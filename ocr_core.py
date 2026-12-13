import io
import platform
import re
import pytesseract
from PIL import Image

if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

PREFIX = re.compile(r"^(tab|tablet|cap|capsule|syp|syrup|inj|injection)\b\.?\s*", re.IGNORECASE)
DOSAGE_START = re.compile(
    r"\b(once|twice|thrice|daily|before|after|bd|od|tds|qid|sos|for)\b|\d\s*-\s*\d\s*-\s*\d",
    re.IGNORECASE,
)
LOOKALIKE = str.maketrans({"@": "0", "O": "0", "o": "0", "l": "1", "I": "1"})
FORM_OF = {
    "tab": "tablet", "tablet": "tablet",
    "cap": "capsule", "capsule": "capsule",
    "syp": "syrup", "syrup": "syrup",
    "inj": "injection", "injection": "injection",
}


def fix_digits(line):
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


def read_prescription(image_bytes):
    image = Image.open(io.BytesIO(image_bytes))
    text = pytesseract.image_to_string(image)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    medicine_lines = [l for l in lines if PREFIX.match(l)] or lines

    found = []
    for raw in medicine_lines:
        query = to_query(raw)
        if len(query) >= 3:
            m = PREFIX.match(raw)
            form = FORM_OF.get(m.group(1).lower()) if m else None
            found.append({"read": raw, "query": query, "form": form})
    return found
