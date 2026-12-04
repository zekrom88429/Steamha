# CDS3004 Steam Project — Step 2

## Run

```bash
cd /Users/lindaiyu/Desktop/steam
python src/analysis.py
python src/validate_step2.py
python src/build_step2_workbook.py
```

In this environment, `python` resolves to Anaconda Python, which has the
required `pandas`, `scikit-learn`, `scipy`, `mlxtend`, `matplotlib`, and
`openpyxl` packages.

## Scope

The analysis uses the frozen 377-row Step-1 cohort and deliberately includes
only:

- K-Means clustering
- Decision Tree classification
- KNN classification
- Apriori association rules
- Three hypothetical new-game decision cases

It does **not** use SVM, Random Forest, nested CV, repeated CV, PR-AUC, Ward
clustering, or PCA.

## Key design controls

- K-Means uses Top-10 binary tags plus `Primary_Genre` one-hot encoding.
  `HighAttention` is never passed to K-Means.
- Classification uses an 80/20 stratified split with `random_state=42`.
- Hyperparameters are tuned only on the training set with 5-fold stratified CV.
- The classification threshold is fixed at 0.50.
- KNN receives median imputation and standardisation inside its Pipeline.
- The Decision Tree receives no standardisation.
- Apriori uses complete tag sets plus `Genre=...`; support is tested at
  0.03, 0.05, and 0.08 with confidence >= 0.50, lift > 1.20, and max_len = 2.

## Main outputs

### Tables
- `outputs/tables/eda_price_bands.csv`
- `outputs/tables/eda_top10_tags.csv`
- `outputs/tables/kmeans_diagnostics.csv`
- `outputs/tables/kmeans_cluster_profiles.csv`
- `outputs/tables/kmeans_cluster_assignments.csv`
- `outputs/tables/classification_cv_results.csv`
- `outputs/tables/classification_test_metrics.csv`
- `outputs/tables/classification_confusion_matrices.csv`
- `outputs/tables/classification_test_predictions.csv`
- `outputs/tables/apriori_threshold_sensitivity.csv`
- `outputs/tables/apriori_rules_support_0_05.csv`
- `outputs/tables/apriori_representative_rules.csv`
- `outputs/tables/new_game_case_predictions.csv`
- `outputs/tables/new_game_case_tag_mapping_audit.csv`
- `outputs/tables/step2_all_tables.xlsx`

### Figures
- `outputs/figures/fig_step2_price_bands.png`
- `outputs/figures/fig_step2_tag_attention.png`
- `outputs/figures/fig_step2_cluster_diagnostics.png`
- `outputs/figures/fig_step2_cluster_profiles.png`
- `outputs/figures/fig_step2_model_comparison.png`
- `outputs/figures/fig_step2_confusion_matrices.png`
- `outputs/figures/fig_step2_apriori_sensitivity.png`
- `outputs/figures/fig_step2_apriori_rules.png`
- `outputs/figures/fig_step2_new_game_cases.png`

### Reports and logs
- `outputs/reports/step2_analysis_summary.md`
- `outputs/reports/decision_tree_rules.txt`
- `outputs/logs/step2_analysis_run.log`
- `outputs/logs/step2_validation.log`

## Important interpretation boundary

This is a head-market study, not a market-wide hit predictor. Price and
discount are snapshot associations, clusters are exploratory personas, and
association rules describe co-occurrence rather than causation.
