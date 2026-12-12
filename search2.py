import re
import pandas as pd
from rapidfuzz import fuzz

df = pd.read_csv("jan_aushadhi_clean.csv")
df["unit_size"] = df["unit_size"].fillna("")

NUMBER = r"\d+(?:\.\d+)?"
FILLER = r"\b(mg|mcg|ml|gm|g|iu|w/v|w/w|tablets?|tabs?|ip|film|coated|injection|syrup|capsules?)\b"
MIN_NAME_SCORE = 85


def name_part(text):
    text = re.sub(NUMBER, " ", text.lower())
    text = re.sub(FILLER, " ", text)
    text = re.sub(r"[^a-z+ ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def name_score(q_words, row_name):
    tokens = [t for t in re.split(r"[ +]", row_name) if t]
    if not tokens:
        return 0
    # every word the user typed must closely match some word in the row's name
    return min(max(fuzz.ratio(w, t) for t in tokens) for w in q_words)


df["name_only"] = df["salt"].apply(name_part)
df["numbers"] = df["salt"].apply(lambda s: set(re.findall(NUMBER, s)))

while True:
    q = input("\nMedicine name + strength (or 'q' to quit): ").strip()
    if q.lower() == "q":
        break

    q_name = name_part(q)
    q_nums = set(re.findall(NUMBER, q))
    q_words = q_name.replace("+", " ").split()
    if not q_words:
        print("Please type the medicine name too, not just a number.")
        continue

    work = df.copy()
    work["name_score"] = work["name_only"].apply(lambda n: name_score(q_words, n))
    work["strength_hits"] = work["numbers"].apply(lambda s: len(q_nums & s))
    work["exact"] = work["name_only"] == q_name
    found = work[work["name_score"] >= MIN_NAME_SCORE]

    if found.empty:
        print("No match found. Try another spelling.")
        continue

    found = found.sort_values(["exact", "strength_hits", "name_score"], ascending=False).head(5)
    if q_nums and found["strength_hits"].max() == 0:
        print("Note: that strength wasn't found; showing other strengths of the same medicine.")

    for _, r in found.iterrows():
        saving = r["avg_top3_brand_mrp"] - r["jan_aushadhi_mrp"]
        pct = saving / r["avg_top3_brand_mrp"] * 100
        label = "  [combination]" if "+" in r["salt"] else ""
        print(f"\n{r['salt']} ({r['unit_size']}){label}   name match {r['name_score']:.0f}%")
        print(f"  Jan Aushadhi: Rs {r['jan_aushadhi_mrp']:.2f}   Leading brands (avg): Rs {r['avg_top3_brand_mrp']:.2f}")
        print(f"  Difference: Rs {saving:.2f} ({pct:.0f}% lower)   [old booklet prices]")