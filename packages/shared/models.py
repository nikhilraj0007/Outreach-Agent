"""
Shared Pydantic models used across backend API, jobs, and shared packages.
Maps directly to the Supabase database schema.
"""

from __future__ import annotations
from datetime import date, datetime
from typing import Optional, List, Any
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


# --------------------------------------------------------------------------- #
#  Enums
# --------------------------------------------------------------------------- #

class LeadSource(str, Enum):
    HN = "hn"
    EDGAR = "edgar"
    YC = "yc"
    WELLFOUND = "wellfound"
    TWITTER = "twitter"
    REDDIT_POST = "reddit_post"
    REDDIT_USER = "reddit_user"
    APOLLO_MANUAL = "apollo_manual"
    MANUAL = "manual"


class LeadStatus(str, Enum):
    NEW = "new"
    ENRICHED = "enriched"
    SCORED = "scored"
    SEQUENCED = "sequenced"
    REPLIED = "replied"
    BOOKED = "booked"
    SIGNED = "signed"
    REJECTED = "rejected"
    NURTURE = "nurture"
    NEEDS_REVIEW = "needs_review"
    ARCHIVED = "archived"


class RawLeadStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    PROCESSED = "processed"
    DUPLICATE = "duplicate"
    FAILED = "failed"


class CampaignChannel(str, Enum):
    EMAIL = "email"
    LINKEDIN = "linkedin"


