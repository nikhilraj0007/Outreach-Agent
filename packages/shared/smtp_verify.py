"""
SMTP email verification.
Verifies email addresses using DNS MX lookup and SMTP VRFY/RCPT TO.
"""

import os
import re
import dns.resolver
import smtplib
import logging
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


def generate_email_patterns(first_name: str, last_name: str, domain: str) -> list[str]:
    """
    Generate 5 email pattern guesses for a person at a company domain.
    Returns in priority order.
    """
    first = first_name.lower().strip()
    last = last_name.lower().strip()
    f = first[0] if first else ""

    patterns = [
        f"{first}.{last}@{domain}",    # john.smith@acme.com
        f"{first}@{domain}",            # john@acme.com
        f"{first}{last}@{domain}",      # johnsmith@acme.com
        f"{f}{last}@{domain}",           # jsmith@acme.com
        f"{f}.{last}@{domain}",          # j.smith@acme.com
    ]

    return [p for p in patterns if p and "@" in p]


def verify_email(email: str, timeout: int = 10) -> Tuple[bool, bool, str]:
    """
    Verify an email address via SMTP.
    
    Returns:
        (is_valid, is_catch_all, status_message)
        - is_valid: True if email appears to be deliverable
        - is_catch_all: True if domain accepts all emails (lower confidence)
        - status_message: Human-readable status
    """
    domain = email.split("@")[1] if "@" in email else ""
    if not domain:
        return False, False, "Invalid email format"

    # Step 1: DNS MX lookup
    try:
        mx_records = dns.resolver.resolve(domain, "MX")
        mx_host = str(sorted(mx_records, key=lambda r: r.preference)[0].exchange).rstrip(".")
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
        return False, False, f"No MX records for {domain}"
    except Exception as e:
        return False, False, f"DNS lookup failed: {e}"

    # Step 2: SMTP verification
    try:
        smtp = smtplib.SMTP(timeout=timeout)
        smtp.connect(mx_host, 25)
        smtp.helo(os.getenv("RESEND_FROM_EMAIL", "verify@outreach.com").split("@")[1])
        smtp.mail("")

        # Test the actual email
        code, message = smtp.rcpt(email)
        message = message.decode("utf-8", errors="replace") if isinstance(message, bytes) else str(message)

        # Test a definitely-fake email to detect catch-all
        fake_email = f"definitely_fake_addr_12345@{domain}"
        fake_code, _ = smtp.rcpt(fake_email)

        smtp.quit()

        is_catch_all = fake_code == 250
        
        if code == 250:
            return True, is_catch_all, "Valid (250)" + (" [catch-all detected]" if is_catch_all else "")
        elif code == 550:
            return False, False, "Invalid (550 - user unknown)"
        elif 400 <= code < 500:
            return False, False, f"Temporary failure ({code}) - retry later"
        else:
            return False, False, f"Unknown response ({code}): {message}"

    except smtplib.SMTPConnectError:
        # Try port 587 as fallback
        try:
            smtp = smtplib.SMTP(timeout=timeout)
            smtp.connect(mx_host, 587)
            smtp.helo("outreach.local")
            smtp.mail("")
            code, message = smtp.rcpt(email)
            smtp.quit()
            return code == 250, False, f"Valid via 587 ({code})"
        except Exception:
            return False, False, "SMTP connection failed (port 25 and 587)"
    except Exception as e:
        return False, False, f"SMTP verification failed: {e}"


def find_and_verify_email(
    first_name: str,
    last_name: str,
    domain: str,
) -> Tuple[Optional[str], bool, bool]:
    """
    Try all 5 email patterns and verify each via SMTP.
    Returns (email, is_verified, is_catch_all) for the first valid match.
    If none verify, returns the best guess (pattern #1) with is_verified=False.
    """
    patterns = generate_email_patterns(first_name, last_name, domain)

    for email in patterns:
        is_valid, is_catch_all, status = verify_email(email)
        if is_valid:
            logger.info(f"Verified email: {email} ({status})")
            return email, True, is_catch_all

    # None verified - return best guess
    best_guess = patterns[0] if patterns else None
    if best_guess:
        logger.warning(f"No email verified for {first_name} {last_name}@{domain}. Using best guess: {best_guess}")
    return best_guess, False, False
