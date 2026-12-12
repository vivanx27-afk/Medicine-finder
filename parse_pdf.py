import re
import pdfplumber
import pandas as pd

PDF_FILE = "pmbjp-book.pdf"
OUT_FILE = "jan_aushadhi.csv"

NUM = r"\d+(?:\.\d+)?"
ROW_FULL = re.compile(rf"^(\d{{1,4}})\s+(.+?[^\d\s])\s*({NUM})\s+({NUM})$")
ROW_START = re.compile(r"^(\d{1,4})\s+([A-Za-z(]\S*)")
UNIT = re.compile(r"\s+(\d+\s?['’]?s)$", re.IGNORECASE)
NOT_A_NAME = {"mg", "mcg", "ml", "g", "gm", "iu", "units", "tablet", "tablets", "tab", "tabs"}
SUSPECT_WORDS = ("drugs acting", "anaesthetic", "vaccine", "miscell", "solutions correcting", "sl.")


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def is_header(line):
    low = line.lower()
    return (
        low.startswith("sl.")
        or low.startswith("no. size")
        or "leading brands" in low
        or "pariyojana" in low
        or low.startswith("pradhan mantri")
        or low.startswith("bhartiya")
    )


def accept_number(n, last_sl):
    # a real new row is the next number in sequence, or 1 when a new table starts
    return last_sl is None or n == 1 or last_sl < n <= last_sl + 3


def starts_like_name(word):
    return word.lower().strip("()/.,") not in NOT_A_NAME


def make_row(match, page_no):
    sl_no, middle, bppi, avg = match.groups()
    unit = ""
    um = UNIT.search(middle)
    if um:
        unit = clean(um.group(1))
        middle = middle[: um.start()]
    return {
        "sl_no": int(sl_no),
        "page": page_no,
        "salt": clean(middle),
        "unit_size": unit,
        "jan_aushadhi_mrp": float(bppi),
        "avg_top3_brand_mrp": float(avg),
        "_cont": "",
    }


rows = []
with pdfplumber.open(PDF_FILE) as pdf:
    for page_no, page in enumerate(pdf.pages, start=1):
        lines = [l.strip() for l in (page.extract_text() or "").split("\n") if l.strip()]

        prev = None
        last_sl = None
        pending = None
        pending_lines = 0

        for line in lines:
            if is_header(line):
                # a section heading may have been glued onto the previous row
                if prev and prev["_cont"] and prev["salt"].endswith(prev["_cont"]):
                    prev["salt"] = clean(prev["salt"][: -len(prev["_cont"])])
                    prev["_cont"] = ""
                pending = None
                continue

            if pending is not None:
                pending += " " + line
                pending_lines += 1
                m = ROW_FULL.match(pending)
                if m:
                    prev = make_row(m, page_no)
                    rows.append(prev)
                    last_sl = prev["sl_no"]
                    pending = None
                elif pending_lines > 3:
                    print(f"Page {page_no}: gave up on row: {pending[:80]}")
                    pending = None
                continue

            m = ROW_FULL.match(line)
            if m and accept_number(int(m.group(1)), last_sl):
                prev = make_row(m, page_no)
                rows.append(prev)
                last_sl = prev["sl_no"]
                continue

            s = ROW_START.match(line)
            if s and accept_number(int(s.group(1)), last_sl) and starts_like_name(s.group(2)):
                pending = line
                pending_lines = 0
            elif prev is not None:
                prev["salt"] = clean(prev["salt"] + " " + line)
                prev["_cont"] = line

for r in rows:
    r.pop("_cont", None)
    r["needs_review"] = len(r["salt"]) > 80 or any(w in r["salt"].lower() for w in SUSPECT_WORDS)

df = pd.DataFrame(rows)
df.to_csv(OUT_FILE, index=False, encoding="utf-8-sig")

print("Rows parsed:", len(df))
print("Rows flagged for review:", int(df["needs_review"].sum()))
print("\nFlagged rows:")
print(df[df["needs_review"]][["page", "sl_no", "salt"]].head(40).to_string())
print("\nFirst 5 rows:")
print(df.head(5)[["sl_no", "salt", "unit_size", "jan_aushadhi_mrp", "avg_top3_brand_mrp"]].to_string())