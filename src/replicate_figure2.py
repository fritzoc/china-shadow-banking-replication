r"""Reproduce Figure 2 placebo permutation test for Zhou et al. (2026).

From repository root on Windows / Positron:
    .\.venv\Scripts\python.exe src\replicate_figure2.py

Follows the supplied Stata do-file's permute PreFin_Post command:
shuffle the main interaction across the 27,570 estimation observations,
re-estimate firm and year fixed effects with eight controls, repeat 1000 times.
It does NOT assign placebo policy dates by firm as described in paper prose.

The authors use Stata's RNG; NumPy uses a different random sequence,
so individual dots do not match, although the distribution should.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import linalg, stats

ROOT = Path(__file__).resolve().parent.parent
CONTROLS = ["FirmAge", "Lev", "ROA", "ROE", "ATO", "Cashflow", "Growth", "Top1"]
WINVAR = ["Shadowbank", "PreFin_Post", *CONTROLS]


def make_inputs(path):
    df = pd.read_stata(path, convert_categoricals=False)
    for name in WINVAR:
        lo, hi = df[name].quantile([0.01, 0.99])
        df[name] = df[name].clip(lower=lo, upper=hi)
    d = df.dropna(subset=WINVAR).copy()
    group, _ = pd.factorize(d["Stkcd"], sort=False)
    n_groups = int(group.max() + 1)
    counts = np.bincount(group, minlength=n_groups)
    y = d["Shadowbank"].to_numpy(dtype=np.float64)
    x = d["PreFin_Post"].to_numpy(dtype=np.float64)
    year_dummies = pd.get_dummies(d["year"], drop_first=True).to_numpy(dtype=np.float64)
    controls_and_years = np.column_stack([d[CONTROLS].to_numpy(dtype=np.float64), year_dummies])
    return group, counts, y, x, controls_and_years


def project_inputs(group, counts, y, x, other_covariates):
    """FWL decomposition: absorb firm FE and partial out controls/year FE."""
    n_groups = len(counts)

    def within(vector):
        sums = np.bincount(group, weights=vector, minlength=n_groups)
        return vector - sums[group] / counts[group]

    # Fixed-effect transformations for controls/year FE are reused each draw.
    W = np.column_stack([within(other_covariates[:, j])
                         for j in range(other_covariates.shape[1])])
    Q, R = linalg.qr(W, mode="economic")
    if np.linalg.matrix_rank(R) != W.shape[1]:
        raise ValueError("Control/year design is not full rank")
    y_within = within(y)
    y_resid = y_within - Q @ (Q.T @ y_within)
    y2 = float(y_resid @ y_resid)
    df_resid = len(y) - n_groups - W.shape[1] - 1
    if df_resid <= 0:
        raise ValueError("Not enough degrees of freedom")

    def coefficient_and_se(variant):
        xr = within(variant)
        xr -= Q @ (Q.T @ xr)
        xx = float(xr @ xr)
        xy = float(xr @ y_resid)
        b = xy / xx
        rss = max(y2 - b * xy, 0.0)
        se = np.sqrt((rss / df_resid) / xx)
        return b, se

    return coefficient_and_se, df_resid


def plot_distribution(draws, obs_coef, out_path, reps):
    fig, ax = plt.subplots(figsize=(9, 5.6))
    xgrid = np.linspace(min(-1.25, obs_coef - .12), 1.25, 500)
    kde = stats.gaussian_kde(draws["placebo_coefficient"])
    ax.plot(xgrid, kde(xgrid), linewidth=2, label="Density of placebo coefficients")
    ax.axvline(obs_coef, color="black", linestyle="--", linewidth=1.8,
               label=f"Actual coefficient: {obs_coef:.3f}")
    ax.axvline(0, color="gray", linewidth=1)
    ax.set_xlim(xgrid[0], xgrid[-1])
    ax.set_xlabel("Estimated coefficient")
    ax.set_ylabel("Density")
    ax2 = ax.twinx()
    ax2.scatter(draws["placebo_coefficient"], draws["p_value"],
                s=9, alpha=.38, color="firebrick", label="Placebo p-values")
    ax2.set_ylabel("Individual regression p-value")
    ax2.set_ylim(0, 1.05)
    ax.set_title("Figure 2 — pooled firm-year placebo permutation test", pad=35)
    ax.text(.5, 1.01, f"{reps:,} shuffles of PreFin_Post; firm and year FE + controls",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "Analysis_Data.dta")
    parser.add_argument("--outdir", type=Path, default=ROOT / "results")
    parser.add_argument("--reps", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=123)
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error(f"Dataset not found: {args.data}")
    if args.reps < 10:
        parser.error("Please use at least 10 repetitions")

    group, counts, y, x, W = make_inputs(args.data)
    fit, df_resid = project_inputs(group, counts, y, x, W)
    true_b, true_se = fit(x)
    print(f"Observations: {len(x):,}; firms: {len(counts):,}")
    print(f"Baseline coefficient: {true_b:.4f}; conventional SE: {true_se:.4f}")
    print(f"Permuting PreFin_Post across firm-years {args.reps:,} times (NumPy seed {args.seed}).")

    random = np.random.default_rng(args.seed)
    estimated = []
    for _ in range(args.reps):
        b, se = fit(random.permutation(x))
        pv = float(2 * stats.t.sf(abs(b / se), df_resid))
        estimated.append((b, se, pv))
    draws = pd.DataFrame(estimated,
                         columns=["placebo_coefficient", "conventional_se", "p_value"])
    count_extreme = int(np.count_nonzero(np.abs(draws.placebo_coefficient) >= abs(true_b)))
    empirical_p = (1 + count_extreme) / (args.reps + 1)
    args.outdir.mkdir(parents=True, exist_ok=True)
    draws.to_csv(args.outdir / "figure2_permutations.csv", index=False)
    plot_distribution(draws, true_b, args.outdir / "figure2_placebo.png", args.reps)
    print("\nPLACEBO RESULTS")
    print(f"Mean placebo coefficient: {draws.placebo_coefficient.mean():.4f}")
    print(f"SD of placebo coefficients: {draws.placebo_coefficient.std():.4f}")
    print(f"Minimum / maximum: {draws.placebo_coefficient.min():.4f} / {draws.placebo_coefficient.max():.4f}")
    print(f"Extreme placebo draws: {count_extreme}/{args.reps}")
    print(f"Empirical two-sided permutation p-value: {empirical_p:.5f}")
    print("Saved results/figure2_permutations.csv and results/figure2_placebo.png")
    print("Note: This shuffles the interaction across observations, not firm-level policy dates.")


if __name__ == "__main__":
    main()
