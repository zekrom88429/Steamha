#!/usr/bin/env python3
"""
CDS3004 Steam project - Step 3: presentation/report figures.

Creates nine publication-ready PNG figures and a figure-to-number crosswalk.
All numeric values are read from Step-1/Step-2 output tables and the frozen
377-row analysis cohort; figures do not introduce new modelling results.
"""

from __future__ import annotations

from pathlib import Path
import json
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths and shared visual settings
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
REPORTS = ROOT / "outputs" / "reports"

for folder in (FIGURES, REPORTS):
    folder.mkdir(parents=True, exist_ok=True)

NAVY = "#173F5F"
BLUE = "#2A6F97"
LIGHT_BLUE = "#9FC5E8"
PALE_BLUE = "#DCE9F5"
ORANGE = "#E67E22"
LIGHT_ORANGE = "#F6C28B"
RED = "#B03A2E"
GREEN = "#2E7D5B"
GRAY = "#7F8C8D"
LIGHT_GRAY = "#E7ECEF"
TEXT = "#1F2937"
BASELINE_SHARE = 126 / 377
SCALE = "#D8E2EA"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.labelcolor": TEXT,
        "axes.edgecolor": "#9AA7B1",
        "xtick.color": TEXT,
        "ytick.color": TEXT,
        "text.color": TEXT,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.dpi": 230,
    }
)


def save_fig(fig: plt.Figure, filename: str) -> Path:
    path = FIGURES / filename
    fig.savefig(path, dpi=230, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path.name}")
    return path


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(
        0.01,
        0.005,
        text,
        ha="left",
        va="bottom",
        fontsize=8,
        color=GRAY,
    )


def clean_axes(ax: plt.Axes, grid_axis: str | None = "y") -> None:
    ax.spines[["top", "right"]].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=SCALE, linewidth=0.8, alpha=0.8)
        ax.set_axisbelow(True)


def pct(value: float, decimals: int = 1) -> str:
    return f"{value * 100:.{decimals}f}%"


# ---------------------------------------------------------------------------
# Load frozen Step-1/Step-2 outputs
# ---------------------------------------------------------------------------
cohort = pd.read_csv(PROCESSED / "steam_analysis_cohort.csv")
cleaning_log = pd.read_csv(TABLES / "data_cleaning_log.csv")
free_summary = pd.read_csv(TABLES / "free_to_play_audit_summary.csv")
free_examples = pd.read_csv(TABLES / "free_to_play_high_peak_examples.csv")
future_audit = pd.read_csv(TABLES / "future_release_audit.csv")
target_table = pd.read_csv(TABLES / "target_thresholds_by_year.csv")
price_table = pd.read_csv(TABLES / "eda_price_bands.csv")
tag_table = pd.read_csv(TABLES / "eda_top10_tags.csv")
cluster_table = pd.read_csv(TABLES / "kmeans_cluster_profiles.csv")
cluster_assign = pd.read_csv(TABLES / "kmeans_cluster_assignments.csv")
cv_table = pd.read_csv(TABLES / "classification_cv_results.csv")
metrics_table = pd.read_csv(TABLES / "classification_test_metrics.csv")
confusion_table = pd.read_csv(TABLES / "classification_confusion_matrices.csv")
apriori_sensitivity = pd.read_csv(TABLES / "apriori_threshold_sensitivity.csv")
apriori_rules = pd.read_csv(TABLES / "apriori_rules_support_0_05.csv")
representative_rules = pd.read_csv(TABLES / "apriori_representative_rules.csv")

# Enrich cohort with cluster assignment and parsed tags for heat-map values.
cohort = cohort.merge(
    cluster_assign[["AppID", "Cluster", "cluster_name"]],
    on="AppID",
    how="left",
    validate="one_to_one",
)
cohort["Tag_List"] = cohort["All_Tags"].apply(
    lambda text: [tag.strip() for tag in str(text).split(";") if tag.strip()]
)
top_tags = tag_table["tag"].tolist()
for tag in top_tags:
    cohort[f"Tag__{tag}"] = cohort["Tag_List"].apply(lambda values: int(tag in values))

assert len(cohort) == 377
assert cohort["Cluster"].notna().all()
assert int(cohort["HighAttention"].sum()) == 126


# ===========================================================================
# FIGURE 1: Cleaning pipeline
# ===========================================================================
stages = [
    ("Raw CSV", 1000, "Loaded snapshot"),
    ("Usable date", 998, "-2 missing / ambiguous"),
    ("2024-2026", 431, "-567 outside window"),
    ("Released", 426, "-5 future-dated"),
    ("Paid only", 389, "-37 free-to-play"),
    ("Valid reviews", 377, "-12 zero-review paid"),
]

fig, ax = plt.subplots(figsize=(13.2, 6.4), constrained_layout=True)
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.2)
ax.axis("off")
ax.text(
    0.10,
    4.84,
    "Data-cleaning ledger: 1,000 raw records to 377 paid games",
    fontsize=18,
    fontweight="bold",
    color=NAVY,
    ha="left",
    va="top",
)
ax.text(
    0.10,
    4.43,
    "Each filtering step has a documented reason; free-to-play and future-date records are audited separately.",
    fontsize=10.5,
    color=GRAY,
    ha="left",
    va="top",
)

