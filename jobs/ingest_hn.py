"""
HN 'Who's Hiring' ingestion job.
Cadence: Monthly on the 1st at 02:00 UTC
Yield: 15-25 leads/month
"""

import re
import logging
import requests
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client
from packages.shared.constants import HN_API_BASE, HN_FUNDING_KEYWORDS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FUNDING_REGEX = re.compile("|".join(HN_FUNDING_KEYWORDS), re.IGNORECASE)


def find_whos_hiring_thread():
    """Find the most recent 'Who is hiring?' thread."""
    resp = requests.get(f"{HN_API_BASE}/askstories.json", timeout=30)
    resp.raise_for_status()
    story_ids = resp.json()

    for story_id in story_ids[:30]:
        item = requests.get(f"{HN_API_BASE}/item/{story_id}.json", timeout=15).json()
        if item and re.match(r"^Ask HN: Who is hiring\?", item.get("title", ""), re.IGNORECASE):
            logger.info(f"Found Who's Hiring thread: {item['title']} (id={story_id})")
            return item

    logger.warning("No 'Who is hiring?' thread found in recent Ask HN stories")
    return None


def extract_company_from_comment(text: str) -> dict:
    """Extract company info from a HN hiring comment."""
    if not text:
        return {}

    # HN format: "CompanyName | Role | Location | Remote | ..."
    parts = text.split("|")
    company_name = parts[0].strip() if parts else ""

    # Clean up company name
    company_name = re.sub(r"\(https?://[^\)]+\)", "", company_name).strip()
    company_name = re.sub(r"https?://\S+", "", company_name).strip()

    if not company_name or len(company_name) < 2 or len(company_name) > 100:
        return {}

    # Extract URL if present
    url_match = re.search(r"https?://[^\s\)]+", text)
    source_url = url_match.group(0) if url_match else None

    # Extract funding info
    funding_info = {}
    for keyword in HN_FUNDING_KEYWORDS:
        match = re.search(keyword, text, re.IGNORECASE)
        if match:
            funding_info["matched_keyword"] = match.group(0)
            break

    return {
        "company_name": company_name,
        "source_url": source_url,
        "funding_info": funding_info,
        "raw_text": text[:2000],
    }


def main():
    """Main ingestion function."""
    logger.info("Starting HN Who's Hiring ingestion...")

    thread = find_whos_hiring_thread()
    if not thread:
        return

    supabase = get_supabase_service_client()
    kids = thread.get("kids", [])
    logger.info(f"Processing {len(kids)} top-level comments")

    inserted = 0
    skipped = 0
    seen_companies = set()

    for comment_id in kids:
        try:
            comment = requests.get(f"{HN_API_BASE}/item/{comment_id}.json", timeout=15).json()
            if not comment or comment.get("deleted") or comment.get("dead"):
                continue

            text = comment.get("text", "")

            # Only interested in comments with funding keywords
            if not FUNDING_REGEX.search(text):
                continue

            data = extract_company_from_comment(text)
            if not data.get("company_name"):
                continue

            # Dedupe by company name (case-insensitive)
            key = data["company_name"].lower()
            if key in seen_companies:
                skipped += 1
                continue
            seen_companies.add(key)

            # Check if already exists in raw_leads
            existing = supabase.table("raw_leads").select("id").eq(
                "company_name", data["company_name"]
            ).eq("source", "hn").execute()

            if existing.data:
                skipped += 1
                continue

            # Insert
            supabase.table("raw_leads").insert({
                "source": "hn",
                "company_name": data["company_name"],
                "source_url": data.get("source_url") or f"https://news.ycombinator.com/item?id={comment_id}",
                "raw_data": {
                    "comment_id": comment_id,
                    "thread_id": thread["id"],
                    "text": data["raw_text"],
                    "funding_info": data.get("funding_info", {}),
                },
                "status": "pending",
            }).execute()

            inserted += 1

        except Exception as e:
            logger.error(f"Error processing comment {comment_id}: {e}")
            continue

    logger.info(f"HN ingestion complete: {inserted} inserted, {skipped} skipped")


if __name__ == "__main__":
    main()
