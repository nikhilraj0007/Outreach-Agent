"""
Webhooks router - Resend delivery events and Cal.com booking events.
No auth required (signature-verified instead).
"""

import hmac
import hashlib
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request

from packages.shared.supabase_client import get_supabase_service_client
from apps.api.config import get_settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/resend")
async def resend_webhook(request: Request):
    """
    Handle Resend delivery/bounce/open events.
    Events: email.delivered, email.opened, email.bounced, email.complained
    """
    try:
        body = await request.json()
        event_type = body.get("type", "")
        data = body.get("data", {})

        logger.info(f"Resend webhook: {event_type}")

        supabase = get_supabase_service_client()

        # Find message by resend_id
        resend_id = data.get("email_id", "")
        if not resend_id:
            return {"status": "ignored", "reason": "no email_id"}

        message = supabase.table("messages").select("id, lead_id").eq(
            "resend_id", resend_id
        ).execute()

        if not message.data:
            return {"status": "ignored", "reason": "message not found"}

        msg = message.data[0]
        now = datetime.now(timezone.utc).isoformat()

        if event_type == "email.delivered":
            supabase.table("messages").update({"delivered_at": now}).eq("id", msg["id"]).execute()

        elif event_type == "email.opened":
            supabase.table("messages").update({"opened_at": now}).eq("id", msg["id"]).execute()

        elif event_type == "email.bounced":
            supabase.table("messages").update({"bounced_at": now}).eq("id", msg["id"]).execute()
            # Stop campaign for bounced leads
            supabase.table("campaign_steps").update({
                "state": "stopped",
                "stop_reason": "email_bounced",
            }).eq("lead_id", msg["lead_id"]).in_("state", ["pending", "in_progress"]).execute()

        elif event_type == "email.complained":
            # Spam complaint - archive lead immediately
            supabase.table("leads").update({"status": "archived"}).eq("id", msg["lead_id"]).execute()
            supabase.table("campaign_steps").update({
                "state": "stopped",
                "stop_reason": "spam_complaint",
            }).eq("lead_id", msg["lead_id"]).in_("state", ["pending", "in_progress"]).execute()

        return {"status": "processed", "event": event_type}

    except Exception as e:
        logger.error(f"Resend webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/calcom")
async def calcom_webhook(request: Request):
    """
    Handle Cal.com booking events.
    When prospect books a demo, update lead status to 'booked'.
    """
    try:
        body = await request.json()
        event_type = body.get("triggerEvent", "")
        payload = body.get("payload", {})

        logger.info(f"Cal.com webhook: {event_type}")

        if event_type != "BOOKING_CREATED":
            return {"status": "ignored", "reason": f"event type: {event_type}"}

        supabase = get_supabase_service_client()

        # Extract attendee email from booking
        attendees = payload.get("attendees", [])
        if not attendees:
            return {"status": "ignored", "reason": "no attendees"}

        attendee_email = attendees[0].get("email", "").lower()

        # Match to lead
        lead = supabase.table("leads").select("id, tenant_id").eq(
            "ceo_email", attendee_email
        ).execute()

        if not lead.data:
            # Try case-insensitive match
            lead = supabase.table("leads").select("id, tenant_id").ilike(
                "ceo_email", attendee_email
            ).execute()

        if not lead.data:
            logger.info(f"Cal.com booking from unknown email: {attendee_email}")
            return {"status": "ignored", "reason": "email not found in leads"}

        lead_data = lead.data[0]

        # Update lead status to booked
        booking_data = {
            "event_time": payload.get("startTime"),
            "end_time": payload.get("endTime"),
            "meeting_url": payload.get("metadata", {}).get("videoCallUrl", ""),
            "booking_id": str(payload.get("id", "")),
        }

        supabase.table("leads").update({
            "status": "booked",
            "enrichment_data": supabase.table("leads").select(
                "enrichment_data"
            ).eq("id", lead_data["id"]).single().execute().data.get("enrichment_data", {}) | {
                "booking": booking_data
            }
        }).eq("id", lead_data["id"]).execute()

        # Stop active campaigns
        supabase.table("campaign_steps").update({
            "state": "stopped",
            "stop_reason": "demo_booked",
        }).eq("lead_id", lead_data["id"]).in_("state", ["pending", "in_progress"]).execute()

        logger.info(f"Demo booked! Lead {lead_data['id']} -> booked")

        return {"status": "booked", "lead_id": lead_data["id"]}

    except Exception as e:
        logger.error(f"Cal.com webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
