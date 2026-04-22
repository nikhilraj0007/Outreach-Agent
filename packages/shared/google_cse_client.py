"""
Google Custom Search Engine client.
Used to find CEO names and LinkedIn profiles for lead enrichment.
"""

import os
import logging
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


def search_ceo(company_name: str, company_domain: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    """
    Search for CEO/Founder of a company using Google Custom Search.
    Returns (ceo_name, linkedin_url) or (None, None).
    """
    try:
        from googleapiclient.discovery import build

        api_key = os.getenv("GOOGLE_CSE_API_KEY", "")
        engine_id = os.getenv("GOOGLE_CSE_ENGINE_ID", "")

        if not api_key or not engine_id:
            logger.warning("Google CSE credentials not configured.")
            return None, None

        service = build("customsearch", "v1", developerKey=api_key)

        # Search LinkedIn for CEO/Founder
        query = f'site:linkedin.com/in "CEO" "{company_name}"'
        result = service.cse().list(q=query, cx=engine_id, num=3).execute()

        items = result.get("items", [])
        if items:
            first = items[0]
            linkedin_url = first.get("link", "")
            title = first.get("title", "")

            # Extract name from LinkedIn title format: "Name - Title - Company | LinkedIn"
            name = title.split(" - ")[0].strip() if " - " in title else title.split(" | ")[0].strip()

            if linkedin_url and "linkedin.com/in/" in linkedin_url:
                return name, linkedin_url

        # Fallback: search for Founder
        query = f'site:linkedin.com/in "Founder" "{company_name}"'
        result = service.cse().list(q=query, cx=engine_id, num=3).execute()

        items = result.get("items", [])
        if items:
            first = items[0]
            linkedin_url = first.get("link", "")
            title = first.get("title", "")
            name = title.split(" - ")[0].strip() if " - " in title else title.split(" | ")[0].strip()

            if linkedin_url and "linkedin.com/in/" in linkedin_url:
                return name, linkedin_url

        return None, None

    except ImportError:
        logger.error("Google API packages not installed.")
        return None, None
    except Exception as e:
        logger.error(f"CEO search failed for {company_name}: {e}")
        return None, None
