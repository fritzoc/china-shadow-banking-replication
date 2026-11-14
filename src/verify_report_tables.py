"""Verify every displayed regression-table coefficient and significance star.

Run from the project root on Windows / Positron:
    .\.venv\Scripts\python.exe src\verify_report_tables.py

Uses the SAME estimator, sample construction and winsorization as replicate.py.
Outputs:
    results/report_baseline_full_audit.csv  (all four Table 3 specifications)
    results/report_extension_full_audit.csv (firm-clustered sensitivity models)

A coefficient being statistically significant does NOT establish causality.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

from replicate import CONTROLS, SPECS, WINSOR, estimate

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data" / "Analysis_Data.dta"
OUT = ROOT / "results"


def mark(p):
    return "***" if p < .01 else "**" if p < .05 else "*" if p < .10 else ""


def rows_for(label, dataset, variables, cluster=False):
    r = estimate(dataset, variables, cluster=cluster)
    n = int(r["n"])
    firms = int(r["firms"])
    nyears = int(dataset["year"].nunique())
    df = firms - 1 if cluster else n - firms - nyears + 1 - len(variables)
    rows = []
    for name in variables:
        beta = float(r["estimates"][name])
        se = float(r["se"][name])
        p = float(2 * t.sf(abs(beta / se), df))
        rows.append({
            "specification": label,
            "variable": name,
            "coefficient": beta,
            "standard_error": se,
            "p_value": p,
            "stars": mark(p),
            "display": f"{beta:.3f}{mark(p)} ({se:.3f})",
            "inference": "firm-clustered" if cluster else "conventional",
            "observations": n,
            "firms": firms,
        })
    return rows


def main():
    if not INPUT.is_file():
        raise SystemExit(f"Missing {INPUT}")
    d = pd.read_stata(INPUT, convert_categoricals=False)
    for name in WINSOR:
        low, high = d[name].quantile([.01, .99])
        d[name] = d[name].clip(low, high).astype(float)

    baseline = []
    for index, regressors in enumerate(SPECS, 1):
        baseline.extend(rows_for(f"Table 3 column {index}", d, regressors))
    base = pd.DataFrame(baseline)

    d["exposure_trend"] = d["PreFin"] * (d.year - 2014)
    extension = []
    extension += rows_for("Baseline full period", d, SPECS[-1], cluster=True)
    extension += rows_for(
        "Add exposure-specific linear time trend", d,
        ["PreFin_Post", "exposure_trend", *CONTROLS], cluster=True
    )
    extension += rows_for(
        "2014-2019 only", d[d.year <= 2019], SPECS[-1], cluster=True
    )
    extension += rows_for(
        "Drop policy year 2018", d[d.year != 2018], SPECS[-1], cluster=True
    )
    ext = pd.DataFrame(extension)

    OUT.mkdir(exist_ok=True)
    base.to_csv(OUT / "report_baseline_full_audit.csv", index=False)
    ext.to_csv(OUT / "report_extension_full_audit.csv", index=False)

    print("\nTABLE 3: ALL COEFFICIENTS, CONVENTIONAL SEs, P-VALUES AND STARS")
    print(base.to_string(index=False, float_format=lambda v: f"{v:.6f}"))
    print("\nEXTENSION: FIRM-CLUSTERED INFERENCE")
    print(ext[ext.variable.isin(["PreFin_Post", "exposure_trend"])]
          .to_string(index=False, float_format=lambda v: f"{v:.6f}"))

    actual = base.loc[(base.specification == "Table 3 column 4") &
                      (base.variable == "FirmAge"), "coefficient"].iat[0]
    print(f"\nNote: our Python FirmAge coefficient in (4) is {actual:.6f} "
          "(rounds to 0.404), versus 0.405 printed in the paper.")
    print("Verified output files:")
    print("  results/report_baseline_full_audit.csv")
    print("  results/report_extension_full_audit.csv")


if __name__ == "__main__":
    main()
