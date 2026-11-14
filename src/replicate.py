"""Educational Python replication of Zhou et al. (2026), Table 3 and diagnostics.

Uses authors' PREPARED Stata analysis dataset, not raw-data reconstruction.
Run from repo root: python src/replicate.py
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_cluster
from scipy import stats
import matplotlib.pyplot as plt

CONTROLS = ["FirmAge", "Lev", "ROA", "ROE", "ATO", "Cashflow", "Growth", "Top1"]
SPECS = [
    ["PreFin_Post"],
    ["PreFin_Post", *CONTROLS[:2]],
    ["PreFin_Post", *CONTROLS[:5]],
    ["PreFin_Post", *CONTROLS],
]
WINSOR = ["Shadowbank", "PreFin_Post", *CONTROLS]


def demean_twfe(values, firms, years, tol=1e-10, max_iter=250):
    """Remove firm and year means via alternating projections; supports unbalanced panels."""
    z = values.astype(float).copy()
    for _ in range(max_iter):
        old = z.to_numpy(copy=True)
        z -= z.groupby(firms).transform("mean")
        z -= z.groupby(years).transform("mean")
        if np.max(np.abs(z.to_numpy() - old)) < tol:
            return z
    raise RuntimeError("Fixed effects projection did not converge")


def estimate(data, variables, cluster=False):
    """OLS after within transformation, with absorbed degrees of freedom."""
    d = data.dropna(subset=["Shadowbank", *variables]).copy()
    if (d.groupby("Stkcd").size() == 1).any():
        d = d[d["Stkcd"].map(d.groupby("Stkcd").size()) > 1].copy()
    z = demean_twfe(d[["Shadowbank", *variables]], d.Stkcd, d.year)
    x = z[variables].to_numpy()
    model = sm.OLS(z.Shadowbank.to_numpy(), x).fit()
    n, k = x.shape
    n_firms, n_years = d.Stkcd.nunique(), d.year.nunique()
    absorbed_df = n_firms + n_years - 1
    residual_df = n - k - absorbed_df
    if residual_df <= 0:
        raise ValueError("Not enough degrees of freedom")

    vcov = (model.resid @ model.resid / residual_df) * np.linalg.inv(x.T @ x)
    unclustered_se = np.sqrt(np.diag(vcov))
    if cluster:
        g = n_firms
        v_cluster = cov_cluster(model, d.Stkcd.to_numpy(), use_correction=False)
        v_cluster *= (g / (g - 1)) * ((n - 1) / residual_df)
        se = np.sqrt(np.diag(v_cluster))
        covariance = v_cluster
    else:
        se = unclustered_se
        covariance = vcov

    return {
        "n": n, "firms": n_firms,
        "year_range": f"{int(d.year.min())}-{int(d.year.max())}",
        "estimates": pd.Series(model.params, index=variables),
        "se": pd.Series(se, index=variables),
        "covariance": pd.DataFrame(covariance, index=variables, columns=variables),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data", type=Path,
        default=Path(__file__).resolve().parent.parent / "data" / "Analysis_Data.dta",
    )
    parser.add_argument(
        "--outdir", type=Path,
        default=Path(__file__).resolve().parent.parent / "results",
    )
    a = parser.parse_args()
    if not a.data.exists():
        parser.error(
            f"Dataset not found: {a.data}\n"
            "Extract the authors' Replicationpackage.rar and copy\n"
            "Replicationpackage/Analysis_Data/Analysis_Data.dta into data/Analysis_Data.dta"
        )

    a.outdir.mkdir(parents=True, exist_ok=True)
    df = pd.read_stata(a.data, convert_categoricals=False)

    # Mimic the author's winsor2 procedure (cuts 1,99; replace).
    for col in WINSOR:
        lo, hi = df[col].quantile([0.01, 0.99])
        df[col] = df[col].clip(lo, hi).astype(float)

    results = []
    for i, variables in enumerate(SPECS, 1):
        r = estimate(df, variables)
        results.append({
            "spec": i, "coefficient": r["estimates"]["PreFin_Post"],
            "se_unclustered": r["se"]["PreFin_Post"], "n": r["n"],
            "firms": r["firms"], "year_range": r["year_range"],
        })
    table3 = pd.DataFrame(results)
    table3.to_csv(a.outdir / "table3_replication.csv", index=False)
    print("\nTABLE 3 REPLICATION\n", table3.to_string(
        index=False, float_format=lambda z: f"{z:.4f}"))

    clustered = estimate(df, SPECS[-1], cluster=True)
    print("\nBASELINE WITH FIRM-CLUSTERED STANDARD ERRORS")
    print(" coefficient:", round(clustered["estimates"]["PreFin_Post"], 4))
    print(" clustered SE:", round(clustered["se"]["PreFin_Post"], 4))

    extensions = []
    for label, subset in [
        ("Full sample", df),
        ("2014–2019 only", df[df.year <= 2019]),
        ("Drop policy year 2018", df[df.year != 2018]),
        ("2014–2019, drop 2018", df[(df.year <= 2019) & (df.year != 2018)]),
    ]:
        m = estimate(subset, SPECS[-1], cluster=True)
        extensions.append({
            "sample": label, "coef": m["estimates"]["PreFin_Post"],
            "clustered_se": m["se"]["PreFin_Post"], "n": m["n"],
            "firms": m["firms"],
        })
    ext = pd.DataFrame(extensions)
    ext.to_csv(a.outdir / "extension_sample_windows.csv", index=False)
    print("\nROBUSTNESS: ALTERNATIVE WINDOWS + FIRM-CLUSTERED SE\n",
          ext.to_string(index=False, float_format=lambda z: f"{z:.4f}"))

    # Event study: baseline exposure interacted with year; 2017 is reference.
    # This is distinct from the authors' mean-preperiod-normalized Figure 1.
    years = sorted(df.year.dropna().astype(int).unique())
    es_cols = []
    for y in years:
        if y == 2017:
            continue
        col = f"exposure_{y}"
        df[col] = df.PreFin * (df.year == y).astype(int)
        es_cols.append(col)

    e = estimate(df, [*es_cols, *CONTROLS], cluster=True)
    evt = pd.DataFrame([
        {"year": y, "beta": e["estimates"][f"exposure_{y}"],
         "clustered_se": e["se"][f"exposure_{y}"]}
        for y in years if y != 2017
    ])
    evt["lower_95"] = evt.beta - 1.96 * evt.clustered_se
    evt["upper_95"] = evt.beta + 1.96 * evt.clustered_se
    evt.to_csv(a.outdir / "event_study.csv", index=False)

    # Wald test of joint pre-trends: 2014, 2015, 2016 coefficients = 0.
    pre = [f"exposure_{y}" for y in [2014, 2015, 2016]]
    v = e["covariance"].loc[pre, pre].to_numpy()
    b = e["estimates"][pre].to_numpy()
    statistic = b @ np.linalg.solve(v, b)
    p_value = stats.chi2.sf(statistic, len(pre))
    print("\nEVENT-STUDY PRETRENDS (2017 omitted; clustered by firm)")
    print("Wald chi-square:", round(statistic, 3), "df:", len(pre),
          "p-value:", round(p_value, 5))
    print(evt.to_string(index=False, float_format=lambda z: f"{z:.4f}"))

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.errorbar(evt.year, evt.beta,
                yerr=1.96 * evt.clustered_se, fmt="o-", capsize=3)
    ax.axhline(0, linewidth=0.9)
    ax.axvline(2018, linestyle="--", linewidth=0.9)
    ax.set(
        title="Event-study check: 2017 omitted (firm-clustered 95% CI)",
        xlabel="Year", ylabel="Exposure × year coefficient",
    )
    ax.set_xticks(years)
    fig.tight_layout()
    fig.savefig(a.outdir / "event_study_clustered.png", dpi=170)
    plt.close(fig)
    print("\nSaved outputs in", a.outdir)


if __name__ == "__main__":
    main()
