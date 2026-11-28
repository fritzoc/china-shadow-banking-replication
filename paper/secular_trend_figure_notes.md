# Section 6: secular-trend figure

Run `python src/plot_secular_trend.py` from the repository root to regenerate the PNG, PDF, SVG and plotting data. The checked-in SVG is a compact vector preview using the same coordinates and regression values. Sources: `results/event_study.csv` and `results/preperiod_only_checks.csv`. The event study is normalized to 2017; the dashed line extrapolates the separate pre-only slope (-0.4290, clustered SE 0.2300), anchored at zero in 2017. The intervals refer only to the event-study estimates; no inference about differences from the dashed line is provided. The pre-only and full-sample regressions can differ in sample and controls' estimated coefficients. The line is a sensitivity benchmark, not a causal prediction.

The optional command `python src/plot_secular_trend.py --groups` produces two descriptive group plots from the prepared Stata file: annual winsorized outcome means for firms above versus at or below the firm-level median PreFin, and the same series with separate 2014–2017 trend extrapolations. It uses a balanced complete-case subset to hold firm composition fixed. These plots are unadjusted and are not the continuous-treatment regression estimand. The optional branch has not been executed against the actual Stata dataset in this session.

No existing analysis or report files are modified.
