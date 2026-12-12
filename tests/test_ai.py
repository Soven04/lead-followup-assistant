from unittest.mock import patch

import pytest

from ai import LeadError, extract_lead


@pytest.fixture(autouse=True)
def fake_settings(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake")
    monkeypatch.setenv("GEMINI_MODEL", "fake-model")


def run_with_reply(reply):
    with patch("ai.genai.Client") as client:
        client.return_value.interactions.create.return_value.output_text = reply
        return extract_lead("Rep: Hello")


def test_empty_transcript():
    with pytest.raises(LeadError, match="Paste a transcript"):
        extract_lead("   ")


def test_blank_field_becomes_not_mentioned():
    lead = run_with_reply(
        '{"lead_name": "", "summary": "Hi", "interest_level": "Low", "next_steps": ""}'
    )
    assert lead.lead_name == "Not mentioned"
    assert lead.next_steps == "Not mentioned"


@pytest.mark.parametrize("reply", ["not json", '{"interest_level": "Huge"}', ""])
def test_invalid_ai_output(reply):
    with pytest.raises(LeadError, match="unusable"):
        run_with_reply(reply)


def test_api_error():
    with patch("ai.genai.Client", side_effect=RuntimeError("boom")):
        with pytest.raises(LeadError, match="request failed"):
            extract_lead("Rep: Hello")
