"""
ICP Scoring Algorithm - Pure function, no LLM call.
Runs inline after enrichment.
"""

from datetime import date
from typing import Optional
from packages.shared.constants import ICP_INDUSTRIES


def calculate_icp_score(lead) -> int:
    """
    Returns 0-100 based on 6 weighted signals.
    Higher score = better ICP match.
    
    Accepts either a Lead Pydantic model or a dict.
    """
    score = 0
    today = date.today()

    # Handle both dict and object
    def get(field, default=None):
        if isinstance(lead, dict):
            return lead.get(field, default)
        return getattr(lead, field, default)

    # Signal 1: Funding recency (weight 25)
    funding_date = get("funding_date")
    if funding_date:
        if isinstance(funding_date, str):
            try:
                funding_date = date.fromisoformat(funding_date[:10])
            except (ValueError, TypeError):
                funding_date = None

        if funding_date:
            days_since = (today - funding_date).days
            if days_since <= 180:
                score += 25
            elif days_since <= 365:
                score += 12

    # Signal 2: No CFO on team (weight 20)
    has_cfo = get("has_cfo")
    if has_cfo is False:
        score += 20

    # Signal 3: Employee count 10-150 (weight 20)
    employee_count = get("employee_count")
    if employee_count:
        if 10 <= employee_count <= 150:
            score += 20
        elif 5 <= employee_count <= 200:
            score += 10

    # Signal 4: Industry match (weight 15)
    industry_tags = get("industry_tags", [])
    if industry_tags:
        if isinstance(industry_tags, str):
            industry_tags = [industry_tags]
        if ICP_INDUSTRIES & set(industry_tags):
            score += 15

    # Signal 5: Funding amount sweet spot (weight 10)
    funding_amount = get("funding_amount")
    if funding_amount:
        try:
            funding_amount = float(funding_amount)
            if 500_000 <= funding_amount <= 50_000_000:
                score += 10
        except (ValueError, TypeError):
            pass

    # Signal 6: CEO email verified (weight 10)
    ceo_email = get("ceo_email")
    enrichment_data = get("enrichment_data", {})
    if ceo_email and (isinstance(enrichment_data, dict) and enrichment_data.get("email_verified")):
        score += 10

    return min(score, 100)


if __name__ == "__main__":
    # Test with sample data
    test_lead = {
        "funding_date": "2026-01-15",
        "has_cfo": False,
        "employee_count": 45,
        "industry_tags": ["saas", "b2b"],
        "funding_amount": 5000000,
        "ceo_email": "john@acme.com",
        "enrichment_data": {"email_verified": True},
    }
    print(f"Test ICP score: {calculate_icp_score(test_lead)}")
