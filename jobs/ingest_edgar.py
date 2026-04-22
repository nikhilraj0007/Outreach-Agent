"""
SEC EDGAR Form D ingestion job.
Cadence: Daily at 05:00 UTC
Yield: 200-500 leads/month (highest volume source)
"""

import re
import logging
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client
from packages.shared.constants import TECH_SIC_CODES, EDGAR_RSS_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "OutreachAgent/1.0 (research@example.com)",
    "Accept": "application/atom+xml",
}


def fetch_form_d_filings():
    """Fetch recent Form D filings from EDGAR RSS feed."""
    try:
        resp = requests.get(EDGAR_RSS_URL, headers=HEADERS, timeout=30)
        resp.raise_for_status()

        root = ET.fromstring(resp.content)
        ns = {"atom": "http://www.w3.org/2005/Atom"}

        entries = root.findall(".//atom:entry", ns)
        logger.info(f"Found {len(entries)} Form D filings")

        filings = []
        for entry in entries:
            title = entry.find("atom:title", ns)
            link = entry.find("atom:link", ns)
            updated = entry.find("atom:updated", ns)
            summary = entry.find("atom:summary", ns)

            company_name = title.text if title is not None else ""
            # Clean up: "Form D - CompanyName (CIK)" -> "CompanyName"
            company_name = re.sub(r"^Form D\s*-?\s*", "", company_name).strip()
            company_name = re.sub(r"\s*\(CIK.*\)$", "", company_name).strip()

            filing_url = link.get("href", "") if link is not None else ""
            filing_date = updated.text if updated is not None else ""
            summary_text = summary.text if summary is not None else ""

            if company_name:
                filings.append({
                    "company_name": company_name,
                    "filing_url": filing_url,
                    "filing_date": filing_date,
                    "summary": summary_text,
                })

        return filings

    except Exception as e:
        logger.error(f"Failed to fetch EDGAR RSS: {e}")
        return []


def parse_filing_details(filing_url: str) -> dict:
    """Parse individual Form D filing page for additional details."""
    try:
        if not filing_url:
            return {}

        resp = requests.get(filing_url, headers=HEADERS, timeout=20)
        if resp.status_code != 200:
            return {}

        text = resp.text

        details = {}

        # Extract offering amount
        amount_match = re.search(r"Total\s+(?:Offering\s+)?Amount.*?\$([0-9,]+)", text, re.IGNORECASE)
        if amount_match:
            amount_str = amount_match.group(1).replace(",", "")
            try:
                details["offering_amount"] = float(amount_str)
            except ValueError:
                pass

        # Extract SIC code
        sic_match = re.search(r"SIC.*?(\d{4})", text)
        if sic_match:
            details["sic_code"] = sic_match.group(1)

        # Extract state
        state_match = re.search(r"State.*?([A-Z]{2})", text)
        if state_match:
            details["state"] = state_match.group(1)

        return details

    except Exception as e:
        logger.warning(f"Failed to parse filing details: {e}")
        return {}


def main():
    """Main ingestion function."""
    logger.info("Starting SEC EDGAR Form D ingestion...")

    supabase = get_supabase_service_client()
    filings = fetch_form_d_filings()

    inserted = 0
    skipped = 0
    filtered = 0

    for filing in filings:
        try:
            company_name = filing["company_name"]

            # Check for duplicates
            existing = supabase.table("raw_leads").select("id").eq(
                "company_name", company_name
            ).eq("source", "edgar").execute()

            if existing.data:
                skipped += 1
                continue

            # Parse filing details
            details = parse_filing_details(filing.get("filing_url", ""))

            # Filter: tech SIC codes only
            sic = details.get("sic_code", "")
            if sic and sic not in TECH_SIC_CODES:
                filtered += 1
                continue

            # Filter: offering amount between $500K and $50M
            amount = details.get("offering_amount", 0)
            if amount and (amount < 500000 or amount > 50000000):
                filtered += 1
                continue

            # Insert
            supabase.table("raw_leads").insert({
                "source": "edgar",
                "company_name": company_name,
                "source_url": filing.get("filing_url"),
                "raw_data": {
                    "filing_date": filing.get("filing_date"),
                    "summary": filing.get("summary"),
                    "offering_amount": amount,
                    "sic_code": sic,
                    "state": details.get("state"),
                },
                "status": "pending",
            }).execute()

            inserted += 1

        except Exception as e:
            logger.error(f"Error processing filing {company_name}: {e}")
            continue

    logger.info(f"EDGAR ingestion: {inserted} inserted, {skipped} dupes, {filtered} filtered")


if __name__ == "__main__":
    main()
