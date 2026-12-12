"""Sends a saved lead to n8n. The UI only calls notify_n8n()."""
import os

import requests


class NotifyError(Exception):
    """An error with a message that is safe to show on screen."""


def notify_n8n(lead: dict) -> None:
    url = os.getenv("N8N_WEBHOOK_URL")
    if not url:
        raise NotifyError("Lead saved, but N8N_WEBHOOK_URL is missing in .env.")
    try:
        response = requests.post(url, json=lead, timeout=5)
        response.raise_for_status()  # treat 404, 500, etc. as errors
    except requests.RequestException as error:
        raise NotifyError(
            "Lead saved, but n8n could not be reached. "
            "Check it is running and the workflow is published."
        ) from error