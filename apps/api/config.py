"""
Environment variable loading and configuration.
Uses Pydantic Settings for validation and defaults.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- Supabase ---
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_KEY: str = ""

    # --- OpenAI ---
    OPENAI_API_KEY: str = ""
    LLM_MODEL_PRIMARY: str = "gpt-4o-mini"
    LLM_MODEL_SECONDARY: str = "gpt-4o-mini"

    # --- Resend ---
    RESEND_API_KEY: str = ""
    RESEND_FROM_EMAIL: str = "nikhil@yourdomain.com"
    RESEND_FROM_NAME: str = "Nikhil"
    RESEND_WEBHOOK_SECRET: str = ""

    # --- Gmail ---
    GMAIL_OAUTH_CLIENT_ID: str = ""
    GMAIL_OAUTH_CLIENT_SECRET: str = ""
    GMAIL_REFRESH_TOKEN: str = ""
    GMAIL_USER_EMAIL: str = ""

    # --- Reddit ---
    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USER_AGENT: str = "OutreachAgent/1.0"

    # --- Cal.com ---
    CALCOM_BOOKING_URL: str = "https://cal.com/nikhil/15min"
    CALCOM_WEBHOOK_SECRET: str = ""

    # --- Google Custom Search ---
    GOOGLE_CSE_API_KEY: str = ""
    GOOGLE_CSE_ENGINE_ID: str = ""

    # --- Kill Switch ---
    LOOM_DEMO_URL: str = ""
    EMAIL_SENDING_ENABLED: bool = False
    MIN_ICP_SCORE_TO_SEND: int = 0

    # --- Tenant ---
    DEFAULT_TENANT_ID: str = ""

    # --- Monitoring ---
    SENTRY_DSN: str = ""

    # --- Misc ---
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # --- Frontend ---
    FRONTEND_URL: str = "http://localhost:3000"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
