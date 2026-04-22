"""
Imports router - Apollo CSV bulk paste import.
"""

import csv
import io
import logging
from fastapi import APIRouter, HTTPException
from typing import List

from packages.shared.supabase_client import get_supabase_service_client, get_tenant_id

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/apollo")
async def import_apollo_csv(body: dict):
    """
    Import leads from Apollo CSV paste.
    Expects: {"csv_data": "name,email,company,...\nJohn,john@acme.com,Acme,..."}
    """
    try:
        csv_data = body.get("csv_data", "")
        if not csv_data:
            raise HTTPException(status_code=400, detail="csv_data is required")

        supabase = get_supabase_service_client()
        tenant_id = get_tenant_id()

        reader = csv.DictReader(io.StringIO(csv_data))

        rows = []
        errors = []
        duplicates = 0

        for i, row in enumerate(reader):
            # Normalize column names (Apollo format)
            company = (
                row.get("company", "") or
                row.get("Company", "") or
                row.get("company_name", "") or
                row.get("Organization Name", "")
            ).strip()

            if not company:
                errors.append(f"Row {i+1}: missing company name")
                continue

            # Check for duplicates
            existing = supabase.table("raw_leads").select("id").eq(
                "company_name", company
            ).eq("source", "apollo_manual").execute()

            if existing.data:
                duplicates += 1
                continue

            name = (row.get("name", "") or row.get("Name", "") or
                    f"{row.get('First Name', '')} {row.get('Last Name', '')}").strip()
            email = (row.get("email", "") or row.get("Email", "") or
                     row.get("Email Address", "")).strip()
            title = (row.get("title", "") or row.get("Title", "") or
                     row.get("Job Title", "")).strip()
            linkedin = (row.get("linkedin_url", "") or row.get("LinkedIn URL", "") or
                        row.get("Person Linkedin Url", "")).strip()
            industry = (row.get("industry", "") or row.get("Industry", "")).strip()

            raw_data = {
                "name": name,
                "email": email,
                "title": title,
                "linkedin_url": linkedin,
                "industry": industry,
                "raw_row": dict(row),
            }

            rows.append({
                "source": "apollo_manual",
                "company_name": company,
                "raw_data": raw_data,
                "status": "pending",
            })

        # Batch insert
        if rows:
            supabase.table("raw_leads").insert(rows).execute()

        return {
            "imported": len(rows),
            "duplicates": duplicates,
            "errors": errors[:10],
            "total_rows_processed": len(rows) + duplicates + len(errors),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Apollo import error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/preview")
async def preview_import(body: dict):
    """Preview parsed CSV rows before confirming import."""
    try:
        csv_data = body.get("csv_data", "")
        if not csv_data:
            raise HTTPException(status_code=400, detail="csv_data is required")

        reader = csv.DictReader(io.StringIO(csv_data))

        preview = []
        for i, row in enumerate(reader):
            if i >= 10:
                break

            company = (
                row.get("company", "") or row.get("Company", "") or
                row.get("company_name", "") or row.get("Organization Name", "")
            ).strip()

            name = (row.get("name", "") or row.get("Name", "") or
                    f"{row.get('First Name', '')} {row.get('Last Name', '')}").strip()

            email = (row.get("email", "") or row.get("Email", "") or
                     row.get("Email Address", "")).strip()

            preview.append({
                "company": company,
                "name": name,
                "email": email,
                "valid": bool(company),
            })

        total_rows = sum(1 for _ in csv.DictReader(io.StringIO(csv_data)))

        return {
            "preview": preview,
            "total_rows": total_rows,
            "showing": len(preview),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
