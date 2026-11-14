"""Explore the authors' prepared Stata dataset before running regressions.

From the project root, on Windows:
    .\\.venv\\Scripts\\python.exe src\\explore_data.py

The source .dta file is deliberately kept out of GitHub.
"""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "Analysis_Data.dta"

if not DATA_PATH.is_file():
    raise SystemExit(
        "Could not find the dataset at:\n"
        f"  {DATA_PATH}\n\n"
        "Extract Replicationpackage.rar, then copy\n"
        "Replicationpackage/Analysis_Data/Analysis_Data.dta\n"
        "into this project's data folder."
    )

df = pd.read_stata(DATA_PATH, convert_categoricals=False)

print("\n=== 1. DATASET SIZE ===")
print(f"Rows (firm-year observations): {len(df):,}")
print(f"Columns (variables): {len(df.columns)}")
print("\n=== 2. VARIABLE NAMES ===")
print(df.columns.tolist())

key_vars = [
    "Stkcd", "year", "Shadowbank", "PreFin", "Post", "PreFin_Post",
    "FirmAge", "Lev", "ROA", "ROE", "ATO", "Cashflow", "Growth", "Top1",
]
present = [c for c in key_vars if c in df.columns]
missing = [c for c in key_vars if c not in df.columns]
print("\n=== 3. KEY VARIABLES: FIRST FIVE RECORDS ===")
print(df[present].head(5).to_string(index=False))
if missing:
    print("\nNot present under these names:", missing)

print("\n=== 4. SAMPLE COVERAGE ===")
if "Stkcd" in df.columns:
    print(f"Unique firms: {df['Stkcd'].nunique():,}")
if "year" in df.columns:
    print("Observations by year:")
    print(df["year"].value_counts(dropna=False).sort_index().to_string())

print("\n=== 5. MISSING VALUES: 12 MOST AFFECTED VARIABLES ===")
print(df.isna().sum().sort_values(ascending=False).head(12).to_string())

numeric_vars = [c for c in ["Shadowbank", "PreFin", "PreFin_Post", "Lev", "ROA"] if c in df.columns]
if numeric_vars:
    print("\n=== 6. SELECTED DESCRIPTIVE STATISTICS (PRE-WINSORIZATION) ===")
    print(df[numeric_vars].describe().round(3).to_string())

print("\nExploration complete. This script does not modify the dataset.")
