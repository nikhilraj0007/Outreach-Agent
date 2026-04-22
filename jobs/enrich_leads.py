"""
Lead enrichment pipeline - 8-step enrichment process.
Cadence: Every 15 minutes
Processes up to 20 pending raw_leads per invocation.
"""

import re
import logging
import requests
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from packages.shared.llm_client import classify_industry
from packages.shared.google_cse_client import search_ceo
from packages.shared.smtp_verify import find_and_verify_email
from packages.shared.linkedin_scraper import extract_employee_count, check_for_cfo
from packages.shared.constants import MAX_LEADS_PER_ENRICH_BATCH, ENRICHMENT_CONFIDENCE_THRESHOLD

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def find_company_domain(company_name: str) -> str | None:
    """Step 2: Find company domain by testing common TLDs."""
    clean = re.sub(r"[^a-zA-Z0-9]", "", company_name.lower())

    tlds = [".com", ".io", ".co", ".ai", ".dev", ".app"]

    for tld in tlds:
        domain = f"{clean}{tld}"
        try:
            resp = requests.head(f"https://{domain}", timeout=5, allow_redirects=True)
            if resp.status_code < 400:
                logger.info(f"Found domain: {domain}")
                return domain
        except Exception:
            continue

        try:
            resp = requests.head(f"https://www.{domain}", timeout=5, allow_redirects=True)
            if resp.status_code < 400:
                return domain
        except Exception:
            continue

    return None


def fetch_website_content(domain: str) -> str:
    """Fetch homepage HTML content for industry classification."""
    try:
        resp = requests.get(f"https://{domain}", timeout=15, headers={
            "User-Agent": "Mozilla/5.0 (compatible; OutreachBot/1.0)"
        })
        if resp.status_code == 200:
            return resp.text[:2000]
    except Exception:
        pass
    return ""


def enrich_single_lead(raw_lead: dict, supabase, tenant_id: str) -> dict:
    """Run 8-step enrichment pipeline on a single raw_lead."""
    company_name = raw_lead["company_name"]
    raw_data = raw_lead.get("raw_data", {})
    source = raw_lead["source"]
    steps_completed = 0
    total_steps = 8
    enrichment_data = {}

    logger.info(f"Enriching: {company_name} (source: {source})")

    # Step 1: Dedupe check
    company_domain = raw_data.get("domain") or raw_data.get("website", "")
    if company_domain:
        company_domain = company_domain.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0]

    existing = None
    if company_domain:
        existing = supabase.table("leads").select("id").eq(
            "tenant_id", tenant_id
        ).eq("company_domain", company_domain).execute()

    if existing and existing.data:
        return {"status": "duplicate", "steps": 0}

    steps_completed += 1

    # Step 2: Find company domain
    if not company_domain:
        company_domain = find_company_domain(company_name)
    if company_domain:
        steps_completed += 1
    enrichment_data["domain_found"] = bool(company_domain)

    # Step 3: Industry classification
    industry_tags = []
    if company_domain:
        content = fetch_website_content(company_domain)
        if content:
            try:
                industry_tags = classify_industry(content)
                steps_completed += 1
            except Exception as e:
                logger.warning(f"Industry classification failed: {e}")
    enrichment_data["industry_classified"] = bool(industry_tags)

    # Step 4: Find CEO via Google Custom Search
    ceo_name = raw_data.get("name") or raw_data.get("ceo_name")
    ceo_linkedin = raw_data.get("linkedin_url") or raw_data.get("ceo_linkedin")

    if not ceo_name and company_name:
        try:
            ceo_name, ceo_linkedin = search_ceo(company_name, company_domain)
            if ceo_name:
                steps_completed += 1
        except Exception as e:
            logger.warning(f"CEO search failed: {e}")
    else:
        steps_completed += 1

    enrichment_data["ceo_found"] = bool(ceo_name)

    # Step 5: Email pattern matching + SMTP verification
    ceo_email = raw_data.get("email") or raw_data.get("ceo_email")
    email_verified = False
    catch_all = False

    if not ceo_email and ceo_name and company_domain:
        name_parts = ceo_name.split(" ", 1)
        first_name = name_parts[0] if name_parts else ""
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        if first_name and last_name:
            try:
                ceo_email, email_verified, catch_all = find_and_verify_email(
                    first_name, last_name, company_domain
                )
                steps_completed += 1
            except Exception as e:
                logger.warning(f"Email verification failed: {e}")
    elif ceo_email:
        email_verified = True  # Apollo-provided emails are pre-verified
        steps_completed += 1

    enrichment_data["email_verified"] = email_verified
    enrichment_data["catch_all_detected"] = catch_all

    # Step 6: Employee count from LinkedIn
    employee_count = None
    if company_domain:
        try:
            employee_count = extract_employee_count(company_domain)
            if employee_count:
                steps_completed += 1
        except Exception as e:
            logger.warning(f"Employee count failed: {e}")

    # Step 7: CFO detection
    has_cfo = None
    if company_domain:
        try:
            clean = company_domain.replace("www.", "").split(".")[0]
            linkedin_company_url = f"https://www.linkedin.com/company/{clean}/"
            has_cfo = check_for_cfo(linkedin_company_url)
            steps_completed += 1
        except Exception as e:
            logger.warning(f"CFO check failed: {e}")

    # Step 8: Reddit username linking
    reddit_username = raw_data.get("reddit_username")
    if source in ("reddit_post", "reddit_user") and reddit_username:
        steps_completed += 1

    # Calculate enrichment confidence
    confidence = int((steps_completed / total_steps) * 100)

    # Extract funding info from raw_data
    funding_stage = raw_data.get("funding_stage") or raw_data.get("funding_info", {}).get("matched_keyword")
    funding_amount = raw_data.get("offering_amount") or raw_data.get("funding_amount")

    funding_date = None
    if raw_data.get("funding_date") or raw_data.get("filing_date"):
        try:
            date_str = raw_data.get("funding_date") or raw_data.get("filing_date", "")
            if date_str and len(date_str) >= 10:
                funding_date = date_str[:10]
        except Exception:
            pass

    investors_raw = raw_data.get("investors", [])
    if isinstance(investors_raw, str):
        investors_raw = [i.strip() for i in investors_raw.split(",")]

    # Determine status based on confidence
    status = "enriched" if confidence >= ENRICHMENT_CONFIDENCE_THRESHOLD else "needs_review"

    return {
        "status": status,
        "steps": steps_completed,
        "confidence": confidence,
        "lead_data": {
            "tenant_id": tenant_id,
            "company_name": company_name,
            "company_domain": company_domain,
            "industry_tags": industry_tags,
            "ceo_name": ceo_name,
            "ceo_email": ceo_email,
            "ceo_linkedin": ceo_linkedin,
            "reddit_username": reddit_username,
            "funding_stage": funding_stage,
            "funding_amount": funding_amount,
            "funding_date": funding_date,
            "investors": investors_raw,
            "employee_count": employee_count,
            "has_cfo": has_cfo,
            "enrichment_confidence": confidence,
            "enrichment_data": enrichment_data,
            "sources": [source],
            "status": status,
        },
    }


