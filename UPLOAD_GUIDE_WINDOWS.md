# Upload generated results from Positron on Windows

Your Python scripts and research notes are already on the **private** GitHub repository. Generated images and CSVs produced on your own computer must be pushed from that computer.

## 1. Check that you are in the CORRECT repository

In Positron's **Terminal**:

```powershell
git rev-parse --show-toplevel
git remote -v
git status --short
```

The top-level path must end in **`china-shadow-banking-replication`**, and the remote must be **`fritzoc/china-shadow-banking-replication`**. The local folder appears to be nested under another Git repository (`r-econdatasets`), which is public; do **not** run a catch-all `git add .` in that parent folder.

## 2. Pull the project's latest code, notes and plot previews

```powershell
git pull origin main
```

If Git reports conflicts, stop and inspect them rather than force-overwriting local outputs.

## 3. Stage *only* output files

```powershell
git add results
git diff --cached --name-only
```

Review the staged file list. It should show only derived files under `results/`, such as:
- `figure1_authors_style.png`, `figure1_clustered_corrected.png`
- `figure2_placebo.png`, `figure2_permutations.csv`
- `figure1_replication.csv`
- `exposure_trend_sensitivity.csv`, `preperiod_only_checks.csv`
- `raw_rebuild_comparison.csv`, plus other derived regression tables

**DO NOT upload** `data/*.dta`, `data/raw/`, the original `Replicationpackage.rar`, journal PDFs, the virtual environment, or credentials. The source files are intentionally excluded via `.gitignore`, but you must review what you stage.

## 4. Commit and push

```powershell
git commit -m "Add reproduced figures, robustness outputs, and raw-data audit"
git push origin main
git status
```

If Git responds `nothing to commit`, the files may already be tracked with identical contents. If it says your remote has new commits, run `git pull --rebase origin main` and retry `git push origin main`; stop if it reports a conflict.

## 5. Confirm on GitHub

Open https://github.com/fritzoc/china-shadow-banking-replication/tree/main/results while signed in. Ensure the latest `.png` and `.csv` files appear.

## Note about reports

The course asks you to write the report yourself and follow OLAT's exact file naming rules. You can version-control your draft if desired, but **do not assume a GitHub push replaces the OLAT submission**. Use `git add report/<your draft filename>` to commit only a draft you intend to store, after checking for personal information and any collaborators' permissions.
