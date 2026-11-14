# China's Asset Management Regulation and Corporate Shadow Banking

Python replication and econometric evaluation of:

Zhou, F.-Y., Xie, T., Zhuang, J., & Zhang, Y. (2026). **Does financial regulation inhibit corporate shadow banking? Evidence from China's new asset management regulations.** *Economic Modelling*, 163, 107751. [DOI](https://doi.org/10.1016/j.econmod.2026.107751).

**University of Zurich — Empirical Methods, HS 2026 — Problem Sets 3 & 4**

This is a student learning project, not the authors' official replication code. The aim is to reproduce Table 3 using Python, explain the identification assumptions, evaluate inference, and investigate robustness before building an interactive website.

## Deadlines
- **16 November 2026** — register paper and data link on https://praxai.ch
- **30 November 2026** — Problem Set 3: 5–7-page report plus analysis code (OLAT)
- **14 December 2026** — Problem Set 4: interactive website and GitHub repository

Check OLAT's exact filename instructions before submitting.

## Data and access

Source: [authors' Mendeley Data replication package](https://data.mendeley.com/datasets/ycx44tkfh3/1).

1. Download and extract `Replicationpackage.rar` from the authors' data repository.
2. Copy `Replicationpackage/Analysis_Data/Analysis_Data.dta` to **`data/Analysis_Data.dta`** in this project.
3. Keep source datasets local. **Never commit datasets, archives or the publisher PDF.** The upstream data involve CSMAR/Wind and redistribution permissions should be checked.

The Python script uses the authors' **prepared** Stata dataset. It is not a complete reconstruction from the source data.

## Setup and run

From the project root:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/replicate.py
```

For data stored elsewhere:

```bash
python src/replicate.py --data /absolute/path/to/Analysis_Data.dta --outdir results
```

Expected baseline Table 3 coefficients:

| Column | PreFin × Post | Conventional SE | Observations |
|---|---:|---:|---:|
| (1) | -1.367 | 0.245 | 28,665 |
| (2) | -1.052 | 0.249 | 27,694 |
| (3) | -1.045 | 0.249 | 27,572 |
| (4) | -1.076 | 0.249 | 27,570 |

The script also reports firm-clustered inference, alternative sample windows, and an independently specified event study referenced to 2017. The event study is **not** the same normalization as the authors' Figure 1. Compare methods carefully before interpreting any differences.

## Contents
- `src/replicate.py` — two-way fixed effects replication, clustered SEs, sample-window robustness and event study
- `data/README.md` — local-data setup
- `results/` — derived coefficient tables (safe to share as aggregate results)
- `report/outline.md` — report-writing checklist; write the report in your own words
- `paper/README.md` — article and data references
- `website/README.md` — plan for the interactive website in Problem Set 4

## Limitations

Numerically reproducing a regression does not establish causality. Examine how pre-policy financial exposure is constructed, the parallel-trends assumption, possible time-varying confounding, and standard errors clustered by firm. The 2014–2019 robustness window provides less post-policy information and should not by itself be viewed as a definitive falsification of the baseline result.

The course encourages AI use for ideas, code, debugging and grammar editing, but explicitly asks students to **write and explain the report themselves**.