class CampaignStepState(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    STOPPED = "stopped"


class MessageChannel(str, Enum):
    EMAIL = "email"
    LINKEDIN = "linkedin"


class MessageDirection(str, Enum):
    OUTBOUND = "outbound"
    INBOUND = "inbound"


class LinkedInStage(str, Enum):
    CONNECT = "connect"
    FOLLOWUP_0 = "followup_0"
    FOLLOWUP_3 = "followup_3"
    FOLLOWUP_8 = "followup_8"
    BREAKUP = "breakup"


class LinkedInQueueStatus(str, Enum):
    QUEUED = "queued"
    SENT = "sent"
    ACCEPTED = "accepted"
    REPLIED = "replied"
    SKIPPED = "skipped"
    FAILED = "failed"


class ReplyClassification(str, Enum):
    INTERESTED = "interested"
    PRICING_QUESTION = "pricing_question"
    TIMING_OBJECTION = "timing_objection"
    COMPETITOR_MENTION = "competitor_mention"
    NOT_INTERESTED = "not_interested"
    WHO_ARE_YOU = "who_are_you"
    OTHER = "other"


class ReplyStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    AUTO_ACTIONED = "auto_actioned"
    APPROVED = "approved"
    DISMISSED = "dismissed"


class RedditSignalType(str, Enum):
    FUNDING_ANNOUNCEMENT = "funding_announcement"
    FINANCE_OPS_QUESTION = "finance_ops_question"
    CFO_SEARCH = "cfo_search"
    REVENUE_CONCERN = "revenue_concern"
    HIRING_SPIKE = "hiring_spike"
    OTHER = "other"


# --------------------------------------------------------------------------- #
#  Database Models
# --------------------------------------------------------------------------- #

class Tenant(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    created_at: datetime
    updated_at: datetime


class RawLead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    source: LeadSource
    company_name: str
    source_url: Optional[str] = None
    raw_data: dict = Field(default_factory=dict)
    status: RawLeadStatus = RawLeadStatus.PENDING
    scraped_at: datetime
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class Lead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    tenant_id: UUID

    # Company
    company_name: str
    company_domain: Optional[str] = None
    company_description: Optional[str] = None
    industry_tags: List[str] = Field(default_factory=list)

    # Contact
    ceo_name: Optional[str] = None
    ceo_email: Optional[str] = None
    ceo_linkedin: Optional[str] = None
    reddit_username: Optional[str] = None

    # Funding
    funding_stage: Optional[str] = None
    funding_amount: Optional[float] = None
    funding_date: Optional[date] = None
    investors: List[Any] = Field(default_factory=list)

    # Team
    employee_count: Optional[int] = None
    has_cfo: Optional[bool] = None

    # Scoring
    icp_score: Optional[int] = None
    enrichment_confidence: Optional[int] = None

    # State
    status: LeadStatus = LeadStatus.NEW

    # Metadata
    enrichment_data: dict = Field(default_factory=dict)
    timezone: str = "America/New_York"
    sources: List[str] = Field(default_factory=list)

    created_at: datetime
    updated_at: datetime


class Campaign(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    tenant_id: UUID
    name: str
    channel: CampaignChannel
    config: dict = Field(default_factory=dict)
    is_active: bool = True
    created_at: datetime


class CampaignStep(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    lead_id: UUID
    campaign_id: UUID
    current_step: int = 0
    state: CampaignStepState = CampaignStepState.PENDING
    next_action_due_at: Optional[datetime] = None
    last_action_at: Optional[datetime] = None
    stop_reason: Optional[str] = None


class Message(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    lead_id: UUID
    campaign_step_id: Optional[UUID] = None
    channel: MessageChannel
    direction: MessageDirection
    subject: Optional[str] = None
    body: str
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    opened_at: Optional[datetime] = None
    replied_at: Optional[datetime] = None
    bounced_at: Optional[datetime] = None
    resend_id: Optional[str] = None
    gmail_message_id: Optional[str] = None
    created_at: datetime


class LinkedInQueueItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    tenant_id: UUID
    lead_id: UUID
    stage: LinkedInStage
    draft_text: str
    template_used: Optional[str] = None
    status: LinkedInQueueStatus = LinkedInQueueStatus.QUEUED
    queued_at: datetime
    marked_sent_at: Optional[datetime] = None
    marked_accepted_at: Optional[datetime] = None


class Reply(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    message_id: UUID
    raw_text: str
    classification: ReplyClassification
    confidence: Optional[int] = None
    proposed_action: Optional[str] = None
    proposed_reply: Optional[str] = None
    status: ReplyStatus = ReplyStatus.PENDING_REVIEW
    actioned_at: Optional[datetime] = None
    created_at: datetime


class RedditWatchlistItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    tenant_id: UUID
    reddit_username: str
    linked_lead_id: Optional[UUID] = None
    confidence_is_founder: Optional[int] = None
    reason_added: Optional[str] = None
    last_activity_at: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime


class RedditSignal(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    tenant_id: UUID
    lead_id: Optional[UUID] = None
    reddit_username: Optional[str] = None
    subreddit: str
    post_url: str
    post_title: Optional[str] = None
    post_snippet: Optional[str] = None
    signal_type: RedditSignalType
    signal_strength: Optional[int] = None
    detected_at: datetime
    surfaced_to_dashboard: bool = False
    actioned_at: Optional[datetime] = None


# --------------------------------------------------------------------------- #
#  API Request/Response Models
# --------------------------------------------------------------------------- #

class LeadListParams(BaseModel):
    status: Optional[List[LeadStatus]] = None
    source: Optional[List[LeadSource]] = None
    min_score: Optional[int] = None
    max_score: Optional[int] = None
    has_cfo: Optional[bool] = None
    page: int = 1
    page_size: int = 50


class LeadUpdate(BaseModel):
    company_name: Optional[str] = None
    company_domain: Optional[str] = None
    ceo_name: Optional[str] = None
    ceo_email: Optional[str] = None
    ceo_linkedin: Optional[str] = None
    icp_score: Optional[int] = None
    status: Optional[LeadStatus] = None


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    config: Optional[dict] = None
    is_active: Optional[bool] = None


class ReplyAction(BaseModel):
    proposed_reply: Optional[str] = None


class BulkImportRow(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: str
    title: Optional[str] = None
    linkedin_url: Optional[str] = None
    industry: Optional[str] = None


class RedditWatchlistAdd(BaseModel):
    reddit_username: str
    reason_added: Optional[str] = None
    linked_lead_id: Optional[UUID] = None


class MetricsSummary(BaseModel):
    new_leads: int = 0
    enriched: int = 0
    emails_sent: int = 0
    replies_received: int = 0
    demos_booked: int = 0
    conversion_rate: float = 0.0
    top_sources: List[dict] = Field(default_factory=list)


class KillSwitchStatus(BaseModel):
    email_sending_enabled: bool = False
    loom_demo_url: str = ""
    is_active: bool = False  # True only if both conditions met
