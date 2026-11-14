# Critical evaluation exercise — Omitted variable bias and differential trends

## Research question

Does the 2018 New Regulations on Asset Management policy cause a decline in corporate shadow banking, or did firms with more pre-policy financial exposure already follow different trajectories?

Paper: Zhou et al. (2026), Equation (1) on page 4; Table 3 and Figure 1 on page 5. Course assignment: Problem Set 3, Critical Evaluation.

## OVB formula after fixed effects and controls

Let `D_it = PreFin_i × Post_t` and a candidate omitted trend `Z_it = PreFin_i × (year_t − 2014)`.

If the true conditional outcome includes `δ Z_it` but the regression omits it, the omitted-variable bias expression is:

```
Bias(beta_hat) = δ * Cov(D_tilde, Z_tilde) / Var(D_tilde)
```

The tildes mean residuals after partialling out firm FE, year FE, and the other control variables.

Under the **hypothesis** that high-exposure firms would have experienced faster declines even without the 2018 regulation, `δ < 0`. If `Cov(D_tilde, Z_tilde) > 0`, the baseline policy coefficient is biased downward (too negative). The actual direction and size are **not established by this sign argument alone**.

## Evidence motivating the check

- Baseline Table 3, column 4: `PreFin_Post = -1.076` (unclustered SE about 0.249; firm-clustered SE about 0.416).
- Independent 2017-reference event study: joint Wald statistic on 2014–2016 exposure-interaction coefficients about 8.876, `p ≈ 0.031`. This raises concerns about differential pre-policy evolution.
- The article itself notes that the central bank introduced off-balance-sheet financing into its macroprudential assessment framework in **2017**, before NRAM in 2018 (p. 2). This is a possible confounding development to investigate; it is not proof of omitted-variable bias.

## One concrete model sensitivity check

Run in Positron:

```powershell
git pull origin main
.\.venv\Scripts\python.exe src\check_exposure_trend.py
```

Verified on the supplied prepared data with 27,570 observations and 3,008 firms, firm and year FE, all eight controls, and firm-clustered standard errors:

| Specification | PreFin_Post coefficient | Clustered SE |
|---|---:|---:|
| Baseline | -1.076 | 0.416 |
| Add `PreFin × (year − 2014)` | -0.211 | 0.550 |

The trend's fitted coefficient is roughly **-0.152** (clustered SE about **0.096**).

**Interpret carefully:** the change of about +0.865 in the policy coefficient is evidence of model sensitivity; it is **not an estimate of the causal bias**, because the linear trend is itself estimated using post-policy data and may absorb a genuinely delayed treatment response. It relies on a strong linear-counterfactual assumption.

## Questions to answer in your own report

1. Why does using `PreFin_i` to define continuous treatment exposure create potential selection or confounding?
2. How does the 2014 coefficient relative to 2017 inform the parallel-trends discussion?
3. What variables would measure competing reforms or contemporaneous events?
4. How could you improve the counterfactual construction without assuming a common linear trend through the post-policy period?

The course asks students to write the analytical report themselves. These notes are learning aids, not report prose.


## Pre-regulation-only checks (avoid estimating the trend on post-policy outcomes)

The original exposure-trend sensitivity is useful but uses outcomes after 2018 to fit the trend, so it can absorb some actual policy response. To address that specific concern, estimate differential trends **only for 2014–2017**:

```powershell
git pull origin main
.\.venv\Scripts\python.exe src\check_preperiod_only.py
```

On the author's prepared dataset, preserving full-sample winsorization cuts and all baseline controls, firm/year fixed effects, and firm-clustered standard errors:

| Pre-policy-only diagnostic | Coefficient | Firm-clustered SE | p-value | Observations |
|---|---:|---:|---:|---:|
| Exposure × linear time (2014–2017) | −0.4290 | 0.2300 | 0.0622 | 9,273 |
| Exposure × fake post-2016 (2014–2017) | −0.9313 | 0.5348 | 0.0817 | 9,273 |

These estimates provide **suggestive**, not 5%-significant, evidence of differential pre-reform dynamics, with only four annual observations per firm at most and 2,579 firms represented in the estimation sample. The artificial 2016 cutoff is a diagnostic, not a plausible policy event. Contrast their limited precision with the joint 2017-reference event-study p-value of about 0.031, noting the latter was fit to the full sample.

Do not infer that the difference in policy coefficients between trend and no-trend models is a causal bias estimate.
