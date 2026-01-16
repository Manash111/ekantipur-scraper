# Ekantipur Data Scraper (Audio Bee Data QA Intern Test)

This project is a Python-based web scraper built using Playwright.
It extracts structured news data from https://ekantipur.com as part of the Audio Bee Data QA Intern assessment.

---

## What this scraper does

1. Opens ekantipur.com using Playwright
2. Navigates to the Entertainment section (मनोरञ्जन)
3. Extracts the Cartoon of the Day (व्यंग्यिचत्र)
4. Extracts the top 5 entertainment news articles:
   - Title
   - Image URL
   - Category
   - Author (if available)
5. Saves all extracted data into a structured `output.json` file

---

## Technologies used

- Python 3.11+
- Playwright (Python)
- uv (Python package manager)

---

## Project files

- `scraper.py` – Main Playwright scraping script
- `output.json` – Extracted data output
- `pyproject.toml` – Project dependencies
- `prompts.txt` – AI prompts used during development
- `README.md` – Project documentation

---

## How to run the scraper

1. Install dependencies:
   ```bash
   uv sync

2. uv run python scraper.py

s