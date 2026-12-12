from unittest.mock import patch

import pytest
import requests

from notify import NotifyError, notify_n8n

URL = "http://example.test/webhook"
LEAD = {"lead_name": "Test", "interest_level": "High"}


def test_sends_lead_to_webhook(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", URL)
    with patch("notify.requests.post") as post:
        notify_n8n(LEAD)
    post.assert_called_once_with(URL, json=LEAD, timeout=5)


def test_warns_when_n8n_is_down(monkeypatch):
    monkeypatch.setenv("N8N_WEBHOOK_URL", URL)
    with patch("notify.requests.post", side_effect=requests.ConnectionError):
        with pytest.raises(NotifyError, match="could not be reached"):
            notify_n8n(LEAD)


def test_warns_when_url_is_missing(monkeypatch):
    monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)
    with pytest.raises(NotifyError, match="missing"):
        notify_n8n(LEAD)
