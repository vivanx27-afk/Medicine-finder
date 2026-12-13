import re
import pandas as pd

SOURCE_FILE = "official_list.csv"   
OUT_FILE = "jan_aushadhi_current.csv"
SKIP_GROUPS = {"Surgical & Medical Consumables"}

df = pd.read_csv(SOURCE_FILE)
df = df.rename(columns={
    "Drug Code": "drug_code",
    "Generic Name": "name",
    "Unit Size": "unit_size",
    "MRP": "mrp",
    "Group Name": "group",
})[["drug_code", "name", "unit_size", "mrp", "group"]]

for col in ("name", "unit_size", "group"):
    df[col] = df[col].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()

total = len(df)
no_price = (df["mrp"] <= 0).sum()
consumables = df["group"].isin(SKIP_GROUPS).sum()

df = df[(df["mrp"] > 0) & (~df["group"].isin(SKIP_GROUPS))]
df = df.drop_duplicates(subset=["name", "unit_size", "mrp"])

df.to_csv(OUT_FILE, index=False, encoding="utf-8-sig")

print("Rows in the official list     :", total)
print("Dropped (MRP is 0 / not listed):", no_price)
print("Dropped (consumables/devices) :", consumables)
print("Rows saved to", OUT_FILE, ":", len(df))
