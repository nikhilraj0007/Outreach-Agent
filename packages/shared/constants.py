"""
Constants, templates, thresholds, and configuration values.
Central source of truth for the entire outreach system.
"""

# --------------------------------------------------------------------------- #
#  Industry Tags (used by enrichment classifier)
# --------------------------------------------------------------------------- #

INDUSTRY_TAGS = [
    "saas", "fintech", "healthtech", "ai_ml", "marketplace",
    "ecommerce", "b2b", "b2c", "dev_tools", "other"
]

ICP_INDUSTRIES = {"saas", "fintech", "healthtech", "ai_ml", "marketplace"}

# --------------------------------------------------------------------------- #
#  Email Patterns (priority order for CEO email guessing)
# --------------------------------------------------------------------------- #

EMAIL_PATTERNS = [
    "{first}.{last}@{domain}",       # john.smith@acme.com
    "{first}@{domain}",               # john@acme.com
    "{first}{last}@{domain}",         # johnsmith@acme.com
    "{f}{last}@{domain}",             # jsmith@acme.com
    "{f}.{last}@{domain}",            # j.smith@acme.com
]

# --------------------------------------------------------------------------- #
#  ICP Scoring Weights
# --------------------------------------------------------------------------- #

ICP_WEIGHTS = {
    "funding_recency": 25,
    "no_cfo": 20,
    "employee_count": 20,
    "industry_match": 15,
    "funding_amount": 10,
    "email_verified": 10,
}

# --------------------------------------------------------------------------- #
#  Email Sequence Templates
# --------------------------------------------------------------------------- #

EMAIL_TEMPLATES = {
    "step_1": {
        "subject": "Quick question about {company_name}'s revenue stack",
        "body": """Hi {first_name},

Saw {company_name} raised {funding_amount_formatted} from {lead_investor} {funding_timeframe} -- congrats.

Quick context: I work with funded SaaS startups to build revenue intelligence systems. I just scanned a similar company's Stripe data and found $4,200/month in failed payment retries they'd never fixed. Figured {company_name} might have similar leaks hiding.

I built a quick walkthrough: {loom_url}

2 minutes. Shows you the dashboard, AI analyst, and leakage scanner. If it resonates, happy to run a free scan on your data.

Worth a 15-minute chat?

Nikhil
Revenue Intelligence for Funded SaaS Startups"""
    },
    "step_2": {
        "subject": "Re: Quick question about {company_name}'s revenue stack",
        "body": """Hi {first_name},

Following up. Quick benchmark for {company_name}:

For {funding_stage} SaaS at your size, typical revenue leakage is $3K-10K/month -- failed payment retries, expired cards, legacy pricing. Most founders have no idea this is happening because Stripe doesn't surface it.

The system I build finds these in 30 minutes. Last 3 clients recovered $4.2K, $7.8K, and $12K/month respectively.

Worth 15 minutes to see the walkthrough?

{loom_url}

Nikhil"""
    },
    "step_3": {
        "subject": "{first_name} -- should I close this out?",
        "body": """Hi {first_name},

Last email from me -- totally understand if the timing's off.

If revenue intelligence is ever on the roadmap, 3 options:

1. Reply with "later" and I'll reach back in Q3
2. Reply with "scan" and I'll run a free leakage scan on your Stripe (30 min, no strings)
3. No response and I'll assume not a fit

Either way, best of luck scaling {company_name}.

Nikhil"""
    }
}

# --------------------------------------------------------------------------- #
#  Email Personalization Prompts
# --------------------------------------------------------------------------- #

