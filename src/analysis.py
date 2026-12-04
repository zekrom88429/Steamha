#!/usr/bin/env python3
"""
CDS3004 Steam project - Step 2.

Simplified analysis only:
  1. EDA: price bands + Top-10 tag attention rates
  2. K-Means clustering (k=2..6; interpret k=4)
  3. Decision Tree vs KNN classification
  4. Apriori association rules with support sensitivity
  5. Three new-game decision cases

Deliberately excluded: SVM, Random Forest, nested CV, repeated CV,
precision-recall AUC, Ward clustering, and PCA.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import json
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from scipy.sparse import csr_matrix, hstack
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
COHORT_PATH = PROJECT_ROOT / "data" / "processed" / "steam_analysis_cohort.csv"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
MODEL_DIR = PROJECT_ROOT / "outputs" / "models"

for folder in (TABLE_DIR, FIGURE_DIR, REPORT_DIR, MODEL_DIR):
    folder.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
TEST_SIZE = 0.20
CLASSIFICATION_THRESHOLD = 0.50
TOP_N_TAGS = 10
CLUSTER_K = 4
BASELINE_HIGH_SHARE = 126 / 377


def heading(title: str) -> None:
    print("\n" + "=" * 82)
    print(title)
    print("=" * 82)


def print_frame(frame: pd.DataFrame, max_rows: int | None = None) -> None:
    if frame.empty:
        print("(empty)")
        return
    view = frame if max_rows is None else frame.head(max_rows)
    print(view.to_string(index=False))


def save_table(frame: pd.DataFrame, filename: str) -> Path:
    path = TABLE_DIR / filename
    frame.to_csv(path, index=False)
    return path


def save_figure(fig: plt.Figure, filename: str) -> Path:
    path = FIGURE_DIR / filename
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return path


def set_frozenset_text(value: frozenset[str]) -> str:
    return " + ".join(sorted(value))


# ---------------------------------------------------------------------------
# 0. Load the frozen Step-1 cohort
# ---------------------------------------------------------------------------
heading("0. LOAD FROZEN ANALYSIS COHORT")

if not COHORT_PATH.exists():
    raise FileNotFoundError(
        f"Missing {COHORT_PATH}. Run `python src/data_prep.py` first."
    )

df = pd.read_csv(COHORT_PATH)
required_columns = {
    "AppID",
    "Name",
    "Release_Year",
    "Primary_Genre",
    "All_Tags",
    "Price_USD",
    "Discount_Pct",
    "Review_Score_Pct",
    "HighAttention",
}
missing_columns = required_columns - set(df.columns)
if missing_columns:
    raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

assert len(df) == 377
assert int(df["HighAttention"].sum()) == 126
assert int((df["HighAttention"] == 0).sum()) == 251
assert df["All_Tags"].notna().all()
assert df["Price_USD"].gt(0).all()

df["Tag_List"] = df["All_Tags"].apply(
    lambda text: [tag.strip() for tag in str(text).split(";") if tag.strip()]
)
tag_counts = Counter(tag for tags in df["Tag_List"] for tag in tags)
top_tags = [tag for tag, _ in tag_counts.most_common(TOP_N_TAGS)]
for tag in top_tags:
    df[f"Tag__{tag}"] = df["Tag_List"].apply(lambda values: int(tag in values))

print(f"Analysis rows: {len(df):,}")
print(f"HighAttention: {int(df['HighAttention'].sum())} ({BASELINE_HIGH_SHARE:.1%})")
print(f"LowerAttention: {int((df['HighAttention'] == 0).sum())} ({1 - BASELINE_HIGH_SHARE:.1%})")
print(f"Top-{TOP_N_TAGS} tags: {', '.join(top_tags)}")
print("K-Means uses only tag/genre features; HighAttention is NOT an input.")


# ---------------------------------------------------------------------------
# 1. EDA: price bands and top-10 tags
# ---------------------------------------------------------------------------
heading("1. EDA: PRICE BANDS AND TOP-10 TAGS")

price_bins = [0, 10, 20, 30, 40, np.inf]
price_labels = ["<$10", "$10-19.99", "$20-29.99", "$30-39.99", "$40+"]
df["Price_Band"] = pd.cut(
    df["Price_USD"], bins=price_bins, labels=price_labels, right=False
)

price_summary = (
    df.groupby("Price_Band", observed=True)["HighAttention"]
    .agg(n_games="size", high_attention_n="sum", high_attention_share="mean")
    .reset_index()
)
price_summary["delta_vs_baseline"] = (
    price_summary["high_attention_share"] - BASELINE_HIGH_SHARE
)
price_summary["overall_baseline"] = BASELINE_HIGH_SHARE
save_table(price_summary, "eda_price_bands.csv")

print("\nPrice-band attention rates (baseline = 33.4%):")
print_frame(
    price_summary.assign(
        high_attention_share=lambda x: (x["high_attention_share"] * 100).round(1),
        delta_vs_baseline=lambda x: (x["delta_vs_baseline"] * 100).round(1),
        overall_baseline=lambda x: (x["overall_baseline"] * 100).round(1),
    )
)

tag_rows: list[dict[str, object]] = []
for frequency_rank, tag in enumerate(top_tags, start=1):
    mask = df[f"Tag__{tag}"].eq(1)
    n_games = int(mask.sum())
    high_n = int(df.loc[mask, "HighAttention"].sum())
    high_share = high_n / n_games
    tag_rows.append(
        {
            "tag_frequency_rank": frequency_rank,
            "tag": tag,
            "n_games": n_games,
            "high_attention_n": high_n,
            "high_attention_share": high_share,
            "delta_vs_baseline": high_share - BASELINE_HIGH_SHARE,
            "lift_vs_baseline": high_share / BASELINE_HIGH_SHARE,
            "overall_baseline": BASELINE_HIGH_SHARE,
        }
    )
tag_summary = pd.DataFrame(tag_rows).sort_values(
    ["high_attention_share", "n_games"], ascending=[False, False]
)
save_table(tag_summary, "eda_top10_tags.csv")

print("\nTop-10 tag attention rates, sorted by rate (baseline = 33.4%):")
print_frame(
    tag_summary.assign(
        high_attention_share=lambda x: (x["high_attention_share"] * 100).round(1),
        delta_vs_baseline=lambda x: (x["delta_vs_baseline"] * 100).round(1),
        lift_vs_baseline=lambda x: x["lift_vs_baseline"].round(2),
        overall_baseline=lambda x: (x["overall_baseline"] * 100).round(1),
    )
)

# EDA figure 1: price bands
fig, ax = plt.subplots(figsize=(8.5, 4.8))
x = np.arange(len(price_summary))
ax.bar(
    x,
    price_summary["high_attention_share"] * 100,
    color="#2A6F97",
    width=0.65,
)
ax.axhline(
    BASELINE_HIGH_SHARE * 100,
    color="#C0392B",
    linestyle="--",
    linewidth=1.6,
    label="Overall baseline (33.4%)",
)
for i, row in price_summary.iterrows():
    ax.text(
        i,
        row["high_attention_share"] * 100 + 1.2,
        f"{row['high_attention_share'] * 100:.1f}%\n(n={row['n_games']})",
        ha="center",
        va="bottom",
        fontsize=9,
    )
ax.set_xticks(x, price_summary["Price_Band"].astype(str))
ax.set_ylabel("HighAttention share (%)")
ax.set_xlabel("Current price band (USD)")
ax.set_ylim(0, 65)
ax.set_title("High-attention share by price band")
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
save_figure(fig, "fig_step2_price_bands.png")

# EDA figure 2: tags
plot_tags = tag_summary.sort_values("high_attention_share", ascending=True)
fig, ax = plt.subplots(figsize=(8.5, 5.2))
ax.hlines(
    y=np.arange(len(plot_tags)),
    xmin=BASELINE_HIGH_SHARE * 100,
    xmax=plot_tags["high_attention_share"] * 100,
    color="#A9C5D8",
    linewidth=2,
)
ax.scatter(
    plot_tags["high_attention_share"] * 100,
    np.arange(len(plot_tags)),
    s=48,
    color="#2A6F97",
    zorder=3,
)
ax.axvline(
    BASELINE_HIGH_SHARE * 100,
    color="#C0392B",
    linestyle="--",
    linewidth=1.5,
    label="Overall baseline (33.4%)",
)
ax.set_yticks(np.arange(len(plot_tags)), plot_tags["tag"])
ax.set_xlabel("HighAttention share (%)")
ax.set_title("High-attention share for the Top-10 most frequent tags")
ax.legend(frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
save_figure(fig, "fig_step2_tag_attention.png")


# ---------------------------------------------------------------------------
# 2. K-Means clustering on content only
# ---------------------------------------------------------------------------
heading("2. K-MEANS CLUSTERING (CONTENT ONLY)")

tag_feature_columns = [f"Tag__{tag}" for tag in top_tags]
tag_matrix = csr_matrix(df[tag_feature_columns].to_numpy(dtype=float))

genre_encoder = OneHotEncoder(handle_unknown="ignore")
genre_matrix = genre_encoder.fit_transform(df[["Primary_Genre"]])
cluster_features = hstack([tag_matrix, genre_matrix]).tocsr()

assert df["HighAttention"].notna().all()  # sanity only; target is not passed to K-Means

diagnostic_rows: list[dict[str, object]] = []
kmeans_models: dict[int, KMeans] = {}
for k in range(2, 7):
    model = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=50)
    labels = model.fit_predict(cluster_features)
    silhouette = silhouette_score(
        cluster_features,
        labels,
        sample_size=len(df),
        random_state=RANDOM_STATE,
    )
    kmeans_models[k] = model
    diagnostic_rows.append(
        {
            "k": k,
            "inertia_sse": round(float(model.inertia_), 4),
            "silhouette": round(float(silhouette), 4),
        }
    )

kmeans_diagnostics = pd.DataFrame(diagnostic_rows)
save_table(kmeans_diagnostics, "kmeans_diagnostics.csv")
print("\nK-Means diagnostics:")
print_frame(kmeans_diagnostics)
print(
    f"\nChosen k = {CLUSTER_K}: selected for interpretability and usable "
    "segment sizes, not because silhouette is maximised at k=4."
)

kmeans = kmeans_models[CLUSTER_K]
df["Cluster"] = kmeans.labels_.astype(int)


def cluster_name_for(group: pd.DataFrame) -> str:
    """Assign a human-readable name from content prevalence only."""
    prevalence = {
        tag: float(group[f"Tag__{tag}"].mean())
        for tag in top_tags
    }
    if prevalence.get("Simulation", 0) >= 0.60:
        return "Simulation & casual management"
    if prevalence.get("Multiplayer", 0) >= 0.60:
        return "Multiplayer co-op action"
    if prevalence.get("Action", 0) >= 0.50 and prevalence.get("Singleplayer", 0) >= 0.25:
        return "Single-player action-adventure"
    return "RPG / strategy / builder"


def dominant_tags_for(group: pd.DataFrame, n_tags: int = 5) -> str:
    counts = Counter(tag for tags in group["Tag_List"] for tag in tags)
    minimum_support = max(1, int(np.ceil(0.10 * len(group))))
    candidates = [(tag, count) for tag, count in counts.most_common() if count >= minimum_support]
    return ", ".join(tag for tag, _ in candidates[:n_tags])


cluster_profile_rows: list[dict[str, object]] = []
cluster_names: dict[int, str] = {}
for cluster_id in sorted(df["Cluster"].unique()):
    group = df[df["Cluster"] == cluster_id]
    name = cluster_name_for(group)
    cluster_names[int(cluster_id)] = name
    cluster_profile_rows.append(
        {
            "cluster": int(cluster_id),
            "cluster_name": name,
            "n_games": len(group),
            "high_attention_n": int(group["HighAttention"].sum()),
            "high_attention_share": float(group["HighAttention"].mean()),
            "delta_vs_baseline": float(group["HighAttention"].mean() - BASELINE_HIGH_SHARE),
            "median_price_usd": float(group["Price_USD"].median()),
            "median_review_score_pct": float(group["Review_Score_Pct"].median()),
            "dominant_genre": group["Primary_Genre"].mode().iloc[0],
            "dominant_tags": dominant_tags_for(group),
        }
    )

cluster_profiles = pd.DataFrame(cluster_profile_rows)
assert cluster_profiles["n_games"].sum() == len(df)
assert cluster_profiles["high_attention_n"].sum() == int(df["HighAttention"].sum())
assert len(set(cluster_profiles["cluster_name"])) == CLUSTER_K
save_table(cluster_profiles, "kmeans_cluster_profiles.csv")

cluster_assignments = df[
    [
        "AppID",
        "Name",
        "Release_Year",
        "Primary_Genre",
        "Price_USD",
        "HighAttention",
        "Cluster",
    ]
].copy()
cluster_assignments["cluster_name"] = cluster_assignments["Cluster"].map(cluster_names)
save_table(cluster_assignments, "kmeans_cluster_assignments.csv")

print("\nFour-cluster profiles:")
print_frame(
    cluster_profiles.assign(
        high_attention_share=lambda x: (x["high_attention_share"] * 100).round(1),
        delta_vs_baseline=lambda x: (x["delta_vs_baseline"] * 100).round(1),
    )
)

# K-Means diagnostics figure
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
axes[0].plot(
    kmeans_diagnostics["k"], kmeans_diagnostics["inertia_sse"],
    marker="o", color="#2A6F97", linewidth=2
)
axes[0].set_title("K-Means elbow")
axes[0].set_xlabel("Number of clusters (k)")
axes[0].set_ylabel("Inertia / SSE")
axes[0].set_xticks(kmeans_diagnostics["k"])
axes[1].plot(
    kmeans_diagnostics["k"], kmeans_diagnostics["silhouette"],
    marker="o", color="#E67E22", linewidth=2
)
axes[1].axvline(CLUSTER_K, color="#7F8C8D", linestyle="--", linewidth=1.2)
axes[1].set_title("Silhouette score")
axes[1].set_xlabel("Number of clusters (k)")
axes[1].set_ylabel("Silhouette")
axes[1].set_xticks(kmeans_diagnostics["k"])
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle(f"Cluster diagnostics (chosen k = {CLUSTER_K})", fontweight="bold")
fig.tight_layout()
save_figure(fig, "fig_step2_cluster_diagnostics.png")

# Cluster attention-share figure
plot_profiles = cluster_profiles.sort_values("high_attention_share")
fig, ax = plt.subplots(figsize=(9.2, 4.8))
bars = ax.barh(
    plot_profiles["cluster_name"],
    plot_profiles["high_attention_share"] * 100,
    color=["#A9C5D8" if value < BASELINE_HIGH_SHARE else "#2A6F97"
           for value in plot_profiles["high_attention_share"]],
)
ax.axvline(
    BASELINE_HIGH_SHARE * 100,
    color="#C0392B",
    linestyle="--",
    linewidth=1.5,
    label="Overall baseline (33.4%)",
)
for bar, (_, row) in zip(bars, plot_profiles.iterrows()):
    ax.text(
        bar.get_width() + 0.8,
        bar.get_y() + bar.get_height() / 2,
        f"{row['high_attention_share'] * 100:.1f}% (n={row['n_games']})",
        va="center",
        fontsize=9,
    )
ax.set_xlim(0, 65)
ax.set_xlabel("HighAttention share (%)")
ax.set_title("High-attention share by K-Means content persona")
ax.legend(frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
save_figure(fig, "fig_step2_cluster_profiles.png")


# ---------------------------------------------------------------------------
# 3. Decision Tree vs KNN
# ---------------------------------------------------------------------------
heading("3. DECISION TREE VS KNN")

numeric_features = ["Price_USD", "Discount_Pct"]
categorical_features = ["Primary_Genre"]
model_features = numeric_features + categorical_features + tag_feature_columns
X = df[model_features].copy()
y = df["HighAttention"].astype(int)

X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
    X,
    y,
    np.arange(len(df)),
    test_size=TEST_SIZE,
    stratify=y,
    random_state=RANDOM_STATE,
)

print(f"Train: {len(y_train)} rows ({int(y_train.sum())} high, {int((y_train == 0).sum())} lower)")
print(f"Test : {len(y_test)} rows ({int(y_test.sum())} high, {int((y_test == 0).sum())} lower)")
print(f"Fixed classification threshold: {CLASSIFICATION_THRESHOLD:.2f} (never tuned on test)")

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

# Decision Tree: no standardisation, because trees are scale-invariant.
dt_preprocessor = ColumnTransformer(
    [
        ("num", SimpleImputer(strategy="median"), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)
dt_pipeline = Pipeline(
    [
        ("preprocessor", dt_preprocessor),
        ("model", DecisionTreeClassifier(random_state=RANDOM_STATE, class_weight="balanced")),
    ]
)
dt_grid = {
    "model__max_depth": [2, 3, 4, 5],
    "model__min_samples_leaf": [5, 10, 20],
}

# KNN: median imputation + StandardScaler only inside its own pipeline.
knn_preprocessor = ColumnTransformer(
    [
        (
            "num",
            Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                ]
            ),
            numeric_features,
        ),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
    ]
)
knn_pipeline = Pipeline(
    [("preprocessor", knn_preprocessor), ("model", KNeighborsClassifier())]
)
knn_grid = {"model__n_neighbors": [3, 5, 7, 9]}

# Dummy baseline: majority class, no tuning.
dummy_pipeline = Pipeline(
    [
        ("preprocessor", ColumnTransformer(
            [("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)],
            remainder="passthrough",
        )),
        ("model", DummyClassifier(strategy="most_frequent")),
    ]
)

search_specs = [
    ("Decision Tree", dt_pipeline, dt_grid),
    ("KNN", knn_pipeline, knn_grid),
]

fitted_models: dict[str, object] = {}
cv_rows: list[dict[str, object]] = []
for name, pipeline, grid in search_specs:
    search = GridSearchCV(
        pipeline,
        grid,
        cv=cv,
        scoring="f1",
        n_jobs=-1,
        refit=True,
        return_train_score=False,
    )
    search.fit(X_train, y_train)
    best_idx = int(search.best_index_)
    fitted_models[name] = search.best_estimator_
    cv_rows.append(
        {
            "model": name,
            "cv_strategy": "5-fold stratified CV on training set",
            "selection_metric": "F1 (positive class = HighAttention)",
            "best_params": json.dumps(search.best_params_, sort_keys=True),
            "best_cv_f1_mean": float(search.cv_results_["mean_test_score"][best_idx]),
            "best_cv_f1_std": float(search.cv_results_["std_test_score"][best_idx]),
        }
    )

dummy_pipeline.fit(X_train, y_train)
fitted_models["Dummy baseline"] = dummy_pipeline
cv_rows.insert(
    0,
    {
        "model": "Dummy baseline",
        "cv_strategy": "No tuning",
        "selection_metric": "Majority-class baseline",
        "best_params": "{}",
        "best_cv_f1_mean": np.nan,
        "best_cv_f1_std": np.nan,
    },
)

cv_results = pd.DataFrame(cv_rows)
save_table(cv_results, "classification_cv_results.csv")
print("\nTraining-only model selection:")
print_frame(cv_results)

metric_rows: list[dict[str, object]] = []
confusion_rows: list[dict[str, object]] = []
prediction_columns: dict[str, pd.Series] = {}

evaluation_order = ["Dummy baseline", "Decision Tree", "KNN"]
for name in evaluation_order:
    model = fitted_models[name]
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= CLASSIFICATION_THRESHOLD).astype(int)
    cm = confusion_matrix(y_test, predictions, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()

    metric_rows.append(
        {
            "model": name,
            "accuracy": float(accuracy_score(y_test, predictions)),
            "precision": float(precision_score(y_test, predictions, zero_division=0)),
            "recall": float(recall_score(y_test, predictions, zero_division=0)),
            "f1": float(f1_score(y_test, predictions, zero_division=0)),
            "roc_auc_supplemental": float(roc_auc_score(y_test, probabilities)),
            "threshold": CLASSIFICATION_THRESHOLD,
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp),
        }
    )

    for actual in (0, 1):
        for predicted in (0, 1):
            confusion_rows.append(
                {
                    "model": name,
                    "actual_label": "LowerAttention" if actual == 0 else "HighAttention",
                    "predicted_label": "LowerAttention" if predicted == 0 else "HighAttention",
                    "count": int(confusion_matrix(y_test, predictions, labels=[0, 1])[actual, predicted]),
                }
            )

    slug = name.lower().replace(" ", "_")
    prediction_columns[f"{slug}_probability"] = pd.Series(probabilities, index=idx_test)
    prediction_columns[f"{slug}_prediction"] = pd.Series(predictions, index=idx_test)

metrics = pd.DataFrame(metric_rows)
confusion_long = pd.DataFrame(confusion_rows)
save_table(metrics, "classification_test_metrics.csv")
save_table(confusion_long, "classification_confusion_matrices.csv")

prediction_table = pd.DataFrame(
    {
        "AppID": df.loc[idx_test, "AppID"].to_numpy(),
        "Name": df.loc[idx_test, "Name"].to_numpy(),
        "actual_HighAttention": y_test.to_numpy(),
    }
)
for column, values in prediction_columns.items():
    prediction_table[column] = values.reindex(idx_test).to_numpy()
save_table(prediction_table, "classification_test_predictions.csv")

print("\nHeld-out test metrics (threshold fixed at 0.50):")
print_frame(
    metrics.assign(
        accuracy=lambda x: (x["accuracy"] * 100).round(1),
        precision=lambda x: (x["precision"] * 100).round(1),
        recall=lambda x: (x["recall"] * 100).round(1),
        f1=lambda x: (x["f1"] * 100).round(1),
        roc_auc_supplemental=lambda x: x["roc_auc_supplemental"].round(3),
    )
)

print("\nConfusion matrices (rows = actual, columns = predicted):")
for name in evaluation_order:
    subset = confusion_long[confusion_long["model"] == name]
    matrix = subset.pivot(
        index="actual_label", columns="predicted_label", values="count"
    ).reindex(index=["LowerAttention", "HighAttention"], columns=["LowerAttention", "HighAttention"])
    print(f"\n{name}:")
    print(matrix.to_string())

# Tree rules for the report
tree_model: DecisionTreeClassifier = fitted_models["Decision Tree"].named_steps["model"]
dt_preprocessor_fitted = fitted_models["Decision Tree"].named_steps["preprocessor"]
tree_feature_names = dt_preprocessor_fitted.get_feature_names_out()
tree_rules = export_text(
    tree_model,
    feature_names=list(tree_feature_names),
    decimals=2,
)
(REPORT_DIR / "decision_tree_rules.txt").write_text(tree_rules, encoding="utf-8")
print("\nDecision Tree rules:")
print(tree_rules)

# Model comparison figure
plot_metrics = metrics.set_index("model").loc[["Dummy baseline", "Decision Tree", "KNN"]]
metric_names = ["accuracy", "precision", "recall", "f1"]
colors = ["#95A5A6", "#2A6F97", "#E67E22"]
x = np.arange(len(metric_names))
width = 0.24
fig, ax = plt.subplots(figsize=(9.5, 4.8))
for offset, (model_name, color) in zip([-width, 0, width], zip(plot_metrics.index, colors)):
    values = plot_metrics.loc[model_name, metric_names].to_numpy(dtype=float) * 100
    ax.bar(x + offset, values, width=width, label=model_name, color=color)
ax.set_xticks(x, ["Accuracy", "Precision", "Recall", "F1"])
ax.set_ylabel("Score (%)")
ax.set_ylim(0, 100)
ax.set_title("Held-out model comparison (threshold = 0.50)")
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13))
ax.spines[["top", "right"]].set_visible(False)
save_figure(fig, "fig_step2_model_comparison.png")

# Confusion matrices figure
fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.0))
for ax, name in zip(axes, ["Decision Tree", "KNN"]):
    subset = confusion_long[confusion_long["model"] == name]
    matrix = subset.pivot(
        index="actual_label", columns="predicted_label", values="count"
    ).reindex(index=["LowerAttention", "HighAttention"], columns=["LowerAttention", "HighAttention"])
    image = ax.imshow(matrix.to_numpy(), cmap="Blues")
    ax.set_xticks([0, 1], ["Pred Lower", "Pred High"])
    ax.set_yticks([0, 1], ["Actual Lower", "Actual High"])
    ax.set_title(name)
    for row in range(2):
        for column in range(2):
            ax.text(
                column,
                row,
                int(matrix.iloc[row, column]),
                ha="center",
                va="center",
                color="white" if matrix.iloc[row, column] > matrix.to_numpy().max() / 2 else "#1F2937",
                fontsize=13,
                fontweight="bold",
            )
fig.colorbar(image, ax=axes.ravel().tolist(), fraction=0.046, pad=0.04)
fig.suptitle("Held-out confusion matrices", fontweight="bold")
save_figure(fig, "fig_step2_confusion_matrices.png")


# ---------------------------------------------------------------------------
# 4. Apriori association rules
# ---------------------------------------------------------------------------
heading("4. APRIORI ASSOCIATION RULES")

transactions: list[list[str]] = []
for _, row in df.iterrows():
    items = list(row["Tag_List"])
    items.append(f"Genre={row['Primary_Genre']}")
    transactions.append(items)

encoder = TransactionEncoder()
transaction_array = encoder.fit(transactions).transform(transactions)
transaction_frame = pd.DataFrame(transaction_array, columns=encoder.columns_)

support_values = [0.03, 0.05, 0.08]
min_confidence = 0.50
lift_cutoff = 1.20
max_len = 2

sensitivity_rows: list[dict[str, object]] = []
rules_by_support: dict[float, pd.DataFrame] = {}

for min_support in support_values:
    frequent_itemsets = apriori(
        transaction_frame,
        min_support=min_support,
        use_colnames=True,
        max_len=max_len,
    )
    all_rules = association_rules(
        frequent_itemsets,
        metric="confidence",
        min_threshold=min_confidence,
        num_itemsets=1,
    )
    filtered_rules = all_rules[all_rules["lift"] > lift_cutoff].copy()
    rules_by_support[min_support] = filtered_rules
    sensitivity_rows.append(
        {
            "min_support": min_support,
            "min_confidence": min_confidence,
            "lift_cutoff": lift_cutoff,
            "max_len": max_len,
            "frequent_itemsets": int(len(frequent_itemsets)),
            "rules_before_lift_filter": int(len(all_rules)),
            "rules_after_lift_filter": int(len(filtered_rules)),
        }
    )

sensitivity = pd.DataFrame(sensitivity_rows)
save_table(sensitivity, "apriori_threshold_sensitivity.csv")
print("\nThreshold sensitivity:")
print_frame(sensitivity)

rules_005 = rules_by_support[0.05].copy()
rules_005["antecedent"] = rules_005["antecedents"].apply(set_frozenset_text)
rules_005["consequent"] = rules_005["consequents"].apply(set_frozenset_text)
rules_005["rule"] = rules_005["antecedent"] + " -> " + rules_005["consequent"]
rules_005 = rules_005.sort_values(
    ["lift", "confidence", "support"], ascending=[False, False, False]
).reset_index(drop=True)
rules_005_output = rules_005[
    ["rule", "antecedent", "consequent", "support", "confidence", "lift"]
].copy()
save_table(rules_005_output, "apriori_rules_support_0_05.csv")

representative_rules = rules_005_output.head(10).copy()
save_table(representative_rules, "apriori_representative_rules.csv")

print("\nRepresentative rules at min_support = 0.05:")
print_frame(
    representative_rules.assign(
        support=lambda x: (x["support"] * 100).round(1),
        confidence=lambda x: (x["confidence"] * 100).round(1),
        lift=lambda x: x["lift"].round(2),
    )
)
print(
    "\nInterpretation: these are co-occurrence rules, not causal effects. "
    "Symmetric pairs such as FPS -> Shooter and Shooter -> FPS are expected."
)

# Sensitivity figure
fig, ax1 = plt.subplots(figsize=(8.2, 4.6))
ax1.plot(
    sensitivity["min_support"],
    sensitivity["frequent_itemsets"],
    marker="o",
    color="#2A6F97",
    linewidth=2,
    label="Frequent itemsets",
)
ax1.set_xlabel("Minimum support")
ax1.set_ylabel("Frequent itemsets", color="#2A6F97")
ax1.tick_params(axis="y", labelcolor="#2A6F97")
ax2 = ax1.twinx()
ax2.plot(
    sensitivity["min_support"],
    sensitivity["rules_after_lift_filter"],
    marker="s",
    color="#E67E22",
    linewidth=2,
    label="Rules after lift > 1.2",
)
ax2.set_ylabel("Rules after lift filter", color="#E67E22")
ax2.tick_params(axis="y", labelcolor="#E67E22")
ax1.set_title("Apriori threshold sensitivity (confidence >= 0.50, max_len = 2)")
ax1.spines[["top"]].set_visible(False)
ax2.spines[["top"]].set_visible(False)
fig.tight_layout()
save_figure(fig, "fig_step2_apriori_sensitivity.png")

# Rule scatter
fig, ax = plt.subplots(figsize=(8.2, 4.8))
scatter = ax.scatter(
    rules_005_output["support"] * 100,
    rules_005_output["confidence"] * 100,
    c=rules_005_output["lift"],
    cmap="viridis",
    s=45,
    alpha=0.85,
)
ax.set_xlabel("Support (%)")
ax.set_ylabel("Confidence (%)")
ax.set_title("Association rules at min_support = 0.05")
cbar = fig.colorbar(scatter, ax=ax, pad=0.02)
cbar.set_label("Lift")
ax.spines[["top", "right"]].set_visible(False)
save_figure(fig, "fig_step2_apriori_rules.png")


# ---------------------------------------------------------------------------
# 5. Three new-game cases
# ---------------------------------------------------------------------------
heading("5. THREE NEW-GAME DECISION CASES")

case_definitions = [
    {
        "case_id": "A",
        "case_name": "Co-op survival crafting",
        "price_usd": 29.99,
        "discount_pct": 10,
        "primary_genre": "Action",
        "key_tags": ["Multiplayer", "Co-op", "Survival", "Crafting", "Open World", "Base Building"],
        "recommendation": (
            "Borderline: the tree predicts lower attention, but the nearest cluster "
            "has the highest historical share. Treat the concept as testable and "
            "validate it with a market test before committing."
        ),
    },
    {
        "case_id": "B",
        "case_name": "Premium cinematic action RPG",
        "price_usd": 59.99,
        "discount_pct": 0,
        "primary_genre": "Action",
        "key_tags": ["Singleplayer", "Action", "Adventure", "Action RPG", "Story Rich", "Open World", "RPG"],
        "recommendation": (
            "Most favourable: high predicted attention and an action-adventure "
            "cluster. Proceed to further validation and budgeting."
        ),
    },
    {
        "case_id": "C",
        "case_name": "Cozy management simulation",
        "price_usd": 19.99,
        "discount_pct": 0,
        "primary_genre": "Simulation",
        "key_tags": ["Simulation", "Management", "Strategy", "Singleplayer", "Sandbox", "Building", "Casual"],
        "recommendation": (
            "Weakest: lower predicted attention and a low-share simulation cluster. "
            "Reposition or differentiate the concept; low price alone is not supported."
        ),
    },
]

cluster_high_share = (
    df.groupby("Cluster")["HighAttention"].agg(["size", "mean"]).to_dict("index")
)
decision_tree = fitted_models["Decision Tree"]

case_rows: list[dict[str, object]] = []
case_audit_rows: list[dict[str, object]] = []
for case in case_definitions:
    encoded_top_tags = [tag for tag in top_tags if tag in case["key_tags"]]
    omitted_tags = [tag for tag in case["key_tags"] if tag not in top_tags]

    case_row = {
        "Price_USD": case["price_usd"],
        "Discount_Pct": case["discount_pct"],
        "Primary_Genre": case["primary_genre"],
    }
    for tag in top_tags:
        case_row[f"Tag__{tag}"] = int(tag in encoded_top_tags)

    case_features = pd.DataFrame([case_row])[model_features]
    probability = float(decision_tree.predict_proba(case_features)[0, 1])
    predicted_class = int(probability >= CLASSIFICATION_THRESHOLD)

    case_tag_vector = csr_matrix(
        np.array([[int(tag in encoded_top_tags) for tag in top_tags]], dtype=float)
    )
    case_genre_vector = genre_encoder.transform([[case["primary_genre"]]])
    case_cluster_vector = hstack([case_tag_vector, case_genre_vector])
    distances = kmeans.transform(case_cluster_vector)[0]
    nearest_cluster = int(np.argmin(distances))

    case_rows.append(
        {
            "case_id": case["case_id"],
            "case_name": case["case_name"],
            "price_usd": case["price_usd"],
            "discount_pct": case["discount_pct"],
            "primary_genre": case["primary_genre"],
            "key_tags": "; ".join(case["key_tags"]),
            "encoded_top10_tags": "; ".join(encoded_top_tags),
            "decision_tree_probability": probability,
            "predicted_class": predicted_class,
            "predicted_label": "HighAttention" if predicted_class == 1 else "LowerAttention",
            "decision_threshold": CLASSIFICATION_THRESHOLD,
            "nearest_cluster": nearest_cluster,
            "cluster_name": cluster_names[nearest_cluster],
            "cluster_distance": float(distances[nearest_cluster]),
            "cluster_historical_high_attention_share": float(
                cluster_high_share[nearest_cluster]["mean"]
            ),
            "cluster_historical_n": int(cluster_high_share[nearest_cluster]["size"]),
            "recommendation": case["recommendation"],
        }
    )
    case_audit_rows.append(
        {
            "case_id": case["case_id"],
            "key_tags": "; ".join(case["key_tags"]),
            "encoded_top10_tags": "; ".join(encoded_top_tags),
            "tags_not_used_by_model": "; ".join(omitted_tags),
        }
    )

case_predictions = pd.DataFrame(case_rows)
case_tag_audit = pd.DataFrame(case_audit_rows)
save_table(case_predictions, "new_game_case_predictions.csv")
save_table(case_tag_audit, "new_game_case_tag_mapping_audit.csv")

print("\nCase feature mapping audit:")
print_frame(case_tag_audit)
print("\nDecision-tree scores and nearest clusters:")
print_frame(
    case_predictions.assign(
        decision_tree_probability=lambda x: x["decision_tree_probability"].round(3),
        cluster_distance=lambda x: x["cluster_distance"].round(3),
        cluster_historical_high_attention_share=lambda x: (
            x["cluster_historical_high_attention_share"] * 100
        ).round(1),
    )[
        [
            "case_id",
            "case_name",
            "decision_tree_probability",
            "predicted_label",
            "nearest_cluster",
            "cluster_name",
            "cluster_distance",
            "cluster_historical_high_attention_share",
        ]
    ]
)

# Case figure
fig, ax = plt.subplots(figsize=(8.4, 4.4))
case_colors = ["#E67E22" if label == "LowerAttention" else "#2A6F97"
               for label in case_predictions["predicted_label"]]
bars = ax.bar(
    case_predictions["case_id"],
    case_predictions["decision_tree_probability"] * 100,
    color=case_colors,
    width=0.55,
)
ax.axhline(
    CLASSIFICATION_THRESHOLD * 100,
    color="#C0392B",
    linestyle="--",
    linewidth=1.5,
    label="Decision threshold (50%)",
)
for bar, (_, row) in zip(bars, case_predictions.iterrows()):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 1.5,
        f"{row['decision_tree_probability'] * 100:.1f}%\n{row['predicted_label']}",
        ha="center",
        va="bottom",
        fontsize=9,
    )
ax.set_ylim(0, 100)
ax.set_ylabel("Decision-tree HighAttention probability (%)")
ax.set_xlabel("Hypothetical game concept")
ax.set_title("New-game screening scores (probability is not a calibrated forecast)")
ax.legend(frameon=False, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
save_figure(fig, "fig_step2_new_game_cases.png")


# ---------------------------------------------------------------------------
# 6. Save manifest and concise report summary
# ---------------------------------------------------------------------------
heading("6. SAVE SUMMARY")

manifest = {
    "step": "Step 2 - core analysis",
    "analysis_rows": int(len(df)),
    "baseline_high_attention_share": BASELINE_HIGH_SHARE,
    "top_10_tags": top_tags,
    "cluster_k_selected": CLUSTER_K,
    "cluster_names": {str(k): v for k, v in cluster_names.items()},
    "classification": {
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
        "cv": "5-fold stratified CV on training data only",
        "selection_metric": "F1",
        "decision_threshold": CLASSIFICATION_THRESHOLD,
        "models": ["Dummy baseline", "Decision Tree", "KNN"],
    },
    "apriori": {
        "min_support_values": support_values,
        "min_confidence": min_confidence,
        "lift_cutoff": lift_cutoff,
        "max_len": max_len,
        "includes_genre_items": True,
    },
    "excluded_methods": [
        "SVM",
        "Random Forest",
        "nested CV",
        "repeated CV",
        "PR-AUC",
        "Ward clustering",
        "PCA",
    ],
}
with open(TABLE_DIR / "step2_analysis_manifest.json", "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, indent=2)

summary_md = f"""# Step 2 Analysis Summary

