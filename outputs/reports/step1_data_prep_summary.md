# Step 1 Data Preparation Summary

## Scope
- Raw file: `steam_games_2026.csv`
- Snapshot cutoff: `2026-03-31`
- Final analysis cohort: **377 paid games**

## Cleaning ledger
| Step | Before | After | Removed | Reason |
|---|---:|---:|---:|---|
| 0. Raw CSV | 1,000 | 1,000 | 0 | Loaded raw snapshot without modification |
| 1. Usable release date | 1,000 | 998 | 2 | Remove 1 missing date and 1 ambiguous non-ISO date |
| 2. Release year 2024-2026 | 998 | 431 | 567 | Keep games released in 2024, 2025, or 2026 |
| 3. Released by 2026-03-31 | 431 | 426 | 5 | Remove future-dated / pre-order records after the snapshot cutoff |
| 4. Paid games | 426 | 389 | 37 | Keep paid games only; free-to-play games are audited separately |
| 5. Valid review volume | 389 | 377 | 12 | Remove paid games with no usable review count |

## Audits
- Invalid/unusable release dates: **2**
- Free-to-play games: **37**; zero-review free games: **30**
- Future-dated records after `2026-03-31`: **5**
- Paid zero-review records removed: **12**
- Duplicate full rows: **0**
- Duplicate AppIDs: **0**
- `Steam_Deck_Status` all `Unknown`: **True**
- `Estimated_Owners == 30 x Total_Reviews`: **True**

## Target
`HighAttention = 1` when `Total_Reviews` is strictly greater than the
66.7th percentile of `Total_Reviews` within the same `Release_Year`.

| Year | n | Threshold | HighAttention | LowerAttention |
|---|---:|---:|---:|---:|
| 2024 | 110 | 26,503.67 | 37 | 73 |
| 2025 | 181 | 15,399.00 | 60 | 121 |
| 2026 | 86 | 2,741.67 | 29 | 57 |

Overall: **HighAttention = 126**, **LowerAttention = 251**.

## Saved dataset
- `data/processed/steam_analysis_cohort.csv` (full audit-traceable cohort)
- `data/processed/steam_classifier_source.csv` (classification-safe source columns only)
- `outputs/tables/data_cleaning_log.csv`
- `outputs/tables/free_to_play_audit.csv`
- `outputs/tables/future_release_audit.csv`
- `outputs/tables/target_thresholds_by_year.csv`
- `outputs/tables/feature_role_and_leakage_policy.csv`
