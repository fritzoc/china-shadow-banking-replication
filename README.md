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

The repository currently contains `data/Analysis_Data.dta`, `data/rebuilt_Analysis_Data.dta`, and 19 `.dta` files under `data/raw/`, committed by the student to this **private** repository. The replication package is also available from the authors' Mendeley Data link above.

**Data access warning:** Privacy of this GitHub repository does not itself establish that redistribution is authorized. The upstream datasets may include third-party CSMAR/Wind material; verify reuse and sharing terms before inviting collaborators or changing visibility. Do not make this repository public with data attached. Deleting tracked data from a future commit does not remove them from Git history; use a separate public code-only repository for the public website if needed. Keep the publisher PDF and original archive out of this repository.

The baseline script uses the authors' **prepared** Stata dataset. We also independently **reconstructed the prepared dataset from the 19 files supplied in the authors' Raw_Data folder** using `src/rebuild_from_raw.py`; all 25 published output variables matched to within 0.000002. The starting `rawdata.dta` is already sample-selected, so this does not recreate extraction from the original CSMAR/Wind database exports.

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

## Windows / Positron workflow

With `data/Analysis_Data.dta` and the extracted 19 `data/raw/*.dta` files present locally:

```powershell
.\.venv\Scripts\python.exe src\explore_data.py
.\.venv\Scripts\python.exe src\rebuild_from_raw.py
.\.venv\Scripts\python.exe src\replicate.py
.\.venv\Scripts\python.exe src\replicate_figure1.py
.\.venv\Scripts\python.exe src\replicate_figure2.py
.\.venv\Scripts\python.exe src\check_exposure_trend.py
.\.venv\Scripts\python.exe src\check_preperiod_only.py
```

Generated `results/*.csv` and `results/*.png` are safe to version-control after checking they contain **aggregate outputs only**. See [the Windows GitHub upload guide](UPLOAD_GUIDE_WINDOWS.md) to push generated plots from Positron. Existing `.svg` files provide version-controlled plot previews.

## Contents
- `src/rebuild_from_raw.py` — reconstruct prepared data from the authors' supplied raw extracts and audit every variable
- `src/explore_data.py` — missing values and descriptive statistics
- `src/replicate.py` — two-way fixed effects Table 3, clustered SEs, sample-window robustness and event study
- `src/replicate_figure1.py` — authors' Figure 1 and a clustered inference comparison
- `src/replicate_figure2.py` — authors' pooled permutation-placebo procedure (1,000 iterations)
- `src/check_exposure_trend.py` and `src/check_preperiod_only.py` — the critical evaluation extensions
- `data/README.md` — local-data setup
- `results/` — derived coefficient tables (safe to share as aggregate results)
- `report/outline.md` — report-writing checklist; write the report in your own words
- `paper/README.md` — article and data references
- `website/README.md` — plan for the interactive website in Problem Set 4

## Limitations

Numerically reproducing a regression does not establish causality. Examine how pre-policy financial exposure is constructed, the parallel-trends assumption, possible time-varying confounding, and standard errors clustered by firm. The 2014–2019 robustness window provides less post-policy information and should not by itself be viewed as a definitive falsification of the baseline result.

The course encourages AI use for ideas, code, debugging and grammar editing, but explicitly asks students to **write and explain the report themselves**.
