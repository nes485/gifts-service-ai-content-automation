"""
Email Service
-------------
Simulates fetching content-request emails from a Gmail inbox.

NOTE:
    In production, this will use Google OAuth 2.0 to authenticate with the
    Gmail API (https://developers.google.com/gmail/api) and fetch unread
    emails from a specific label (e.g. "Content Requests"). For this
    prototype we read data with the same shape from a local JSON file so
    the rest of the pipeline (AI generation, publishing, notifications)
    can be built and tested without needing real Gmail credentials.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List

logger = logging.getLogger(__name__)

MOCK_EMAILS_PATH = (
    Path(__file__).resolve().parent.parent / "mock_data" / "mock_emails.json"
)


def fetch_emails(source_path: Path = MOCK_EMAILS_PATH) -> List[Dict]:
    """
    Fetch content-request emails.

    In production, this will use Google OAuth 2.0 to authenticate with the
    Gmail API and pull real unread messages. For now, it reads a local
    mock_emails.json file that mirrors the structure of a Gmail message
    (id, from, subject, body, received_at).

    Args:
        source_path: Path to the JSON file containing mock emails.

    Returns:
        A list of dictionaries, each representing one email.

    Raises:
        FileNotFoundError: If the mock data file does not exist.
        json.JSONDecodeError: If the mock data file is not valid JSON.
    """
    try:
        with open(source_path, "r", encoding="utf-8") as f:
            emails = json.load(f)
        logger.info("Fetched %d mock email(s) from %s", len(emails), source_path)
        return emails
    except FileNotFoundError:
        logger.error("Mock email file not found at %s", source_path)
        raise
    except json.JSONDecodeError as exc:
        logger.error("Mock email file is not valid JSON: %s", exc)
        raise
