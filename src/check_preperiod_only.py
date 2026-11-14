"""Test exposure-related trends using only pre-regulation observations (2014–2017).

Windows / Positron, from project root:
    .\.venv\Scripts\python.exe src\check_preperiod_only.py

Two checks using only 2014–2017:
  (A) Does pre-policy financial exposure predict a different linear time trend?
  (B) Fake reform in 2016: does exposure × 1[year >= 2016] predict the outcome?

Both models contain firm and year fixed effects, Table 3 controls, and
firm-clustered standard errors. Neither is a definitive causal test.
"""
from pathlib import Path
import pandas as pd
from scipy import stats

from replicate import estimate, CONTROLS, WINSOR

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "Analysis_Data.dta"
OUT = ROOT / "results"

if not DATA.is_file():
    raise SystemExit(f"Dataset missing: {DATA}. Copy Analysis_Data.dta into data/ first.")

df = pd.read_stata(DATA, convert_categoricals=False)

# Match prior replication: compute winsorization thresholds on the FULL panel.
for variable in WINSOR:
    lo, hi = df[variable].quantile([0.01, 0.99])
    df[variable] = df[variable].clip(lo, hi).astype(float)

# Now drop 2018 onward so trends are estimated only from pre-policy data.
pre = df[df["year"].between(2014, 2017)].copy()
pre["pre_exposure_trend"] = pre["PreFin"] * (pre["year"] - 2014)
pre["placebo_post_2016"] = pre["PreFin"] * (pre["year"] >= 2016).astype(float)

specifications = [
    ("Exposure-dependent pre-policy linear trend", "pre_exposure_trend"),
    ("Fake 2016 reform (pre-period only)", "placebo_post_2016"),
]

records = []
for label, variable in specifications:
    model = estimate(pre, [variable, *CONTROLS], cluster=True)
    beta = float(model["estimates"][variable])
    se = float(model["se"][variable])
    p_value = float(2 * stats.t.sf(abs(beta / se), df=model["firms"] - 1))
    records.append({
        "test": label, "coefficient": beta, "firm_clustered_se": se,
        "p_value": p_value, "observations": model["n"], "firms": model["firms"],
        "years": model["year_range"]
    })

results = pd.DataFrame(records)
print("\nCHECKING PRE-POLICY TRENDS USING 2014–2017 ONLY")
print(results.round(4).to_string(index=False))
print("\nINTERPRETATION:")
print("These checks do not use outcomes from 2018 onward.")
print("A negative trend or 2016 placebo estimate is suggestive of")
print("pre-existing exposure differences, but 4 pre-policy years")
print("provide limited precision and linearity is an assumption.")
OUT.mkdir(exist_ok=True)
results.to_csv(OUT / "preperiod_only_checks.csv", index=False)
print("\nSaved results/preperiod_only_checks.csv")