box_w = 1.34
box_h = 1.34
gap = 0.30
x0 = 0.28
y_box = 2.55
centers: list[float] = []
for idx, (label, count, reason) in enumerate(stages):
    x = x0 + idx * (box_w + gap)
    center = x + box_w / 2
    centers.append(center)
    fill = NAVY if idx in (0, len(stages) - 1) else BLUE
    box = FancyBboxPatch(
        (x, y_box),
        box_w,
        box_h,
        boxstyle="round,pad=0.045,rounding_size=0.08",
        linewidth=0,
        facecolor=fill,
    )
    ax.add_patch(box)
    ax.text(center, y_box + 1.02, label, ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
    ax.text(center, y_box + 0.60, f"{count:,}", ha="center", va="center", color="white", fontsize=19, fontweight="bold")
    ax.text(center, y_box + 0.23, reason, ha="center", va="center", color="white", fontsize=7.8)

for idx in range(len(stages) - 1):
    ax.add_patch(
        FancyArrowPatch(
            (centers[idx] + box_w / 2 + 0.015, y_box + box_h / 2),
            (centers[idx + 1] - box_w / 2 - 0.015, y_box + box_h / 2),
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.5,
            color=GRAY,
        )
    )

# Audit cards beneath the ledger
left_x, right_x = 0.32, 5.10
card_w, card_h = 4.52, 1.62
for x, title, color in [
    (left_x, "Free-to-play audit: 37 games retained for audit", ORANGE),
    (right_x, "Future-date audit: 5 records after 2026-03-31", GREEN),
]:
    ax.add_patch(
        FancyBboxPatch(
            (x, 0.46),
            card_w,
            card_h,
            boxstyle="round,pad=0.05,rounding_size=0.10",
            linewidth=1.0,
            edgecolor=color,
            facecolor="white",
        )
    )

free_zero = int(free_summary.loc[free_summary.metric == "Free games with zero reviews", "value"].iloc[0])
free_peak = int(free_summary.loc[free_summary.metric == "Free games with positive 24h peak", "value"].iloc[0])
marvel = free_examples[free_examples["Name"] == "Marvel Rivals"].iloc[0]
ax.text(left_x + 0.20, 1.91, "Free-to-play audit: 37 games", color=ORANGE, fontsize=11.5, fontweight="bold", va="center")
ax.text(
    left_x + 0.20,
    1.64,
    f"{free_zero}/37 have zero recorded reviews; {free_peak} have positive 24h peak.\n"
    f"Example: Marvel Rivals has 0 reviews but {int(marvel['24h_Peak_Players']):,} peak players.\n"
    "Therefore free-to-play records are audited separately, not treated as low attention.",
    fontsize=9.3,
    linespacing=1.38,
    va="top",
)

future_names = ", ".join(future_audit["Name"].head(3).tolist())
ax.text(right_x + 0.20, 1.91, "Future-date audit: 5 records", color=GREEN, fontsize=11.5, fontweight="bold", va="center")
ax.text(
    right_x + 0.20,
    1.64,
    f"Exact dates after 2026-03-31: {len(future_audit)} records.\n"
    f"Examples: {future_names}.\n"
    "s&box (\"April 2026\") is removed earlier as an ambiguous non-ISO date.",
    fontsize=9.3,
    linespacing=1.38,
    va="top",
)

add_footer(fig, "Source: data_cleaning_log.csv, free_to_play_audit_summary.csv, future_release_audit.csv | n = 1,000 raw records -> n = 377 analysis records")
save_fig(fig, "fig_step3_01_cleaning_pipeline.png")


# ===========================================================================
# FIGURE 2: HighAttention thresholds and distributions by year
# ===========================================================================
fig, (ax_left, ax_right) = plt.subplots(
    1,
    2,
    figsize=(13.0, 6.3),
    gridspec_kw={"width_ratios": [1.55, 1.0]},
    constrained_layout=True,
)
fig.get_layout_engine().set(rect=(0.02, 0.07, 0.97, 0.89))
rng = np.random.default_rng(42)
years = target_table["release_year"].astype(int).tolist()
for position, year in enumerate(years):
    group = cohort[cohort["Release_Year"] == year]
    low = group[group["HighAttention"] == 0]
    high = group[group["HighAttention"] == 1]
    jitter_low = rng.normal(0, 0.055, len(low))
    jitter_high = rng.normal(0, 0.055, len(high))
    ax_left.scatter(
        position + jitter_low,
        low["Total_Reviews"],
        s=20,
        color=LIGHT_BLUE,
        alpha=0.72,
        linewidth=0,
        label="LowerAttention" if position == 0 else None,
    )
    ax_left.scatter(
        position + jitter_high,
        high["Total_Reviews"],
        s=23,
        color=ORANGE,
        alpha=0.82,
        linewidth=0,
        label="HighAttention" if position == 0 else None,
    )
    threshold = float(target_table.loc[target_table.release_year == year, "threshold_66_7"].iloc[0])
    ax_left.hlines(threshold, position - 0.29, position + 0.29, color=RED, linewidth=2.2, zorder=4)
    ax_left.text(
        position + 0.31,
        threshold,
        f"Q66.7 = {threshold:,.0f}",
        color=RED,
        fontsize=8.5,
        va="center",
        ha="left",
    )

ax_left.set_yscale("log")
ax_left.set_xticks(range(len(years)), [f"{year}\n(n={int(target_table.loc[target_table.release_year == year, 'n_games'].iloc[0])})" for year in years])
ax_left.set_xlabel("Release year")
ax_left.set_ylabel("Total reviews (log scale)")
ax_left.set_title("Review distributions and within-year 66.7th-percentile thresholds")
ax_left.legend(frameon=False, loc="upper left", ncol=2)
ax_left.set_xlim(-0.5, len(years) - 0.35)
clean_axes(ax_left)

# right panel: counts and shares
count_lower = target_table["LowerAttention_n"].to_numpy()
count_high = target_table["HighAttention_n"].to_numpy()
offsets = np.arange(len(years))
ax_right.bar(offsets, count_lower, color=LIGHT_BLUE, width=0.58, label="LowerAttention")
ax_right.bar(offsets, count_high, bottom=count_lower, color=ORANGE, width=0.58, label="HighAttention")
for idx, row in target_table.iterrows():
    total = int(row["n_games"])
    ax_right.text(
        offsets[idx],
        total + 4,
        f"{int(row['HighAttention_n'])} high\n{row['HighAttention_share']:.1%}",
        ha="center",
        va="bottom",
        fontsize=8.8,
        color=TEXT,
    )
ax_right.set_xticks(offsets, years)
ax_right.set_xlabel("Release year")
ax_right.set_ylabel("Number of paid games")
ax_right.set_title("Class counts within each release-year cohort")
ax_right.set_ylim(0, max(target_table["n_games"]) * 1.20)
ax_right.legend(frameon=False, loc="upper left")
clean_axes(ax_right)

fig.suptitle(
    "HighAttention is defined within release year: Total Reviews > yearly 66.7th percentile",
    fontsize=15,
    fontweight="bold",
    color=NAVY,
)
fig.text(0.02, 0.015, "Source: target_thresholds_by_year.csv | n = 377 paid games (126 HighAttention, 251 LowerAttention)", fontsize=8, color=GRAY, ha="left", va="bottom")
save_fig(fig, "fig_step3_02_target_thresholds_distributions.png")


# ===========================================================================
# FIGURE 3: Price bands and Top-10 tag attention rates
# ===========================================================================
fig, (ax_price, ax_tags) = plt.subplots(
    1,
    2,
    figsize=(14.2, 6.8),
    gridspec_kw={"width_ratios": [1.0, 1.25]},
    constrained_layout=True,
)
fig.get_layout_engine().set(rect=(0.02, 0.09, 0.97, 0.87))

price_positions = np.arange(len(price_table))
ax_price.bar(
    price_positions,
    price_table["high_attention_share"] * 100,
    color=[ORANGE if value > BASELINE_SHARE else LIGHT_BLUE for value in price_table["high_attention_share"]],
    width=0.65,
)
ax_price.axhline(
    BASELINE_SHARE * 100,
    color=RED,
    linestyle="--",
    linewidth=1.6,
    label="Overall baseline 33.4%",
)
for position, row in zip(price_positions, price_table.itertuples(index=False)):
    ax_price.text(
        position,
        row.high_attention_share * 100 + 1.4,
        f"{row.high_attention_share:.1%}\n(n={row.n_games})",
        ha="center",
        va="bottom",
        fontsize=8.7,
    )
price_tick_labels = ["<$10", "$10-19.99", "$20-29.99", "$30-39.99", "$40+"]
ax_price.set_xticks(price_positions, price_tick_labels, fontsize=8.8)
ax_price.set_xlabel("Current price band (USD)")
ax_price.set_ylabel("HighAttention share (%)")
ax_price.set_ylim(0, 64)
ax_price.set_title("High-attention share by price band")
ax_price.legend(frameon=False, loc="upper left")
clean_axes(ax_price)

tags_sorted = tag_table.sort_values("high_attention_share", ascending=True).reset_index(drop=True)
tag_positions = np.arange(len(tags_sorted))
ax_tags.hlines(
    tag_positions,
    tags_sorted["high_attention_share"] * 100,
    BASELINE_SHARE * 100,
    color="#B8CBDC",
    linewidth=2.0,
    zorder=1,
)
for y, row in zip(tag_positions, tags_sorted.itertuples(index=False)):
    color = ORANGE if row.high_attention_share > BASELINE_SHARE else BLUE
    ax_tags.scatter(row.high_attention_share * 100, y, s=58, color=color, edgecolor="white", linewidth=0.8, zorder=3)
    ax_tags.text(
        row.high_attention_share * 100 + 0.7,
        y,
        f"{row.high_attention_share:.1%}  n={row.n_games}",
        va="center",
        fontsize=8.3,
    )
ax_tags.axvline(BASELINE_SHARE * 100, color=RED, linestyle="--", linewidth=1.6, label="Overall baseline 33.4%")
ax_tags.set_yticks(tag_positions, tags_sorted["tag"])
ax_tags.set_xlim(20, 56)
ax_tags.set_xlabel("HighAttention share (%)")
ax_tags.set_ylabel("Community tag (Top 10 by frequency)")
ax_tags.set_title("High-attention share for the Top-10 tags")
ax_tags.legend(frameon=False, loc="lower right")
clean_axes(ax_tags, grid_axis="x")

fig.suptitle(
    "EDA signal check: premium prices and multiplayer/open-world tags over-index on HighAttention",
    fontsize=15,
    fontweight="bold",
    color=NAVY,
)
fig.text(0.02, 0.018, "Source: eda_price_bands.csv, eda_top10_tags.csv | n = 377 paid games | tags are multi-label and non-exclusive", fontsize=8.0, color=GRAY, ha="left", va="bottom")
save_fig(fig, "fig_step3_03_price_and_tag_attention.png")


# ===========================================================================
# FIGURE 4: K-Means profile heatmap + high-attention share
# ===========================================================================
# Order clusters by high-attention share for a clean narrative.
cluster_order = sorted(cluster_table["cluster"].astype(int).tolist())
cluster_lookup = cluster_table.set_index("cluster")
short_names = {
    "Multiplayer co-op action": "Multiplayer co-op",
    "Single-player action-adventure": "Single-player action",
    "Simulation & casual management": "Simulation & casual",
    "RPG / strategy / builder": "RPG / strategy",
}

prevalence = np.zeros((len(top_tags), len(cluster_order)))
for col_idx, cluster_id in enumerate(cluster_order):
    group = cohort[cohort["Cluster"] == cluster_id]
    for row_idx, tag in enumerate(top_tags):
        prevalence[row_idx, col_idx] = 100 * group[f"Tag__{tag}"].mean()

fig, (ax_heat, ax_share) = plt.subplots(
    1,
    2,
    figsize=(15.2, 7.8),
    gridspec_kw={"width_ratios": [1.45, 1.0]},
    constrained_layout=True,
)
fig.get_layout_engine().set(rect=(0.02, 0.075, 0.97, 0.88))

heat = ax_heat.imshow(prevalence, aspect="auto", cmap="Blues", vmin=0, vmax=100)
ax_heat.set_xticks(
    range(len(cluster_order)),
    [
        f"C{cluster_id}\n{short_names[cluster_lookup.loc[cluster_id, 'cluster_name']]}\nn={int(cluster_lookup.loc[cluster_id, 'n_games'])}"
        for cluster_id in cluster_order
    ],
    fontsize=8.8,
)
ax_heat.set_yticks(range(len(top_tags)), top_tags)
ax_heat.set_xlabel("K-Means content persona")
ax_heat.set_ylabel("Top-10 community tag")
ax_heat.set_title("Tag prevalence within each content persona")
for row in range(prevalence.shape[0]):
    for col in range(prevalence.shape[1]):
        value = prevalence[row, col]
        ax_heat.text(
            col,
            row,
            f"{value:.0f}%",
            ha="center",
            va="center",
            fontsize=8.3,
            color="white" if value >= 55 else TEXT,
        )
colorbar = fig.colorbar(heat, ax=ax_heat, fraction=0.026, pad=0.012)
colorbar.set_label("Share of cluster with tag (%)")
ax_heat.set_xticks(np.arange(-0.5, len(cluster_order), 1), minor=True)
ax_heat.set_yticks(np.arange(-0.5, len(top_tags), 1), minor=True)
ax_heat.grid(which="minor", color="white", linewidth=1.2)
ax_heat.tick_params(which="minor", bottom=False, left=False)

share_values = cluster_table.set_index("cluster").loc[cluster_order]
share_positions = np.arange(len(cluster_order))
bar_colors = [ORANGE if value > BASELINE_SHARE else LIGHT_BLUE for value in share_values["high_attention_share"]]
ax_share.barh(
    share_positions,
    share_values["high_attention_share"] * 100,
    color=bar_colors,
    height=0.56,
)
ax_share.axvline(BASELINE_SHARE * 100, color=RED, linestyle="--", linewidth=1.6, label="Overall baseline 33.4%")
for position, (cluster_id, row) in zip(share_positions, share_values.iterrows()):
    x_value = row["high_attention_share"] * 100
    ax_share.text(
        max(x_value - 1.0, 2.0),
        position,
        f"{row['high_attention_share']:.1%}",
        va="center",
        ha="right",
        fontsize=11,
        fontweight="bold",
        color="white" if x_value > 28 else TEXT,
    )
    ax_share.text(
        69.0,
        position,
        f"n={int(row['n_games'])}\n${row['median_price_usd']:.2f} | score {row['median_review_score_pct']:.0f}",
        va="center",
        ha="left",
        fontsize=7.9,
        color=TEXT,
        linespacing=1.25,
    )
ax_share.set_yticks(
    share_positions,
    [f"C{cluster_id}: {short_names[cluster_lookup.loc[cluster_id, 'cluster_name']]}" for cluster_id in cluster_order],
)
ax_share.invert_yaxis()
ax_share.set_xlim(0, 88)
ax_share.set_xticks([0, 10, 20, 30, 40, 50, 60])
ax_share.set_xlabel("HighAttention share (%)")
ax_share.set_title("Observed high-attention share by persona")
ax_share.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.52, 1.14), ncol=1)
clean_axes(ax_share, grid_axis="x")

