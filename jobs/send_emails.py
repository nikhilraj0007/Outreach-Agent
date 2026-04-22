"""
Email Campaign Engine - 3-email sequence sender.
Cadence: Every 15 min during US business hours (9 AM - 6 PM Eastern)
Handles ramp schedule, kill switch, timezone-aware sending.
"""

import os
import logging
from datetime import datetime, timezone, timedelta, date
import pytz

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from packages.shared.resend_client import send_email
from packages.shared.llm_client import personalize_email
from packages.shared.constants import RAMP_SCHEDULE

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_kill_switch(supabase, tenant_id: str) -> tuple[bool, str]:
    """Check both layers of the kill switch. Returns (can_send, reason)."""
    # Layer 1: Environment variable
    email_enabled = os.getenv("EMAIL_SENDING_ENABLED", "false").lower() == "true"
    if not email_enabled:
        # Also check campaign config
        campaigns = supabase.table("campaigns").select("config").eq(
            "tenant_id", tenant_id
        ).eq("channel", "email").eq("is_active", True).execute()
        if campaigns.data:
            config = campaigns.data[0].get("config", {})
            email_enabled = config.get("email_sending_enabled", False)

    if not email_enabled:
        return False, "EMAIL_SENDING_ENABLED is false"

    # Layer 2: Loom URL
    loom_url = os.getenv("LOOM_DEMO_URL", "")
    if not loom_url:
        campaigns = supabase.table("campaigns").select("config").eq(
            "tenant_id", tenant_id
        ).eq("channel", "email").eq("is_active", True).execute()
        if campaigns.data:
            loom_url = campaigns.data[0].get("config", {}).get("loom_url", "")

    if not loom_url:
        return False, "LOOM_DEMO_URL not set"

    return True, loom_url


def get_daily_limit(supabase, tenant_id: str) -> tuple[int, int]:
    """Get today's send limit and current count. Returns (limit, sent)."""
    today = date.today().isoformat()

    result = supabase.table("daily_send_limits").select("*").eq(
        "tenant_id", tenant_id
    ).eq("date", today).execute()

    if result.data:
        row = result.data[0]
        return row["limit_count"], row["sent_count"]

    # Create today's limit based on ramp schedule
    campaigns = supabase.table("campaigns").select("config, created_at").eq(
        "tenant_id", tenant_id
    ).eq("channel", "email").eq("is_active", True).execute()

    if not campaigns.data:
        return 0, 0

    campaign_created = campaigns.data[0].get("created_at", datetime.now(timezone.utc).isoformat())
    try:
        created_date = datetime.fromisoformat(campaign_created.replace("Z", "+00:00")).date()
        days_active = (date.today() - created_date).days + 1
    except Exception:
        days_active = 1

    daily_cap = 15  # default
    for ramp in RAMP_SCHEDULE:
        if ramp["day_range_start"] <= days_active <= ramp["day_range_end"]:
            daily_cap = ramp["daily_cap"]
            break

    supabase.table("daily_send_limits").insert({
        "date": today,
        "tenant_id": tenant_id,
        "limit_count": daily_cap,
        "sent_count": 0,
    }).execute()

    return daily_cap, 0


def is_in_send_window(lead_timezone: str) -> bool:
    """Check if current time is within 9 AM - 6 PM in the lead's timezone."""
    try:
        tz = pytz.timezone(lead_timezone or "America/New_York")
    except pytz.UnknownTimeZoneError:
        tz = pytz.timezone("America/New_York")

    lead_time = datetime.now(tz)

    # Only send Mon-Fri
    if lead_time.weekday() >= 5:
        return False

    # Only send 9 AM - 6 PM
    if lead_time.hour < 9 or lead_time.hour >= 18:
        return False

    return True


