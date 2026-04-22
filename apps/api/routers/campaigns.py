"""
Campaigns router - Config, kill switch toggle, template editor.
"""

import os
from fastapi import APIRouter, HTTPException
from typing import Optional

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id
from apps.api.config import get_settings

router = APIRouter()


@router.get("")
async def list_campaigns():
    """List all campaigns with config."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        result = supabase.table("campaigns").select("*").eq("tenant_id", tenant_id).execute()

        settings = get_settings()
        return {
            "campaigns": result.data,
            "kill_switch": {
                "email_sending_enabled": settings.EMAIL_SENDING_ENABLED,
                "loom_demo_url": settings.LOOM_DEMO_URL,
                "is_active": settings.EMAIL_SENDING_ENABLED and bool(settings.LOOM_DEMO_URL),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{campaign_id}")
async def get_campaign(campaign_id: str):
    """Get campaign detail with config."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        result = supabase.table("campaigns").select("*").eq(
            "id", campaign_id
        ).eq("tenant_id", tenant_id).single().execute()

        return {"campaign": result.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{campaign_id}")
async def update_campaign(campaign_id: str, updates: dict):
    """Edit campaign config (Loom URL, ramp, min_score)."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        allowed = {"name", "config", "is_active"}
        clean = {k: v for k, v in updates.items() if k in allowed}

        result = supabase.table("campaigns").update(clean).eq(
            "id", campaign_id
        ).eq("tenant_id", tenant_id).execute()

        return {"campaign": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/kill-switch")
async def toggle_kill_switch(body: dict):
    """
    Toggle the email sending kill switch.
    Accepts: {"email_sending_enabled": bool, "loom_demo_url": str}
    
    NOTE: In production, this modifies Railway environment variables.
    For local dev, we store it in the campaign config.
    """
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        email_enabled = body.get("email_sending_enabled")
        loom_url = body.get("loom_demo_url")

        # Store kill switch state in active campaign config
        campaigns = supabase.table("campaigns").select("*").eq(
            "tenant_id", tenant_id
        ).eq("channel", "email").eq("is_active", True).execute()

        if campaigns.data:
            campaign = campaigns.data[0]
            config = campaign.get("config", {})

            if loom_url is not None:
                config["loom_url"] = loom_url

            if email_enabled is not None:
                config["email_sending_enabled"] = email_enabled

            supabase.table("campaigns").update({
                "config": config
            }).eq("id", campaign["id"]).execute()

        settings = get_settings()
        return {
            "kill_switch": {
                "email_sending_enabled": email_enabled if email_enabled is not None else settings.EMAIL_SENDING_ENABLED,
                "loom_demo_url": loom_url if loom_url is not None else settings.LOOM_DEMO_URL,
                "is_active": (email_enabled or settings.EMAIL_SENDING_ENABLED) and bool(loom_url or settings.LOOM_DEMO_URL),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/kill-switch/status")
async def kill_switch_status():
    """Get current kill switch status."""
    settings = get_settings()
    return {
        "email_sending_enabled": settings.EMAIL_SENDING_ENABLED,
        "loom_demo_url": settings.LOOM_DEMO_URL,
        "is_active": settings.EMAIL_SENDING_ENABLED and bool(settings.LOOM_DEMO_URL),
    }
