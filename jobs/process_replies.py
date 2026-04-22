"""
Reply classifier and auto-action engine.
Cadence: Every 5 minutes
Polls Gmail for unread replies, classifies intent, auto-actions high-confidence.
"""

import os
import logging
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from packages.shared.gmail_client import get_unread_messages, mark_as_read
from packages.shared.llm_client import classify_reply
from packages.shared.resend_client import send_email
from packages.shared.constants import AUTO_ACTION_THRESHOLDS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def handle_auto_action(classification: str, confidence: int, lead: dict, proposed_reply: str, supabase) -> bool:
    """Execute auto-action if confidence meets threshold. Returns True if auto-actioned."""
    threshold = AUTO_ACTION_THRESHOLDS.get(classification, {})
    min_conf = threshold.get("min_confidence", 999)
    action = threshold.get("action", "flag_for_review")

    if confidence < min_conf or action == "flag_for_review":
        return False

    if action == "send_calcom_link":
        # Auto-send Cal.com booking link
        calcom_url = os.getenv("CALCOM_BOOKING_URL", "https://cal.com/nikhil/15min")
        first_name = (lead.get("ceo_name", "") or "").split(" ")[0] or "there"

        booking_reply = f"""Great, {first_name}. Grab any 15-min slot that works:

{calcom_url}

Looking forward to chatting.

Nikhil"""

        send_email(
            to_email=lead.get("ceo_email", ""),
            subject=f"Re: {lead.get('_original_subject', 'Revenue Intelligence')}",
            body=booking_reply,
        )
        supabase.table("leads").update({"status": "replied"}).eq("id", lead["id"]).execute()
        logger.info(f"Auto-sent Cal.com link to {lead.get('ceo_email')}")
        return True

    elif action == "archive_lead":
        supabase.table("leads").update({"status": "archived"}).eq("id", lead["id"]).execute()
        # Stop campaigns
        supabase.table("campaign_steps").update({
            "state": "stopped", "stop_reason": "not_interested"
        }).eq("lead_id", lead["id"]).in_("state", ["pending", "in_progress"]).execute()
        logger.info(f"Auto-archived lead {lead.get('company_name')}")
        return True

    elif action == "move_to_nurture":
        supabase.table("leads").update({"status": "nurture"}).eq("id", lead["id"]).execute()
        # Send brief reply
        first_name = (lead.get("ceo_name", "") or "").split(" ")[0] or "there"
        nurture_reply = f"""Totally get it, {first_name}. I'll reach back in Q3 when timing might be better.

Best of luck with {lead.get('company_name', 'everything')} in the meantime.

Nikhil"""
        send_email(
            to_email=lead.get("ceo_email", ""),
            subject=f"Re: {lead.get('_original_subject', 'Revenue Intelligence')}",
            body=nurture_reply,
        )
        logger.info(f"Auto-moved {lead.get('company_name')} to nurture")
        return True

    return False


def main():
    """Poll Gmail, classify replies, execute auto-actions."""
    logger.info("Starting reply processor...")

    supabase = get_supabase_service_client()
    tenant_id = get_tenant_id()

    # Get unread messages
    messages = get_unread_messages(max_results=20)
    if not messages:
        logger.info("No unread messages")
        return

    processed = 0
    auto_actioned = 0
    flagged = 0

    for msg in messages:
        try:
            sender_email = msg.get("sender_email", "").lower()
            if not sender_email:
                continue

            # Look up sender in leads
            lead_result = supabase.table("leads").select("*").ilike(
                "ceo_email", sender_email
            ).execute()

            if not lead_result.data:
                # Not a prospect reply, skip
                mark_as_read(msg["gmail_message_id"])
                continue

            lead = lead_result.data[0]
            reply_text = msg.get("body", "")

            if not reply_text.strip():
                mark_as_read(msg["gmail_message_id"])
                continue

            # Classify the reply
            try:
                classification = classify_reply(reply_text)
            except Exception as e:
                logger.error(f"Classification failed: {e}")
                classification = {
                    "classification": "other",
                    "confidence": 50,
                    "proposed_action": "Manual review needed",
                    "proposed_reply": "",
                }

            # Record inbound message
            inbound_msg = supabase.table("messages").insert({
                "lead_id": lead["id"],
                "channel": "email",
                "direction": "inbound",
                "subject": msg.get("subject", ""),
                "body": reply_text,
                "replied_at": datetime.now(timezone.utc).isoformat(),
                "gmail_message_id": msg["gmail_message_id"],
            }).execute()

            message_id = inbound_msg.data[0]["id"] if inbound_msg.data else None

            # Update lead status
            supabase.table("leads").update({"status": "replied"}).eq("id", lead["id"]).execute()

            # Stop active campaigns for this lead
            supabase.table("campaign_steps").update({
                "state": "stopped",
                "stop_reason": "prospect_replied",
            }).eq("lead_id", lead["id"]).in_("state", ["pending", "in_progress"]).execute()

            # Try auto-action
            lead["_original_subject"] = msg.get("subject", "")
            was_auto = handle_auto_action(
                classification["classification"],
                classification.get("confidence", 0),
                lead,
                classification.get("proposed_reply", ""),
                supabase,
            )

            # Record reply classification
            if message_id:
                supabase.table("replies").insert({
                    "message_id": message_id,
                    "raw_text": reply_text,
                    "classification": classification["classification"],
                    "confidence": classification.get("confidence", 50),
                    "proposed_action": classification.get("proposed_action", ""),
                    "proposed_reply": classification.get("proposed_reply", ""),
                    "status": "auto_actioned" if was_auto else "pending_review",
                    "actioned_at": datetime.now(timezone.utc).isoformat() if was_auto else None,
                }).execute()

            if was_auto:
                auto_actioned += 1
            else:
                flagged += 1

            # Mark Gmail message as read
            mark_as_read(msg["gmail_message_id"])
            processed += 1

        except Exception as e:
            logger.error(f"Error processing reply from {msg.get('sender_email')}: {e}")
            continue

    logger.info(f"Replies: {processed} processed, {auto_actioned} auto-actioned, {flagged} flagged")


if __name__ == "__main__":
    main()