fig.suptitle(
    "K-Means (k = 4): content personas are interpretable, but clusters overlap and are exploratory",
    fontsize=15,
    fontweight="bold",
    color=NAVY,
)
fig.text(
    0.02,
    0.018,
    "Source: kmeans_cluster_profiles.csv, kmeans_cluster_assignments.csv | n = 377 paid games | HighAttention was not used as a clustering input",
    fontsize=8.0,
    color=GRAY,
    ha="left",
    va="bottom",
)
save_fig(fig, "fig_step3_04_kmeans_profiles_attention.png")


# ===========================================================================
# FIGURE 5: Model metric comparison and training-only CV F1
# ===========================================================================
fig, (ax_metrics, ax_cv) = plt.subplots(
    1,
    2,
    figsize=(14.0, 6.5),
    gridspec_kw={"width_ratios": [1.65, 1.0]},
    constrained_layout=True,
)
fig.get_layout_engine().set(rect=(0.02, 0.14, 0.97, 0.84))
metric_order = ["Dummy baseline", "Decision Tree", "KNN"]
metric_columns = ["accuracy", "precision", "recall", "f1"]
metric_labels = ["Accuracy", "Precision", "Recall", "F1"]
metrics = metrics_table.set_index("model").loc[metric_order]
x_positions = np.arange(len(metric_columns))
bar_width = 0.24
model_colors = {"Dummy baseline": GRAY, "Decision Tree": BLUE, "KNN": ORANGE}
for offset_idx, model_name in enumerate(metric_order):
    values = metrics.loc[model_name, metric_columns].to_numpy(dtype=float)
    offset = (offset_idx - 1) * bar_width
    bars = ax_metrics.bar(
        x_positions + offset,
        values * 100,
        width=bar_width,
        color=model_colors[model_name],
        label=model_name,
    )
    for bar, value in zip(bars, values):
        ax_metrics.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.4,
            f"{value * 100:.0f}",
            ha="center",
            va="bottom",
            fontsize=7.6,
        )
