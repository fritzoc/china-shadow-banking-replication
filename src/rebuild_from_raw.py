r"""Rebuild Analysis_Data.dta from the authors' original Raw_Data files.

Windows / Positron project terminal:
    .\.venv\Scripts\python.exe src\rebuild_from_raw.py

Extract the archive's Replicationpackage/Raw_Data/ files into data/raw/.
All .dta files remain local and are excluded by the project's .gitignore.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PREPARED = ROOT / "data" / "Analysis_Data.dta"
REBUILT = ROOT / "data" / "rebuilt_Analysis_Data.dta"
COMPARISON = ROOT / "results" / "raw_rebuild_comparison.csv"

KEEP = [
    "Stkcd", "year", "City", "Industry", "Province", "Shadowbank",
    "PreFin_Post", "PreFin", "Post", "FirmAge", "Lev", "ROA", "ROE",
    "ATO", "Cashflow", "Growth", "Top1", "PreFin_Post2", "Finratio",
    "finreg", "findevelop1", "findevelop2", "Sfli", "Cost",
    "ExcessiveDebt"
]
FIRM_YEAR = ["Stkcd", "year"]


def load(name):
    path = RAW / name
    if not path.is_file():
        raise SystemExit(
            f"Missing file: {path}\n"
            "Extract the 19 .dta files in Replicationpackage/Raw_Data "
            "to this project's data/raw/ folder."
        )
    return pd.read_stata(path, convert_categoricals=False)


def left_merge(master, filename, keys=FIRM_YEAR):
    extra = load(filename)
    if extra.duplicated(keys).any():
        raise ValueError(f"Non-unique keys in {filename}: {keys}")
    # Some raw sources repeat extra descriptive metadata such as 'Time'.
    repeated = [c for c in extra.columns if c in master.columns and c not in keys]
    extra = extra.drop(columns=repeated)
    return master.merge(extra, on=keys, how="left",
                        validate="many_to_one", sort=False)


def build():
    d = load("rawdata.dta")  # Already selected firm-year population.
    original_n = len(d)
    for file in ["PrivateLending.dta", "Loan.dta", "Invest.dta"]:
        d = left_merge(d, file)

    amounts = ["AssetAmount", "EntrustedLoan", "Privatelending"]
    component_missing = d[amounts].isna().sum()
    d[amounts] = d[amounts].fillna(0)
    d["TOTAL"] = d[amounts].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        d["Shadowbank"] = np.log(d["TOTAL"].where(d["TOTAL"] > 0))
    zero_totals = int((d["TOTAL"] == 0).sum())

    d = left_merge(d, "CFinA.dta")
    post = d["year"] >= 2018
    d.loc[post, "Held_to_Maturity_Investments_Net"] = (
        d.loc[post, "Debt_Investments"]
    )
    d.loc[post, "Available_SFA_Net"] = d.loc[
        post, ["Other_Debt_Investments", "Other_EquityII"]
    ].sum(axis=1)
    components = [
        "Trading_Financial_Assets", "Derivative_Financial_Assets",
        "Loans_and_Advances_Net", "Available_SFA_Net",
        "Held_to_Maturity_Investments_Net", "Investment_Property_Net"
    ]
    # Stata egen rowtotal treats component missing values as zero.
    d["Financial_Assets"] = d[components].sum(axis=1)
    d["CFina"] = d["Financial_Assets"] / d["Total_Assets"]
    d["PreFin"] = (d["CFina"].where(d.year.between(2014, 2017))
                   .groupby(d["Stkcd"]).transform("mean"))
    d["Post"] = post.astype(int)
    d["PreFin_Post"] = d["PreFin"] * d["Post"]

    for file in ["FirmAge.dta", "Lev.dta", "ROA.dta", "ROE.dta",
                 "ATO.dta", "Cashflow.dta", "Growth.dta", "Top1.dta"]:
        d = left_merge(d, file)

    d["PreFin2"] = (d["CFina"].where(d.year.between(2015, 2017))
                    .groupby(d["Stkcd"]).transform("mean"))
    # Replicate Stata carryforward: it cannot fill 2014 backward.
    d.loc[d.year < 2015, "PreFin2"] = np.nan
    d["PreFin_Post2"] = d["PreFin2"] * d["Post"]

    for file in ["Finde.dta", "Debtcost.dta", "Sfli.dta"]:
        d = left_merge(d, file)
    # Finreg's Province-year keys are unique, so m:1 is safe.
    d = left_merge(d, "Finreg.dta", ["Province", "year"])
    d = left_merge(d, "Findevelop.dta", ["City", "year"])
    d = left_merge(d, "Excessivedebt.dta")

    if len(d) != original_n:
        raise ValueError("Merge unexpectedly changed the number of firm-years")
    # The .do file includes undefined 'Ind' in its keep list; the published
    # dataset actually contains 'Industry', which is retained here.
    return d[KEEP].copy(), component_missing, zero_totals


def audit(rebuilt, published):
    a = rebuilt.sort_values(FIRM_YEAR).reset_index(drop=True)
    b = published.sort_values(FIRM_YEAR).reset_index(drop=True)
    if not a[FIRM_YEAR].equals(b[FIRM_YEAR]):
        raise ValueError("Firm-year keys differ")
    records = []
    for column in KEEP:
        x = pd.to_numeric(a[column], errors="coerce").to_numpy(dtype=float)
        y = pd.to_numeric(b[column], errors="coerce").to_numpy(dtype=float)
        delta = np.abs(x - y)
        different_na = np.isnan(x) != np.isnan(y)
        records.append({
            "variable": column,
            "mismatches_above_2e-6": int(np.count_nonzero(
                (delta > 0.000002) | different_na)),
            "max_absolute_difference": float(np.nanmax(delta)),
            "missing_rebuilt": int(np.isnan(x).sum()),
            "missing_published": int(np.isnan(y).sum())
        })
    return pd.DataFrame(records)


def main():
    rebuilt, missing, zero_total = build()
    print("\nRAW-DATA RECONSTRUCTION")
    print(f"Rows: {len(rebuilt):,}, variables: {len(rebuilt.columns)}")
    print("Missing original components (before fillna):", missing.to_dict())
    print("TOTAL = 0 firm-years:", zero_total)
    print("Missing Shadowbank:", int(rebuilt.Shadowbank.isna().sum()))
    print("Missing PreFin:", int(rebuilt.PreFin.isna().sum()))
    print("Missing PreFin_Post2:", int(rebuilt.PreFin_Post2.isna().sum()))

    REBUILT.parent.mkdir(parents=True, exist_ok=True)
    rebuilt.to_stata(REBUILT, write_index=False, version=118)
    print("Saved reconstructed dataset locally:", REBUILT)
    if PREPARED.is_file():
        published = pd.read_stata(PREPARED, convert_categoricals=False)
        comparison = audit(rebuilt, published)
        COMPARISON.parent.mkdir(parents=True, exist_ok=True)
        comparison.to_csv(COMPARISON, index=False)
        print("\nCOMPARISON WITH AUTHORS' PREPARED DATA")
        print(comparison.to_string(index=False))
        if comparison["mismatches_above_2e-6"].sum() == 0:
            print("PASS: all 25 columns agree within 0.000002.")
        else:
            print("CHECK: some differences; inspect", COMPARISON)
    else:
        print("Authors' Analysis_Data.dta missing; skipped comparison")


if __name__ == "__main__":
    main()
