"""Everything about Google Sheets lives here. The UI only calls save_lead()."""
import os
from datetime import date

import gspread

HEADERS = ["date", "lead_name", "summary", "interest_level", "next_steps"]


class SheetError(Exception):
    """An error with a message that is safe to show on screen."""


def save_lead(lead: dict) -> None:
    key_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE")
    sheet_id = os.getenv("GOOGLE_SHEET_ID")
    if not key_file or not sheet_id:
        raise SheetError("Add GOOGLE_SERVICE_ACCOUNT_FILE and GOOGLE_SHEET_ID to .env.")
    if not os.path.isfile(key_file):
        raise SheetError(f"Key file not found: {key_file}")

    row = [date.today().isoformat()] + [lead[name] for name in HEADERS[1:]]
    try:
        client = gspread.service_account(filename=key_file)
        sheet = client.open_by_key(sheet_id).sheet1  # the first tab
        if not sheet.row_values(1):
            sheet.append_row(HEADERS, value_input_option="RAW")
        # RAW stores text as text, so "=..." never runs as a formula
        sheet.append_row(row, value_input_option="RAW")
    except PermissionError as error:
        raise SheetError(
            "Access denied. Share the sheet with the service account email "
            "as Editor, and check the Sheets API is enabled."
        ) from error
    except gspread.SpreadsheetNotFound as error:
        raise SheetError("Sheet not found. Check GOOGLE_SHEET_ID.") from error
    except Exception as error:  # no internet, bad key file, quota, etc.
        raise SheetError(f"Could not save to Google Sheets: {error}") from error