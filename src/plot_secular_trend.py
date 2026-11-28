"""Section 6: continuous-exposure dynamics and pre-policy trend.

Run: python src/plot_secular_trend.py
Optional descriptive group plots: python src/plot_secular_trend.py --groups
The dashed line is anchored at 2017; it is a sensitivity benchmark,
not an identified untreated outcome.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams["svg.fonttype"] = "none"

ROOT = Path(__file__).resolve().parent.parent


def continuous(out):
    es = pd.read_csv(out / 'event_study.csv')
    pre = pd.read_csv(out / 'preperiod_only_checks.csv').iloc[0]
    assert pre['years'] == '2014-2017'
    assert set(es.year) == set(range(2014, 2024)) - {2017}
    slope = float(pre.coefficient)
    years = np.arange(2014, 2024)
    es = pd.concat([es, pd.DataFrame({'year': [2017], 'beta': [0.]})],
                   ignore_index=True).sort_values('year')
    es['pretrend_benchmark'] = slope * (years - 2017)
    es['baseline_counterfactual'] = np.where(years >= 2017, 0., np.nan)
    es.to_csv(out / 'secular_trend_plot_data.csv', index=False)
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    ax.axvline(2018, color='0.65', lw=1, zorder=0)
    ax.plot(es.year, es.beta, color='#20557c', lw=2.5, label='Observed trend (estimated)')
    ax.plot(es.year, es.baseline_counterfactual, color='0.38', ls='--', lw=2,
            label='Baseline counterfactual')
    ax.plot(es.year, es.pretrend_benchmark, color='#ad5a28', ls='--', lw=2,
            label='Secular-trend counterfactual')
    ax.text(2018.10, 1.62, '2018 reform', fontsize=10, color='0.35', va='top')
    ax.set(xlim=(2013.8, 2023.2), ylim=(-2.85, 1.85), xticks=years,
           xlabel='Year', ylabel='Exposure-related change (2017 = 0)',
           title='Observed trend and alternative counterfactuals')
    ax.legend(loc='lower left', frameon=False, fontsize=10)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', alpha=.15)
    fig.text(.12, .02, 'Annual estimates; 2017 is the reference year. Dashed trend uses 2014–2017 only.\n'
             'Counterfactuals are assumptions; confidence intervals omitted for clarity.', fontsize=8.5, color='0.35')
    fig.tight_layout(rect=(0, .10, 1, 1))
    for ext in ('png', 'svg', 'pdf'):
        fig.savefig(out / f'figure3_secular_trend.{ext}', dpi=300)
    plt.close(fig)


def groups(data, out):
    from replicate import CONTROLS, WINSOR
    df = pd.read_stata(data, convert_categoricals=False)
    for v in WINSOR:
        lo, hi = df[v].quantile([.01, .99])
        df[v] = df[v].clip(lo, hi).astype(float)
    d = df.dropna(subset=['Stkcd', 'year', 'PreFin', 'Shadowbank',
                          'PreFin_Post', *CONTROLS]).copy()
    d = d[d.year.between(2014, 2023)]
    if d.duplicated(['Stkcd', 'year']).any():
        raise ValueError('Duplicate firm-year rows')
    if (d.groupby('Stkcd').PreFin.nunique() > 1).any():
        raise ValueError('PreFin varies within firm')
    # Balanced subset avoids changing firm composition in group means.
    d = d[d.groupby('Stkcd').year.transform('nunique') == 10].copy()
    if d.empty:
        raise ValueError('No balanced firms in complete-case sample')
    firm = d.drop_duplicates('Stkcd').set_index('Stkcd').PreFin
    cutoff = firm.median()
    d['group'] = np.where(d.PreFin > cutoff, 'High PreFin', 'Low PreFin')
    if d.group.nunique() != 2:
        raise ValueError('Median split produces an empty group')
    avg = d.groupby(['year', 'group']).Shadowbank.agg(['mean', 'size']).reset_index()
    avg.to_csv(out / 'secular_trend_group_means.csv', index=False)
    for extrapolate, suffix in [(False, 'means'), (True, 'extrapolation')]:
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        for group, g in avg.groupby('group'):
            g = g.sort_values('year')
            line, = ax.plot(g.year, g['mean'], 'o-', label=group)
            if extrapolate:
                p = g[g.year < 2018]
                coef = np.polyfit(p.year - 2017, p['mean'], 1)
                ax.plot(g.year, np.polyval(coef, g.year - 2017), '--',
                        color=line.get_color(), label=f'{group}: pre-trend')
        ax.axvline(2017.5, color='0.5', ls='--')
        ax.set(xlabel='Year', ylabel='Mean Shadowbank (winsorized)',
               xticks=range(2014, 2024), title='Descriptive exposure-group trends')
        ax.legend(frameon=False)
        note = f'Balanced complete-case sample: {len(firm):,} firms; firm-level median PreFin split. Unadjusted means.'
        if extrapolate:
            note += ' Dashed trends use 2014–2017 only.'
        fig.text(.12, .015, note, fontsize=8)
        fig.tight_layout(rect=(0, .05, 1, 1))
        for ext in ('png', 'svg', 'pdf'):
            fig.savefig(out / f'figure3_group_{suffix}.{ext}', dpi=300)
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--outdir', type=Path, default=ROOT / 'results')
    parser.add_argument('--data', type=Path, default=ROOT / 'data' / 'Analysis_Data.dta')
    parser.add_argument('--groups', action='store_true')
    args = parser.parse_args()
    continuous(args.outdir)
    if args.groups:
        groups(args.data, args.outdir)
