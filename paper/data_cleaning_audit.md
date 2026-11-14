# Audit of the original Data Management Code.do

Source: uploaded authors' `Replicationpackage/Data_Management_Code/Data Management Code.do` and the **19 raw .dta datasets** in `Replicationpackage/Raw_Data`.

## Reproduced with Python

`src/rebuild_from_raw.py` reconstructs the published 25-column, 28,676-row `Analysis_Data.dta` from the raw `.dta` files. A local full reconstruction has been tested: every output variable matches the original prepared dataset with identical missing-value locations and maximum absolute numeric error approximately **1.0052e-6** (Stata/Python floating-point precision).

### Shadowbank

1. `rawdata.dta` contains the preselected 2014–2023 firm-year sample (28,676 rows).
2. Left-merge `PrivateLending.dta`, `Loan.dta` and `Invest.dta` on `Stkcd,year`, keeping the raw sample rows.
3. Set missing `Privatelending`, `EntrustedLoan`, and `AssetAmount` to zero.
4. Compute `TOTAL = AssetAmount + EntrustedLoan + Privatelending`.
5. Compute `Shadowbank = ln(TOTAL)`; this is missing if `TOTAL=0`.

In the rebuilt source, there are **11 firm-years with `TOTAL=0`**, matching the **11 missing `Shadowbank` values**. Before zero-filling, 20,562 `AssetAmount` entries, 27,527 `EntrustedLoan` entries, and 14 `Privatelending` entries are missing. Replacing missing values with zero is an assumption about what the source means, not evidence that every missing transaction represents no lending.

### PreFin

1. Left-merge `CFinA.dta` on firm and year.
2. For 2018 onward, `Held_to_Maturity_Investments_Net = Debt_Investments` and `Available_SFA_Net = rowtotal(Other_Debt_Investments, Other_EquityII)`.
3. Form `Financial_Assets = rowtotal(Trading_Financial_Assets, Derivative_Financial_Assets, Loans_and_Advances_Net, Available_SFA_Net, Held_to_Maturity_Investments_Net, Investment_Property_Net)`.
4. `CFina = Financial_Assets / Total_Assets`.
5. `PreFin_i = mean(CFina_i,t)` across **2014–2017** (available firm-years).
6. `Post_t = 1` from 2018 onward. `PreFin_Post = PreFin × Post`.

The 2018 accounting conversion does not change the **pre-2018** treatment exposure, but matters for the financialization variable for later observations. The paper inconsistently describes three versus four pre-policy years; its cleaning code and variable table implement **four (2014–2017)**.

### Other important differences between code and final dataset

- The author's Stata code contains an `Ind` variable in the final `keep` list which is not found in supplied inputs; the actual prepared data include `Industry`.
- The author's regional-finance join uses `merge m:m Province year`. Source keys are unique by Province-year, so a `many_to_one` join is sufficient and avoids a risky m:m operation.
- The author's other exposure variable `PreFin2` is based on **2015–2017**. Since `carryforward` does not fill 2014 backward, `PreFin_Post2` has **2,264 missing values** in 2014. It does not affect the baseline `PreFin_Post` results.
- Some Stata file paths are hard-coded Windows paths and `carryforward` requires a user-installed Stata package; the Python reconstruction avoids both.

## Reproduce locally in Positron on Windows

1. Extract the 19 `.dta` files from the authors' `Raw_Data` directory to the repository's local `data/raw/` folder.
2. Keep `data/Analysis_Data.dta` (supplied prepared data) in place for comparison.
3. Run:

```powershell
git pull origin main
.\.venv\Scripts\python.exe src\rebuild_from_raw.py
```

4. Inspect the console output. The program saves a rebuilt dataset as `data/rebuilt_Analysis_Data.dta` and a detailed comparison as `results/raw_rebuild_comparison.csv`.

The starting `rawdata.dta` already fixes the analyzed firm-year population; this audit **does not** re-create the initial sample construction from CSMAR/Wind source exports. It verifies the data management transformations *from the files provided by the authors*. Data redistribution permissions must be checked; no source .dta files have been uploaded to GitHub.
