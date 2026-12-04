#!/usr/bin/env python3
"""
CDS3004 Steam project - Step 1: data cleaning, audit, and target construction.

Reads the raw March-2026 Steam top-1000 snapshot and produces the 377-game
paid-game analysis cohort required by CDS3004_Steam_SIMPLE_Project_Plan.md.

Run from the project root:
    python3 src/data_prep.py

The raw CSV is read-only and is never overwritten.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable
import json

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "steam_games_2026.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"

for folder in (PROCESSED_DIR, TABLE_DIR, REPORT_DIR):
    folder.mkdir(parents=True, exist_ok=True)

SNAPSHOT_CUTOFF = pd.Timestamp("2026-03-31")
TARGET_QUANTILE = 2 / 3  # exact upper-third cut; reported as the 66.7th percentile
RANDOM_SEED = 42  # retained for later train/test reproducibility

EXPECTED_COUNTS = {
    "raw": 1_000,
    "valid_release_date": 998,
    "release_year_2024_2026": 431,
    "released_by_cutoff": 426,
    "paid_games": 389,
    "valid_review_volume": 377,
}
EXPECTED_TARGET_COUNTS = {"HighAttention": 126, "LowerAttention": 251}

FORCED_EXCLUSIONS = [
    "AppID",
    "Name",
    "Release_Date",
    "Total_Reviews",
    "Estimated_Owners",
    "Review_Score_Pct",
    "24h_Peak_Players",
    "Steam_Deck_Status",
    "Release_Year",
    "Attention_Threshold_66_7",
    "HighAttention",
]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def heading(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def print_frame(frame: pd.DataFrame, max_rows: int = 20) -> None:
    if frame.empty:
        print("(empty)")
    else:
        print(frame.head(max_rows).to_string(index=False))


def save_csv(frame: pd.DataFrame, filename: str) -> Path:
    path = TABLE_DIR / filename
    frame.to_csv(path, index=False)
    return path


def excluded_rows(
    before: pd.DataFrame,
    after_index: pd.Index,
    stage: str,
    reason: str,
) -> pd.DataFrame:
    """Return the rows removed at one filtering stage, with audit metadata."""
    removed = before.loc[~before.index.isin(after_index)].copy()
    keep_cols = [
        "AppID",
        "Name",
        "Release_Date",
        "Release_Year",
        "Price_USD",
        "Total_Reviews",
        "Review_Score_Pct",
        "24h_Peak_Players",
    ]
    removed = removed[[c for c in keep_cols if c in removed.columns]]
    removed.insert(0, "cleaning_stage", stage)
    removed.insert(1, "removal_reason", reason)
    return removed


# ---------------------------------------------------------------------------
# 1. Load and audit the raw data
# ---------------------------------------------------------------------------
heading("1. RAW DATA AUDIT")

if not RAW_PATH.exists():
    raise FileNotFoundError(f"Raw data not found: {RAW_PATH}")

raw = pd.read_csv(RAW_PATH)

print(f"Raw file: {RAW_PATH.name}")
print(f"Raw shape: {raw.shape[0]:,} rows x {raw.shape[1]} columns")
print("Columns:", ", ".join(raw.columns))

missing = pd.DataFrame(
    {
        "column": raw.columns,
        "dtype": [str(raw[c].dtype) for c in raw.columns],
        "missing_n": [int(raw[c].isna().sum()) for c in raw.columns],
        "missing_pct": [round(float(raw[c].isna().mean() * 100), 2) for c in raw.columns],
        "unique_values": [int(raw[c].nunique(dropna=True)) for c in raw.columns],
    }
)
missing["non_missing_n"] = len(raw) - missing["missing_n"]
missing = missing[
    ["column", "dtype", "non_missing_n", "missing_n", "missing_pct", "unique_values"]
]
print("\nMissing-value statistics:")
print_frame(missing, max_rows=20)
save_csv(missing, "raw_missingness_audit.csv")

duplicate_full_rows = int(raw.duplicated().sum())
duplicate_appids = int(raw["AppID"].duplicated().sum())
duplicate_names = int(raw["Name"].duplicated().sum())
print("\nDuplicate checks:")
print(f"  Fully duplicated rows : {duplicate_full_rows}")
print(f"  Duplicated AppIDs     : {duplicate_appids}")
print(f"  Duplicated game names : {duplicate_names}")

deck_values = raw["Steam_Deck_Status"].value_counts(dropna=False)
deck_all_unknown = bool(raw["Steam_Deck_Status"].eq("Unknown").all())
print("\nSteam_Deck_Status distribution:")
print(deck_values.to_string())
print(f"  All values equal 'Unknown': {deck_all_unknown}")

owner_diff = (raw["Estimated_Owners"] - 30 * raw["Total_Reviews"]).abs()
owner_identity_holds = bool((owner_diff == 0).all())
print("\nOwner-proxy validation:")
print(f"  Estimated_Owners == 30 x Total_Reviews: {owner_identity_holds}")
print(f"  Mismatching rows: {int((owner_diff != 0).sum())}")
print(f"  Maximum absolute difference: {int(owner_diff.max())}")

raw_integrity = {
    "raw_shape": [int(raw.shape[0]), int(raw.shape[1])],
    "fully_duplicated_rows": duplicate_full_rows,
    "duplicated_appids": duplicate_appids,
    "duplicated_names": duplicate_names,
    "steam_deck_all_unknown": deck_all_unknown,
    "estimated_owners_equals_30x_total_reviews": owner_identity_holds,
    "owner_identity_mismatch_rows": int((owner_diff != 0).sum()),
    "owner_identity_max_abs_difference": int(owner_diff.max()),
}
with open(TABLE_DIR / "raw_integrity_checks.json", "w", encoding="utf-8") as fh:
    json.dump(raw_integrity, fh, indent=2)

# Hard checks: these are data facts, not assumptions to be silently ignored.
assert raw.shape == (1_000, 12)
assert duplicate_full_rows == 0
assert duplicate_appids == 0
assert deck_all_unknown
assert owner_identity_holds


# ---------------------------------------------------------------------------
# 2. Parse release dates and apply the sequential cleaning ledger
# ---------------------------------------------------------------------------
heading("2. SEQUENTIAL CLEANING: 1,000 -> 377")

# Only exact ISO dates are accepted. This intentionally treats "April 2026"
# as unusable because a day is required to calculate release age and snapshot
# ordering consistently.
raw["Release_Date_Parsed"] = pd.to_datetime(
    raw["Release_Date"], format="%Y-%m-%d", errors="coerce"
)
raw["Release_Year"] = raw["Release_Date_Parsed"].dt.year.astype("Int64")

invalid_dates = raw[raw["Release_Date_Parsed"].isna()].copy()
invalid_dates["reason"] = np.where(
    invalid_dates["Release_Date"].isna(),
    "Missing release date",
    "Release date is not an exact ISO date (YYYY-MM-DD)",
)
invalid_dates = invalid_dates[["AppID", "Name", "Release_Date", "reason"]]
save_csv(invalid_dates, "invalid_release_date_audit.csv")
print(f"Invalid/unusable release dates removed: {len(invalid_dates)}")
print_frame(invalid_dates)

cleaning_rows: list[dict[str, object]] = []
exclusion_frames: list[pd.DataFrame] = []

# Step 0: raw ledger entry
cleaning_rows.append(
    {
        "step": "0. Raw CSV",
        "rows_before": len(raw),
        "rows_after": len(raw),
        "removed": 0,
        "reason": "Loaded raw snapshot without modification",
    }
)

# Step 1: usable release date
current = raw
next_df = current[current["Release_Date_Parsed"].notna()].copy()
exclusion_frames.append(
    excluded_rows(
        current,
        next_df.index,
        "1. Usable release date",
        "Missing date or non-ISO date (e.g. 'April 2026')",
    )
)
cleaning_rows.append(
    {
        "step": "1. Usable release date",
        "rows_before": len(current),
        "rows_after": len(next_df),
        "removed": len(current) - len(next_df),
        "reason": "Remove 1 missing date and 1 ambiguous non-ISO date",
    }
)
current = next_df

# Step 2: release year in 2024-2026
next_df = current[current["Release_Year"].between(2024, 2026)].copy()
exclusion_frames.append(
    excluded_rows(
        current,
        next_df.index,
        "2. Release year 2024-2026",
        "Release year outside the 2024-2026 study window",
    )
)
cleaning_rows.append(
    {
        "step": "2. Release year 2024-2026",
        "rows_before": len(current),
        "rows_after": len(next_df),
        "removed": len(current) - len(next_df),
        "reason": "Keep games released in 2024, 2025, or 2026",
    }
)
current = next_df

# Step 3: already released at snapshot date
next_df = current[current["Release_Date_Parsed"] <= SNAPSHOT_CUTOFF].copy()
future_audit = excluded_rows(
    current,
    next_df.index,
    "3. Released by snapshot cutoff",
    "Release date is after the 2026-03-31 snapshot cutoff",
).drop(columns=["cleaning_stage", "removal_reason"])
future_audit["days_after_cutoff"] = (
    future_audit["Release_Date"]
    .pipe(pd.to_datetime, format="%Y-%m-%d", errors="coerce")
    .sub(SNAPSHOT_CUTOFF)
    .dt.days
)
save_csv(future_audit, "future_release_audit.csv")
exclusion_frames.append(
    excluded_rows(
        current,
        next_df.index,
        "3. Released by snapshot cutoff",
        "Release date is after the 2026-03-31 snapshot cutoff",
    )
)
cleaning_rows.append(
    {
        "step": "3. Released by 2026-03-31",
        "rows_before": len(current),
        "rows_after": len(next_df),
        "removed": len(current) - len(next_df),
        "reason": "Remove future-dated / pre-order records after the snapshot cutoff",
    }
)
current = next_df

# Step 4: paid games only
next_df = current[current["Price_USD"] > 0].copy()
free_audit = current[current["Price_USD"] == 0].copy()
save_csv(free_audit, "free_to_play_audit.csv")
exclusion_frames.append(
    excluded_rows(
        current,
        next_df.index,
        "4. Paid games",
        "Free-to-play game (0 USD); reviewed separately because review coverage is incomplete",
    )
)
cleaning_rows.append(
    {
        "step": "4. Paid games",
        "rows_before": len(current),
        "rows_after": len(next_df),
        "removed": len(current) - len(next_df),
        "reason": "Keep paid games only; free-to-play games are audited separately",
    }
)
current = next_df

# Step 5: valid review volume
next_df = current[current["Total_Reviews"].notna() & (current["Total_Reviews"] > 0)].copy()
paid_zero_review_audit = current[current["Total_Reviews"].fillna(0) <= 0].copy()
save_csv(paid_zero_review_audit, "paid_zero_review_audit.csv")
exclusion_frames.append(
    excluded_rows(
        current,
        next_df.index,
        "5. Valid review volume",
        "Total_Reviews is zero or missing despite a recorded review score",
    )
)
cleaning_rows.append(
    {
        "step": "5. Valid review volume",
        "rows_before": len(current),
        "rows_after": len(next_df),
        "removed": len(current) - len(next_df),
        "reason": "Remove paid games with no usable review count",
    }
)
current = next_df

analysis = current.copy()

cleaning_log = pd.DataFrame(cleaning_rows)
cleaning_log["expected_rows_after"] = cleaning_log["step"].map(
    {
        "0. Raw CSV": EXPECTED_COUNTS["raw"],
        "1. Usable release date": EXPECTED_COUNTS["valid_release_date"],
        "2. Release year 2024-2026": EXPECTED_COUNTS["release_year_2024_2026"],
        "3. Released by 2026-03-31": EXPECTED_COUNTS["released_by_cutoff"],
        "4. Paid games": EXPECTED_COUNTS["paid_games"],
        "5. Valid review volume": EXPECTED_COUNTS["valid_review_volume"],
    }
)
cleaning_log["check"] = np.where(
    cleaning_log["rows_after"] == cleaning_log["expected_rows_after"],
    "PASS",
    "FAIL",
)
save_csv(cleaning_log, "data_cleaning_log.csv")

exclusions = pd.concat(exclusion_frames, ignore_index=True)
save_csv(exclusions, "cleaning_exclusions.csv")

print("\nCleaning ledger:")
print_frame(cleaning_log, max_rows=10)
print("\nRemoved-row counts by stage:")
print(exclusions.groupby("cleaning_stage", sort=False).size().to_string())

assert len(analysis) == EXPECTED_COUNTS["valid_review_volume"]
assert analysis["Price_USD"].gt(0).all()
assert analysis["Total_Reviews"].gt(0).all()
assert analysis["Release_Year"].between(2024, 2026).all()
assert analysis["Release_Date_Parsed"].le(SNAPSHOT_CUTOFF).all()


# ---------------------------------------------------------------------------
# 3. Free-to-play and future-date audit summaries
# ---------------------------------------------------------------------------
heading("3. FREE-TO-PLAY AUDIT")

free_zero_reviews = int((free_audit["Total_Reviews"] == 0).sum())
free_zero_owners = int((free_audit["Estimated_Owners"] == 0).sum())
free_positive_peak = int((free_audit["24h_Peak_Players"] > 0).sum())
free_examples = (
    free_audit.sort_values("24h_Peak_Players", ascending=False)[
        ["Name", "Release_Year", "Total_Reviews", "Review_Score_Pct", "24h_Peak_Players"]
    ]
    .head(8)
    .reset_index(drop=True)
)

free_summary = pd.DataFrame(
    [
        {"metric": "Free-to-play games", "value": len(free_audit)},
        {"metric": "Free games with zero reviews", "value": free_zero_reviews},
        {"metric": "Free games with zero estimated owners", "value": free_zero_owners},
        {"metric": "Free games with positive 24h peak", "value": free_positive_peak},
    ]
)
save_csv(free_summary, "free_to_play_audit_summary.csv")
save_csv(free_examples, "free_to_play_high_peak_examples.csv")

print_frame(free_summary)
print("\nHighest 24h-peak free games (illustrating incomplete review coverage):")
print_frame(free_examples, max_rows=8)
print(
    f"Interpretation: {free_zero_reviews}/{len(free_audit)} free games have zero "
    "recorded reviews, so free games are audited separately and excluded from "
    "the paid-game classification cohort."
)

heading("4. FUTURE-DATE AUDIT")

print(f"Records after snapshot cutoff {SNAPSHOT_CUTOFF.date()}: {len(future_audit)}")
print_frame(
    future_audit[
        [
            "AppID",
            "Name",
            "Release_Date",
            "days_after_cutoff",
            "Price_USD",
            "Total_Reviews",
        ]
    ],
    max_rows=10,
)
print(
    "Note: 's&box' has 'April 2026' as its raw release date. It is removed "
    "earlier as an unusable non-ISO date, so it is not among these five exact "
    "future dates."
)

heading("5. PAID ZERO-REVIEW AUDIT")

print(
    f"Paid records removed for no usable review count: "
    f"{len(paid_zero_review_audit)}"
)
print_frame(
    paid_zero_review_audit[
        ["AppID", "Name", "Release_Date", "Price_USD", "Review_Score_Pct", "Total_Reviews"]
    ].sort_values("Release_Date"),
    max_rows=20,
)


# ---------------------------------------------------------------------------
# 6. Construct HighAttention within release-year cohort
# ---------------------------------------------------------------------------
heading("6. TARGET CONSTRUCTION: HighAttention")

# Each release year gets its own 66.7th percentile. The exact upper-third cut
# is the 2/3 quantile. Strictly greater than the threshold is labelled 1.
analysis["Attention_Threshold_66_7"] = analysis.groupby("Release_Year")[
    "Total_Reviews"
].transform(lambda values: values.quantile(TARGET_QUANTILE))
analysis["HighAttention"] = (
    analysis["Total_Reviews"] > analysis["Attention_Threshold_66_7"]
).astype(int)

target_rows: list[dict[str, object]] = []
for year, group in analysis.groupby("Release_Year", sort=True):
    high = group[group["HighAttention"] == 1]
    low = group[group["HighAttention"] == 0]
    target_rows.append(
        {
            "release_year": int(year),
            "n_games": len(group),
            "threshold_66_7": round(float(group["Attention_Threshold_66_7"].iloc[0]), 2),
            "HighAttention_n": len(high),
            "LowerAttention_n": len(low),
            "HighAttention_share": round(len(high) / len(group), 4),
            "min_reviews_in_HighAttention": int(high["Total_Reviews"].min()),
            "max_reviews_in_LowerAttention": int(low["Total_Reviews"].max()),
        }
    )

thresholds = pd.DataFrame(target_rows)
save_csv(thresholds, "target_thresholds_by_year.csv")

class_counts = analysis["HighAttention"].value_counts().reindex([0, 1], fill_value=0)
class_balance = pd.DataFrame(
    [
        {
            "class": "LowerAttention",
            "HighAttention": 0,
            "n": int(class_counts.loc[0]),
            "share": round(float(class_counts.loc[0] / len(analysis)), 4),
        },
        {
            "class": "HighAttention",
            "HighAttention": 1,
            "n": int(class_counts.loc[1]),
            "share": round(float(class_counts.loc[1] / len(analysis)), 4),
        },
    ]
)
save_csv(class_balance, "target_class_balance.csv")

print(
    "Definition: HighAttention = 1 when Total_Reviews is strictly greater "
    "than the 66.7th percentile of Total_Reviews within the same Release_Year."
)
print("\nPer-year thresholds and class counts:")
print_frame(thresholds, max_rows=10)
print("\nOverall class balance:")
print_frame(class_balance)

high_n = int((analysis["HighAttention"] == 1).sum())
lower_n = int((analysis["HighAttention"] == 0).sum())
assert high_n == EXPECTED_TARGET_COUNTS["HighAttention"]
assert lower_n == EXPECTED_TARGET_COUNTS["LowerAttention"]
assert analysis["HighAttention"].notna().all()


# ---------------------------------------------------------------------------
# 7. Feature-role and leakage policy
# ---------------------------------------------------------------------------
heading("7. FEATURE-ROLE / LEAKAGE POLICY")

feature_policy = pd.DataFrame(
    [
        ("AppID", "Identifier", "No", "Unique row identifier; no generalisable predictive signal."),
        ("Name", "Identifier / text", "No", "Game title; not a causal or generalisable feature."),
        ("Release_Date", "Date", "No", "Used only to define the study cohort and release year."),
        ("Release_Year", "Date-derived cohort variable", "No", "Target is defined within year; excluded to avoid cohort shortcut."),
        ("Primary_Genre", "Categorical", "Yes", "Use one-hot encoding in the modelling step."),
        ("All_Tags", "Multi-label text", "Derive later", "Parse into Top-10 binary tag indicators before modelling."),
        ("Price_USD", "Numerical", "Yes", "Use raw price for Decision Tree and log1p price for KNN."),
        ("Discount_Pct", "Numerical", "Yes", "Snapshot promotional signal; never interpret causally."),
        ("Review_Score_Pct", "Post-release outcome", "No", "Measured after release; leakage for an attention classifier."),
        ("Total_Reviews", "Target source", "No", "Directly used to construct HighAttention; leakage."),
        ("Steam_Deck_Status", "Constant", "No", "All values are 'Unknown'; zero variance."),
        ("Estimated_Owners", "Derived proxy", "No", "Exactly 30 x Total_Reviews; target leakage and not independent sales."),
        ("24h_Peak_Players", "Post-release outcome", "No", "Measured after release and mostly zero; leakage."),
        ("Attention_Threshold_66_7", "Target-derived threshold", "No", "Derived from Total_Reviews; leakage."),
        ("HighAttention", "Target", "No", "Prediction target, never a model input."),
    ],
    columns=["column", "feature_role", "use_in_classifier", "reason"],
)
save_csv(feature_policy, "feature_role_and_leakage_policy.csv")

print("Forced classifier exclusions:")
for column in FORCED_EXCLUSIONS:
    row = feature_policy.loc[feature_policy["column"] == column]
    reason = row["reason"].iloc[0] if not row.empty else "Explicitly excluded by project rule."
    print(f"  - {column}: {reason}")

print("\nCandidate raw features for the next modelling step:")
candidate_features = feature_policy[feature_policy["use_in_classifier"].isin(["Yes", "Derive later"])]
print_frame(candidate_features[["column", "feature_role", "use_in_classifier"]])

for column in FORCED_EXCLUSIONS:
    assert column not in set(candidate_features["column"])

manifest = {
    "project": "CDS3004 Steam Top-1000 analysis",
    "snapshot_cutoff": str(SNAPSHOT_CUTOFF.date()),
    "target_definition": (
        "HighAttention = 1 if Total_Reviews is strictly greater than the "
        "66.7th percentile of Total_Reviews within the same Release_Year"
    ),
    "target_quantile": TARGET_QUANTILE,
    "analysis_rows": int(len(analysis)),
    "class_counts": {
        "HighAttention": int(high_n),
        "LowerAttention": int(lower_n),
    },
    "forced_exclusions": FORCED_EXCLUSIONS,
    "candidate_raw_features": candidate_features["column"].tolist(),
    "classifier_source_table_columns": [
        "Price_USD", "Discount_Pct", "Primary_Genre", "All_Tags", "HighAttention"
    ],
    "random_seed_for_later_splits": RANDOM_SEED,
}
with open(TABLE_DIR / "analysis_manifest.json", "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, indent=2)


# ---------------------------------------------------------------------------
# 8. Save cleaned main analysis dataset and a short Markdown summary
# ---------------------------------------------------------------------------
heading("8. SAVE OUTPUTS")

# Keep all raw fields for audit traceability, plus derived audit/target fields.
# Model code must use feature_role_and_leakage_policy.csv to enforce exclusions.
analysis_out = analysis.drop(columns=["Release_Date_Parsed"]).copy()
analysis_out["HighAttention"] = analysis_out["HighAttention"].astype("int8")
analysis_out.to_csv(PROCESSED_DIR / "steam_analysis_cohort.csv", index=False)

# A classification-safe source table: identifiers, post-release outcomes,
# target-source fields, constant fields, and target-derived thresholds are
# physically absent. All_Tags is still raw text and will be expanded into
# binary indicators in the modelling step.
classifier_source_columns = [
    "Price_USD",
    "Discount_Pct",
    "Primary_Genre",
    "All_Tags",
    "HighAttention",
]
classifier_predictor_columns = [c for c in classifier_source_columns if c != "HighAttention"]
assert not (set(FORCED_EXCLUSIONS) & set(classifier_predictor_columns))
analysis_out[classifier_source_columns].to_csv(
    PROCESSED_DIR / "steam_classifier_source.csv", index=False
)

summary_md = f"""# Step 1 Data Preparation Summary

