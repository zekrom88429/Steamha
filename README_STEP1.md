# CDS3004 Steam Project — Step 1

## Run

```bash
python src/data_prep.py
python src/validate_step1.py
```

Use the Anaconda Python environment (`python`) that has `pandas` and `numpy` installed. On this machine, `python` resolves to Anaconda; `/usr/bin/python3` may lack the required packages.

## Main outputs

- `data/processed/steam_analysis_cohort.csv` — 377-row, audit-traceable analysis cohort
- `data/processed/steam_classifier_source.csv` — classification-safe source columns only: price, discount, genre, tags, target
- `outputs/tables/data_cleaning_log.csv` — 1,000 → 998 → 431 → 426 → 389 → 377
- `outputs/tables/free_to_play_audit.csv` — 37 free games kept for audit
- `outputs/tables/future_release_audit.csv` — 5 records after 2026-03-31
- `outputs/tables/target_thresholds_by_year.csv` — yearly 66.7th-percentile thresholds
- `outputs/tables/target_class_balance.csv` — 126 HighAttention / 251 LowerAttention
- `outputs/tables/feature_role_and_leakage_policy.csv` — explicit exclusions
- `outputs/reports/step1_data_prep_summary.md` — concise report-ready summary
- `outputs/logs/data_prep_run.log` — full console output
- `outputs/logs/step1_validation.log` — independent verification results

## Target

`HighAttention = 1` when `Total_Reviews` is strictly greater than the 66.7th
percentile (exact upper-third cut, 2/3 quantile) of `Total_Reviews` within the
same `Release_Year`.
