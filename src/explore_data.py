"""Explore Zhou et al. (2026) Analysis_Data.dta before Table 3 replication.

From the project root in Positron on Windows:
    .\\.venv\\Scripts\\python.exe src\\explore_data.py

The underlying .dta dataset remains local and is not committed to GitHub.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "Analysis_Data.dta"
OUT = ROOT / "results"
BASELINE = [
    "Shadowbank", "PreFin_Post", "FirmAge", "Lev", "ROA", "ROE",
    "ATO", "Cashflow", "Growth", "Top1",
]

if not DATA.is_file():
    raise SystemExit(
        "Dataset not found at: " + str(DATA) + "\n"
        "Place the authors' Analysis_Data.dta in the local data folder."
    )

df = pd.read_stata(DATA, convert_categoricals=False)
print("\n=== 1. DATA STRUCTURE ===")
print(f"{len(df):,} firm-year rows and {len(df.columns)} variables")
print(f"Number of distinct firms: {df['Stkcd'].nunique():,}")
print(f"Years: {int(df.year.min())} through {int(df.year.max())}")
print("Duplicate firm-years:", df.duplicated(["Stkcd", "year"]).sum())
print("\nVariables:\n" + ", ".join(df.columns))

print("\n=== 2. FIRMS PER YEAR ===")
print(df.groupby("year")["Stkcd"].nunique().rename("firms").to_string())

print("\n=== 3. MISSING VALUES ===")
missing = pd.DataFrame({
    "missing": df.isna().sum(),
    "percent": (100 * df.isna().mean()).round(2),
}).sort_values("missing", ascending=False)
print(missing.to_string())

print("\n=== 4. BASELINE VARIABLE PREVIEW ===")
print(df[["Stkcd", "year", *BASELINE]].head(5).round(3).to_string(index=False))

print("\n=== 5. RAW DATA SUMMARY (BEFORE AUTHORS' WINSORIZATION) ===")
print(df[BASELINE].describe().loc[["count", "mean", "std", "min", "50%", "max"]].round(3).T.to_string())

# Match Stata's winsor2 cuts(1 99) replace convention.
# IMPORTANT: use a copy, do not modify the loaded original.
w = df.copy()
for var in BASELINE:
    lo, hi = w[var].quantile([0.01, 0.99])
    w[var] = w[var].clip(lower=lo, upper=hi)

print("\n=== 6. AUTHORS' TABLE 2: WINSORIZED VARIABLES ===")
table2 = w[BASELINE].describe(percentiles=[.10, .25, .50, .75, .90]).T
table2 = table2[["mean", "std", "10%", "25%", "50%", "75%", "90%"]]
print(table2.round(3).to_string())

print("\n=== 7. WHY THE TABLE 3 SAMPLE SHRINKS ===")
specs = {
    "Column (1)": ["Shadowbank", "PreFin_Post"],
    "Column (2)": ["Shadowbank", "PreFin_Post", "FirmAge", "Lev"],
    "Column (3)": ["Shadowbank", "PreFin_Post", "FirmAge", "Lev", "ROA", "ROE", "ATO"],
    "Column (4)": BASELINE,
}
for spec, vars_ in specs.items():
    usable = w.dropna(subset=vars_)
    print(f"{spec}: N={len(usable):,}; firms={usable.Stkcd.nunique():,}")

OUT.mkdir(exist_ok=True)
missing.to_csv(OUT / "missing_values.csv")
table2.round(6).to_csv(OUT / "descriptive_table2.csv")
print("\nSaved missing_values.csv and descriptive_table2.csv in results/")
print("Original .dta file and original df have not been changed.")
