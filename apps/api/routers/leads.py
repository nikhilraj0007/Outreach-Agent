"""
Leads router - CRUD operations, filtering, archiving.
"""

from fastapi import APIRouter, Query, HTTPException
from typing import Optional, List
from uuid import UUID

from apps.api.config import get_settings
from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id

router = APIRouter()


@router.get("")
async def list_leads(
    status: Optional[str] = Query(None, description="Comma-separated statuses"),
    source: Optional[str] = Query(None, description="Comma-separated sources"),
    min_score: Optional[int] = Query(None, ge=0, le=100),
    max_score: Optional[int] = Query(None, ge=0, le=100),
    has_cfo: Optional[bool] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", description="asc or desc"),
):
    """List leads with filters, sorting, and pagination."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        query = supabase.table("leads").select("*", count="exact").eq("tenant_id", tenant_id)

        # Apply filters
        if status:
            statuses = [s.strip() for s in status.split(",")]
            query = query.in_("status", statuses)

        if source:
            sources = [s.strip() for s in source.split(",")]
            query = query.overlaps("sources", sources)

        if min_score is not None:
            query = query.gte("icp_score", min_score)

        if max_score is not None:
            query = query.lte("icp_score", max_score)

        if has_cfo is not None:
            query = query.eq("has_cfo", has_cfo)

        if search:
            query = query.or_(
                f"company_name.ilike.%{search}%,"
                f"ceo_name.ilike.%{search}%,"
                f"ceo_email.ilike.%{search}%"
            )

        # Sorting
        desc = sort_order.lower() == "desc"
        query = query.order(sort_by, desc=desc)

        # Pagination
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1)

        result = query.execute()

        return {
            "leads": result.data,
            "total": result.count,
            "page": page,
            "page_size": page_size,
            "total_pages": (result.count + page_size - 1) // page_size if result.count else 0,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{lead_id}")
async def get_lead(lead_id: str):
    """Get lead detail with full message history and reddit activity."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        # Get lead
        lead = supabase.table("leads").select("*").eq("id", lead_id).eq("tenant_id", tenant_id).single().execute()

        # Get messages
        messages = supabase.table("messages").select("*").eq("lead_id", lead_id).order("created_at", desc=True).execute()

        # Get campaign steps
        steps = supabase.table("campaign_steps").select("*").eq("lead_id", lead_id).execute()

        # Get reddit signals
        signals = supabase.table("reddit_signals").select("*").eq("lead_id", lead_id).order("detected_at", desc=True).execute()

        # Get linkedin queue items
        queue = supabase.table("linkedin_queue").select("*").eq("lead_id", lead_id).order("queued_at", desc=True).execute()

        return {
            "lead": lead.data,
            "messages": messages.data,
            "campaign_steps": steps.data,
            "reddit_signals": signals.data,
            "linkedin_queue": queue.data,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{lead_id}")
async def update_lead(lead_id: str, updates: dict):
    """Update lead fields (override score, email, status, etc)."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        # Ensure we're only updating our own leads
        allowed_fields = {
            "company_name", "company_domain", "company_description",
            "ceo_name", "ceo_email", "ceo_linkedin", "reddit_username",
            "funding_stage", "funding_amount", "funding_date",
            "employee_count", "has_cfo", "icp_score", "status",
            "timezone", "industry_tags",
        }
        clean = {k: v for k, v in updates.items() if k in allowed_fields}

        result = supabase.table("leads").update(clean).eq("id", lead_id).eq("tenant_id", tenant_id).execute()
        return {"lead": result.data[0] if result.data else None}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{lead_id}/archive")
async def archive_lead(lead_id: str):
    """Manually archive a lead. Stops all active campaign steps."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        # Archive lead
        supabase.table("leads").update({"status": "archived"}).eq("id", lead_id).eq("tenant_id", tenant_id).execute()

        # Stop active campaign steps
        supabase.table("campaign_steps").update({
            "state": "stopped",
            "stop_reason": "lead_archived",
        }).eq("lead_id", lead_id).in_("state", ["pending", "in_progress"]).execute()

        return {"status": "archived", "lead_id": lead_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{lead_id}/re-enrich")
async def re_enrich_lead(lead_id: str):
    """Queue a lead for re-enrichment by resetting its status."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        supabase.table("leads").update({
            "status": "new",
            "enrichment_confidence": None,
        }).eq("id", lead_id).eq("tenant_id", tenant_id).execute()

        return {"status": "queued_for_enrichment", "lead_id": lead_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/overview")
async def lead_stats():
    """Get lead statistics overview."""
    try:
        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        # Get counts by status
        all_leads = supabase.table("leads").select("status", count="exact").eq("tenant_id", tenant_id).execute()

        status_counts = {}
        for lead in all_leads.data:
            s = lead.get("status", "unknown")
            status_counts[s] = status_counts.get(s, 0) + 1

        return {
            "total": all_leads.count,
            "by_status": status_counts,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