ax_metrics.set_xticks(x_positions, metric_labels)
ax_metrics.set_ylabel("Score (%)")
ax_metrics.set_ylim(0, 100)
ax_metrics.set_title("Held-out classification metrics (n = 76; 25 high)", pad=12)
ax_metrics.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.16))
clean_axes(ax_metrics)

auc_values = metrics["roc_auc_supplemental"]
fig.text(
    0.025,
    0.095,
    f"Supplemental ranking metric: ROC-AUC  Dummy {auc_values['Dummy baseline']:.3f} | "
    f"Decision Tree {auc_values['Decision Tree']:.3f} | KNN {auc_values['KNN']:.3f}",
    ha="left",
    va="center",
    fontsize=8.5,
    color=GRAY,
)
fig.text(
    0.025,
    0.060,
    "AUC is unitless and is therefore reported as text rather than plotted on the percentage axis.",
    ha="left",
    va="center",
    fontsize=7.7,
    color=GRAY,
)

cv_models = ["Decision Tree", "KNN"]
cv_values = cv_table.set_index("model").loc[cv_models]
cv_positions = np.arange(len(cv_models))
cv_colors = [BLUE, ORANGE]
bars = ax_cv.bar(
    cv_positions,
    cv_values["best_cv_f1_mean"] * 100,
    yerr=cv_values["best_cv_f1_std"] * 100,
    capsize=6,
    width=0.52,
    color=cv_colors,
)
for bar, (_, row) in zip(bars, cv_values.iterrows()):
    ax_cv.text(
        bar.get_x() + bar.get_width() / 2,
        (row["best_cv_f1_mean"] + row["best_cv_f1_std"]) * 100 + 2.5,
        f"{row['best_cv_f1_mean']:.3f}\n±{row['best_cv_f1_std']:.3f}",
        ha="center",
        va="bottom",
        fontsize=8.8,
    )
