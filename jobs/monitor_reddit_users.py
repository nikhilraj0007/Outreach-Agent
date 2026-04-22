"""
Reddit user watchlist monitor.
Cadence: Hourly (staggered 30 min after post scraper)
Watches known founders for buy-intent signals.
"""

import logging
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from packages.shared.reddit_client import get_user_activity

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Monitor watchlist users for new activity."""
    logger.info("Starting Reddit watchlist monitor...")

    supabase = get_supabase_service_client()
    tenant_id = get_tenant_id()

    # Get active watchlist
    watchlist = supabase.table("reddit_watchlist").select("*").eq(
        "tenant_id", tenant_id
    ).eq("is_active", True).execute()

    if not watchlist.data:
        logger.info("No users on watchlist")
        return

    logger.info(f"Monitoring {len(watchlist.data)} watchlist users")

    total_signals = 0

    for user in watchlist.data:
        username = user["reddit_username"]
        try:
            activity = get_user_activity(username, hours_back=24)

            if activity:
                logger.info(f"u/{username}: {len(activity)} signals detected")

                for signal in activity:
                    # Check for duplicate
                    existing = supabase.table("reddit_signals").select("id").eq(
                        "post_url", signal["post_url"]
                    ).execute()

                    if existing.data:
                        continue

                    # Insert signal
                    supabase.table("reddit_signals").insert({
                        "tenant_id": tenant_id,
                        "lead_id": user.get("linked_lead_id"),
                        "reddit_username": username,
                        "subreddit": signal["subreddit"],
                        "post_url": signal["post_url"],
                        "post_title": signal.get("post_title"),
                        "post_snippet": signal.get("post_snippet"),
                        "signal_type": signal["signal_type"],
                        "signal_strength": signal.get("signal_strength", 50),
                        "surfaced_to_dashboard": False,
                    }).execute()
                    total_signals += 1

                # Update last_activity_at
                supabase.table("reddit_watchlist").update({
                    "last_activity_at": datetime.now(timezone.utc).isoformat(),
                }).eq("id", user["id"]).execute()

        except Exception as e:
            logger.error(f"Error monitoring u/{username}: {e}")
            continue

    logger.info(f"Watchlist monitor: {total_signals} new signals")


if __name__ == "__main__":
    main()