def main():
    """Process pending campaign steps and send emails."""
    logger.info("Starting email campaign engine...")

    supabase = get_supabase_service_client()
    tenant_id = get_tenant_id()

    # Kill switch check
    can_send, reason = check_kill_switch(supabase, tenant_id)
    if not can_send:
        logger.info(f"Kill switch active: {reason}")
        return

    loom_url = reason  # If can_send is True, reason contains the loom_url

    # Daily limit check
    limit, sent = get_daily_limit(supabase, tenant_id)
    remaining = limit - sent
    if remaining <= 0:
        logger.info(f"Daily limit reached: {sent}/{limit}")
        return

    # Get campaign config
    campaigns = supabase.table("campaigns").select("*").eq(
        "tenant_id", tenant_id
    ).eq("channel", "email").eq("is_active", True).execute()

    if not campaigns.data:
        logger.info("No active email campaigns")
        return

    campaign = campaigns.data[0]
    min_score = int(campaign.get("config", {}).get("min_score_to_send", 0))

    # Get pending campaign steps
    now = datetime.now(timezone.utc).isoformat()
    steps = supabase.table("campaign_steps").select(
        "*, leads(*)"
    ).in_("state", ["pending", "in_progress"]).lte(
        "next_action_due_at", now
    ).order("next_action_due_at", desc=False).limit(remaining).execute()

    if not steps.data:
        # If no active steps, enroll new scored leads
        enroll_new_leads(supabase, tenant_id, campaign, min_score, remaining)
        return

    sent_count = 0
    for step in steps.data:
        lead = step.get("leads", {})

        # Hard stop conditions
        if not lead:
            continue
        if lead.get("status") in ("replied", "booked", "signed", "rejected", "archived"):
            continue
        if (lead.get("icp_score") or 0) < min_score:
            continue
        if not is_in_send_window(lead.get("timezone", "America/New_York")):
            continue

        # Check for bounce
        bounced = supabase.table("messages").select("id").eq(
            "lead_id", lead["id"]
        ).not_.is_("bounced_at", "null").execute()
        if bounced.data:
            supabase.table("campaign_steps").update({
                "state": "stopped", "stop_reason": "bounced"
            }).eq("id", step["id"]).execute()
            continue

        # Generate and send email
        current_step = step.get("current_step", 0)
        email_step = current_step + 1

        try:
            first_name = (lead.get("ceo_name", "") or "").split(" ")[0] or "there"
            lead_data = {
                "company_name": lead.get("company_name", ""),
                "industry_tags": ", ".join(lead.get("industry_tags", [])),
                "funding_stage": lead.get("funding_stage", "Seed"),
                "funding_amount": lead.get("funding_amount", ""),
                "investors": ", ".join(lead.get("investors", [])) if lead.get("investors") else "",
                "ceo_first_name": first_name,
                "loom_url": loom_url,
                "loom_url_or_empty": loom_url,
                "industry": (lead.get("industry_tags") or ["SaaS"])[0],
                "funding_amount_formatted": f"${int(lead.get('funding_amount', 0)):,}" if lead.get("funding_amount") else "funding",
                "lead_investor": (lead.get("investors") or ["investors"])[0] if lead.get("investors") else "investors",
                "funding_timeframe": "recently",
                "first_name": first_name,
            }

            email = personalize_email(email_step, lead_data)
            subject = email.get("subject", f"Quick question about {lead.get('company_name', '')}")
            body = email.get("body", "")

            if not body:
                logger.warning(f"Empty email body for lead {lead['id']}")
                continue

            # Send via Resend
            result = send_email(
                to_email=lead.get("ceo_email", ""),
                subject=subject,
                body=body,
            )

            if result:
                # Record message
                supabase.table("messages").insert({
                    "lead_id": lead["id"],
                    "campaign_step_id": step["id"],
                    "channel": "email",
                    "direction": "outbound",
                    "subject": subject,
                    "body": body,
                    "sent_at": datetime.now(timezone.utc).isoformat(),
                    "resend_id": result.get("id"),
                }).execute()

                # Update campaign step
                next_step = email_step
                if next_step >= 3:
                    supabase.table("campaign_steps").update({
                        "state": "completed",
                        "current_step": next_step,
                        "last_action_at": datetime.now(timezone.utc).isoformat(),
                    }).eq("id", step["id"]).execute()

                    # Move lead to nurture after full sequence
                    supabase.table("leads").update({"status": "nurture"}).eq("id", lead["id"]).execute()
                else:
                    # Schedule next step
                    days_gap = 4 if next_step == 1 else 6  # Day 4 for step 2, Day 10 for step 3
                    next_due = datetime.now(timezone.utc) + timedelta(days=days_gap)

                    supabase.table("campaign_steps").update({
                        "state": "in_progress",
                        "current_step": next_step,
                        "last_action_at": datetime.now(timezone.utc).isoformat(),
                        "next_action_due_at": next_due.isoformat(),
                    }).eq("id", step["id"]).execute()

                # Update daily counter
                today = date.today().isoformat()
                supabase.table("daily_send_limits").update({
                    "sent_count": sent + sent_count + 1,
                }).eq("date", today).eq("tenant_id", tenant_id).execute()

                sent_count += 1
                logger.info(f"Sent email {email_step} to {lead.get('ceo_email')}")

        except Exception as e:
            logger.error(f"Failed to send to {lead.get('ceo_email')}: {e}")
            continue

    logger.info(f"Campaign engine: {sent_count} emails sent")


def enroll_new_leads(supabase, tenant_id, campaign, min_score, max_count):
    """Enroll scored leads into the email campaign."""
    scored_leads = supabase.table("leads").select("id, timezone").eq(
        "tenant_id", tenant_id
    ).eq("status", "scored").gte(
        "icp_score", min_score
    ).order("icp_score", desc=True).limit(max_count).execute()

    enrolled = 0
    for lead in (scored_leads.data or []):
        if not is_in_send_window(lead.get("timezone", "America/New_York")):
            continue

        # Create campaign step
        supabase.table("campaign_steps").insert({
            "lead_id": lead["id"],
            "campaign_id": campaign["id"],
            "current_step": 0,
            "state": "pending",
            "next_action_due_at": datetime.now(timezone.utc).isoformat(),
        }).execute()

        supabase.table("leads").update({"status": "sequenced"}).eq("id", lead["id"]).execute()
        enrolled += 1

    if enrolled:
        logger.info(f"Enrolled {enrolled} new leads into email campaign")


if __name__ == "__main__":
    main()