## Sample
- Analysis cohort: **{len(df)} paid games**
- HighAttention: **{int(df['HighAttention'].sum())}**
- LowerAttention: **{int((df['HighAttention'] == 0).sum())}**
- Baseline high-attention share: **{BASELINE_HIGH_SHARE:.1%}**

## EDA
### Price bands
| Price band | n | HighAttention share |
|---|---:|---:|
"""
for row in price_summary.itertuples(index=False):
    summary_md += f"| {row.Price_Band} | {row.n_games} | {row.high_attention_share:.1%} |\n"

summary_md += f"""
### Top-10 tags
| Tag | n | HighAttention share | Delta vs baseline |
|---|---:|---:|---:|
"""
for row in tag_summary.itertuples(index=False):
    summary_md += (
        f"| {row.tag} | {row.n_games} | {row.high_attention_share:.1%} | "
        f"{row.delta_vs_baseline:+.1%} |\n"
    )

summary_md += f"""
## K-Means
Chosen **k = {CLUSTER_K}** for interpretability.

| Cluster | Name | n | HighAttention share | Median price | Median score |
|---|---|---:|---:|---:|---:|
"""
for row in cluster_profiles.itertuples(index=False):
    summary_md += (
        f"| {row.cluster} | {row.cluster_name} | {row.n_games} | "
        f"{row.high_attention_share:.1%} | ${row.median_price_usd:.2f} | "
        f"{row.median_review_score_pct:.0f} |\n"
    )

summary_md += f"""
## Classification
80/20 stratified hold-out; 5-fold stratified CV on training data only;
fixed threshold = 0.50; test set not used for tuning.

