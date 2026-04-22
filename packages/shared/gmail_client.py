"""
Gmail API client for reading inbound replies.
Uses OAuth2 refresh token for authentication.
"""

import os
import base64
import logging
from typing import Optional, List
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)

_service = None


def _get_gmail_service():
    """Build Gmail API service using refresh token."""
    global _service
    if _service is not None:
        return _service

    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        client_id = os.getenv("GMAIL_OAUTH_CLIENT_ID", "")
        client_secret = os.getenv("GMAIL_OAUTH_CLIENT_SECRET", "")
        refresh_token = os.getenv("GMAIL_REFRESH_TOKEN", "")

        if not all([client_id, client_secret, refresh_token]):
            logger.warning("Gmail OAuth credentials not fully configured.")
            return None

        creds = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
            scopes=["https://www.googleapis.com/auth/gmail.modify"],
        )

        _service = build("gmail", "v1", credentials=creds)
        return _service

    except ImportError:
        logger.error("Google API packages not installed. Run: pip install google-api-python-client google-auth")
        return None
    except Exception as e:
        logger.error(f"Failed to build Gmail service: {e}")
        return None


def get_unread_messages(max_results: int = 20) -> List[dict]:
    """
    Fetch unread messages from Gmail inbox.
    Returns list of dicts: {id, sender_email, sender_name, subject, body, gmail_message_id}
    """
    service = _get_gmail_service()
    if service is None:
        return []

    try:
        user_email = os.getenv("GMAIL_USER_EMAIL", "me")
        results = service.users().messages().list(
            userId="me",
            q="is:unread in:inbox",
            maxResults=max_results,
        ).execute()

        messages = results.get("messages", [])
        parsed = []

        for msg_ref in messages:
            msg = service.users().messages().get(
                userId="me",
                id=msg_ref["id"],
                format="full",
            ).execute()

            headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}

            # Extract body text
            body = _extract_body(msg.get("payload", {}))

            # Strip quoted previous thread (get only the latest reply)
            body = _strip_quoted_text(body)

            parsed.append({
                "gmail_message_id": msg["id"],
                "sender_email": _extract_email(headers.get("from", "")),
                "sender_name": _extract_name(headers.get("from", "")),
                "subject": headers.get("subject", ""),
                "body": body,
                "date": headers.get("date", ""),
            })

        return parsed

    except Exception as e:
        logger.error(f"Failed to fetch Gmail messages: {e}")
        return []


def mark_as_read(message_id: str) -> bool:
    """Remove UNREAD label from a Gmail message."""
    service = _get_gmail_service()
    if service is None:
        return False

    try:
        service.users().messages().modify(
            userId="me",
            id=message_id,
            body={"removeLabelIds": ["UNREAD"]},
        ).execute()
        return True
    except Exception as e:
        logger.error(f"Failed to mark message {message_id} as read: {e}")
        return False


def _extract_body(payload: dict) -> str:
    """Extract plain text body from Gmail message payload."""
    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")

    parts = payload.get("parts", [])
    for part in parts:
        if part.get("mimeType") == "text/plain":
            data = part.get("body", {}).get("data", "")
            if data:
                return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
        # Recurse into multipart
        if part.get("parts"):
            result = _extract_body(part)
            if result:
                return result

    return ""


def _strip_quoted_text(body: str) -> str:
    """Strip quoted previous messages from reply (get only the new reply content)."""
    lines = body.split("\n")
    clean_lines = []
    for line in lines:
        # Stop at common quote markers
        stripped = line.strip()
        if stripped.startswith("On ") and stripped.endswith("wrote:"):
            break
        if stripped.startswith(">"):
            break
        if stripped.startswith("---------- Forwarded message"):
            break
        if stripped == "---":
            break
        clean_lines.append(line)

    return "\n".join(clean_lines).strip()


def _extract_email(from_header: str) -> str:
    """Extract email from 'Name <email@example.com>' format."""
    if "<" in from_header and ">" in from_header:
        return from_header.split("<")[1].split(">")[0].strip()
    return from_header.strip()


def _extract_name(from_header: str) -> str:
    """Extract name from 'Name <email@example.com>' format."""
    if "<" in from_header:
        return from_header.split("<")[0].strip().strip('"')
    return ""
