# Section 6: secular-trend figure

Run `python src/plot_secular_trend.py` from the repository root to regenerate the PNG, PDF, SVG and plotting data. The checked-in SVG is a compact vector preview of the same series. Sources: `results/event_study.csv` and `results/preperiod_only_checks.csv`.

- Observed trend (estimated): annual continuous-exposure event-study coefficients; 2017 is the omitted reference, normalized to zero, not independently estimated. These are regression estimates, not raw group averages.
- Baseline counterfactual: zero differential change from 2017 onward under parallel trends.
- Secular-trend counterfactual: the pre-policy-only slope (-0.4290, firm-clustered SE 0.2300, p=0.0622) anchored at zero in 2017 and extrapolated. This assumes the differential linear trend would continue without NRAM.
- The vertical line marks the first treated calendar year (2018); the final guidelines were issued April 27, 2018 (https://english.www.gov.cn/policies/policy_watch/2018/05/02/content_281476131889934.htm). Annual data cannot locate a within-year response.

Intervals are omitted from this figure for clarity; event-study intervals remain in the saved CSV. The pre-only and full-sample regressions may differ in samples and estimated control coefficients. Neither counterfactual is observed; no formal inference on differences from the dashed lines is provided.

Optional: `python src/plot_secular_trend.py --groups` generates descriptive plots from the Stata data on a balanced complete-case subset using the firm-level median PreFin. This optional branch has not been tested on the actual binary dataset in this session.
