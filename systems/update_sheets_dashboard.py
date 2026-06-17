#!/usr/bin/env python3
"""Schrijft een trending-videos CSV naar het Google Sheets dashboard (tabblad 'Dashboard')."""
import argparse
import csv
from pathlib import Path

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
import os

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
GOOGLE_SHEET_ID = os.environ.get("GOOGLE_SHEET_ID")
GOOGLE_SERVICE_ACCOUNT_FILE = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
WORKSHEET_NAME = "Dashboard"
HEADER = ["Rank", "Titel", "Kanaal", "Views", "Gepubliceerd op", "URL"]


def load_rows(csv_path: Path) -> list[list]:
    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [HEADER]
        for i, row in enumerate(reader, start=1):
            rows.append([i, row["title"], row["channel"], row["views"], row["published_at"], row["url"]])
        return rows


def main():
    parser = argparse.ArgumentParser(description="Update het Google Sheets dashboard.")
    parser.add_argument("csv_path", type=Path)
    args = parser.parse_args()

    if not GOOGLE_SHEET_ID:
        raise SystemExit("GOOGLE_SHEET_ID ontbreekt in .env")
    if not Path(GOOGLE_SERVICE_ACCOUNT_FILE).exists():
        raise SystemExit(f"Service account bestand niet gevonden: {GOOGLE_SERVICE_ACCOUNT_FILE}")
    if not args.csv_path.exists():
        raise SystemExit(f"CSV-bestand niet gevonden: {args.csv_path}")

    rows = load_rows(args.csv_path)
    if len(rows) <= 1:
        print("CSV bevat geen video's, dashboard wordt niet aangepast.")
        return

    creds = Credentials.from_service_account_file(GOOGLE_SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(GOOGLE_SHEET_ID)

    try:
        worksheet = sheet.worksheet(WORKSHEET_NAME)
    except gspread.WorksheetNotFound:
        worksheet = sheet.add_worksheet(title=WORKSHEET_NAME, rows=len(rows) + 10, cols=len(HEADER))

    worksheet.clear()
    worksheet.update("A1", rows)

    print(f"Dashboard bijgewerkt: {len(rows) - 1} video's in tabblad '{WORKSHEET_NAME}'")


if __name__ == "__main__":
    main()
