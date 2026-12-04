#!/usr/bin/env python3
"""Package the Step-3 figure crosswalk and inventory into one Excel workbook."""

from pathlib import Path
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "outputs" / "tables"
OUT = T / "step3_figures_and_numbers.xlsx"

crosswalk = pd.read_csv(T / "step3_figure_numeric_crosswalk.csv")
inventory = pd.read_csv(T / "step3_figure_inventory.csv")
caption_rows = []
captions = {
    "Figure 3.1": "Cleaning ledger from 1,000 raw records to 377 paid games, with separate audits for free-to-play and future-dated records.",
    "Figure 3.2": "Within-year HighAttention definition, showing review distributions, yearly 66.7th-percentile thresholds, and class counts.",
    "Figure 3.3": "HighAttention shares by price band and by the Top-10 most frequent tags, compared with the 33.4% overall baseline.",
    "Figure 3.4": "K-Means k=4 content personas: Top-10 tag prevalence and observed HighAttention share. Clusters do not use the target.",
    "Figure 3.5": "Held-out classification metrics and training-only 5-fold CV F1 for Dummy, Decision Tree, and KNN.",
    "Figure 3.6": "Decision Tree confusion matrix on the untouched 76-game test set.",
    "Figure 3.7": "Simplified Decision Tree rule regions with training counts and observed HighAttention rates.",
    "Figure 3.8": "Top Apriori rules by lift at min_support=0.05.",
    "Figure 3.9": "Apriori threshold sensitivity for frequent itemsets and post-filter rule counts.",
}
for row in crosswalk.itertuples(index=False):
    caption_rows.append(
        {
            "figure_id": row.figure_id,
            "figure_file": row.figure_file,
            "recommended_caption": captions[row.figure_id],
            "source_tables": row.source_tables,
        }
    )
caption_table = pd.DataFrame(caption_rows)

with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
    crosswalk.to_excel(writer, sheet_name="Figure and Numbers", index=False)
    caption_table.to_excel(writer, sheet_name="Caption Bank", index=False)
    inventory.to_excel(writer, sheet_name="File Inventory", index=False)

    workbook = writer.book
    header_fill = PatternFill("solid", fgColor="173F5F")
    header_font = Font(color="FFFFFF", bold=True)
    alternate_fill = PatternFill("solid", fgColor="EAF1F8")
    for worksheet in workbook.worksheets:
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        worksheet.row_dimensions[1].height = 30
        for column_idx, column in enumerate(worksheet.columns, start=1):
            max_length = min(max(len(str(cell.value or "")) for cell in column) + 2, 60)
            worksheet.column_dimensions[get_column_letter(column_idx)].width = max(14, max_length)
        for row_idx in range(2, worksheet.max_row + 1):
            if row_idx % 2 == 0:
                for cell in worksheet[row_idx]:
                    cell.fill = alternate_fill
            for cell in worksheet[row_idx]:
                cell.alignment = Alignment(vertical="top", wrap_text=True)

print(f"Saved workbook: {OUT}")
print("Sheets: Figure and Numbers, Caption Bank, File Inventory")
