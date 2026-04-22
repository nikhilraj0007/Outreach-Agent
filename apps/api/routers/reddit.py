"""
Reddit router - Signals listing, watchlist management.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id

router = APIRouter()


# --- Signals ---

@router.get("/signals")
async def list_signals(
    surfaced: Optional[bool] = Query(None),
    signal_type: Optional[str] = None,
    min_strength: Optional[int] = None,
    limit: int = Query(30, ge=1, le=100),
):
    """List Reddit signals, sorted by strength and recency."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        query = supabase.table("reddit_signals").select(
            "*, leads(company_name, ceo_name, status)"
        ).eq("tenant_id", tenant_id)

        if surfaced is not None:
            query = query.eq("surfaced_to_dashboard", surfaced)

        if signal_type:
            query = query.eq("signal_type", signal_type)

        if min_strength is not None:
            query = query.gte("signal_strength", min_strength)

        result = query.order("detected_at", desc=True).limit(limit).execute()

        return {"signals": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/signals/{signal_id}/action")
async def action_signal(signal_id: str):
    """Mark a Reddit signal as actioned."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("reddit_signals").update({
            "surfaced_to_dashboard": True,
            "actioned_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", signal_id).execute()

        return {"status": "actioned"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- Watchlist ---

@router.get("/watchlist")
async def list_watchlist(
    active_only: bool = Query(True),
):
    """List Reddit watchlist users."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        query = supabase.table("reddit_watchlist").select(
            "*, leads(company_name, ceo_name)"
        ).eq("tenant_id", tenant_id)

        if active_only:
            query = query.eq("is_active", True)

        result = query.order("created_at", desc=True).execute()

        return {"watchlist": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/watchlist")
async def add_to_watchlist(data: dict):
    """Add a Reddit user to the watchlist."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        result = supabase.table("reddit_watchlist").insert({
            "tenant_id": tenant_id,
            "reddit_username": data.get("reddit_username"),
            "reason_added": data.get("reason_added"),
            "linked_lead_id": data.get("linked_lead_id"),
            "confidence_is_founder": data.get("confidence_is_founder"),
        }).execute()

        return {"watchlist_item": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/watchlist/{item_id}")
async def remove_from_watchlist(item_id: str):
    """Remove a user from the watchlist (soft delete)."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("reddit_watchlist").update({
            "is_active": False,
        }).eq("id", item_id).execute()

        return {"status": "removed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
