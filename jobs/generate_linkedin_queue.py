"""
LinkedIn Queue Generator - Nightly queue of 10-15 cards.
Cadence: Daily 22:30 IST (17:00 UTC)
5 template variants with deterministic rotation.
"""

import os
import logging
from datetime import datetime, timezone, timedelta

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from packages.shared.constants import LINKEDIN_VARIANTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

VARIANT_KEYS = list(LINKEDIN_VARIANTS.keys())


def get_variant_for_lead(lead_id: str) -> str:
    """Deterministic variant assignment based on lead_id."""
    hex_id = lead_id.replace("-", "")
    idx = int(hex_id[:8], 16) % len(VARIANT_KEYS)
    return VARIANT_KEYS[idx]


def fill_template(template: str, lead: dict) -> str:
    """Fill a template with lead data."""
    first_name = (lead.get("ceo_name", "") or "").split(" ")[0] or "there"
    loom_url = os.getenv("LOOM_DEMO_URL", "")
    calcom_url = os.getenv("CALCOM_BOOKING_URL", "https://cal.com/nikhil/15min")

    investors = lead.get("investors", [])
    lead_investor = investors[0] if investors and isinstance(investors, list) else "investors"

    return template.format(
        first_name=first_name,
        company_name=lead.get("company_name", "your company"),
        round_type=lead.get("funding_stage", "funding"),
        lead_investor=lead_investor,
        stage=lead.get("funding_stage", "funded"),
        loom_url=loom_url or "[Loom URL]",
        calcom_url=calcom_url,
    )


def main():
    """Generate nightly LinkedIn queue."""
    logger.info("Generating LinkedIn queue...")

    supabase = get_supabase_service_client()
    tenant_id = get_tenant_id()

    queue_items = []

    # Priority 1: Breakup messages (Day-8, 0-2 cards)
    breakups = supabase.table("linkedin_queue").select("*, leads(*)").eq(
        "tenant_id", tenant_id
    ).eq("status", "accepted").execute()

    for item in (breakups.data or []):
        if not item.get("marked_accepted_at"):
            continue
        try:
            accepted_dt = datetime.fromisoformat(item["marked_accepted_at"].replace("Z", "+00:00"))
            days_since = (datetime.now(timezone.utc) - accepted_dt).days

            if days_since >= 8:
                lead = item.get("leads", {})
                variant_key = get_variant_for_lead(item["lead_id"])
                variant = LINKEDIN_VARIANTS[variant_key]
                draft = fill_template(variant["breakup"], lead)

                queue_items.append({
                    "tenant_id": tenant_id,
                    "lead_id": item["lead_id"],
                    "stage": "breakup",
                    "draft_text": draft,
                    "template_used": f"variant_{variant_key}_breakup",
                    "status": "queued",
                })
        except Exception:
            continue

    # Priority 2: Day-3 follow-ups (2-3 cards)
    for item in (breakups.data or []):
        if not item.get("marked_accepted_at"):
            continue
        try:
            accepted_dt = datetime.fromisoformat(item["marked_accepted_at"].replace("Z", "+00:00"))
            days_since = (datetime.now(timezone.utc) - accepted_dt).days

            if 3 <= days_since < 8:
                lead = item.get("leads", {})
                variant_key = get_variant_for_lead(item["lead_id"])
                variant = LINKEDIN_VARIANTS[variant_key]
                draft = fill_template(variant["followup_3"], lead)

                queue_items.append({
                    "tenant_id": tenant_id,
                    "lead_id": item["lead_id"],
                    "stage": "followup_3",
                    "draft_text": draft,
                    "template_used": f"variant_{variant_key}_followup3",
                    "status": "queued",
                })
        except Exception:
            continue

    # Priority 3: Day-0 follow-ups for recently accepted (3-5 cards)
    for item in (breakups.data or []):
        if not item.get("marked_accepted_at"):
            continue
        try:
            accepted_dt = datetime.fromisoformat(item["marked_accepted_at"].replace("Z", "+00:00"))
            days_since = (datetime.now(timezone.utc) - accepted_dt).days

            if days_since < 1:
                lead = item.get("leads", {})
                variant_key = get_variant_for_lead(item["lead_id"])
                variant = LINKEDIN_VARIANTS[variant_key]
                draft = fill_template(variant["followup_0"], lead)

                queue_items.append({
                    "tenant_id": tenant_id,
                    "lead_id": item["lead_id"],
                    "stage": "followup_0",
                    "draft_text": draft,
                    "template_used": f"variant_{variant_key}_followup0",
                    "status": "queued",
                })
        except Exception:
            continue

    # Priority 4: New connection requests (5-7 cards)
    new_connections_needed = max(0, 15 - len(queue_items))

    # Find scored leads with ICP >= 65, no prior LinkedIn activity
    existing_linkedin_leads = supabase.table("linkedin_queue").select("lead_id").eq(
        "tenant_id", tenant_id
    ).execute()
    existing_lead_ids = {item["lead_id"] for item in (existing_linkedin_leads.data or [])}

    scored_leads = supabase.table("leads").select("*").eq(
        "tenant_id", tenant_id
    ).in_("status", ["scored", "enriched", "sequenced"]).gte(
        "icp_score", 65
    ).not_.is_("ceo_linkedin", "null").order(
        "icp_score", desc=True
    ).limit(new_connections_needed + 10).execute()

    for lead in (scored_leads.data or []):
        if len(queue_items) >= 15:
            break
        if lead["id"] in existing_lead_ids:
            continue

        variant_key = get_variant_for_lead(lead["id"])
        variant = LINKEDIN_VARIANTS[variant_key]
        draft = fill_template(variant["connect"], lead)

        queue_items.append({
            "tenant_id": tenant_id,
            "lead_id": lead["id"],
            "stage": "connect",
            "draft_text": draft,
            "template_used": f"variant_{variant_key}_connect",
            "status": "queued",
        })

    # Insert all queue items
    if queue_items:
        supabase.table("linkedin_queue").insert(queue_items).execute()

    logger.info(f"LinkedIn queue: {len(queue_items)} cards generated")
    for item in queue_items:
        logger.info(f"  {item['stage']}: lead {item['lead_id'][:8]}... ({item['template_used']})")


if __name__ == "__main__":
    main()
