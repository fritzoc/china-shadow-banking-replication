"""Reproduce Zhou et al. (2026), Figure 1, using authors' prepared data.

Windows / Positron terminal (from repository root):
    .\.venv\Scripts\python.exe src\replicate_figure1.py

Author's original Stata code uses 2017 as omitted reference year,
shifts coefficients by the mean of 2014–2016 coefficients, and plots
unclustered confidence intervals. A second plot checks clustering
and covariance-aware uncertainty after re-centering.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from replicate import estimate, CONTROLS, WINSOR

PROJECT = Path(__file__).resolve().parent.parent
YEARS = [2014, 2015, 2016, 2018, 2019, 2020, 2021, 2022, 2023]
VARIABLES = ["pre_4", "pre_3", "pre_2", "current1",
             "las_1", "las_2", "las_3", "las_4", "las_5"]
PRE = ["pre_4", "pre_3", "pre_2"]


def summary(fit):
    """Transform coefficients like the original figure; adjust SE for estimated offset."""
    b = fit["estimates"]
    v = fit["covariance"].loc[VARIABLES, VARIABLES].to_numpy()
    pre_mean = float(b[PRE].mean())
    records = []
    for j, (year, name) in enumerate(zip(YEARS, VARIABLES)):
        contrast = np.zeros(len(VARIABLES))
        contrast[j] = 1.0
        contrast[:3] -= 1.0 / 3.0
        adjusted_se = np.sqrt(max(float(contrast @ v @ contrast), 0.0))
        records.append({
            "year": year,
            "relative_year": year - 2018,
            "variable": name,
            "original_coefficient": float(b[name]),
            "preperiod_average": pre_mean,
            "recentered_coefficient": float(b[name] - pre_mean),
            "original_se": float(fit["se"][name]),
            "corrected_recentered_se": float(adjusted_se),
        })
    return pd.DataFrame(records)


def plot(df, path, title, se_col, subtitle):
    x = df.relative_year.to_numpy()
    y = df.recentered_coefficient.to_numpy()
    errors = 1.96 * df[se_col].to_numpy()
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    ax.errorbar(x, y, yerr=errors, fmt="o-", color="black",
                ecolor="black", capsize=4, linewidth=1.6, markersize=5.5)
    ax.axvline(0, linestyle="--", color="black", linewidth=1.0)
    ax.axhline(0, color="0.8", linewidth=1.0)
    ax.set_xticks(x)
    ax.set_xticklabels([str(int(xi)) for xi in x])
    ax.set_xlabel("Years relative to 2018 (2017 omitted)")
    ax.set_ylabel("Corporate shadow banking: exposure coefficient")
    ax.set_title(title, pad=33, fontsize=14)
    ax.text(0.5, 1.01, subtitle, transform=ax.transAxes, ha="center",
            va="bottom", fontsize=9, color="0.35")
    ax.grid(axis="y", alpha=0.15)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path,
                        default=PROJECT / "data" / "Analysis_Data.dta")
    parser.add_argument("--outdir", type=Path, default=PROJECT / "results")
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error(f"Dataset missing at {args.data}. Copy Analysis_Data.dta there.")

    df = pd.read_stata(args.data, convert_categoricals=False)
    for col in WINSOR:
        low, high = df[col].quantile([.01, .99])
        df[col] = df[col].clip(low, high).astype(float)

    # Match Figure1_code.do. Do NOT winsorize PreFin itself:
    # the source script creates these interactions from the raw PreFin.
    # All 2017 interactions are omitted: the source script sets pre_1 = 0.
    for year, name in zip(YEARS, VARIABLES):
        df[name] = df.PreFin * (df.year == year).astype(float)

    covariates = [*VARIABLES, *CONTROLS]
    fitted_original = estimate(df, covariates, cluster=False)
    fitted_clustered = estimate(df, covariates, cluster=True)
    original = summary(fitted_original)
    robust = summary(fitted_clustered)

    original = original.rename(columns={"original_se": "authors_plot_se",
                                        "corrected_recentered_se": "unclustered_recentered_se"})
    original["firm_clustered_se_of_original_coef"] = robust.original_se
    original["firm_clustered_recentered_se"] = robust.corrected_recentered_se
    args.outdir.mkdir(parents=True, exist_ok=True)
    original.to_csv(args.outdir / "figure1_replication.csv", index=False)

    plot(original, args.outdir / "figure1_authors_style.png",
         "Figure 1 — authors' normalization and conventional intervals",
         "authors_plot_se",
         "Mean pre-period coefficient subtracted; unclustered standard errors")
    plot(original, args.outdir / "figure1_clustered_corrected.png",
         "Figure 1 — covariance-aware, firm-clustered intervals",
         "firm_clustered_recentered_se",
         "Same coefficients; intervals account for firm clustering and re-centering")

    print("\nFIGURE 1 REPLICATION")
    print("Observations:", fitted_original["n"], "Firms:", fitted_original["firms"])
    print("2014–2016 pre-period mean:",
          round(original.preperiod_average.iloc[0], 4))
    print(original[["relative_year", "original_coefficient",
                    "recentered_coefficient", "authors_plot_se",
                    "firm_clustered_recentered_se"]]
          .round(4).to_string(index=False))
    print("\nSaved figure1_replication.csv, figure1_authors_style.png,"
          " and figure1_clustered_corrected.png in results/")


if __name__ == "__main__":
    main()