| Model | Accuracy | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
"""
for row in metrics.itertuples(index=False):
    summary_md += (
        f"| {row.model} | {row.accuracy:.1%} | {row.precision:.1%} | "
        f"{row.recall:.1%} | {row.f1:.1%} | {row.roc_auc_supplemental:.3f} |\n"
    )

summary_md += f"""
## Apriori
Threshold sensitivity (confidence >= {min_confidence:.2f}, lift > {lift_cutoff:.1f}, max_len = {max_len}):

| Min support | Frequent itemsets | Rules after lift filter |
|---:|---:|---:|
"""
for row in sensitivity.itertuples(index=False):
    summary_md += (
        f"| {row.min_support:.2f} | {row.frequent_itemsets} | "
        f"{row.rules_after_lift_filter} |\n"
    )

summary_md += """
## New-game cases
| Case | Decision-tree probability | Predicted label | Nearest cluster | Cluster high share |
|---|---:|---|---|---:|
"""
for row in case_predictions.itertuples(index=False):
    summary_md += (
        f"| {row.case_id} | {row.decision_tree_probability:.3f} | "
        f"{row.predicted_label} | {row.cluster_name} | "
        f"{row.cluster_historical_high_attention_share:.1%} |\n"
    )

summary_md += """
## Interpretation limits
- This is a top-1000 head-market sample, not the full Steam market.
- Price and discount are snapshot associations, not causal effects.
- Clusters overlap; report them as exploratory personas.
- Association rules are co-occurrence patterns, not causal rules.
- The tree score is a relative screening score, not a calibrated hit forecast.
"""
(REPORT_DIR / "step2_analysis_summary.md").write_text(summary_md, encoding="utf-8")

print(f"Saved report summary: {REPORT_DIR / 'step2_analysis_summary.md'}")
print("Core outputs saved under outputs/tables, outputs/figures and outputs/reports.")

heading("FINAL CHECK")
print(f"EDA price bands: {len(price_summary)}")
print(f"EDA tags: {len(tag_summary)}")
print(f"K-Means: k=2..6 diagnostics, k={CLUSTER_K} profiles")
print(f"Classification: {len(metrics)} models, {len(prediction_table)} test cases")
print(f"Apriori: {len(sensitivity)} support thresholds, {len(representative_rules)} representative rules")
print(f"New cases: {len(case_predictions)}")
print("Analysis completed successfully.")