PERSONALIZATION_PROMPTS = {
    "step_1": {
        "system": """You are writing cold outreach emails on behalf of Nikhil, who runs an agency that builds Revenue Intelligence Systems for funded SaaS startups at $1,500-3,000/month retainers.

Rules:
- Under 150 words
- Specific to the lead (use funding amount, investors, industry if known)
- Conversational, not salesy
- Single CTA at end
- No em dashes (user preference)
- No AI-sounding phrases ('leverage', 'synergy', 'excited to', 'hope this finds you well')
- If LOOM_URL is provided, include it naturally in body
- If LOOM_URL is empty, say 'Happy to share a 3-min walkthrough if relevant' instead
- Open with company-specific context (funding, investors, what they do)
- Hook = specific dollar finding from a similar company's scan
- Sign off: Nikhil""",
        "user": """Write initial email for:
Company: {company_name}
Industry: {industry_tags}
Funding: {funding_stage}, {funding_amount}, from {investors}
CEO first name: {ceo_first_name}
Loom URL: {loom_url_or_empty}

Output format: JSON with keys 'subject' and 'body'."""
    },
    "step_2": {
        "system": """Write follow-up email. Reference industry benchmark. Ask for 15-min chat. Under 100 words. No em dashes.""",
        "user": """Follow-up email for {company_name} ({industry}). First name: {ceo_first_name}. Stage: {funding_stage}. Loom: {loom_url}.

Output JSON: {{subject, body}}."""
    },
    "step_3": {
        "system": """Write breakup email. 3-option format (later / scan / no response). Under 80 words. Friendly close. No em dashes.""",
        "user": """Breakup email for {company_name}. First name: {ceo_first_name}.
Output JSON: {{subject, body}}."""
    }
}

# --------------------------------------------------------------------------- #
#  Reply Classification Prompt
# --------------------------------------------------------------------------- #

REPLY_CLASSIFICATION_PROMPT = {
    "system": """You classify prospect replies to cold outreach emails. The outreach is from Nikhil's agency offering Revenue Intelligence Systems to funded SaaS startups at $1,500-3,000/month.

For each reply, output JSON with keys:
- classification: one of [interested, pricing_question, timing_objection, competitor_mention, not_interested, who_are_you, other]
- confidence: 0-100, how sure you are
- proposed_action: short description of what to do
- proposed_reply: draft reply text (if action needed)

Classifications:
- interested: prospect wants to chat/learn more. Auto-send Cal.com.
- pricing_question: asking about cost. Draft price justification.
- timing_objection: 'not now', 'maybe Q3', 'too busy'. Move to nurture.
- competitor_mention: 'we use ChartMogul/X'. Draft differentiator.
- not_interested: explicit no, unsubscribe. Archive lead.
- who_are_you: confused about sender. Draft honest intro.
- other: ambiguous. Flag for manual review.

Important:
- High confidence (>= 80) for clear positive/negative signals only.
- Questions and nuanced replies should score 40-70 confidence.
- If unsure, bias toward 'other' with 50 confidence.""",
    "user": """Reply text: '''{reply_text}'''

Output JSON only. No prose."""
}

# --------------------------------------------------------------------------- #
#  Auto-action Thresholds
# --------------------------------------------------------------------------- #

AUTO_ACTION_THRESHOLDS = {
    "interested": {"min_confidence": 80, "action": "send_calcom_link"},
    "not_interested": {"min_confidence": 90, "action": "archive_lead"},
    "timing_objection": {"min_confidence": 80, "action": "move_to_nurture"},
    "pricing_question": {"min_confidence": 0, "action": "flag_for_review"},
    "competitor_mention": {"min_confidence": 0, "action": "flag_for_review"},
    "who_are_you": {"min_confidence": 0, "action": "flag_for_review"},
    "other": {"min_confidence": 0, "action": "flag_for_review"},
}

# --------------------------------------------------------------------------- #
#  Send Ramp Schedule (7-day)
# --------------------------------------------------------------------------- #

RAMP_SCHEDULE = [
    {"day_range_start": 1, "day_range_end": 3, "daily_cap": 15},
    {"day_range_start": 4, "day_range_end": 5, "daily_cap": 25},
    {"day_range_start": 6, "day_range_end": 7, "daily_cap": 40},
    {"day_range_start": 8, "day_range_end": 999, "daily_cap": 50},
]

# --------------------------------------------------------------------------- #
#  LinkedIn Template Variants
# --------------------------------------------------------------------------- #

