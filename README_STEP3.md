# CDS3004 Steam Project — Step 3

## Run

```bash
cd /Users/lindaiyu/Desktop/steam
python src/figures.py
python src/validate_step3.py
python src/build_step3_workbook.py
```

## Deliverables

### Nine core figures

| ID | File | Use |
|---|---|---|
| 3.1 | `outputs/figures/fig_step3_01_cleaning_pipeline.png` | Data cleaning and audit |
| 3.2 | `outputs/figures/fig_step3_02_target_thresholds_distributions.png` | Target definition and yearly thresholds |
| 3.3 | `outputs/figures/fig_step3_03_price_and_tag_attention.png` | Price and tag EDA |
| 3.4 | `outputs/figures/fig_step3_04_kmeans_profiles_attention.png` | K-Means personas and attention |
| 3.5 | `outputs/figures/fig_step3_05_model_metrics.png` | Model comparison and CV |
| 3.6 | `outputs/figures/fig_step3_06_decision_tree_confusion_matrix.png` | Decision Tree errors |
| 3.7 | `outputs/figures/fig_step3_07_simplified_tree_rules.png` | Simplified tree rules |
| 3.8 | `outputs/figures/fig_step3_08_apriori_high_lift_rules.png` | High-lift association rules |
| 3.9 | `outputs/figures/fig_step3_09_apriori_threshold_sensitivity.png` | Support sensitivity |

All figures are PNG, at least 1674 × 1282 px, and include labelled axes,
units, sample-size annotations, and a source footer.

### Figure-to-number crosswalk

- `outputs/tables/step3_figure_numeric_crosswalk.csv`
- `outputs/tables/step3_figure_numeric_crosswalk.md` (in reports folder)
- `outputs/tables/step3_figures_and_numbers.xlsx`
  - Sheet 1: Figure and Numbers
  - Sheet 2: Caption Bank
  - Sheet 3: File Inventory

### Logs

- `outputs/logs/step3_figures_run.log`
- `outputs/logs/step3_validation.log`
- `outputs/logs/step3_workbook_build.log`

## Important design choice

Figure 3.5 plots Accuracy, Precision, Recall, and F1 on a percentage axis.
AUC is unitless, so it is reported as supplemental text below the chart rather
than mixed into the percentage bars.

## Provenance

The figure script reads the frozen 377-row cohort and the Step-2 result CSV
files. It does not refit models except for recovering the already-tuned
Decision Tree's exact thresholds and training-region counts for Figure 3.7.
