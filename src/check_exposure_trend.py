"""Sensitivity analysis: omitted exposure-related time trend.

Runs two versions of Table 3 column 4 on the same firm-year sample:
1) Zhou et al. (2026) baseline
2) baseline plus pre-reform exposure × linear calendar-time trend

Windows / Positron (from project folder):
    .\.venv\Scripts\python.exe src\check_exposure_trend.py

IMPORTANT: The extra trend is a robustness check, not a validated causal
counterfactual. It is estimated using post-policy years and can absorb
delayed genuine policy effects.
"""
from pathlib import Path
import pandas as pd
from scipy import stats

from replicate import estimate, CONTROLS, WINSOR

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "Analysis_Data.dta"
OUT = ROOT / "results"

if not DATA.is_file():
    raise SystemExit(
        f"Missing {DATA}\nCopy Analysis_Data.dta into the local data folder."
    )

df = pd.read_stata(DATA, convert_categoricals=False)
for name in WINSOR:
    lower, upper = df[name].quantile([0.01, 0.99])
    df[name] = df[name].clip(lower, upper).astype(float)

# Time-invariant PreFin by itself would be absorbed by firm fixed effects.
# The interaction PreFin × time can capture a differential secular trend.
df["exposure_trend"] = df["PreFin"] * (df["year"] - 2014)

specs = [
    ("Baseline", ["PreFin_Post", *CONTROLS]),
    ("Add exposure × linear time trend",
     ["PreFin_Post", "exposure_trend", *CONTROLS]),
]

rows = []
for label, explanatory_vars in specs:
    result = estimate(df, explanatory_vars, cluster=True)
    coef = float(result["estimates"]["PreFin_Post"])
    se = float(result["se"]["PreFin_Post"])
    # Conservative finite-cluster approximation for two-sided inference.
    pval = float(2 * stats.t.sf(abs(coef / se), df=result["firms"] - 1))
    rows.append({
        "specification": label,
        "PreFin_Post_coefficient": coef,
        "firm_clustered_se": se,
        "p_value_cluster_t": pval,
        "observations": result["n"],
        "firms": result["firms"],
        "exposure_trend_coefficient":
            result["estimates"].get("exposure_trend", float("nan")),
        "exposure_trend_clustered_se":
            result["se"].get("exposure_trend", float("nan")),
    })

table = pd.DataFrame(rows)
print("\nSENSITIVITY TO EXPOSURE-RELATED TIME TRENDS")
print(table.round(4).to_string(index=False))
print("\nINTERPRETATION: A change in the policy coefficient shows")
print("sensitivity to the assumed counterfactual trend; it is NOT")
print("by itself an estimate of the magnitude of omitted-variable bias.")
OUT.mkdir(exist_ok=True)
table.to_csv(OUT / "exposure_trend_sensitivity.csv", index=False)
print("\nSaved: results/exposure_trend_sensitivity.csv")
