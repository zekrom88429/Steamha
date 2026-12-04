#!/usr/bin/env python3
"""Validate Step-3 figure files, dimensions, and figure-number crosswalk."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "outputs" / "figures"
T = ROOT / "outputs" / "tables"
R = ROOT / "outputs" / "reports"

expected = [
    ("Figure 3.1", "fig_step3_01_cleaning_pipeline.png", "1,000 -> 998 -> 431 -> 426 -> 389 -> 377"),
    ("Figure 3.2", "fig_step3_02_target_thresholds_distributions.png", "126 HighAttention / 251 LowerAttention"),
    ("Figure 3.3", "fig_step3_03_price_and_tag_attention.png", "baseline=33.4%"),
    ("Figure 3.4", "fig_step3_04_kmeans_profiles_attention.png", "C1 Multiplayer co-op action"),
    ("Figure 3.5", "fig_step3_05_model_metrics.png", "Decision Tree: Acc 65.8%"),
    ("Figure 3.6", "fig_step3_06_decision_tree_confusion_matrix.png", "TN=34, FP=17, FN=9, TP=16"),
    ("Figure 3.7", "fig_step3_07_simplified_tree_rules.png", "Price > $30.74"),
    ("Figure 3.8", "fig_step3_08_apriori_high_lift_rules.png", "Shooter -> FPS"),
    ("Figure 3.9", "fig_step3_09_apriori_threshold_sensitivity.png", "350 itemsets, 103 rules"),
]

checks: list[tuple[str, bool, str]] = []
def check(name: str, condition: bool, detail: str = "") -> None:
    checks.append((name, bool(condition), detail))
    print(f"[{'PASS' if condition else 'FAIL'}] {name}: {detail}")

crosswalk_csv = pd.read_csv(T / "step3_figure_numeric_crosswalk.csv")
crosswalk_md = (R / "step3_figure_numeric_crosswalk.md").read_text(encoding="utf-8")

for figure_id, filename, core_fragment in expected:
    path = FIG / filename
    check(f"{figure_id} exists", path.exists(), filename)
    if not path.exists():
        continue
    with Image.open(path) as image:
        width, height = image.size
    check(f"{figure_id} is a high-resolution PNG", width >= 1500 and height >= 1000, f"{width}x{height}")
    row = crosswalk_csv[crosswalk_csv["figure_id"] == figure_id]
    check(f"{figure_id} appears once in crosswalk", len(row) == 1, str(len(row)))
    if not row.empty:
        check(
            f"{figure_id} crosswalk retains key number",
            core_fragment in str(row.iloc[0]["core_numbers"]),
            core_fragment,
        )
    check(f"{figure_id} referenced in Markdown crosswalk", filename in crosswalk_md)

check("crosswalk has exactly nine figures", len(crosswalk_csv) == 9, str(len(crosswalk_csv)))
check("crosswalk source tables populated", crosswalk_csv.source_tables.notna().all() and crosswalk_csv.source_tables.str.len().gt(0).all())
check("all figure files are non-trivial", all((FIG / filename).stat().st_size > 40_000 for _, filename, _ in expected))

# Confirm crosswalk numbers are consistent with source tables.
metrics = pd.read_csv(T / "classification_test_metrics.csv").set_index("model")
check("DT values match source table", f"Decision Tree: Acc {metrics.loc['Decision Tree', 'accuracy']:.1%}" in crosswalk_csv.iloc[4].core_numbers)
check("KNN values match source table", f"KNN: Acc {metrics.loc['KNN', 'accuracy']:.1%}" in crosswalk_csv.iloc[4].core_numbers)

targets = pd.read_csv(T / "target_thresholds_by_year.csv")
check("2024 threshold in crosswalk matches source", f"{targets.loc[targets.release_year == 2024, 'threshold_66_7'].iloc[0]:,.2f}" in crosswalk_csv.iloc[1].core_numbers)
check("2025 threshold in crosswalk matches source", f"{targets.loc[targets.release_year == 2025, 'threshold_66_7'].iloc[0]:,.2f}" in crosswalk_csv.iloc[1].core_numbers)
check("2026 threshold in crosswalk matches source", f"{targets.loc[targets.release_year == 2026, 'threshold_66_7'].iloc[0]:,.2f}" in crosswalk_csv.iloc[1].core_numbers)

aux = pd.read_csv(T / "apriori_threshold_sensitivity.csv")
check("Apriori 0.03 counts match", "350 itemsets, 103 rules" in crosswalk_csv.iloc[8].core_numbers)
check("Apriori 0.05 counts match", "166 itemsets, 53 rules" in crosswalk_csv.iloc[8].core_numbers)
check("Apriori 0.08 counts match", f"{int(aux.loc[aux.min_support == 0.08, 'frequent_itemsets'].iloc[0])} itemsets, {int(aux.loc[aux.min_support == 0.08, 'rules_after_lift_filter'].iloc[0])} rules" in crosswalk_csv.iloc[8].core_numbers)

print("\nOverall:", "ALL CHECKS PASSED" if all(item[1] for item in checks) else "FAILED")
if not all(item[1] for item in checks):
    raise SystemExit(1)
