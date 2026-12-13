# Medicine Finder

Search for a medicine and compare the Jan Aushadhi generic price with the average price of leading brands.

> **Status: work in progress.** The prices come from an old government booklet and are for testing only. This tool compares options. It does not replace a doctor or pharmacist, and nobody should change a medicine based on it.

## What it does today
- Search Jan Aushadhi medicines by name and strength, with typo tolerance (`telmisarten 40` still finds Telmisartan 40 mg)
- Refuses to match the wrong drug: similar names like Losartan and Telmisartan are kept apart
- Labels combination products and ranks single-ingredient medicines first
- Upload a prescription photo: OCR reads the medicine lines, and you can correct them before any result is shown
- Uses the prescription's Tab / Cap / Syp / Inj prefix to prefer the right dosage form

## How it works
1. `prepare_data.py` cleans the official Jan Aushadhi price list (drops unpriced rows and consumables)
2. `search_core.py` does fuzzy name matching with strength and dosage-form ranking
3. `ocr_core.py` reads prescription photos with Tesseract and fixes common OCR slips (such as `4@` to `40`)
4. `api.py` serves the search, the OCR endpoint and the web page (`index.html`)

## Run it locally
```
Tesseract OCR must be installed separately
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn api:app --reload
```
Then open http://127.0.0.1:8000/

## Data
Prices come from the official Jan Aushadhi product list downloaded from janaushadhi.gov.in on 13 Dec 2026 (1,819 priced medicines after cleaning). Prices change, so re-download the list and run `prepare_data.py` to refresh. The official list contains generic names only, so brand names (such as Dolo) are not searchable yet.

## Roadmap
- [ ] Prescription photo upload with OCR, plus a "confirm what we read" screen
- [ ] Replace old prices with the current official list and fix the skipped rows
- [ ] Brand name to salt mapping (the booklet lists salts, not brands)
- [ ] Deploy with a live demo link
- [ ] Map of nearby Jan Aushadhi Kendras

## Tech
Python, FastAPI, pandas, RapidFuzz, pdfplumber, HTML/JavaScript
