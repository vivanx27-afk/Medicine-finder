# Medicine Finder

Search for a medicine and compare the Jan Aushadhi generic price with the average price of leading brands.

> **Status: work in progress.** The prices come from an old government booklet and are for testing only. This tool compares options. It does not replace a doctor or pharmacist, and nobody should change a medicine based on it.

## What it does today
- Fuzzy search that tolerates typos (`telmisarten 40` still finds Telmisartan 40 mg)
- Refuses to match the wrong drug: similar names like Losartan and Telmisartan are kept apart
- Labels combination products and ranks single-ingredient medicines first
- Shows the saving in rupees and percent, with a safety warning on every response
- FastAPI backend (`/search?q=...`) plus a simple web page

## How it works
1. `parse_pdf.py` extracts the price table from the Jan Aushadhi booklet (PDF) into a CSV
2. Rows the parser cannot read reliably are set aside for manual review instead of being guessed
3. `search_core.py` matches a medicine name and strength against the cleaned data
4. `api.py` serves the search and the web page (`index.html`)

## Run it locally
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn api:app --reload
```
Then open http://127.0.0.1:8000/

## Data
The prices come from the official Jan Aushadhi product booklet published on janaushadhi.gov.in. The booklet is not included in this repo. The data is likely several years old and about 5% of rows could not be parsed reliably, so it must be refreshed from the current official list before real use.

## Roadmap
- [ ] Prescription photo upload with OCR, plus a "confirm what we read" screen
- [ ] Replace old prices with the current official list and fix the skipped rows
- [ ] Brand name to salt mapping (the booklet lists salts, not brands)
- [ ] Deploy with a live demo link
- [ ] Map of nearby Jan Aushadhi Kendras

## Tech
Python, FastAPI, pandas, RapidFuzz, pdfplumber, HTML/JavaScript
