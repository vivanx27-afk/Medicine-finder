import re
import pandas as pd
from rapidfuzz import fuzz

NUMBER = r"\d+(?:\.\d+)?"
FILLER = r"\b(mg|mcg|ml|gm|g|iu|w/v|w/w|tablets?|tabs?|ip|film|coated|injection|syrup|capsules?)\b"
MIN_NAME_SCORE = 85
FORM_WORDS = {
    "tablet": r"\b(?:tab|tabs|tablet|tablets)\b",
    "capsule": r"\b(?:cap|caps|capsule|capsules)\b",
    "syrup": r"\b(?:syrup|suspension|oral solution|drops|syp)\b",
    "injection": r"\b(?:inj|injection|vial|amp|ampoule)\b",
}
WARNING = ("Prices come from an old booklet and are for testing only. "
           "Always confirm with a doctor or pharmacist before changing any medicine.")

df = pd.read_csv("jan_aushadhi_clean.csv")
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


df["name_only"] = df["salt"].apply(name_part)
df["numbers"] = df["salt"].apply(lambda s: set(re.findall(NUMBER, s)))


def search(q, limit=8, form=None):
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
        work["form_match"] = work["salt"].str.lower().str.contains(pattern, regex=True)
    else:
        work["form_match"] = True

    found = work[work["name_score"] >= MIN_NAME_SCORE]

    if found.empty:
        return {"query": q, "note": "No match found. Try another spelling.",
                "warning": WARNING, "results": []}

    found = found.sort_values(
        ["exact", "strength_hits", "form_match", "name_score"], ascending=False
    ).head(limit)

    note = None
    if q_nums and found["strength_hits"].max() == 0:
        note = "That strength wasn't found; showing other strengths of the same medicine."

    results = []
    for _, r in found.iterrows():
        jan = float(r["jan_aushadhi_mrp"])
        brand = float(r["avg_top3_brand_mrp"])
        results.append({
            "name": r["salt"],
            "unit_size": r["unit_size"],
            "is_combination": "+" in r["salt"],
            "name_match_percent": round(float(r["name_score"])),
            "jan_aushadhi_mrp": jan,
            "avg_top3_brand_mrp": brand,
            "difference": round(brand - jan, 2),
            "percent_lower": round((brand - jan) / brand * 100),
        })

    return {"query": q, "note": note, "warning": WARNING, "results": results}