"""
Supabase client singleton.
Used by both the FastAPI backend and cron job workers.
"""

import os
from functools import lru_cache
from supabase import create_client, Client


@lru_cache(maxsize=1)
def get_supabase_client() -> Client:
    """Returns a singleton Supabase client using anon key (for user-context operations)."""
    url = os.getenv("SUPABASE_URL", "")
    key = os.getenv("SUPABASE_ANON_KEY", "")
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set")
    return create_client(url, key)


@lru_cache(maxsize=1)
def get_supabase_service_client() -> Client:
    """
    Returns a Supabase client using the service role key.
    Bypasses RLS. Use ONLY in scheduled jobs and backend service layer.
    NEVER expose service key to frontend.
    """
    url = os.getenv("SUPABASE_URL", "")
    key = os.getenv("SUPABASE_SERVICE_KEY", "")
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
    return create_client(url, key)


def get_tenant_id() -> str:
    """Returns the default tenant ID from environment."""
    tenant_id = os.getenv("DEFAULT_TENANT_ID", "")
    if not tenant_id:
        raise ValueError("DEFAULT_TENANT_ID must be set")
    return tenant_id