def main():
    """Process pending raw_leads through enrichment pipeline."""
    logger.info("Starting enrichment pipeline...")

    supabase = get_supabase_service_client()
    tenant_id = get_tenant_id()

    # Get pending raw_leads
    pending = supabase.table("raw_leads").select("*").eq(
        "status", "pending"
    ).order("scraped_at", desc=False).limit(MAX_LEADS_PER_ENRICH_BATCH).execute()

    if not pending.data:
        logger.info("No pending leads to enrich")
        return

    logger.info(f"Processing {len(pending.data)} raw leads")

    enriched = 0
    duplicates = 0
    failed = 0

    for raw_lead in pending.data:
        try:
            # Mark as processing
            supabase.table("raw_leads").update({"status": "processing"}).eq("id", raw_lead["id"]).execute()

            result = enrich_single_lead(raw_lead, supabase, tenant_id)

            if result["status"] == "duplicate":
                supabase.table("raw_leads").update({
                    "status": "duplicate",
                    "processed_at": datetime.now(timezone.utc).isoformat(),
                }).eq("id", raw_lead["id"]).execute()
                duplicates += 1
                continue

            # Insert enriched lead
            lead_data = result["lead_data"]
            supabase.table("leads").insert(lead_data).execute()

            # Run scoring inline
            from jobs.score_leads import calculate_icp_score
            from packages.shared.models import Lead

            lead_obj = Lead(**{**lead_data, "id": "00000000-0000-0000-0000-000000000000",
                              "created_at": datetime.now(timezone.utc),
                              "updated_at": datetime.now(timezone.utc)})
            score = calculate_icp_score(lead_obj)

            # Update score on the lead we just inserted
            supabase.table("leads").update({
                "icp_score": score,
                "status": "scored" if lead_data["status"] == "enriched" else lead_data["status"],
            }).eq("company_name", lead_data["company_name"]).eq(
                "tenant_id", tenant_id
            ).execute()

            # Mark raw_lead as processed
            supabase.table("raw_leads").update({
                "status": "processed",
                "processed_at": datetime.now(timezone.utc).isoformat(),
            }).eq("id", raw_lead["id"]).execute()

            enriched += 1

        except Exception as e:
            logger.error(f"Enrichment failed for {raw_lead.get('company_name')}: {e}")
            supabase.table("raw_leads").update({
                "status": "failed",
                "error_message": str(e)[:500],
            }).eq("id", raw_lead["id"]).execute()
            failed += 1

    logger.info(f"Enrichment done: {enriched} enriched, {duplicates} dupes, {failed} failed")


if __name__ == "__main__":
    main()
