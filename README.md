# Medicine Finder

Find cheaper generic alternatives for your medicines, using the official **Jan Aushadhi (PMBJP)** price list. Upload a photo of a prescription or search by brand or salt name, see the active salt first, then the Jan Aushadhi options with prices.

<img width="941" height="429" alt="Medicine Finder home page" src="https://github.com/user-attachments/assets/e3159fb5-bc13-44fa-821b-f548b13ef72c" />

**Live demo:** https://vivanx27-afk.github.io/Medicine-finder/
**API:** https://medicine-finder-1-c83w.onrender.com/ (free hosting, the first request after a pause can take about a minute)

> **Disclaimer:** This tool only compares options. It does not give medical advice and does not replace a doctor or pharmacist. Always confirm the active salt and strength with a doctor or pharmacist before changing any medicine.

**Live demo:** https://vivanx27-afk.github.io/Medicine-finder/
**API:** https://medicine-finder-1-c83w.onrender.com/ (free hosting, the first request after a pause can take about a minute)

> **Disclaimer:** This tool only compares options. It does not give medical advice and does not replace a doctor or pharmacist. Always confirm the active salt and strength with a doctor or pharmacist before changing any medicine.

<!-- Add a screenshot here after you take one, for example: ![Home page](docs/home.png) -->

## Features

**Search**
- Brand-to-salt conversion for popular Indian brands (Dolo 650, Pantocid 40, Telma 40, Pan-D, Glycomet 500, Augmentin 625 and more), keeping the strength
- Live suggestions after 2 characters, quick-search chips and a dosage-form filter (tablet, capsule, syrup)
- Fuzzy search over about 1,800 official Jan Aushadhi medicines, with pack size, price per unit, category and MRP

**Prescription scanning**
- Image upload (JPG, PNG, WEBP up to 10 MB) or live phone camera capture
- Hybrid OCR: Tesseract through the FastAPI `/ocr` endpoint, plus an AI vision option
- Editable confirmation screen: add, remove or edit medicines, form, timing (for example 1-0-1 after food) and duration

**Results and safety**
- Three-part results: medicines read, common use with typical recovery time, best Jan Aushadhi matches
- Duplicate active-salt alert when two medicines contain the same ingredient
- Bilingual pharmacist slip (English and Hindi) to show at a Kendra
- One-tap WhatsApp share with a disclaimer

**3D model**
- Interactive 3D capsule (Three.js / WebGL): rotate, split X-ray view and pulse effect

**Accessibility and personal health**
- 8 languages (English, Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada) with voice read-aloud
- Personal health and hospital card stored only on the user's device
- Medicine reminders, hydration tracker, 60-second breathing timer and a general weekly diet chart
- Kendra locator by GPS or PIN code, India emergency numbers (112, 108) and a permanent disclaimer
- Light and dark theme, with sound feedback that can be turned off
## How it works

1. The prescription image is sent to the `/ocr` endpoint, which reads the text with Tesseract and extracts medicine lines.
2. You confirm or edit each line.
3. Each line is sent to `/search`. A small brand-to-generic dictionary converts common brand names to their salt, then fuzzy matching (RapidFuzz) finds the best rows in the Jan Aushadhi price list.
4. Results show the salt, strength matches, pack size and price.

## Tech stack

| Part | Tools |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Search | pandas, RapidFuzz |
| OCR | Tesseract, pytesseract, Pillow |
| Data preparation | pdfplumber |
| Front end | HTML, CSS, JavaScript, Three.js |
| Hosting | Render (backend, Docker), GitHub Pages (front end) |

## Data

Prices come from the official **Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)** product and price list dated **13 Dec 2026** (about 1,800 medicines). The PDF was parsed, cleaned and checked with the scripts in this repo. Prices can change, so always check the latest list at [janaushadhi.gov.in](https://janaushadhi.gov.in/).

This is an independent student project and is not affiliated with PMBJP, BPPI or the Government of India.

## API

| Method | Path | Description |
|---|---|---|
| `GET` | `/search?q=dolo 650&limit=5&form=tablet` | Returns the salt, a note and the matching Jan Aushadhi results |
| `POST` | `/ocr` | Upload an image file, returns the lines read from it |

Interactive docs are available at `/docs` when the server is running.

## Run it locally (Windows)

Requirements: Python 3.11 or newer and [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) installed at `C:\Program Files\Tesseract-OCR\`.

```powershell
git clone https://github.com/vivanx27-afk/Medicine-finder.git
cd Medicine-finder
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn api:app --reload
```

Open http://127.0.0.1:8000/

If PowerShell blocks `activate`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

## Run with Docker

```bash
docker build -t medicine-finder .
docker run -p 8000:8000 medicine-finder
```

The Dockerfile installs Tesseract on Linux, so OCR works the same way on Render.

## Project structure

```
api.py                     FastAPI app and endpoints
search_core.py             Search and fuzzy matching logic
brands.py                  Brand name to generic salt dictionary
ocr_core.py                Prescription OCR and line extraction
jan_aushadhi_current.csv   Cleaned Jan Aushadhi price data
index.html                 Front end
Dockerfile                 Container build for deployment
parse_pdf.py, prepare_data.py, clean_data.py, check_gaps.py
                           Scripts used to build the price data from the official PDF
```

## Known limitations

- OCR works best on clear, printed prescriptions. Handwriting is often misread, which is why you confirm the text before searching.
- The brand dictionary covers about 100 common brands. Brands that are not in it need to be searched by salt name.
- Only Jan Aushadhi prices are shown. Brand prices are not in the data.
- Diet and care content is general information, not a personal treatment plan.
- The free hosting plan pauses when unused, so the first load can be slow.

## Roadmap

- Better handwriting reading with a vision model
- Duplicate-salt warning when two medicines on a prescription share the same active ingredient
- Larger brand dictionary
- Live map of nearby Jan Aushadhi Kendras, stores and hospitals
  

## Author

Built by **vivanx27-afk**. Questions or ideas are welcome, please open an issue.

## License

MIT License. See the [LICENSE](LICENSE) file.
