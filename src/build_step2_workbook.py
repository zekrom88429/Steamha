#!/usr/bin/env python3
"""Build a single formatted Excel workbook from the Step-2 result tables."""

from pathlib import Path
import json
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "outputs" / "tables"
OUT = T / "step2_all_tables.xlsx"

sheets: list[tuple[str, pd.DataFrame]] = [
    ("EDA Price Bands", pd.read_csv(T / "eda_price_bands.csv")),
    ("EDA Top10 Tags", pd.read_csv(T / "eda_top10_tags.csv")),
    ("KMeans Diagnostics", pd.read_csv(T / "kmeans_diagnostics.csv")),
    ("Cluster Profiles", pd.read_csv(T / "kmeans_cluster_profiles.csv")),
    ("Cluster Assignments", pd.read_csv(T / "kmeans_cluster_assignments.csv")),
    ("CV Results", pd.read_csv(T / "classification_cv_results.csv")),
    ("Test Metrics", pd.read_csv(T / "classification_test_metrics.csv")),
    ("Confusion Matrices", pd.read_csv(T / "classification_confusion_matrices.csv")),
    ("Test Predictions", pd.read_csv(T / "classification_test_predictions.csv")),
    ("Apriori Sensitivity", pd.read_csv(T / "apriori_threshold_sensitivity.csv")),
    ("Apriori Rules 0.05", pd.read_csv(T / "apriori_rules_support_0_05.csv")),
    ("Representative Rules", pd.read_csv(T / "apriori_representative_rules.csv")),
    ("New Game Cases", pd.read_csv(T / "new_game_case_predictions.csv")),
    ("Case Tag Audit", pd.read_csv(T / "new_game_case_tag_mapping_audit.csv")),
]

summary = pd.DataFrame(
    [
        ("Sample rows", 377),
        ("HighAttention", 126),
        ("LowerAttention", 251),
        ("Baseline share", 126 / 377),
        ("Train rows", 301),
        ("Test rows", 76),
        ("Classification threshold", 0.50),
        ("K-Means chosen k", 4),
        ("Apriori support values", "0.03, 0.05, 0.08"),
        ("Apriori confidence", 0.50),
        ("Apriori lift cutoff", 1.20),
        ("Apriori max_len", 2),
        ("Case A prediction", "LowerAttention / nearest cluster high share"),
        ("Case B prediction", "HighAttention"),
        ("Case C prediction", "LowerAttention"),
    ],
    columns=["item", "value"],
)

with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Overview", index=False)
    for sheet_name, frame in sheets:
        frame.to_excel(writer, sheet_name=sheet_name, index=False)

    workbook = writer.book
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    alt_fill = PatternFill("solid", fgColor="EAF1F8")
    percent_terms = ("share", "rate", "confidence", "support", "probability", "accuracy", "precision", "recall", "f1", "delta", "baseline")

    for worksheet in workbook.worksheets:
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        worksheet.row_dimensions[1].height = 32

        for column_idx, column_cells in enumerate(worksheet.columns, start=1):
            values = [str(cell.value) if cell.value is not None else "" for cell in column_cells]
            max_len = min(max(len(value) for value in values) + 2, 52)
            worksheet.column_dimensions[get_column_letter(column_idx)].width = max(11, max_len)

        headers = [cell.value for cell in worksheet[1]]
        for row_idx in range(2, worksheet.max_row + 1):
            if row_idx % 2 == 0:
                for cell in worksheet[row_idx]:
                    cell.fill = alt_fill
            for col_idx, header in enumerate(headers, start=1):
                cell = worksheet.cell(row=row_idx, column=col_idx)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if header and any(term in str(header).lower() for term in percent_terms):
                    if isinstance(cell.value, (int, float)):
                        cell.number_format = "0.0%"

print(f"Saved workbook: {OUT}")
print(f"Sheets: {', '.join(['Overview'] + [name for name, _ in sheets])}")
