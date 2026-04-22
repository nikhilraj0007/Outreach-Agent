-- ============================================================================
-- Outreach Agent - Initial Schema (001)
-- Apply via: Supabase Dashboard > SQL Editor > paste > Run
-- ============================================================================

-- TENANTS & USERS -----------------------------------------------------------

CREATE TABLE tenants (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE users (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  email TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'owner'
    CHECK (role IN ('owner','admin','viewer')),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_users_tenant ON users(tenant_id);

-- INGESTION STAGING ---------------------------------------------------------

CREATE TABLE raw_leads (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT NOT NULL CHECK (source IN (
    'hn','edgar','yc','wellfound','twitter',
    'reddit_post','reddit_user','apollo_manual','manual'
  )),
  company_name TEXT NOT NULL,
  source_url TEXT,
  raw_data JSONB NOT NULL DEFAULT '{}',
  status TEXT NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','processing','processed','duplicate','failed')),
  scraped_at TIMESTAMPTZ DEFAULT NOW(),
  processed_at TIMESTAMPTZ,
  error_message TEXT
);
CREATE INDEX idx_raw_leads_status ON raw_leads(status)
  WHERE status = 'pending';
CREATE INDEX idx_raw_leads_source ON raw_leads(source, scraped_at DESC);

-- ENRICHED LEADS ------------------------------------------------------------

CREATE TABLE leads (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,

  -- Company info
  company_name TEXT NOT NULL,
  company_domain TEXT,
  company_description TEXT,
  industry_tags TEXT[] DEFAULT '{}',

  -- Contact info
  ceo_name TEXT,
  ceo_email TEXT,
  ceo_linkedin TEXT,
  reddit_username TEXT,

  -- Funding info
  funding_stage TEXT,
  funding_amount NUMERIC,
  funding_date DATE,
  investors JSONB DEFAULT '[]',

  -- Team info
  employee_count INT,
  has_cfo BOOLEAN,

  -- Scoring
  icp_score INT CHECK (icp_score BETWEEN 0 AND 100),
  enrichment_confidence INT CHECK (enrichment_confidence BETWEEN 0 AND 100),

  -- State
  status TEXT NOT NULL DEFAULT 'new' CHECK (status IN (
    'new','enriched','scored','sequenced','replied','booked',
    'signed','rejected','nurture','needs_review','archived'
  )),

  -- Metadata
  enrichment_data JSONB DEFAULT '{}',
  timezone TEXT DEFAULT 'America/New_York',
  sources TEXT[] DEFAULT '{}',

  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_leads_tenant_status ON leads(tenant_id, status);
CREATE INDEX idx_leads_icp_score ON leads(tenant_id, icp_score DESC);
CREATE UNIQUE INDEX idx_leads_domain_unique ON leads(tenant_id, company_domain)
  WHERE company_domain IS NOT NULL;
CREATE INDEX idx_leads_email ON leads(ceo_email) WHERE ceo_email IS NOT NULL;

-- CAMPAIGNS -----------------------------------------------------------------

CREATE TABLE campaigns (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  channel TEXT NOT NULL CHECK (channel IN ('email','linkedin')),
  config JSONB NOT NULL DEFAULT '{}',
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_campaigns_tenant ON campaigns(tenant_id, is_active);

CREATE TABLE campaign_steps (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lead_id UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
  campaign_id UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
  current_step INT NOT NULL DEFAULT 0,
  state TEXT NOT NULL DEFAULT 'pending'
    CHECK (state IN ('pending','in_progress','completed','stopped')),
  next_action_due_at TIMESTAMPTZ,
  last_action_at TIMESTAMPTZ,
  stop_reason TEXT,
  UNIQUE(lead_id, campaign_id)
);
CREATE INDEX idx_campaign_steps_due ON campaign_steps(next_action_due_at)
  WHERE state IN ('pending','in_progress');

-- MESSAGES ------------------------------------------------------------------

CREATE TABLE messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  lead_id UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
  campaign_step_id UUID REFERENCES campaign_steps(id) ON DELETE SET NULL,
  channel TEXT NOT NULL CHECK (channel IN ('email','linkedin')),
  direction TEXT NOT NULL CHECK (direction IN ('outbound','inbound')),
  subject TEXT,
  body TEXT NOT NULL,
  sent_at TIMESTAMPTZ,
  delivered_at TIMESTAMPTZ,
  opened_at TIMESTAMPTZ,
  replied_at TIMESTAMPTZ,
  bounced_at TIMESTAMPTZ,
  resend_id TEXT,
  gmail_message_id TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_messages_lead ON messages(lead_id, created_at DESC);
CREATE INDEX idx_messages_resend ON messages(resend_id) WHERE resend_id IS NOT NULL;
CREATE INDEX idx_messages_gmail ON messages(gmail_message_id) WHERE gmail_message_id IS NOT NULL;

-- RATE LIMIT ----------------------------------------------------------------

CREATE TABLE daily_send_limits (
  date DATE NOT NULL,
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  limit_count INT NOT NULL,
  sent_count INT NOT NULL DEFAULT 0,
  PRIMARY KEY (date, tenant_id)
);

-- LINKEDIN QUEUE ------------------------------------------------------------

CREATE TABLE linkedin_queue (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  lead_id UUID NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
  stage TEXT NOT NULL CHECK (stage IN (
    'connect','followup_0','followup_3','followup_8','breakup'
  )),
  draft_text TEXT NOT NULL,
  template_used TEXT,
  status TEXT NOT NULL DEFAULT 'queued'
    CHECK (status IN ('queued','sent','accepted','replied','skipped','failed')),
  queued_at TIMESTAMPTZ DEFAULT NOW(),
  marked_sent_at TIMESTAMPTZ,
  marked_accepted_at TIMESTAMPTZ
);
CREATE INDEX idx_linkedin_queue_status
  ON linkedin_queue(tenant_id, status, queued_at DESC);

-- REPLIES -------------------------------------------------------------------

CREATE TABLE replies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  message_id UUID NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
  raw_text TEXT NOT NULL,
  classification TEXT NOT NULL CHECK (classification IN (
    'interested','pricing_question','timing_objection',
    'competitor_mention','not_interested','who_are_you','other'
  )),
  confidence INT CHECK (confidence BETWEEN 0 AND 100),
  proposed_action TEXT,
  proposed_reply TEXT,
  status TEXT NOT NULL DEFAULT 'pending_review'
    CHECK (status IN ('pending_review','auto_actioned','approved','dismissed')),
  actioned_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_replies_status ON replies(status, created_at DESC)
  WHERE status = 'pending_review';

-- REDDIT --------------------------------------------------------------------

CREATE TABLE reddit_watchlist (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  reddit_username TEXT NOT NULL UNIQUE,
  linked_lead_id UUID REFERENCES leads(id) ON DELETE SET NULL,
  confidence_is_founder INT CHECK (confidence_is_founder BETWEEN 0 AND 100),
  reason_added TEXT,
  last_activity_at TIMESTAMPTZ,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_reddit_watchlist_active ON reddit_watchlist(tenant_id, is_active);

CREATE TABLE reddit_signals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  lead_id UUID REFERENCES leads(id) ON DELETE SET NULL,
  reddit_username TEXT,
  subreddit TEXT NOT NULL,
  post_url TEXT NOT NULL,
  post_title TEXT,
  post_snippet TEXT,
  signal_type TEXT NOT NULL CHECK (signal_type IN (
    'funding_announcement','finance_ops_question','cfo_search',
    'revenue_concern','hiring_spike','other'
  )),
  signal_strength INT CHECK (signal_strength BETWEEN 0 AND 100),
  detected_at TIMESTAMPTZ DEFAULT NOW(),
  surfaced_to_dashboard BOOLEAN DEFAULT false,
  actioned_at TIMESTAMPTZ
);
CREATE INDEX idx_reddit_signals_surfaced
  ON reddit_signals(tenant_id, detected_at DESC)
  WHERE surfaced_to_dashboard = false;
CREATE INDEX idx_reddit_signals_strength ON reddit_signals(signal_strength DESC);

-- UPDATED_AT TRIGGERS -------------------------------------------------------

CREATE OR REPLACE FUNCTION update_updated_at() RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_tenants_updated BEFORE UPDATE ON tenants
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_leads_updated BEFORE UPDATE ON leads
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
