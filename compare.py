"""Compares Gemini's interest level with my expected label."""
import csv
import time

from dotenv import load_dotenv

from ai import LeadError, extract_lead

load_dotenv()

with open("transcripts.csv", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

matches = checked = 0
for number, row in enumerate(rows, start=1):
    try:
        predicted = extract_lead(row["transcript"]).interest_level
    except LeadError as error:
        print(f"{number}. skipped: {error}")
    else:
        checked += 1
        matches += predicted == row["expected"]
        mark = "OK" if predicted == row["expected"] else "DIFFERENT"
        print(f"{number}. expected {row['expected']}, got {predicted}: {mark}")
    time.sleep(7)  # slow down to stay within free-tier limits

print(f"\n{matches} of {checked} checked matched ({len(rows) - checked} skipped)")
