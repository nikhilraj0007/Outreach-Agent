"""
Resend email sending client.
Handles outbound email via Resend API with custom domain.
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

_resend_client = None


def _get_resend():
    global _resend_client
    if _resend_client is None:
        try:
            import resend
            api_key = os.getenv("RESEND_API_KEY", "")
            if not api_key:
                logger.warning("RESEND_API_KEY not set. Email sending disabled.")
                return None
            resend.api_key = api_key
            _resend_client = resend
        except ImportError:
            logger.error("resend package not installed. Run: pip install resend")
            return None
    return _resend_client


def send_email(
    to_email: str,
    subject: str,
    body: str,
    reply_to: Optional[str] = None,
    from_email: Optional[str] = None,
    from_name: Optional[str] = None,
) -> Optional[dict]:
    """
    Send an email via Resend.
    Returns the Resend API response dict with 'id' key, or None on failure.
    """
    client = _get_resend()
    if client is None:
        logger.error("Resend client not available. Email not sent.")
        return None

    sender_email = from_email or os.getenv("RESEND_FROM_EMAIL", "nikhil@yourdomain.com")
    sender_name = from_name or os.getenv("RESEND_FROM_NAME", "Nikhil")

    params = {
        "from": f"{sender_name} <{sender_email}>",
        "to": [to_email],
        "subject": subject,
        "text": body,
    }
    if reply_to:
        params["reply_to"] = reply_to

    try:
        response = client.Emails.send(params)
        logger.info(f"Email sent to {to_email}: {response.get('id', 'unknown')}")
        return response
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return None


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """Verify Resend webhook HMAC signature."""
    import hmac
    import hashlib

    secret = os.getenv("RESEND_WEBHOOK_SECRET", "")
    if not secret:
        logger.warning("RESEND_WEBHOOK_SECRET not set. Skipping verification.")
        return True

    expected = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(expected, signature)
