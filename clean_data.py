import pandas as pd

df = pd.read_csv("jan_aushadhi.csv")

bad = df[df["needs_review"]]
good = df[~df["needs_review"]].drop(columns=["needs_review"])

good.to_csv("jan_aushadhi_clean.csv", index=False, encoding="utf-8-sig")
bad.to_csv("needs_manual_review.csv", index=False, encoding="utf-8-sig")

print(len(good), "clean rows saved;", len(bad), "rows set aside for manual fixing")