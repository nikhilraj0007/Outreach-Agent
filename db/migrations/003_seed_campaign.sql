-- ============================================================================
-- Outreach Agent - Seed Data (003)
-- Run AFTER schema + RLS. Replace tenant UUID after first INSERT.
-- ============================================================================

-- Create default tenant
INSERT INTO tenants (name) VALUES ('Revenue Intelligence Agency')
ON CONFLICT DO NOTHING;

-- Seed default email campaign (config follows doc spec Section 9)
-- NOTE: Update tenant_id after you get the UUID from the INSERT above
-- INSERT INTO campaigns (tenant_id, name, channel, config) VALUES (
--   '<YOUR_TENANT_UUID>',
--   'Primary Email Sequence',
--   'email',
--   '{
--     "loom_url": "",
--     "min_score_to_send": 0,
--     "ramp_schedule": [
--       {"day_range_start": 1, "day_range_end": 3, "daily_cap": 15},
--       {"day_range_start": 4, "day_range_end": 5, "daily_cap": 25},
--       {"day_range_start": 6, "day_range_end": 7, "daily_cap": 40},
--       {"day_range_start": 8, "day_range_end": 999, "daily_cap": 50}
--     ],
--     "send_window_start_hour": 9,
--     "send_window_end_hour": 18,
--     "send_days": ["mon","tue","wed","thu","fri"]
--   }'
-- );
