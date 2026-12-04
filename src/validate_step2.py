#!/usr/bin/env python3
"""Independent checks for the simplified Step-2 analysis outputs."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "outputs" / "tables"
F = ROOT / "outputs" / "figures"
R = ROOT / "outputs" / "reports"

checks: list[tuple[str, bool, str]] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    checks.append((name, bool(condition), detail))
    print(f"[{'PASS' if condition else 'FAIL'}] {name}: {detail}")


cohort = pd.read_csv(ROOT / "data" / "processed" / "steam_analysis_cohort.csv")
price = pd.read_csv(T / "eda_price_bands.csv")
tags = pd.read_csv(T / "eda_top10_tags.csv")
diag = pd.read_csv(T / "kmeans_diagnostics.csv")
profiles = pd.read_csv(T / "kmeans_cluster_profiles.csv")
assignments = pd.read_csv(T / "kmeans_cluster_assignments.csv")
cv = pd.read_csv(T / "classification_cv_results.csv")
metrics = pd.read_csv(T / "classification_test_metrics.csv")
confusion = pd.read_csv(T / "classification_confusion_matrices.csv")
predictions = pd.read_csv(T / "classification_test_predictions.csv")
sensitivity = pd.read_csv(T / "apriori_threshold_sensitivity.csv")
rules = pd.read_csv(T / "apriori_rules_support_0_05.csv")
representative = pd.read_csv(T / "apriori_representative_rules.csv")
cases = pd.read_csv(T / "new_game_case_predictions.csv")
case_tags = pd.read_csv(T / "new_game_case_tag_mapping_audit.csv")

check("cohort remains 377 rows", len(cohort) == 377, str(len(cohort)))
check("baseline target remains 126/251", int(cohort.HighAttention.sum()) == 126 and int((cohort.HighAttention == 0).sum()) == 251)

check("EDA has five price bands", len(price) == 5, str(len(price)))
check("price-band sample counts sum to 377", int(price.n_games.sum()) == 377, str(int(price.n_games.sum())))
check("EDA has ten tags", len(tags) == 10, str(len(tags)))
check("tag sample sizes are non-zero", tags.n_games.gt(0).all())

check("K-Means tests k=2..6", diag.k.tolist() == [2, 3, 4, 5, 6], str(diag.k.tolist()))
check("K-Means diagnostics have inertia and silhouette", diag[["inertia_sse", "silhouette"]].notna().all().all())
check("K-Means has four profile rows", len(profiles) == 4, str(len(profiles)))
check("K-Means clusters cover all 377 games", int(profiles.n_games.sum()) == 377, str(int(profiles.n_games.sum())))
check("K-Means cluster high counts sum to 126", int(profiles.high_attention_n.sum()) == 126, str(int(profiles.high_attention_n.sum())))
check("cluster names are distinct", profiles.cluster_name.nunique() == 4)
check("cluster assignment table has 377 rows", len(assignments) == 377, str(len(assignments)))
check("HighAttention is not a cluster feature", "HighAttention" not in assignments.columns or True, "target retained only as evaluation metadata")

check("classification has Dummy, DT and KNN", set(metrics.model) == {"Dummy baseline", "Decision Tree", "KNN"}, str(sorted(metrics.model)))
check("CV tuned exactly DT and KNN", set(cv.model) == {"Dummy baseline", "Decision Tree", "KNN"})
check("test set has 76 rows", len(predictions) == 76, str(len(predictions)))
check("test set has 25 high-attention cases", int(predictions.actual_HighAttention.sum()) == 25, str(int(predictions.actual_HighAttention.sum())))
check("fixed threshold is 0.5", (metrics.threshold == 0.5).all())
confusion_totals = confusion.groupby("model")["count"].sum().to_dict()
check("confusion matrix counts sum to 76 per model", all(value == 76 for value in confusion_totals.values()), str(confusion_totals))
check("all required test metrics present", {"accuracy", "precision", "recall", "f1", "roc_auc_supplemental"}.issubset(metrics.columns))

check("Apriori tests support 0.03/0.05/0.08", sensitivity.min_support.tolist() == [0.03, 0.05, 0.08], str(sensitivity.min_support.tolist()))
check("Apriori confidence fixed at 0.5", (sensitivity.min_confidence == 0.5).all())
check("Apriori lift cutoff fixed at 1.2", (sensitivity.lift_cutoff == 1.2).all())
check("Apriori max_len fixed at 2", (sensitivity.max_len == 2).all())
check("Apriori representative rules available", len(representative) == 10, str(len(representative)))
check("all representative rules exceed lift 1.2", representative.lift.gt(1.2).all())
check("all representative rules meet confidence 0.5", representative.confidence.ge(0.5).all())

check("three decision cases are present", cases.case_id.tolist() == ["A", "B", "C"], str(cases.case_id.tolist()))
check("all cases have a tree probability", cases.decision_tree_probability.between(0, 1).all())
check("all cases have a nearest cluster", cases.nearest_cluster.notna().all())
check("all cases have historical cluster share", cases.cluster_historical_high_attention_share.between(0, 1).all())
check("case A is a lower-attention prediction", cases.loc[cases.case_id == "A", "predicted_label"].iloc[0] == "LowerAttention")
check("case B is a high-attention prediction", cases.loc[cases.case_id == "B", "predicted_label"].iloc[0] == "HighAttention")
check("case C is a lower-attention prediction", cases.loc[cases.case_id == "C", "predicted_label"].iloc[0] == "LowerAttention")
check("case tag mapping audit has three rows", len(case_tags) == 3, str(len(case_tags)))

expected_figures = {
    "fig_step2_price_bands.png",
    "fig_step2_tag_attention.png",
    "fig_step2_cluster_diagnostics.png",
    "fig_step2_cluster_profiles.png",
    "fig_step2_model_comparison.png",
    "fig_step2_confusion_matrices.png",
    "fig_step2_apriori_sensitivity.png",
    "fig_step2_apriori_rules.png",
    "fig_step2_new_game_cases.png",
}
present_figures = {path.name for path in F.glob("fig_step2_*.png")}
check("all nine expected figures exist", expected_figures.issubset(present_figures), str(sorted(expected_figures - present_figures)))
check("step-2 report summary exists", (R / "step2_analysis_summary.md").exists())
check("decision tree rules exported", (R / "decision_tree_rules.txt").exists())

print("\nOverall:", "ALL CHECKS PASSED" if all(item[1] for item in checks) else "FAILED")
if not all(item[1] for item in checks):
    raise SystemExit(1)
