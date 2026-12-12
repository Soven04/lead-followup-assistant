from unittest.mock import patch

import pytest

from sheets import SheetError, save_lead

LEAD = {"lead_name": "Test", "summary": "s", "interest_level": "High", "next_steps": "n"}


@pytest.fixture(autouse=True)
def fake_settings(monkeypatch):
    # any existing file will do, because Google is faked
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_FILE", __file__)
    monkeypatch.setenv("GOOGLE_SHEET_ID", "fake")


def test_saves_one_row():
    with patch("sheets.gspread.service_account") as account:
        sheet = account.return_value.open_by_key.return_value.sheet1
        sheet.row_values.return_value = ["date"]  # headings already exist
        save_lead(LEAD)
    sheet.append_row.assert_called_once()
    assert sheet.append_row.call_args.args[0][1:] == ["Test", "s", "High", "n"]


def test_access_denied():
    with patch("sheets.gspread.service_account", side_effect=PermissionError):
        with pytest.raises(SheetError, match="Access denied"):
            save_lead(LEAD)
