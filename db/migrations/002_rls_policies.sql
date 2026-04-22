-- ============================================================================
-- Outreach Agent - Row Level Security Policies (002)
-- Apply AFTER 001_initial_schema.sql
-- ============================================================================

ALTER TABLE tenants            ENABLE ROW LEVEL SECURITY;
ALTER TABLE users              ENABLE ROW LEVEL SECURITY;
ALTER TABLE leads              ENABLE ROW LEVEL SECURITY;
ALTER TABLE campaigns          ENABLE ROW LEVEL SECURITY;
ALTER TABLE campaign_steps     ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages           ENABLE ROW LEVEL SECURITY;
ALTER TABLE daily_send_limits  ENABLE ROW LEVEL SECURITY;
ALTER TABLE linkedin_queue     ENABLE ROW LEVEL SECURITY;
ALTER TABLE replies            ENABLE ROW LEVEL SECURITY;
ALTER TABLE reddit_watchlist   ENABLE ROW LEVEL SECURITY;
ALTER TABLE reddit_signals     ENABLE ROW LEVEL SECURITY;

-- raw_leads intentionally WITHOUT RLS (shared staging, only service role writes)

-- Helper function: get current user's tenant_id from JWT
CREATE OR REPLACE FUNCTION auth.tenant_id() RETURNS UUID
LANGUAGE sql STABLE AS $$
  SELECT NULLIF(
    (auth.jwt() -> 'app_metadata' ->> 'tenant_id'),
    ''
  )::UUID;
$$;

-- Policies: every table uses same tenant isolation pattern
CREATE POLICY tenant_self_access ON tenants
  FOR ALL USING (id = auth.tenant_id());
CREATE POLICY tenant_users ON users
  FOR ALL USING (tenant_id = auth.tenant_id());
CREATE POLICY tenant_isolation ON leads
  FOR ALL USING (tenant_id = auth.tenant_id());
CREATE POLICY tenant_isolation ON campaigns
  FOR ALL USING (tenant_id = auth.tenant_id());
CREATE POLICY tenant_isolation ON campaign_steps
  FOR ALL USING (EXISTS (
    SELECT 1 FROM leads WHERE leads.id = campaign_steps.lead_id
    AND leads.tenant_id = auth.tenant_id()
  ));
CREATE POLICY tenant_isolation ON messages
  FOR ALL USING (EXISTS (
    SELECT 1 FROM leads WHERE leads.id = messages.lead_id
    AND leads.tenant_id = auth.tenant_id()
  ));
CREATE POLICY tenant_isolation ON daily_send_limits
  FOR ALL USING (tenant_id = auth.tenant_id());
CREATE POLICY tenant_isolation ON linkedin_queue
  FOR ALL USING (tenant_id = auth.tenant_id());
CREATE POLICY tenant_isolation ON replies
  FOR ALL USING (EXISTS (
    SELECT 1 FROM messages m
    JOIN leads l ON l.id = m.lead_id
    WHERE m.id = replies.message_id
    AND l.tenant_id = auth.tenant_id()
  ));
CREATE POLICY tenant_isolation ON reddit_watchlist
  FOR ALL USING (tenant_id = auth.tenant_id());
CREATE POLICY tenant_isolation ON reddit_signals
  FOR ALL USING (tenant_id = auth.tenant_id());

-- Service role bypasses RLS automatically; scheduled jobs use service key
