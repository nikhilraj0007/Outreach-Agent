# Outreach Agent — Revenue Intelligence System

> **Industry-level automated lead discovery, enrichment, scoring, email outreach, and reply classification system.**

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                    GitHub Actions (Cron)                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐            │
│  │  HN      │ │  EDGAR   │ │ Reddit   │ │ LinkedIn │            │
│  │  Scraper │ │  Scraper │ │ Scanner  │ │ Queue Gen│            │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘            │
│       │             │            │             │                  │
│  ┌────▼─────────────▼────────────▼─────────────▼─────┐           │
│  │              Enrichment Pipeline                   │           │
│  │  Domain → Industry → CEO → Email → Score → Enroll │           │
│  └────────────────────┬──────────────────────────────┘           │
│                       │                                          │
│  ┌────────────────────▼──────────────────────────────┐           │
│  │           Email Campaign Engine                    │           │
│  │  Kill Switch → Ramp → Personalize → Send → Track  │           │
│  └────────────────────┬──────────────────────────────┘           │
│                       │                                          │
│  ┌────────────────────▼──────────────────────────────┐           │
│  │         Reply Processor + Classifier               │           │
│  │  Gmail Poll → LLM Classify → Auto-Action          │           │
│  └───────────────────────────────────────────────────┘           │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│  FastAPI Backend (Railway)           │  Next.js Dashboard        │
│  ├── /leads       (CRUD, filter)     │  ├── Dashboard            │
│  ├── /linkedin-queue (queue mgmt)    │  ├── Leads                │
│  ├── /replies     (approve/dismiss)  │  ├── Campaigns            │
│  ├── /reddit      (signals/watchlist)│  ├── Replies              │
│  ├── /campaigns   (kill switch)      │  ├── LinkedIn Queue       │
│  ├── /metrics     (weekly/daily)     │  ├── Reddit Intel         │
│  ├── /webhooks    (Resend/Cal.com)   │  ├── Import               │
│  └── /imports     (Apollo CSV)       │  └── Settings             │
└──────────────────────────────────────┴───────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                    Supabase (PostgreSQL)                          │
│  12 tables with Row-Level Security for multi-tenant isolation    │
└──────────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer      | Technology                         |
|------------|-------------------------------------|
| Frontend   | Next.js 15, React 19, Recharts      |
| Backend    | FastAPI, Python 3.11                 |
| Database   | Supabase (PostgreSQL 15 + RLS)       |
| Email      | Resend (outbound) + Gmail (inbound)  |
| LLM        | OpenAI GPT-4o-mini                   |
| Cron Jobs  | GitHub Actions                       |
| Monitoring | Sentry                               |
| Hosting    | Railway (API) + Vercel (Frontend)    |

## Quick Start

### 1. Clone & Configure

```bash
git clone <repo-url>
cd "Outreach Agent"
cp .env.example .env
# Fill in your API keys in .env
```

### 2. Backend Setup

```bash
pip install -r requirements.txt
cd apps/api
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### 4. Database Setup

Run the migrations in order in your Supabase SQL Editor:
1. `db/migrations/001_initial_schema.sql`
2. `db/migrations/002_rls_policies.sql`
3. `db/migrations/003_seed_campaign.sql`

## Safety Features

### Two-Layer Kill Switch
1. **`EMAIL_SENDING_ENABLED`** — Master toggle (env var)
2. **`LOOM_DEMO_URL`** — Must be set before any email sends

Both must be active for any outbound email. This prevents accidental sends during development.

### Send Ramp Schedule
| Days  | Daily Cap |
|-------|-----------|
| 1-3   | 5         |
| 4-7   | 10        |
| 8-14  | 15        |
| 15-21 | 20        |
| 22+   | 25        |

## Lead Sources

| Source       | Cadence  | Expected Yield    |
|-------------|----------|-------------------|
| SEC EDGAR   | Daily    | 200-500/month     |
| HN Hiring   | Monthly  | 15-25/month       |
| Reddit      | Hourly   | 100-200/month     |
| Apollo CSV  | Manual   | Unlimited         |

## Project Structure

```
├── apps/api/                # FastAPI backend
│   ├── config.py            # Settings/env vars
│   ├── main.py              # App entry point
│   └── routers/             # API endpoints
├── frontend/                # Next.js dashboard
│   └── src/
│       ├── app/             # Pages (8 routes)
│       ├── components/      # UI components
│       └── lib/             # API client
├── packages/shared/         # Core business logic
│   ├── models.py            # Pydantic schemas
│   ├── constants.py         # Templates/prompts
│   ├── llm_client.py        # OpenAI wrapper
│   ├── supabase_client.py   # DB client
│   ├── resend_client.py     # Email sender
│   ├── gmail_client.py      # Gmail reader
│   ├── reddit_client.py     # PRAW wrapper
│   ├── smtp_verify.py       # Email verification
│   ├── linkedin_scraper.py  # Public LinkedIn
│   └── google_cse_client.py # CEO search
├── jobs/                    # Cron workers
│   ├── ingest_hn.py         # HN scraper
│   ├── ingest_edgar.py      # SEC EDGAR
│   ├── ingest_reddit_posts.py
│   ├── monitor_reddit_users.py
│   ├── enrich_leads.py      # 8-step pipeline
│   ├── score_leads.py       # ICP scoring
│   ├── send_emails.py       # Campaign engine
│   ├── process_replies.py   # Reply classifier
│   └── generate_linkedin_queue.py
├── db/migrations/           # SQL schema
├── .github/workflows/       # CI/CD + cron
├── .env.example             # Config template
└── requirements.txt         # Python deps
```

## License

Proprietary — Revenue Intelligence Agency