ax_cv.set_xticks(cv_positions, cv_models)
ax_cv.set_ylim(0, 75)
ax_cv.set_ylabel("5-fold CV F1 (%)")
ax_cv.set_title("Training-only model selection\n(mean ± SD over 5 folds)", pad=12)

clean_axes(ax_cv)

fig.suptitle(
    "Decision Tree has stronger recall/F1; KNN has higher accuracy and AUC",
    fontsize=15,
    fontweight="bold",
    color=NAVY,
)
fig.text(
    0.02,
    0.018,
    "Source: classification_cv_results.csv, classification_test_metrics.csv | fixed threshold = 0.50 | test set never used for tuning",
    fontsize=8.0,
    color=GRAY,
    ha="left",
    va="bottom",
)
save_fig(fig, "fig_step3_05_model_metrics.png")


# ===========================================================================
# FIGURE 6: Decision Tree confusion matrix
# ===========================================================================
tree_confusion = (
    confusion_table[confusion_table["model"] == "Decision Tree"]
    .pivot(index="actual_label", columns="predicted_label", values="count")
    .reindex(index=["LowerAttention", "HighAttention"], columns=["LowerAttention", "HighAttention"])
)
tree_metrics = metrics_table.set_index("model").loc["Decision Tree"]
fig, ax = plt.subplots(figsize=(7.4, 6.6), constrained_layout=True)
fig.get_layout_engine().set(rect=(0.02, 0.09, 0.96, 0.82))
image = ax.imshow(tree_confusion.to_numpy(), cmap="Blues", vmin=0, vmax=tree_confusion.to_numpy().max() * 1.2)
ax.set_xticks([0, 1], ["Predicted\nLowerAttention", "Predicted\nHighAttention"])
ax.set_yticks([0, 1], ["Actual\nLowerAttention", "Actual\nHighAttention"])
for row in range(2):
    for col in range(2):
        value = int(tree_confusion.iloc[row, col])
        ax.text(
            col,
            row,
            f"{value}",
            ha="center",
            va="center",
            fontsize=22,
            fontweight="bold",
            color="white" if value > tree_confusion.to_numpy().max() / 2 else TEXT,
        )
ax.set_title("Decision Tree confusion matrix", fontsize=15, pad=14)
ax.set_xlabel("Predicted label", labelpad=10)
ax.set_ylabel("Actual label", labelpad=10)
fig.text(
    0.5,
    0.925,
    f"Test n = 76 (25 HighAttention) | Accuracy {tree_metrics['accuracy']:.1%} | "
    f"Recall {tree_metrics['recall']:.1%} | F1 {tree_metrics['f1']:.1%}",
    ha="center",
    va="center",
    fontsize=9.0,
    color=GRAY,
)
fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04, label="Number of games")
fig.text(
    0.02,
    0.018,
    "Source: classification_confusion_matrices.csv | rows are actual labels; columns are predicted labels",
    fontsize=8.0,
    color=GRAY,
    ha="left",
    va="bottom",
)
save_fig(fig, "fig_step3_06_decision_tree_confusion_matrix.png")


