"""
LinkedIn public page scraper.
Scrapes ONLY public data (no login, no API, no browser automation).
Best-effort: expect 20-30% failure rate from captchas/empty responses.
"""

import re
import logging
from typing import Optional, Tuple
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def scrape_company_page(company_linkedin_url: str) -> Optional[dict]:
    """
    Scrape public LinkedIn company page for company info.
    Returns dict with: name, tagline, industry, employee_count_range, hq_location
    or None on failure.
    """
    try:
        resp = requests.get(company_linkedin_url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            logger.warning(f"LinkedIn company page returned {resp.status_code}")
            return None

        soup = BeautifulSoup(resp.text, "html.parser")

        data = {}

        # Try to extract from meta tags (works on public pages)
        og_title = soup.find("meta", property="og:title")
        if og_title:
            data["name"] = og_title.get("content", "")

        og_desc = soup.find("meta", property="og:description")
        if og_desc:
            data["tagline"] = og_desc.get("content", "")

        # Try to find employee count in page text
        page_text = soup.get_text()
        emp_match = re.search(r'(\d[\d,]*)\s*(?:employees|team members)', page_text, re.IGNORECASE)
        if emp_match:
            count_str = emp_match.group(1).replace(",", "")
            data["employee_count"] = int(count_str)

        # Employee range patterns: "11-50 employees"
        range_match = re.search(r'(\d+)\s*-\s*(\d+)\s*employees', page_text, re.IGNORECASE)
        if range_match:
            low, high = int(range_match.group(1)), int(range_match.group(2))
            data["employee_count"] = (low + high) // 2

        return data if data else None

    except Exception as e:
        logger.warning(f"LinkedIn company scrape failed: {e}")
        return None


def check_for_cfo(company_linkedin_url: str) -> bool:
    """
    Check if company has a CFO/VP Finance/Head of Finance on team.
    Scrapes public people tab. Returns True if found.
    """
    try:
        # Public LinkedIn people search
        people_url = company_linkedin_url.rstrip("/") + "/people/"
        resp = requests.get(people_url, headers=HEADERS, timeout=15)

        if resp.status_code != 200:
            return False

        page_text = resp.text.lower()

        cfo_titles = [
            "chief financial officer", "cfo",
            "vp finance", "vp of finance",
            "head of finance", "finance director",
            "controller", "financial controller",
        ]

        for title in cfo_titles:
            if title in page_text:
                logger.info(f"CFO detected at {company_linkedin_url}")
                return True

        return False

    except Exception as e:
        logger.warning(f"CFO check failed: {e}")
        return False


def extract_employee_count(company_domain: str) -> Optional[int]:
    """
    Try to find employee count from LinkedIn company page.
    Uses Google search to find the company's LinkedIn page first.
    """
    try:
        # First, try direct LinkedIn URL construction
        clean_domain = company_domain.replace("www.", "").split(".")[0]
        linkedin_url = f"https://www.linkedin.com/company/{clean_domain}/"

        data = scrape_company_page(linkedin_url)
        if data and "employee_count" in data:
            return data["employee_count"]

        return None

    except Exception as e:
        logger.warning(f"Employee count extraction failed for {company_domain}: {e}")
        return None