LINKEDIN_VARIANTS = {
    "A": {
        "name": "Funding Congrats",
        "connect": "Hi {first_name} -- saw {company_name} raised {round_type} from {lead_investor}, congrats! I work with funded SaaS on revenue intelligence systems. Would love to connect.",
        "followup_0": """Thanks for connecting, {first_name}. Quick q: how are you tracking MRR, churn, and runway right now? Most founders I talk to spend 20+ hrs/month on this manually. I built a system that automates it with an AI analyst. Here's a 2-min walkthrough: {loom_url}

Worth a 15-min call to see if it fits?""",
        "followup_3": """{first_name} -- did the walkthrough land okay? Happy to run a free revenue leakage scan on your Stripe (finds typically $3K-10K/month in recoverable revenue). 30 min, zero commitment. Interested?""",
        "breakup": """{first_name} -- last nudge. If revenue ops isn't a priority right now, totally get it. Reply 'later' and I'll reach back in Q3. Otherwise I'll assume not a fit and let this go. Either way good luck scaling {company_name}.""",
    },
    "B": {
        "name": "Pain Identification",
        "connect": "Hi {first_name} -- most {stage} founders I talk to spend 20+ hrs/month pulling revenue data manually. Built a system that fixes that. Would love to connect.",
        "followup_0": """Thanks for connecting. Here's the system in 2 min: {loom_url}

Real-time Stripe dashboard, AI analyst trained on your data, weekly insights. Most clients see 5-10x ROI in month 1 from the leakage scan alone. Open to a 15-min call?""",
        "followup_3": """{first_name}, offering a free leakage scan on your Stripe this week. 30 min, finds $3K-10K/month in most SaaS businesses. No strings.

Grab a time: {calcom_url}""",
        "breakup": """{first_name} -- last nudge. If revenue ops isn't a priority right now, totally get it. Reply 'later' and I'll reach back in Q3. Otherwise I'll assume not a fit and let this go. Either way good luck scaling {company_name}.""",
    },
    "C": {
        "name": "Social Proof",
        "connect": "Hi {first_name} -- working with a few Series A SaaS founders on real-time revenue dashboards + AI analysts. Would love to connect and share what's working.",
        "followup_0": """Thanks {first_name}. Last 3 clients found $4.2K, $7.8K, and $12K/month in revenue leakage they'd never caught. Dashboard + AI analyst + leakage scanner, all automated.

2-min walkthrough: {loom_url}

Want to see if it works for {company_name}?""",
        "followup_3": """{first_name} -- the walkthrough usually lands well with founders who are spending too much time on financial ops. Happy to run the free scan on your Stripe this week if you're open.

Worth a quick call? {calcom_url}""",
        "breakup": """{first_name} -- last nudge. If revenue ops isn't a priority right now, totally get it. Reply 'later' and I'll reach back in Q3. Otherwise I'll assume not a fit and let this go. Either way good luck scaling {company_name}.""",
    },
    "D": {
        "name": "Direct Question",
        "connect": "Hi {first_name} -- quick question: how do you currently track MRR, NRR, and churn at {company_name}? Might have something that helps. Would love to connect.",
        "followup_0": """Thanks {first_name}. Here's what I built for funded SaaS: {loom_url}

Real-time Stripe dashboard, AI analyst you can ask questions to, weekly insights, leakage scanner. Replaces spending 20+ hrs/month on financial ops. Open to a 15-min call?""",
        "followup_3": """{first_name} -- did the walkthrough land okay? Happy to run a free revenue leakage scan on your Stripe (finds typically $3K-10K/month in recoverable revenue). 30 min, zero commitment. Interested?""",
        "breakup": """{first_name} -- last nudge. If revenue ops isn't a priority right now, totally get it. Reply 'later' and I'll reach back in Q3. Otherwise I'll assume not a fit and let this go. Either way good luck scaling {company_name}.""",
    },
    "E": {
        "name": "Referral Setup",
        "connect": "Hi {first_name} -- saw you're building at {company_name}. I work with a few funded SaaS founders on revenue ops automation. Would love to connect and learn what you're working on.",
        "followup_0": """Thanks for connecting {first_name}. What I do specifically: build revenue intelligence systems for SaaS (dashboard + AI analyst + leakage scan). Usually finds $3K-10K/month in recoverable revenue.

2-min walkthrough if curious: {loom_url}""",
        "followup_3": """{first_name}, offering a free leakage scan on your Stripe this week. 30 min, finds $3K-10K/month in most SaaS businesses. No strings.

Grab a time: {calcom_url}""",
        "breakup": """{first_name} -- last nudge. If revenue ops isn't a priority right now, totally get it. Reply 'later' and I'll reach back in Q3. Otherwise I'll assume not a fit and let this go. Either way good luck scaling {company_name}.""",
    },
}

