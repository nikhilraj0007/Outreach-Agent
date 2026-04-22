"""
FastAPI application entry point.
Deployed to Railway. Includes CORS, Sentry, health check, and all routers.
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.config import get_settings
from apps.api.routers import leads, queue, replies, reddit, campaigns, metrics, webhooks, imports


# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    settings = get_settings()

    # Initialize Sentry if DSN is configured
    if settings.SENTRY_DSN:
        try:
            import sentry_sdk
            sentry_sdk.init(
                dsn=settings.SENTRY_DSN,
                environment=settings.ENVIRONMENT,
                traces_sample_rate=0.1,
            )
            logger.info("Sentry initialized")
        except ImportError:
            logger.warning("sentry-sdk not installed. Skipping Sentry init.")

    logger.info(f"Outreach Agent API starting ({settings.ENVIRONMENT})")
    logger.info(f"Kill switch: EMAIL_SENDING_ENABLED={settings.EMAIL_SENDING_ENABLED}")
    logger.info(f"Loom URL configured: {bool(settings.LOOM_DEMO_URL)}")

    yield

    logger.info("Outreach Agent API shutting down")


# --- App ---
app = FastAPI(
    title="Outreach Agent API",
    description="Revenue Intelligence Agency - Automated Lead Outreach System",
    version="1.0.0",
    lifespan=lifespan,
)

# --- CORS ---
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(leads.router, prefix="/leads", tags=["Leads"])
app.include_router(queue.router, prefix="/linkedin-queue", tags=["LinkedIn Queue"])
app.include_router(replies.router, prefix="/replies", tags=["Replies"])
app.include_router(reddit.router, prefix="/reddit", tags=["Reddit"])
app.include_router(campaigns.router, prefix="/campaigns", tags=["Campaigns"])
app.include_router(metrics.router, prefix="/metrics", tags=["Metrics"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
app.include_router(imports.router, prefix="/imports", tags=["Imports"])


# --- Health Check ---
@app.get("/health")
async def health_check():
    """Health check endpoint (no auth required)."""
    settings = get_settings()
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "kill_switch": {
            "email_sending_enabled": settings.EMAIL_SENDING_ENABLED,
            "loom_url_set": bool(settings.LOOM_DEMO_URL),
        }
    }


@app.get("/")
async def root():
    return {"message": "Outreach Agent API v1.0.0", "docs": "/docs"}