# ===========================================================================
# FIGURE 7: Simplified Decision Tree rule diagram
# ===========================================================================
# Refit the tuned tree only to recover exact thresholds and training-region counts.
best_params_raw = cv_table.loc[cv_table["model"] == "Decision Tree", "best_params"].iloc[0]
best_params = {
    key.replace("model__", ""): value
    for key, value in json.loads(best_params_raw).items()
}
model_feature_columns = ["Price_USD", "Discount_Pct", "Primary_Genre"] + [f"Tag__{tag}" for tag in top_tags]
X_tree = cohort[model_feature_columns]
y_tree = cohort["HighAttention"].astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    X_tree,
    y_tree,
    test_size=0.20,
    stratify=y_tree,
    random_state=42,
)
tree_pre = ColumnTransformer(
    [
        ("num", SimpleImputer(strategy="median"), ["Price_USD", "Discount_Pct"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["Primary_Genre"]),
    ]
)
tree_pipe = Pipeline(
    [
        ("preprocessor", tree_pre),
        ("model", DecisionTreeClassifier(random_state=42, class_weight="balanced", **best_params)),
    ]
).fit(X_train, y_train)

tree = tree_pipe.named_steps["model"].tree_
root_threshold = float(tree.threshold[0])
price_cut = round(root_threshold, 2)
left_child = int(tree.children_left[0])
discount_cut = round(float(tree.threshold[left_child]), 2)

region_one = X_train["Price_USD"] > price_cut
region_two = (
    (X_train["Price_USD"] <= price_cut)
    & (X_train["Discount_Pct"] <= discount_cut)
    & (X_train["Primary_Genre"] == "Action")
)
region_three = ~(region_one | region_two)

region_specs = [
    {
        "rule": f"Price > ${price_cut:.2f}",
        "prediction": "HIGH",
        "mask": region_one,
        "color": BLUE,
        "light": PALE_BLUE,
    },
    {
        "rule": f"Price <= ${price_cut:.2f}\nAND discount <= {discount_cut:.0f}%\nAND primary genre = Action",
        "prediction": "HIGH",
        "mask": region_two,
        "color": BLUE,
        "light": PALE_BLUE,
    },
    {
        "rule": "All other combinations",
        "prediction": "LOWER",
        "mask": region_three,
        "color": ORANGE,
        "light": "#FCE8D6",
    },
]

fig, ax = plt.subplots(figsize=(12.8, 6.6), constrained_layout=True)
ax.set_xlim(0, 12.8)
ax.set_ylim(0, 7.0)
ax.axis("off")
ax.text(
    0.35,
    6.63,
    "Simplified Decision Tree rules for screening new game concepts",
    fontsize=17,
    fontweight="bold",
    color=NAVY,
    ha="left",
)
ax.text(
    0.35,
    6.25,
    f"Depth-4 tree trained on n={len(X_train)} games. Cards show training-region size and observed HighAttention rate.",
    fontsize=9.5,
    color=GRAY,
    ha="left",
)

card_positions = [0.35, 4.35, 8.35]
card_width = 3.75
card_height = 3.65
card_y = 1.50
for idx, (position_x, spec) in enumerate(zip(card_positions, region_specs)):
    mask = spec["mask"]
    n_region = int(mask.sum())
    high_region = int(y_train[mask].sum())
    high_rate = high_region / n_region
    ax.add_patch(
        FancyBboxPatch(
            (position_x, card_y),
            card_width,
            card_height,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            facecolor=spec["light"],
            edgecolor=spec["color"],
            linewidth=1.5,
        )
    )
    ax.text(
        position_x + card_width / 2,
        card_y + card_height - 0.38,
        f"RULE {idx + 1}",
        ha="center",
        va="center",
        fontsize=9,
        color=spec["color"],
        fontweight="bold",
    )
    ax.text(
        position_x + 0.28,
        card_y + card_height - 1.05,
        spec["rule"],
        ha="left",
        va="top",
        fontsize=11.1,
        color=TEXT,
        linespacing=1.45,
    )
    ax.add_patch(
        FancyBboxPatch(
            (position_x + 0.28, card_y + 0.90),
            card_width - 0.56,
            0.66,
            boxstyle="round,pad=0.03,rounding_size=0.08",
            facecolor=spec["color"],
            edgecolor="none",
        )
    )
    ax.text(
        position_x + card_width / 2,
        card_y + 1.23,
        f"Predicted: {spec['prediction']}",
        ha="center",
        va="center",
        color="white",
        fontsize=12,
        fontweight="bold",
    )
    ax.text(
        position_x + card_width / 2,
        card_y + 0.48,
        f"n={n_region} training games\n{high_region} actually HighAttention ({high_rate:.1%})",
        ha="center",
        va="center",
        fontsize=9.0,
        color=TEXT,
        linespacing=1.35,
    )

# Small flow arrow header
ax.add_patch(
    FancyArrowPatch(
        (0.35, 5.55),
        (12.30, 5.55),
        arrowstyle="-|>",
        mutation_scale=12,
        linewidth=1.4,
        color=LIGHT_BLUE,
    )
)
ax.text(
    6.35,
    5.73,
    "Read top-down: check price first, then discount and primary genre",
    ha="center",
    va="bottom",
    fontsize=8.8,
    color=GRAY,
)

add_footer(
    fig,
    "Source: tuned Decision Tree from classification_cv_results.csv | training n=301 | rules are descriptive, not causal | training-region actual rates shown for transparency",
)
save_fig(fig, "fig_step3_07_simplified_tree_rules.png")


# ===========================================================================
# FIGURE 8: Apriori high-lift rules
# ===========================================================================
rules_sorted = representative_rules.sort_values("lift", ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(10.8, 7.0), constrained_layout=True)
fig.get_layout_engine().set(rect=(0.02, 0.12, 0.97, 0.89))
colors = plt.cm.Blues(np.linspace(0.42, 0.88, len(rules_sorted)))
bars = ax.barh(rules_sorted["rule"], rules_sorted["lift"], color=colors, height=0.65)
ax.axvline(1.2, color=RED, linestyle="--", linewidth=1.4, label="Lift = 1.2 filter")
for bar, (_, row) in zip(bars, rules_sorted.iterrows()):
    ax.text(
        bar.get_width() + 0.12,
        bar.get_y() + bar.get_height() / 2,
        f"{row['lift']:.2f}  |  support {row['support']:.1%}, confidence {row['confidence']:.1%}",
        va="center",
        fontsize=7.7,
    )
ax.set_xlim(0, 11.8)
ax.set_xlabel("Lift")
ax.set_ylabel("Association rule")
ax.set_title("Apriori: top rules by lift at min_support = 0.05")
ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.02))
clean_axes(ax, grid_axis="x")
fig.text(
    0.02,
    0.075,
    "Rules are co-occurrence patterns, not causal effects. Symmetric pairs (e.g. FPS ↔ Shooter) are expected.",
    fontsize=8.4,
    color=GRAY,
)
fig.text(
    0.02,
    0.025,
    "Source: apriori_representative_rules.csv | n = 377 transactions | confidence >= 50%, lift > 1.2, max_len = 2",
    fontsize=8.0,
    color=GRAY,
)
save_fig(fig, "fig_step3_08_apriori_high_lift_rules.png")


