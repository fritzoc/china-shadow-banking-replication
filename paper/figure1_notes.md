# Figure 1: parallel-trends replication — learning notes

Original source: authors' \`Replicationpackage/Analysis_Code/Figure1_code.do\` and \`Replicationpackage/Tables_Figures/Figure1.png\`.

Run from the project root in Positron on Windows:

\`\`\`powershell
git pull origin main
.\.venv\Scripts\python.exe src\replicate_figure1.py
\`\`\`

The script outputs:
- \`results/figure1_authors_style.png\` — reproduction of the published graph's event-time positions, baseline coefficients and conventional confidence intervals.
- \`results/figure1_clustered_corrected.png\` — the same recentered coefficients, with firm-clustered, covariance-adjusted confidence intervals.
- \`results/figure1_replication.csv\` — source coefficients, the pre-period average, recentered coefficients, and standard errors.

## How the authors construct the figure

- Treat 2018 as time zero. Pre-years are -4 (2014), -3 (2015), -2 (2016); 2017 is excluded as the reference period.
- Estimate \`Shadowbank\` on \`PreFin × 1[year = t]\` indicators and the Table 3 controls, absorbing firm and year effects.
- The original Stata script winsorizes \`Shadowbank\`, \`PreFin_Post\`, and controls (1st/99th percentiles), then creates the event-time indicators using **unwinsorized \`PreFin\`**.
- **After estimation**, calculate the average of the 2014, 2015 and 2016 interaction coefficients, approximately **0.5836**.
- Subtract this mean from all coefficients **in the plotted graph**. That is why the -4 plotted point is about **0.957**, although its original (2017-referenced) coefficient is about **1.540**.
- The original graph's error bars are based on unclustered standard errors; recentering point estimates alone does not adjust their covariance correctly.

## Critical evaluation

The plotted values are not raw percentage changes in shadow banking; they are exposure-interaction coefficients from a log-outcome model.

The original Figure 1 should not be treated as definitive proof of parallel trends. The separate 2017-reference, firm-clustered event study already in \`src/replicate.py\` gives a joint test of the three pre-2018 coefficients with a p-value about **0.031**. That rejects the joint zero-precoefficient null at 5% for **that specification**, a warning sign for identification, not conclusive proof of policy invalidity.

When comparing charts, distinguish (a) level shift from recentering, (b) unclustered versus firm-clustered standard errors, and (c) covariance correction after subtracting an estimated average.

The course instructions require you to write your own evaluation; use these notes as a study aid.