# --------------------------------------------------------------------------- #
#  Reddit Monitoring Config
# --------------------------------------------------------------------------- #

REDDIT_SUBREDDITS = [
    "SaaS", "startups", "Entrepreneur", "YCombinator",
    "SaaSMarketing", "smallbusiness", "indiehackers"
]

REDDIT_SIGNAL_PATTERNS = {
    "funding_announcement": {
        "patterns": [r"just raised", r"series [a-d]", r"led by", r"closed round"],
        "strength": 90,
    },
    "cfo_search": {
        "patterns": [r"looking for cfo", r"fractional cfo", r"finance lead", r"hire cfo"],
        "strength": 95,
    },
    "finance_ops_question": {
        "patterns": [r"how do you handle", r"first finance hire", r"bookkeeper", r"mrr tracking"],
        "strength": 80,
    },
    "revenue_concern": {
        "patterns": [r"our mrr", r"churn is killing", r"failed payments", r"billing issues"],
        "strength": 70,
    },
    "hiring_spike": {
        "patterns": [r"we're hiring", r"expanding team", r"[0-9]+ open roles"],
        "strength": 60,
    },
}

# --------------------------------------------------------------------------- #
#  SEC EDGAR Config
# --------------------------------------------------------------------------- #

TECH_SIC_CODES = [
    "7370", "7371", "7372", "7373", "7374", "7375",
    "7376", "7377", "7378", "7379", "7389", "3674"
]

EDGAR_RSS_URL = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&type=D&dateb=&owner=include&count=40&output=atom"

# --------------------------------------------------------------------------- #
#  HN Config
# --------------------------------------------------------------------------- #

HN_API_BASE = "https://hacker-news.firebaseio.com/v0"
HN_FUNDING_KEYWORDS = [
    r"Series A", r"Series B", r"Series C", r"raised",
    r"YC W\d+", r"YC S\d+", r"backed by"
]

# --------------------------------------------------------------------------- #
#  Nitter Instances (fallback order)
# --------------------------------------------------------------------------- #

NITTER_INSTANCES = [
    "https://nitter.net",
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
    "https://nitter.1d4.us",
]

VC_TWITTER_ACCOUNTS = [
    "a16z", "sequoia", "ycombinator", "BessemerVP",
    "acaborting", "kleaborting", "foundersfund", "benchmark"
]

# --------------------------------------------------------------------------- #
#  Industry Classification Prompt
# --------------------------------------------------------------------------- #

INDUSTRY_CLASSIFICATION_PROMPT = {
    "system": "You classify companies into industry tags based on their website content.",
    "user": """Classify this company based on the following website content (first 2000 chars):

{website_content}

Return a JSON array of matching tags from this list: {tags_list}

Output JSON array only. Example: ["saas", "b2b", "ai_ml"]"""
}

# --------------------------------------------------------------------------- #
#  Misc
# --------------------------------------------------------------------------- #

ENRICHMENT_CONFIDENCE_THRESHOLD = 70
MAX_LEADS_PER_ENRICH_BATCH = 20
SEND_WINDOW_START_HOUR = 9
SEND_WINDOW_END_HOUR = 18
SEND_DAYS = ["mon", "tue", "wed", "thu", "fri"]
NURTURE_PERIOD_DAYS = 90
