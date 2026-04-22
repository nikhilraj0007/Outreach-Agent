"""
Replies router - Pending replies, approve, dismiss, edit.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id

router = APIRouter()


@router.get("/pending")
async def list_pending_replies(
    limit: int = Query(20, ge=1, le=50),
):
    """List replies awaiting approval, sorted by oldest first (2-hour SLA)."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("replies").select(
            "*, messages(*, leads(company_name, ceo_name, ceo_email, icp_score, status))"
        ).eq("status", "pending_review").order(
            "created_at", desc=False
        ).limit(limit).execute()

        return {"replies": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("")
async def list_all_replies(
    status: Optional[str] = None,
    limit: int = Query(50, ge=1, le=100),
    page: int = Query(1, ge=1),
):
    """List all replies with optional status filter."""
    try:
        supabase = get_supabase_service_client()

        query = supabase.table("replies").select(
            "*, messages(*, leads(company_name, ceo_name, ceo_email))",
            count="exact"
        )

        if status:
            query = query.eq("status", status)

        offset = (page - 1) * limit
        result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()

        return {
            "replies": result.data,
            "total": result.count,
            "page": page,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{reply_id}/approve")
async def approve_reply(reply_id: str, body: Optional[dict] = None):
    """Approve and send the proposed reply via Resend."""
    try:
        supabase = get_supabase_service_client()

        # Get reply + original message + lead
        reply_data = supabase.table("replies").select(
            "*, messages(*, leads(ceo_email, ceo_name, company_name))"
        ).eq("id", reply_id).single().execute()

        if not reply_data.data:
            raise HTTPException(status_code=404, detail="Reply not found")

        reply = reply_data.data
        message = reply.get("messages", {})
        lead = message.get("leads", {})

        # Use custom reply text if provided, otherwise use proposed_reply
        reply_text = (body or {}).get("proposed_reply", reply.get("proposed_reply", ""))
        if not reply_text:
            raise HTTPException(status_code=400, detail="No reply text to send")

        # Send via Resend
        from packages.shared.resend_client import send_email

        original_subject = message.get("subject", "")
        subject = f"Re: {original_subject}" if not original_subject.startswith("Re:") else original_subject

        send_result = send_email(
            to_email=lead.get("ceo_email", ""),
            subject=subject,
            body=reply_text,
        )

        # Update reply status
        supabase.table("replies").update({
            "status": "approved",
            "proposed_reply": reply_text,
            "actioned_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", reply_id).execute()

        # Create outbound message record
        if send_result:
            supabase.table("messages").insert({
                "lead_id": message.get("lead_id"),
                "channel": "email",
                "direction": "outbound",
                "subject": subject,
                "body": reply_text,
                "sent_at": datetime.now(timezone.utc).isoformat(),
                "resend_id": send_result.get("id"),
            }).execute()

        return {"status": "approved", "sent": bool(send_result)}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{reply_id}/dismiss")
async def dismiss_reply(reply_id: str):
    """Dismiss a reply without sending."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("replies").update({
            "status": "dismissed",
            "actioned_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", reply_id).execute()

        return {"status": "dismissed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{reply_id}")
async def edit_reply(reply_id: str, updates: dict):
    """Edit the proposed reply text before approving."""
    try:
        supabase = get_supabase_service_client()

        allowed = {"proposed_reply", "proposed_action"}
        clean = {k: v for k, v in updates.items() if k in allowed}

        result = supabase.table("replies").update(clean).eq("id", reply_id).execute()

        return {"reply": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
