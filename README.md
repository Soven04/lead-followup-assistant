# Lead Follow-up Assistant

A small Streamlit app that turns a sales call transcript into a reviewed lead record in Google Sheets, and alerts me by email when the lead is highly interested.

## Problem

After a sales call, the useful details (who the lead is, what they said, how interested they are, what to do next) sit in a messy transcript. Copying them into a sheet by hand is slow and easy to forget.

## Solution

1. Paste a call transcript into the app.
2. Gemini extracts `lead_name`, `summary`, `interest_level` (High, Medium or Low) and `next_steps` as JSON.
3. I review and edit the result in a form.
4. One click adds a dated row to a Google Sheet.
5. After the save, the app sends the lead to an n8n webhook. If the interest level is High, n8n emails me an alert.

Rules built into the code:

- Details missing from the transcript are written as "Not mentioned", never guessed.
- Empty input, invalid AI output and API errors show a clear message instead of crashing.
- The lead is saved to the sheet before n8n is called, so if n8n is not running the lead is still saved and the app shows a warning.

## Screenshots

![Transcript and review form](docs/screenshots/extract.png)

![Saved rows in Google Sheets](docs/screenshots/sheet.png)

![n8n workflow](docs/screenshots/workflow.png)

![High-interest email alert](docs/screenshots/email.png)
## Tech

- Python and Streamlit (UI)
- Google Gemini through the `google-genai` SDK, with Pydantic validating the answer
- Google Sheets through a service account and `gspread`
- n8n (self-hosted, local) with Webhook, If and Gmail nodes
- pytest for tests

## Project structure

```
app.py            Streamlit screen
ai.py             Gemini extraction and validation
sheets.py         Saving rows to Google Sheets
notify.py         Sending the lead to the n8n webhook
compare.py        Compares Gemini's interest level with my labels
transcripts.csv   10 made-up transcripts with expected labels
tests/            pytest tests
n8n/workflow.json Exported n8n workflow
.env.example      Names of the settings to fill in
```

## Setup (Windows)

1. Install Python and create the environment:

   ```
   py -m venv venv
   venv\Scripts\python -m pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill it in (never commit `.env`):

   - `GEMINI_API_KEY`: a key from Google AI Studio
   - `GEMINI_MODEL`: the Gemini model name to use
   - `GOOGLE_SERVICE_ACCOUNT_FILE`: path to the service account key file, for example `credentials.json`
   - `GOOGLE_SHEET_ID`: the ID in your sheet's address
   - `N8N_WEBHOOK_URL`: for example `http://localhost:5678/webhook/lead-saved`

3. Google Sheets: enable the Google Sheets API in a Google Cloud project, create a service account and a JSON key, then share your sheet with the service account's email as Editor. The key file is ignored by Git.

4. Run the app:

   ```
   venv\Scripts\python -m streamlit run app.py
   ```

Use only made-up transcripts, since free-tier Gemini data may be used by Google to improve its products.

## n8n alert (optional)

The app works without n8n; you just get a warning after saving.

1. Start n8n locally with `npx n8n` (check the n8n docs for the Node.js version it needs) and open `http://localhost:5678`.
2. Import `n8n/workflow.json`.
3. Connect your own Gmail account to the Gmail node, and replace the placeholder recipient `you@example.com`.
4. Publish the workflow so the production webhook address works.

The workflow has three nodes:

- **Webhook** (POST, path `lead-saved`) receives the lead.
- **If** checks whether `interest_level` equals `High`.
- **Gmail** sends me the lead name, summary and next steps. The False branch is left empty, so other leads trigger nothing.

## Tests

```
venv\Scripts\python -m pytest
```

The 11 tests use fake Gemini, Google Sheets and webhook calls, so they run offline and send nothing. They cover empty input, invalid AI output, API errors, blank fields becoming "Not mentioned", saving a row, access errors, and the n8n webhook call including when n8n is down.

## Evaluation

`compare.py` sends the 10 made-up transcripts in `transcripts.csv` to Gemini and compares its interest level with the expected label.

```
venv\Scripts\python compare.py
```

In my run with `gemini-3.1-flash-lite`, 10 of 10 matched and none were skipped. This is a small check on short, clear-cut, synthetic transcripts that I labelled myself. It does not show how accurate the app would be on real sales calls.

## Limitations

- The AI can be wrong, which is why a person reviews every lead before it is saved.
- n8n runs on my own computer, so the email alert works only while n8n is running.
- Rows go to the first tab of one sheet.
- Gemini can be slow or overloaded at times; requests give up after 30 seconds and show an error.