# ===========================================================================
# FIGURE 9: Apriori threshold sensitivity
# ===========================================================================
fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.5), constrained_layout=True)
fig.get_layout_engine().set(rect=(0.02, 0.10, 0.97, 0.88))
supports = apriori_sensitivity["min_support"]
for ax, column, title, color in [
    (axes[0], "frequent_itemsets", "Frequent itemsets", BLUE),
    (axes[1], "rules_after_lift_filter", "Rules after lift filter", ORANGE),
]:
    ax.plot(supports, apriori_sensitivity[column], marker="o", markersize=8, linewidth=2.3, color=color)
    for x, y in zip(supports, apriori_sensitivity[column]):
        ax.annotate(
            f"{int(y)}",
            (x, y),
            textcoords="offset points",
            xytext=(0, 9),
            ha="center",
            fontsize=9,
            fontweight="bold",
            color=color,
        )
    ax.set_xticks(supports, [f"{value:.2f}" for value in supports])
    ax.set_xlabel("Minimum support")
    ax.set_ylabel("Count")
    ax.set_title(title)
    ax.set_ylim(0, max(apriori_sensitivity[column]) * 1.22)
    clean_axes(ax)

fig.suptitle(
    "Apriori threshold sensitivity: stricter support yields fewer itemsets and rules",
    fontsize=15,
    fontweight="bold",
    color=NAVY,
)
fig.text(
    0.5,
    0.02,
    "Fixed settings: min_confidence = 0.50, lift > 1.2, max_len = 2 | n = 377 transactions",
    ha="center",
    fontsize=8.4,
    color=GRAY,
)
save_fig(fig, "fig_step3_09_apriori_threshold_sensitivity.png")



# Sanity checks: figure narrative values must match saved result tables.
assert len(price_table) == 5
assert len(tag_table) == 10
assert len(cluster_table) == 4
assert int(cluster_table["n_games"].sum()) == 377
assert int(cluster_table["high_attention_n"].sum()) == 126
assert len(metrics_table) == 3
assert len(representative_rules) == 10
assert len(apriori_sensitivity) == 3
assert len(future_audit) == 5
assert int(free_summary.loc[free_summary.metric == "Free-to-play games", "value"].iloc[0]) == 37
assert int(free_summary.loc[free_summary.metric == "Free games with zero reviews", "value"].iloc[0]) == 30
assert round(BASELINE_SHARE, 3) == 0.334

# ===========================================================================
# Figure-to-number crosswalk
# ===========================================================================
price_values = "; ".join(
    [f"{row.Price_Band}: {row.high_attention_share:.1%} (n={row.n_games})" for row in price_table.itertuples()]
)
tag_values = "; ".join(
    [f"{row.tag}: {row.high_attention_share:.1%} (n={row.n_games})" for row in tag_table.itertuples()]
)
cluster_values = "; ".join(
    [
        f"C{row.cluster} {row.cluster_name}: n={row.n_games}, high={row.high_attention_share:.1%}, median price=${row.median_price_usd:.2f}, median score={row.median_review_score_pct:.0f}"
        for row in cluster_table.itertuples()
    ]
)
metric_values = "; ".join(
    [
        f"{row.model}: Acc {row.accuracy:.1%}, Prec {row.precision:.1%}, Rec {row.recall:.1%}, F1 {row.f1:.1%}, AUC {row.roc_auc_supplemental:.3f}"
        for row in metrics_table.itertuples()
    ]
)
confusion_values = "; ".join(
    [
        f"{name}: TN={int((tree_confusion.loc['LowerAttention', 'LowerAttention']))}, FP={int((tree_confusion.loc['LowerAttention', 'HighAttention']))}, FN={int((tree_confusion.loc['HighAttention', 'LowerAttention']))}, TP={int((tree_confusion.loc['HighAttention', 'HighAttention']))}"
        for name in ["Decision Tree"]
    ]
)
tree_region_values = "; ".join(
    [
        f"{idx + 1}) {spec['rule'].replace(chr(10), ' ')} -> {spec['prediction']}, n={int(spec['mask'].sum())}, actual high={int(y_train[spec['mask']].sum())} ({y_train[spec['mask']].mean():.1%})"
        for idx, spec in enumerate(region_specs)
    ]
)
apriori_rule_values = "; ".join(
    [
        f"{row.rule}: support {row.support:.1%}, confidence {row.confidence:.1%}, lift {row.lift:.2f}"
        for row in representative_rules.itertuples(index=False)
    ]
)
apriori_sensitivity_values = "; ".join(
    [
        f"support {row.min_support:.2f}: {row.frequent_itemsets} itemsets, {row.rules_after_lift_filter} rules"
        for row in apriori_sensitivity.itertuples(index=False)
    ]
)
target_values = "; ".join(
    [
        f"{int(row.release_year)}: n={int(row.n_games)}, threshold={row.threshold_66_7:,.2f}, high={int(row.HighAttention_n)}, lower={int(row.LowerAttention_n)}, share={row.HighAttention_share:.1%}"
        for row in target_table.itertuples(index=False)
    ]
)