## Scope
- Raw file: `steam_games_2026.csv`
- Snapshot cutoff: `{SNAPSHOT_CUTOFF.date()}`
- Final analysis cohort: **{len(analysis):,} paid games**

## Cleaning ledger
| Step | Before | After | Removed | Reason |
|---|---:|---:|---:|---|
"""
for row in cleaning_log.itertuples(index=False):
    summary_md += (
        f"| {row.step} | {row.rows_before:,} | {row.rows_after:,} | "
        f"{row.removed:,} | {row.reason} |\n"
    )

summary_md += f"""
## Audits
- Invalid/unusable release dates: **{len(invalid_dates)}**
- Free-to-play games: **{len(free_audit)}**; zero-review free games: **{free_zero_reviews}**
- Future-dated records after `{SNAPSHOT_CUTOFF.date()}`: **{len(future_audit)}**
- Paid zero-review records removed: **{len(paid_zero_review_audit)}**
- Duplicate full rows: **{duplicate_full_rows}**
- Duplicate AppIDs: **{duplicate_appids}**
- `Steam_Deck_Status` all `Unknown`: **{deck_all_unknown}**
- `Estimated_Owners == 30 x Total_Reviews`: **{owner_identity_holds}**

## Target
`HighAttention = 1` when `Total_Reviews` is strictly greater than the
66.7th percentile of `Total_Reviews` within the same `Release_Year`.

