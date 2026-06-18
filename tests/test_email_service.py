"""
Basic unit test for the email service, demonstrating test coverage for
the mocked Gmail integration layer.
"""

import json
import tempfile
from pathlib import Path

from services.email_service import fetch_emails


def test_fetch_emails_returns_list_of_dicts():
    sample = [
        {
            "id": "1",
            "from": "a@b.com",
            "subject": "Hi",
            "body": "Test",
            "received_at": "2026-01-01T00:00:00Z",
        }
    ]

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tmp:
        json.dump(sample, tmp)
        tmp_path = Path(tmp.name)

    try:
        result = fetch_emails(source_path=tmp_path)
        assert isinstance(result, list)
        assert result[0]["id"] == "1"
    finally:
        tmp_path.unlink()
