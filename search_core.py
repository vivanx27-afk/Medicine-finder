import re
import pandas as pd
from rapidfuzz import fuzz

NUMBER = r"\d+(?:\.\d+)?"
FILLER = r"\b(mg|mcg|ml|gm|g|iu|w/v|w/w|tablets?|tabs?|ip|film|coated|injection|syrup|capsules?)\b"
MIN_NAME_SCORE = 85
MAX_COMBOS = 5
LIST_DATE = "13 Dec 2026"
WARNING = (
    f"Prices are from the official Jan Aushadhi list dated {LIST_DATE} and can change. "
    "Government sources say Jan Aushadhi medicines are typically 50-80% cheaper than comparable brands; "
    "exact brand prices vary by shop. This tool only compares options. "
    "Always confirm with a doctor or pharmacist before changing any medicine."
)
FORM_WORDS = {
    "tablet": r"\b(?:tab|tabs|tablet|tablets)\b",
    "capsule": r"\b(?:cap|caps|capsule|capsules)\b",
    "syrup": r"\b(?:syrup|suspension|oral solution|drops|syp)\b",
    "injection": r"\b(?:inj|injection|vial|amp|ampoule)\b",
}

df = pd.read_csv("jan_aushadhi_current.csv")
df["unit_size"] = df["unit_size"].fillna("")


def name_part(text):
    text = re.sub(NUMBER, " ", text.lower())
    text = re.sub(FILLER, " ", text)
    text = re.sub(r"[^a-z+ ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def name_score(q_words, row_name):
    tokens = [t for t in re.split(r"[ +]", row_name) if t]
    if not tokens:
        return 0
    return min(max(fuzz.ratio(w, t) for t in tokens) for w in q_words)


def looks_like_combination(name):
    return bool(re.search(r"\+|,|&|\band\b", name, re.IGNORECASE))


df["name_only"] = df["name"].apply(name_part)
df["numbers"] = df["name"].apply(lambda s: set(re.findall(NUMBER, s)))
df["is_combination"] = df["name"].apply(looks_like_combination)


def search(q, limit=5, form=None):
    q_name = name_part(q)
    q_nums = set(re.findall(NUMBER, q))
    q_words = q_name.replace("+", " ").split()

    if not q_words:
        return {"query": q, "note": "Please include the medicine name, not just a number.",
                "warning": WARNING, "results": []}

    work = df.copy()
    work["name_score"] = work["name_only"].apply(lambda n: name_score(q_words, n))
    work["strength_hits"] = work["numbers"].apply(lambda s: len(q_nums & s))
    work["exact"] = work["name_only"] == q_name

    pattern = FORM_WORDS.get(form)
    if pattern:
        work["form_match"] = work["name"].str.lower().str.contains(pattern, regex=True)
    else:
        work["form_match"] = True

    found = work[work["name_score"] >= MIN_NAME_SCORE]
    if found.empty:
        return {"query": q, "note": "No match found. Try another spelling.",
                "warning": WARNING, "results": []}

    found = found.sort_values(
        ["form_match", "strength_hits", "exact", "name_score"], ascending=False
    )
    singles = found[~found["is_combination"]].head(limit)
    combos = found[found["is_combination"]].head(MAX_COMBOS)
    shown = pd.concat([singles, combos])

    note = None
    if q_nums and shown["strength_hits"].max() == 0:
        note = "That strength wasn't found; showing other strengths of the same medicine."

    results = []
    for _, r in shown.iterrows():
        results.append({
            "name": r["name"],
            "unit_size": r["unit_size"],
            "group": r["group"],
            "is_combination": bool(r["is_combination"]),
            "name_match_percent": round(float(r["name_score"])),
            "jan_aushadhi_mrp": float(r["mrp"]),
        })

    return {"query": q, "note": note, "warning": WARNING, "results": results}
