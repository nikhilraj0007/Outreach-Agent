"""
Reddit posts ingestion job.
Cadence: Hourly
Yield: 100-200 leads/month
Monitors 7 subreddits for buy signals.
"""

import logging
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from packages.shared.reddit_client import scan_subreddit
from packages.shared.constants import REDDIT_SUBREDDITS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Scan all monitored subreddits for signal posts."""
    logger.info("Starting Reddit post ingestion...")

    supabase = get_supabase_service_client()
    tenant_id = get_tenant_id()

    total_signals = 0
    total_leads = 0

    for subreddit in REDDIT_SUBREDDITS:
        try:
            signals = scan_subreddit(subreddit, hours_back=1)
            logger.info(f"r/{subreddit}: {len(signals)} signals found")

            for signal in signals:
                # Check for duplicate signal (same post_url)
                existing = supabase.table("reddit_signals").select("id").eq(
                    "post_url", signal["post_url"]
                ).execute()

                if existing.data:
                    continue

                # Insert signal
                supabase.table("reddit_signals").insert({
                    "tenant_id": tenant_id,
                    "reddit_username": signal.get("reddit_username"),
                    "subreddit": signal["subreddit"],
                    "post_url": signal["post_url"],
                    "post_title": signal.get("post_title"),
                    "post_snippet": signal.get("post_snippet"),
                    "signal_type": signal["signal_type"],
                    "signal_strength": signal.get("signal_strength", 50),
                    "surfaced_to_dashboard": False,
                }).execute()
                total_signals += 1

                # Also insert as raw_lead if it has company-like info
                username = signal.get("reddit_username")
                if username:
                    existing_lead = supabase.table("raw_leads").select("id").eq(
                        "company_name", f"reddit_user_{username}"
                    ).eq("source", "reddit_post").execute()

                    if not existing_lead.data:
                        supabase.table("raw_leads").insert({
                            "source": "reddit_post",
                            "company_name": f"reddit_user_{username}",
                            "source_url": signal["post_url"],
                            "raw_data": {
                                "reddit_username": username,
                                "subreddit": signal["subreddit"],
                                "post_title": signal.get("post_title"),
                                "post_snippet": signal.get("post_snippet"),
                                "signal_type": signal["signal_type"],
                                "signal_strength": signal.get("signal_strength"),
                            },
                            "status": "pending",
                        }).execute()
                        total_leads += 1

        except Exception as e:
            logger.error(f"Error scanning r/{subreddit}: {e}")
            continue

    logger.info(f"Reddit ingestion: {total_signals} signals, {total_leads} new leads")


if __name__ == "__main__":
    main()