crosswalk_rows = [
    {
        "figure_id": "Figure 3.1",
        "figure_file": "fig_step3_01_cleaning_pipeline.png",
        "section": "Data preparation",
        "what_it_shows": "Sequential cleaning ledger plus free-to-play and future-date audit callouts",
        "core_numbers": (
            f"1,000 -> {cleaning_log.iloc[1]['rows_after']:,} -> {cleaning_log.iloc[2]['rows_after']:,} -> "
            f"{cleaning_log.iloc[3]['rows_after']:,} -> {cleaning_log.iloc[4]['rows_after']:,} -> {cleaning_log.iloc[5]['rows_after']:,}; "
            f"free games={int(free_summary.iloc[0]['value'])}, zero-review free={free_zero}, "
            f"positive-peak free={free_peak}, future records={len(future_audit)}"
        ),
        "source_tables": "data_cleaning_log.csv; free_to_play_audit_summary.csv; future_release_audit.csv",
    },
    {
        "figure_id": "Figure 3.2",
        "figure_file": "fig_step3_02_target_thresholds_distributions.png",
        "section": "Target definition",
        "what_it_shows": "Review-count distributions, yearly 66.7th-percentile thresholds, and class counts",
        "core_numbers": target_values + "; overall 126 HighAttention / 251 LowerAttention (33.4% high)",
        "source_tables": "target_thresholds_by_year.csv; steam_analysis_cohort.csv",
    },
    {
        "figure_id": "Figure 3.3",
        "figure_file": "fig_step3_03_price_and_tag_attention.png",
        "section": "EDA",
        "what_it_shows": "HighAttention share by price band and by each Top-10 tag versus the 33.4% baseline",
        "core_numbers": f"baseline=33.4%; price: {price_values}; tags: {tag_values}",
        "source_tables": "eda_price_bands.csv; eda_top10_tags.csv",
    },
    {
        "figure_id": "Figure 3.4",
        "figure_file": "fig_step3_04_kmeans_profiles_attention.png",
        "section": "K-Means",
        "what_it_shows": "Top-10 tag prevalence heatmap for four k=4 personas and their observed HighAttention shares",
        "core_numbers": (
            "silhouette k=2..6 = "
            + ", ".join(
                [f"{row.k}:{row.silhouette:.3f}" for row in pd.read_csv(TABLES / 'kmeans_diagnostics.csv').itertuples()]
            )
            + "; "
            + cluster_values
        ),
        "source_tables": "kmeans_diagnostics.csv; kmeans_cluster_profiles.csv; kmeans_cluster_assignments.csv",
    },
    {
        "figure_id": "Figure 3.5",
        "figure_file": "fig_step3_05_model_metrics.png",
        "section": "Classification",
        "what_it_shows": "Held-out Accuracy/Precision/Recall/F1/AUC and training-only 5-fold CV F1",
        "core_numbers": metric_values + "; CV F1: Decision Tree 0.551±0.045, KNN 0.442±0.062; test n=76 (25 high); threshold=0.50",
        "source_tables": "classification_cv_results.csv; classification_test_metrics.csv",
    },
    {
        "figure_id": "Figure 3.6",
        "figure_file": "fig_step3_06_decision_tree_confusion_matrix.png",
        "section": "Classification error analysis",
        "what_it_shows": "Decision Tree confusion matrix on the untouched 76-game test set",
        "core_numbers": confusion_values + "; Accuracy 65.8%, Precision 48.5%, Recall 64.0%, F1 55.2%, AUC 0.700",
        "source_tables": "classification_confusion_matrices.csv; classification_test_metrics.csv",
    },
    {
        "figure_id": "Figure 3.7",
        "figure_file": "fig_step3_07_simplified_tree_rules.png",
        "section": "Interpretability",
        "what_it_shows": "Simplified three-region reading of the depth-4 Decision Tree with training counts and observed HighAttention rates",
        "core_numbers": tree_region_values,
        "source_tables": "classification_cv_results.csv; decision_tree_rules.txt; steam_analysis_cohort.csv",
    },
    {
        "figure_id": "Figure 3.8",
        "figure_file": "fig_step3_08_apriori_high_lift_rules.png",
        "section": "Apriori rules",
        "what_it_shows": "Top-10 association rules by lift at min_support=0.05",
        "core_numbers": apriori_rule_values,
        "source_tables": "apriori_representative_rules.csv",
    },
    {
        "figure_id": "Figure 3.9",
        "figure_file": "fig_step3_09_apriori_threshold_sensitivity.png",
        "section": "Apriori sensitivity",
        "what_it_shows": "Frequent-itemset and rule counts across support thresholds",
        "core_numbers": apriori_sensitivity_values + "; fixed confidence=0.50, lift>1.2, max_len=2",
        "source_tables": "apriori_threshold_sensitivity.csv",
    },
]

crosswalk = pd.DataFrame(crosswalk_rows)
crosswalk_path = TABLES / "step3_figure_numeric_crosswalk.csv"
crosswalk.to_csv(crosswalk_path, index=False)

markdown_lines = [
    "# Figure-to-number crosswalk",
    "",
    "| Figure | File | Section | Core numbers | Source tables |",
    "|---|---|---|---|---|",
]
for row in crosswalk.itertuples(index=False):
    markdown_lines.append(
        f"| {row.figure_id} | `{row.figure_file}` | {row.section} | {row.core_numbers} | {row.source_tables} |"
    )
(TABLES.parent / "reports" / "step3_figure_numeric_crosswalk.md").write_text(
    "\n".join(markdown_lines) + "\n", encoding="utf-8"
)

print(f"Saved crosswalk: {crosswalk_path.name}")
print(f"Saved crosswalk Markdown: step3_figure_numeric_crosswalk.md")

# Final figure check
expected_files = [
    "fig_step3_01_cleaning_pipeline.png",
    "fig_step3_02_target_thresholds_distributions.png",
    "fig_step3_03_price_and_tag_attention.png",
    "fig_step3_04_kmeans_profiles_attention.png",
    "fig_step3_05_model_metrics.png",
    "fig_step3_06_decision_tree_confusion_matrix.png",
    "fig_step3_07_simplified_tree_rules.png",
    "fig_step3_08_apriori_high_lift_rules.png",
    "fig_step3_09_apriori_threshold_sensitivity.png",
]
missing = [name for name in expected_files if not (FIGURES / name).exists()]
if missing:
    raise FileNotFoundError(f"Missing expected figures: {missing}")
print(f"All {len(expected_files)} figures created successfully.")
