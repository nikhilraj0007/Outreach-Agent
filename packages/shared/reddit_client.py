"""
Reddit client wrapper using PRAW (Python Reddit API Wrapper).
Handles subreddit monitoring and user watchlist tracking.
"""

import os
import re
import logging
from typing import Optional, List
from datetime import datetime, timezone, timedelta

logger = logging.getLogger(__name__)

_reddit = None


def _get_reddit():
    """Initialize PRAW Reddit client."""
    global _reddit
    if _reddit is not None:
        return _reddit

    try:
        import praw

        client_id = os.getenv("REDDIT_CLIENT_ID", "")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET", "")
        user_agent = os.getenv("REDDIT_USER_AGENT", "OutreachAgent/1.0")

        if not client_id or not client_secret:
            logger.warning("Reddit API credentials not configured.")
            return None

        _reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        return _reddit

    except ImportError:
        logger.error("praw package not installed. Run: pip install praw")
        return None
    except Exception as e:
        logger.error(f"Failed to init Reddit client: {e}")
        return None


def scan_subreddit(subreddit_name: str, hours_back: int = 1) -> List[dict]:
    """
    Scan a subreddit for recent posts matching signal patterns.
    Returns list of dicts with post data + matched signal info.
    """
    from packages.shared.constants import REDDIT_SIGNAL_PATTERNS

    reddit = _get_reddit()
    if reddit is None:
        return []

    results = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours_back)

    try:
        subreddit = reddit.subreddit(subreddit_name)

        for submission in subreddit.new(limit=100):
            post_time = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
            if post_time < cutoff:
                break

            # Check title + selftext against signal patterns
            text = f"{submission.title} {submission.selftext or ''}".lower()

            for signal_type, config in REDDIT_SIGNAL_PATTERNS.items():
                for pattern in config["patterns"]:
                    if re.search(pattern, text, re.IGNORECASE):
                        results.append({
                            "reddit_username": str(submission.author) if submission.author else None,
                            "subreddit": subreddit_name,
                            "post_url": f"https://reddit.com{submission.permalink}",
                            "post_title": submission.title[:500],
                            "post_snippet": (submission.selftext or "")[:500],
                            "signal_type": signal_type,
                            "signal_strength": config["strength"],
                            "detected_at": post_time.isoformat(),
                        })
                        break  # Only one signal per post
                else:
                    continue
                break

    except Exception as e:
        logger.error(f"Failed to scan r/{subreddit_name}: {e}")

    return results


def get_user_activity(username: str, hours_back: int = 24) -> List[dict]:
    """
    Get recent submissions and comments from a specific Reddit user.
    For watchlist tracking.
    """
    from packages.shared.constants import REDDIT_SIGNAL_PATTERNS

    reddit = _get_reddit()
    if reddit is None:
        return []

    results = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours_back)

    try:
        user = reddit.redditor(username)

        # Check recent submissions
        for submission in user.submissions.new(limit=20):
            post_time = datetime.fromtimestamp(submission.created_utc, tz=timezone.utc)
            if post_time < cutoff:
                break

            text = f"{submission.title} {submission.selftext or ''}".lower()

            for signal_type, config in REDDIT_SIGNAL_PATTERNS.items():
                for pattern in config["patterns"]:
                    if re.search(pattern, text, re.IGNORECASE):
                        results.append({
                            "reddit_username": username,
                            "subreddit": str(submission.subreddit),
                            "post_url": f"https://reddit.com{submission.permalink}",
                            "post_title": submission.title[:500],
                            "post_snippet": (submission.selftext or "")[:500],
                            "signal_type": signal_type,
                            "signal_strength": config["strength"],
                            "detected_at": post_time.isoformat(),
                            "type": "submission",
                        })
                        break
                else:
                    continue
                break

        # Check recent comments
        for comment in user.comments.new(limit=50):
            comment_time = datetime.fromtimestamp(comment.created_utc, tz=timezone.utc)
            if comment_time < cutoff:
                break

            text = comment.body.lower()

            for signal_type, config in REDDIT_SIGNAL_PATTERNS.items():
                for pattern in config["patterns"]:
                    if re.search(pattern, text, re.IGNORECASE):
                        results.append({
                            "reddit_username": username,
                            "subreddit": str(comment.subreddit),
                            "post_url": f"https://reddit.com{comment.permalink}",
                            "post_title": f"Comment in r/{comment.subreddit}",
                            "post_snippet": comment.body[:500],
                            "signal_type": signal_type,
                            "signal_strength": config["strength"],
                            "detected_at": comment_time.isoformat(),
                            "type": "comment",
                        })
                        break
                else:
                    continue
                break

    except Exception as e:
        logger.error(f"Failed to get activity for u/{username}: {e}")

    return results