| Year | n | Threshold | HighAttention | LowerAttention |
|---|---:|---:|---:|---:|
"""
for row in thresholds.itertuples(index=False):
    summary_md += (
        f"| {row.release_year} | {row.n_games} | {row.threshold_66_7:,.2f} | "
        f"{row.HighAttention_n} | {row.LowerAttention_n} |\n"
    )

summary_md += f"""
Overall: **HighAttention = {high_n}**, **LowerAttention = {lower_n}**.

## Saved dataset
- `data/processed/steam_analysis_cohort.csv` (full audit-traceable cohort)
- `data/processed/steam_classifier_source.csv` (classification-safe source columns only)
- `outputs/tables/data_cleaning_log.csv`
- `outputs/tables/free_to_play_audit.csv`
- `outputs/tables/future_release_audit.csv`
- `outputs/tables/target_thresholds_by_year.csv`
- `outputs/tables/feature_role_and_leakage_policy.csv`
"""

(REPORT_DIR / "step1_data_prep_summary.md").write_text(summary_md, encoding="utf-8")

print(f"Saved cleaned cohort: {PROCESSED_DIR / 'steam_analysis_cohort.csv'}")
print(f"Saved classifier source: {PROCESSED_DIR / 'steam_classifier_source.csv'}")
print(f"Saved cleaning log:   {TABLE_DIR / 'data_cleaning_log.csv'}")
print(f"Saved feature policy: {TABLE_DIR / 'feature_role_and_leakage_policy.csv'}")
print(f"Saved Markdown:       {REPORT_DIR / 'step1_data_prep_summary.md'}")

heading("FINAL CHECK")
print(f"Rows: {len(analysis):,}")
print(f"HighAttention: {high_n}")
print(f"LowerAttention: {lower_n}")
print(f"HighAttention share: {pct(high_n / len(analysis))}")
print("All assertions passed.")
