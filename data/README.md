# Research datasets — private repository

This private repository currently tracks the following Stata datasets:

- `Analysis_Data.dta` — the authors' prepared analysis file.
- `rebuilt_Analysis_Data.dta` — reconstructed using `src/rebuild_from_raw.py`.
- `raw/*.dta` — all 19 raw extraction files supplied in the authors' replication archive.

Source: https://data.mendeley.com/datasets/ycx44tkfh3/1

**Permissions:** Check the applicable license and any underlying third-party CSMAR/Wind data rights. A private GitHub repository is not a substitute for redistribution permission. Do not make this repository public while it contains these datasets, and remember that deleting files in a later commit does not remove them from Git history.

The repo's `.gitignore` excludes newly added `.dta` files by default, but **already tracked** `.dta` files remain in Git history and future commits. No data files need to be uploaded again to reproduce the analysis.
