import re
import pytesseract
from PIL import Image
from search_core import search

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

IMAGE_FILE = "test_rx.png"

PREFIX = re.compile(r"^(tab|tablet|cap|capsule|syp|syrup|inj|injection)\b\.?\s*", re.IGNORECASE)
DOSAGE_START = re.compile(
    r"\b(once|twice|thrice|daily|before|after|bd|od|tds|qid|sos|for)\b|\d\s*-\s*\d\s*-\s*\d",
    re.IGNORECASE,
)
LOOKALIKE = str.maketrans({"@": "0", "O": "0", "o": "0", "l": "1", "I": "1"})


def fix_digits(line):
    # inside a number-like word, OCR often swaps look-alike characters for digits
    words = []
    for w in line.split():
        if re.fullmatch(r"[\dOo@lI.]+", w) and re.search(r"\d|@", w):
            w = w.translate(LOOKALIKE)
        words.append(w)
    return " ".join(words)


def to_query(line):
    line = fix_digits(line.strip())
    line = PREFIX.sub("", line)
    line = DOSAGE_START.split(line)[0]
    return line.strip(" .,-")


text = pytesseract.image_to_string(Image.open(IMAGE_FILE))
lines = [l.strip() for l in text.splitlines() if l.strip()]

medicine_lines = [l for l in lines if PREFIX.match(l)] or lines

for raw in medicine_lines:
    query = to_query(raw)
    if len(query) < 3:
        continue

    print("\n" + "=" * 60)
    print("OCR read    :", raw)
    print("Searched for:", query)

    data = search(query, limit=3)
    if not data["results"]:
        print("  No match found. The user would be asked to correct the text.")
        continue

    for r in data["results"]:
        tag = " [combination]" if r["is_combination"] else ""
        print(f"  {r['name']} ({r['unit_size']}){tag}")
        print(f"    Jan Aushadhi Rs {r['jan_aushadhi_mrp']:.2f}  vs  brands Rs {r['avg_top3_brand_mrp']:.2f}")

print("\n" + data["warning"])