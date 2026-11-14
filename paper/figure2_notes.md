# Figure 2 — Placebo permutation test (Zhou et al., 2026)

## Source and interpretation

This project follows the supplied **Analysis_Code/Figure2_code.do** in the authors' replication archive, not a reconstructed textbook placebo design. The supplied script first winsorizes the outcome, treatment interaction and eight controls at the 1st/99th percentiles, then runs a baseline regression and the Stata command:

```stata
permute PreFin_Post beta = _b[PreFin_Post] se = _se[PreFin_Post] df = e(df_r), reps(1000) seed(123) saving("simulations_1.dta"): xtreg Shadowbank PreFin_Post FirmAge Lev ROA ROE ATO Cashflow Growth Top1 i.year, fe
```

**Important discrepancy:** the paper text describes assigning fictitious policy dates, but the Stata code **permutes PreFin_Post across firm-year observations**. It does not randomize policy dates for each firm. This disrupts within-firm treatment patterns and can yield an overly narrow placebo distribution if a firm-year-independent permutation is not a defensible randomization scheme.

## Run it on Windows / Positron

From the project root:

```powershell
git pull origin main
.\.venv\Scripts\python.exe src\replicate_figure2.py
```

The full default test uses 1,000 draws. For a quick initial check, you can run `--reps 100`, but use the default for the figure.

Outputs created locally:
- `results/figure2_placebo.png` — kernel density of placebo coefficients and individual conventional-regression p-values
- `results/figure2_permutations.csv` — one coefficient, standard error, and p-value per permutation

## Verified results (NumPy random generator, seed 123)

Baseline Table 3 Column 4 from the same sample:
- N = 27,570 firm-year observations from 3,008 firms
- Actual interaction coefficient: **-1.0760**
- Conventional SE: **0.2490**

In one independently executed set of 1,000 permutations:
- Mean simulated coefficient: **-0.0062**
- Standard deviation: **0.1443**
- Minimum / maximum: **-0.4641 / 0.4633**
- Simulations as extreme as the original coefficient: **0 / 1,000**
- Monte Carlo two-sided p-value with plus-one correction: **0.0010**

NumPy and Stata use different pseudorandom sequences. **Do not expect each individual dot to match the published Figure 2**; compare the shape and conclusion instead.

## What the plot can and cannot establish

The dashed line is the **original (non-randomized)** estimate. The density displays what happens when values of the interaction are mixed across firm-years. The red points are the **separate regression p-values** from each permuted dataset; they are not the Monte Carlo permutation p-value.

The test shows that the baseline estimate is unusual under this **specific permutation scheme**. It does **not** prove causal identification or validate parallel trends, because shuffling firm-year treatment values can break the panel structure and does not match the original quasi-experimental exposure assignment.

For the course report, you must write your own critical evaluation. A useful extension would preserve the firm-level exposure structure while testing placebo assignments, with careful consideration of which assignment mechanism is defensible.
