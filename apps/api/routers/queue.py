"""
LinkedIn Queue router - Tonight's queue, mark sent/accepted/skipped.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime, timezone

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id

router = APIRouter()


@router.get("")
async def get_queue(
    status: str = Query("queued", description="Filter by status"),
    limit: int = Query(20, ge=1, le=50),
):
    """Get tonight's LinkedIn queue with lead details."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        result = supabase.table("linkedin_queue").select(
            "*, leads(*)"
        ).eq("tenant_id", tenant_id).eq(
            "status", status
        ).order("queued_at", desc=True).limit(limit).execute()

        return {"queue": result.data, "count": len(result.data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{item_id}/mark-sent")
async def mark_sent(item_id: str):
    """Mark a LinkedIn queue item as sent."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("linkedin_queue").update({
            "status": "sent",
            "marked_sent_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", item_id).execute()

        return {"status": "sent", "item": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{item_id}/mark-accepted")
async def mark_accepted(item_id: str):
    """Mark a LinkedIn connection as accepted."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("linkedin_queue").update({
            "status": "accepted",
            "marked_accepted_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", item_id).execute()

        return {"status": "accepted", "item": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{item_id}/skip")
async def skip_item(item_id: str):
    """Skip a LinkedIn queue item without sending."""
    try:
        supabase = get_supabase_service_client()

        result = supabase.table("linkedin_queue").update({
            "status": "skipped",
        }).eq("id", item_id).execute()

        return {"status": "skipped", "item": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{item_id}/regenerate")
async def regenerate_draft(item_id: str):
    """Regenerate the draft text for a queue item using LLM."""
    try:
        supabase = get_supabase_service_client()

        # Get current item with lead info
        item = supabase.table("linkedin_queue").select("*, leads(*)").eq("id", item_id).single().execute()
        if not item.data:
            raise HTTPException(status_code=404, detail="Queue item not found")

        lead = item.data.get("leads", {})
        stage = item.data.get("stage", "connect")

        # Regenerate using LLM
        from packages.shared.llm_client import llm_call
        from packages.shared.constants import LINKEDIN_VARIANTS

        # Get variant for this lead
        variant_keys = list(LINKEDIN_VARIANTS.keys())
        lead_id_hex = item.data.get("lead_id", "0").replace("-", "")
        variant_idx = int(lead_id_hex[:8], 16) % len(variant_keys)
        variant_key = variant_keys[variant_idx]
        variant = LINKEDIN_VARIANTS[variant_key]

        template = variant.get(stage, variant.get("connect", ""))

        # Simple template fill
        first_name = (lead.get("ceo_name", "") or "").split(" ")[0] or "there"
        draft = template.format(
            first_name=first_name,
            company_name=lead.get("company_name", "your company"),
            round_type=lead.get("funding_stage", "funding"),
            lead_investor=", ".join(lead.get("investors", [])) if lead.get("investors") else "investors",
            stage=lead.get("funding_stage", "funded"),
            loom_url=get_settings_val("LOOM_DEMO_URL", ""),
            calcom_url=get_settings_val("CALCOM_BOOKING_URL", ""),
        )

        # Update in DB
        result = supabase.table("linkedin_queue").update({
            "draft_text": draft
        }).eq("id", item_id).execute()

        return {"draft_text": draft, "variant": variant_key}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def get_settings_val(key: str, default: str = "") -> str:
    """Quick helper to get a setting value."""
    import os
    return os.getenv(key, default)
