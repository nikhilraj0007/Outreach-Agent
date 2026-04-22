"""
Metrics router - Weekly/daily pipeline metrics.
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone, timedelta

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id

router = APIRouter()


@router.get("/weekly")
async def weekly_metrics():
    """Pipeline metrics for the past 7 days."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        now = datetime.now(timezone.utc)
        week_ago = (now - timedelta(days=7)).isoformat()

        # New leads this week
        new_leads = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).gte("created_at", week_ago).execute()

        # Emails sent this week
        emails_sent = supabase.table("messages").select("id", count="exact").eq(
            "direction", "outbound"
        ).eq("channel", "email").gte("sent_at", week_ago).execute()

        # Replies received this week
        replies_recv = supabase.table("replies").select("id", count="exact").gte(
            "created_at", week_ago
        ).execute()

        # Demos booked this week
        booked = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).eq("status", "booked").gte("updated_at", week_ago).execute()

        # Source breakdown
        all_leads = supabase.table("leads").select("sources").eq(
            "tenant_id", tenant_id
        ).gte("created_at", week_ago).execute()

        source_counts = {}
        for lead in all_leads.data:
            for src in (lead.get("sources") or []):
                source_counts[src] = source_counts.get(src, 0) + 1

        top_sources = sorted(
            [{"source": k, "count": v} for k, v in source_counts.items()],
            key=lambda x: x["count"],
            reverse=True,
        )

        # Conversion funnel
        total_leads = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).execute()

        sequenced = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).in_("status", ["sequenced", "replied", "booked", "signed"]).execute()

        replied = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).in_("status", ["replied", "booked", "signed"]).execute()

        booked_total = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).in_("status", ["booked", "signed"]).execute()

        signed_total = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).eq("status", "signed").execute()

        return {
            "period": "7d",
            "weekly": {
                "new_leads": new_leads.count or 0,
                "emails_sent": emails_sent.count or 0,
                "replies_received": replies_recv.count or 0,
                "demos_booked": booked.count or 0,
            },
            "funnel": {
                "total_leads": total_leads.count or 0,
                "sequenced": sequenced.count or 0,
                "replied": replied.count or 0,
                "booked": booked_total.count or 0,
                "signed": signed_total.count or 0,
            },
            "top_sources": top_sources[:5],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/daily")
async def daily_metrics():
    """Today's activity summary."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0).isoformat()

        # Today's numbers
        new_leads = supabase.table("leads").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).gte("created_at", today).execute()

        emails_sent = supabase.table("messages").select("id", count="exact").eq(
            "direction", "outbound"
        ).eq("channel", "email").gte("sent_at", today).execute()

        replies = supabase.table("replies").select("id", count="exact").gte(
            "created_at", today
        ).execute()

        pending_replies = supabase.table("replies").select("id", count="exact").eq(
            "status", "pending_review"
        ).execute()

        queued_linkedin = supabase.table("linkedin_queue").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).eq("status", "queued").execute()

        unsurfaced_reddit = supabase.table("reddit_signals").select("id", count="exact").eq(
            "tenant_id", tenant_id
        ).eq("surfaced_to_dashboard", False).execute()

        # Send limit
        today_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        send_limit = supabase.table("daily_send_limits").select("*").eq(
            "tenant_id", tenant_id
        ).eq("date", today_date).execute()

        limit_data = send_limit.data[0] if send_limit.data else {"limit_count": 0, "sent_count": 0}

        return {
            "today": {
                "new_leads": new_leads.count or 0,
                "emails_sent": emails_sent.count or 0,
                "replies": replies.count or 0,
            },
            "pending": {
                "replies_to_review": pending_replies.count or 0,
                "linkedin_queue": queued_linkedin.count or 0,
                "reddit_signals": unsurfaced_reddit.count or 0,
            },
            "send_limit": {
                "limit": limit_data.get("limit_count", 0),
                "sent": limit_data.get("sent_count", 0),
                "remaining": max(0, limit_data.get("limit_count", 0) - limit_data.get("sent_count", 0)),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/send-history")
async def send_history(days: int = 30):
    """Daily send counts for the past N days."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")

        result = supabase.table("daily_send_limits").select("*").eq(
            "tenant_id", tenant_id
        ).gte("date", cutoff).order("date", desc=False).execute()

        return {"send_history": result.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
