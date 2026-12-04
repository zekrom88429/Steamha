# What Separates High-Attention Games in Steam's Top 1000?
## A Data-Mining Study of Price, Tags, and Positioning

**Course:** CDS3004 Data Mining  
**Group size:** 2 students  
**Presentation length:** about 13 minutes  
**Data snapshot:** March 2026  
**Analysis cohort:** 377 paid games released in 2024–2026  
**Methods:** K-Means; Decision Tree; KNN; Apriori

---

## Executive Summary

Steam is a discovery market. Price, genre, tags, and store visibility shape whether players notice a game and how they discuss it. This project studies those relationships inside a **March 2026 Kaggle snapshot of Steam's Top 1000**. All games in the sample are already successful head-market titles, so the study compares high-attention and lower-attention games *within* the Top 1000 rather than predicting success across the whole market.

The cleaned modelling cohort contains **377 paid games released in 2024–2026**. `HighAttention` is defined as the upper third of review counts within each release year. This produces **126 HighAttention** and **251 LowerAttention** games.

Three course-level methods answer complementary questions:

1. **K-Means** identifies four content personas without using the target.
2. **Decision Tree and KNN** test whether price, discount, genre, and tag features separate attention levels.
3. **Apriori** describes which tags and genres commonly co-occur.

The result is a cautious screening workflow, not a hit predictor. Premium prices and multiplayer/open-world tags over-index descriptively. High review score is not the same as high attention. The Decision Tree offers better recall/F1 and readable rules; KNN offers higher accuracy and AUC but misses more high-attention cases. The final concept cases should therefore be read as directional business evidence.

---

# 1. Background and Motivation

## 1.1 Why Steam is an interesting data-mining setting

Steam is a large digital distribution platform with strong discoverability signals. Before a player reads reviews, they encounter a price, a genre, screenshots, and community tags. These signals shape audience expectations and may influence whether a game reaches the right players.

This makes Steam useful for a data-mining project because the relevant information is structured and observable:

- price and discount are numerical;
- primary genre is categorical;
- community tags are multi-label;
- review volume is a measurable outcome.

## 1.2 Why focus on high-attention games inside the Top 1000

A market-wide "hit prediction" study would require successful and unsuccessful games. The supplied dataset contains only Top-1000 titles, so it lacks the long-tail failure group. A model trained only on these records cannot estimate the probability that an arbitrary Steam game will succeed.

The project therefore asks a narrower and more defensible question:

> **Within an already-successful head market, which positioning features distinguish games with high attention from games with lower attention?**

This is still useful. A team can use such evidence to compare a new concept with existing high-attention positions, assess whether its tag bundle is coherent, and decide what to test next.

## 1.3 Research questions

**RQ1.** Which price, discount, genre, and tag features distinguish high-attention paid games in the Top-1000 snapshot?

**RQ2.** What content-based positioning personas emerge when the target variable is not used?

**RQ3.** Which genres and tags commonly co-occur, and how sensitive are the rules to support thresholds?

**RQ4.** How can the learned models support cautious decisions for three hypothetical game concepts?

---

# 2. Data Source and Provenance

## 2.1 Dataset

- **Dataset:** Top 1000 Steam Games (2024–2026)
- **Creator:** Waddah Ali
- **Platform:** Kaggle
- **Snapshot:** March 2026
- **Raw file:** `steam_games_2026.csv`
- **Licence:** CC BY-NC-SA 4.0
- **URL:** https://www.kaggle.com/datasets/waddahali/top-1000-steam-games-20242026

The dataset combines Steam storefront metadata, store-page information, and player/review signals. The raw file contains **1,000 rows and 12 columns**.

## 2.2 Fields and analytical roles

| Column | Type | Role |
|---|---|---|
| `AppID` | Identifier | Excluded from modelling |
| `Name` | Text identifier | Excluded |
| `Release_Date` | Date | Cohort and release-year construction |
| `Primary_Genre` | Categorical | One-hot encoded |
| `All_Tags` | Multi-label text | Top-10 binary indicators; Apriori transactions |
| `Price_USD` | Numerical | Pricing feature |
| `Discount_Pct` | Numerical | Current promotion signal |
| `Review_Score_Pct` | Post-release outcome | Excluded from predictors |
| `Total_Reviews` | Target source | Excluded from predictors |
| `Steam_Deck_Status` | Categorical | Constant in this snapshot; excluded |
| `Estimated_Owners` | Derived proxy | Exactly 30 × `Total_Reviews`; excluded |
| `24h_Peak_Players` | Post-release outcome | Excluded from predictors |

## 2.3 Raw data audit

| Check | Result |
|---|---:|
| Raw rows × columns | 1,000 × 12 |
| Fully duplicated rows | 0 |
| Duplicated AppIDs | 0 |
| `Steam_Deck_Status` all `Unknown` | True |
| `Estimated_Owners == 30 × Total_Reviews` | True for all 1,000 rows |
| Missing `Release_Date` | 1 |
| Missing `All_Tags` | 14 |

---

# 3. Data Cleaning and Auditing

## 3.1 Cleaning ledger

| Step | Rows before | Rows after | Removed | Reason |
|---|---:|---:|---:|---|
| Raw CSV | 1,000 | 1,000 | 0 | Loaded raw snapshot |
| Usable release date | 1,000 | 998 | 2 | One missing date and `April 2026` is not an exact date |
| Release year 2024–2026 | 998 | 431 | 567 | Focus on recent release cohorts |
| Released by 2026-03-31 | 431 | 426 | 5 | Remove future-dated / pre-order records |
| Paid games | 426 | 389 | 37 | Free-to-play audited separately |
| Valid review volume | 389 | 377 | 12 | Remove paid games with no usable review count |

Final cohort: **377 paid games**.

## 3.2 Free-to-play audit

There are **37 free-to-play games** in the released 2024–2026 cohort.

- **30/37** have zero recorded reviews.
- **7/37** have a positive 24-hour peak.
- Example: *Marvel Rivals* has 0 recorded reviews but 106,611 peak players.

The review field is therefore incomplete for free games. Treating zero reviews as low attention would confuse data coverage with player interest. Free games are audited separately and excluded from the paid-game classification cohort.

## 3.3 Future-date audit

Five exact release dates are after 2026-03-31:

- PRAGMATA — 2026-04-16
- Forza Horizon 6 — 2026-05-18
- 007 First Light — 2026-05-27
- LEGO Batman: Legacy of the Dark Knight — 2026-05-29
- Echoes of Aincrad — 2026-07-09

`s&box` has the raw value `April 2026`; it is removed at the earlier date-validation stage.

## 3.4 Paid zero-review audit

Twelve paid records have zero recorded reviews. Several still report a review score, indicating inconsistent review fields. They are removed from the final analysis cohort.

---

# 4. Target Variable and Leakage Control

## 4.1 `HighAttention`

For each release year \(y\):

\[
HighAttention_i =
\begin{cases}
1, & TotalReviews_i > Q_{0.667}(TotalReviews \mid ReleaseYear_i) \\
0, & otherwise
\end{cases}
\]

The exact upper-third cut is the 2/3 quantile, reported as the 66.7th percentile in the technical appendix.

## 4.2 Why use a within-year definition

Review counts accumulate over time. A global threshold would systematically favour older releases because they have had more time to collect reviews. Comparing each game with games from the same release year removes much of this exposure-time artefact.

## 4.3 Yearly thresholds and class balance

| Release year | n | Threshold | HighAttention | LowerAttention | High share |
|---|---:|---:|---:|---:|---:|
| 2024 | 110 | 26,503.67 | 37 | 73 | 33.6% |
| 2025 | 181 | 15,399.00 | 60 | 121 | 33.1% |
| 2026 | 86 | 2,741.67 | 29 | 57 | 33.7% |
| **Total** | **377** | — | **126** | **251** | **33.4%** |

## 4.4 Predictor exclusions and reasons

| Excluded variable | Reason |
|---|---|
| `Total_Reviews` | Directly used to define the target |
| `Estimated_Owners` | Exactly 30 × `Total_Reviews` |
| `Review_Score_Pct` | Post-release outcome |
| `24h_Peak_Players` | Post-release outcome |
| `Release_Year` | Used to define the within-year target |
| `AppID`, `Name` | Identifier / text |
| `Release_Date` | Cohort construction only |
| `Steam_Deck_Status` | Constant in the snapshot |

All preprocessing is fitted inside training pipelines. The test set is not used for tuning or threshold selection.

---

# 5. Exploratory Data Analysis

## 5.1 Price bands

| Price band | n | HighAttention share | Difference from baseline |
|---|---:|---:|---:|
| <$10 | 64 | 32.8% | -0.6 pp |
| $10–19.99 | 113 | 16.8% | -16.6 pp |
| $20–29.99 | 88 | 30.7% | -2.7 pp |
| $30–39.99 | 39 | 53.8% | +20.4 pp |
| $40+ | 73 | 52.1% | +18.6 pp |

The pattern is not monotonic. The cheapest band is close to baseline; $10–19.99 is weakest; premium bands over-index. This is a snapshot association, not evidence that raising price causes attention.

## 5.2 Top-10 tags

| Tag | n | HighAttention share | Difference from baseline |
|---|---:|---:|---:|
| First-Person | 69 | 49.3% | +15.9 pp |
| Open World | 78 | 47.4% | +14.0 pp |
| Multiplayer | 118 | 46.6% | +13.2 pp |
| Action | 121 | 41.3% | +7.9 pp |
| Online Co-Op | 71 | 40.8% | +7.4 pp |
| Singleplayer | 119 | 36.1% | +2.7 pp |
| RPG | 81 | 35.8% | +2.4 pp |
| Adventure | 99 | 33.3% | -0.1 pp |
| Exploration | 80 | 27.5% | -5.9 pp |
| Simulation | 91 | 26.4% | -7.0 pp |

Tags are multi-label, so the percentages are not mutually exclusive.

---

# 6. K-Means Clustering

## 6.1 Method

K-Means uses only Top-10 tag indicators and `Primary_Genre` one-hot encoding. `HighAttention` is never passed to the clustering step.

We test \(k=2\ldots6\):

| k | Inertia / SSE | Silhouette |
|---:|---:|---:|
| 2 | 783.51 | 0.171 |
| 3 | 719.51 | 0.156 |
| 4 | 662.42 | 0.151 |
| 5 | 625.38 | 0.155 |
| 6 | 591.59 | 0.159 |

## 6.2 k = 4

k = 4 is selected for interpretability and usable group sizes, not because silhouette is maximised. The result should be described as exploratory content personas, not natural market segments.

| Cluster | Persona | n | HighAttention share | Median price | Median review score |
|---|---|---:|---:|---:|---:|
| C0 | RPG / strategy / builder | 99 | 21.2% | $19.99 | 88 |
| C1 | Multiplayer co-op action | 86 | 52.3% | $24.99 | 84 |
| C2 | Single-player action-adventure | 116 | 37.1% | $24.99 | 86 |
| C3 | Simulation & casual management | 76 | 22.4% | $19.99 | 83 |

## 6.3 Interpretation

C0 has the highest median review score (88) but only 21.2% high attention. C1 has the lowest median score (84) but the highest high-attention share (52.3%). High review quality and high attention are related but not interchangeable.

---

# 7. Classification

## 7.1 Evaluation design

- 80/20 stratified train/test split.
- `random_state=42`.
- Training n = 301; test n = 76 (25 high-attention).
- Five-fold stratified CV inside the training set only.
- Model selection metric: F1 for the positive class.
- Fixed threshold: 0.50.
- Test set never used for tuning or model selection.

## 7.2 Preprocessing

- Decision Tree: median imputation and one-hot encoding; no scaling.
- KNN: median imputation, standardisation, and one-hot encoding inside the KNN pipeline.

## 7.3 Training CV

| Model | Best settings | CV F1 |
|---|---|---:|
| Decision Tree | depth 4, min leaf 20 | 0.551 ± 0.045 |
| KNN | k = 7 | 0.442 ± 0.062 |

## 7.4 Test metrics

| Model | Accuracy | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
| Dummy baseline | 67.1% | 0.0% | 0.0% | 0.0% | 0.500 |
| Decision Tree | 65.8% | 48.5% | 64.0% | 55.2% | 0.700 |
| KNN | 72.4% | 62.5% | 40.0% | 48.8% | 0.792 |

## 7.5 Confusion matrices

### Decision Tree

|  | Predicted Lower | Predicted High |
|---|---:|---:|
| Actual Lower | 34 | 17 |
| Actual High | 9 | 16 |

### KNN

|  | Predicted Lower | Predicted High |
|---|---:|---:|
| Actual Lower | 45 | 6 |
| Actual High | 15 | 10 |

## 7.6 Interpretation

Accuracy alone is misleading because the Dummy baseline reaches 67.1% by predicting every case as lower attention. KNN has higher accuracy and AUC, indicating better overall ranking, but its recall is 40.0% and it misses 15 of 25 high-attention test cases. The Decision Tree has higher recall and F1 and provides readable rules. It is used for concept screening; KNN is retained as a benchmark.

## 7.7 Simplified tree rules

| Region | Rule | Prediction | Training n | Actual High | Rate |
|---|---|---|---:|---:|---:|
| 1 | Price > $30.74 | High | 97 | 51 | 52.6% |
| 2 | Price ≤ $30.74; discount ≤ 5%; Action | High | 44 | 19 | 43.2% |
| 3 | All other cases | Lower | 160 | 31 | 19.4% |

These are descriptive training-set rules, not causal effects.

---

# 8. Apriori Association Rules

## 8.1 Transaction design

Each transaction contains all tags for one game plus one `Genre=...` item.

Parameters:

- confidence ≥ 0.50;
- lift > 1.20;
- max_len = 2.

## 8.2 Threshold sensitivity

| Min support | Frequent itemsets | Rules before lift | Rules after lift |
|---:|---:|---:|---:|
| 0.03 | 350 | 115 | 103 |
| 0.05 | 166 | 60 | 53 |
| 0.08 | 70 | 24 | 19 |

## 8.3 Representative rules at support 0.05

| Rule | Support | Confidence | Lift |
|---|---:|---:|---:|
| Shooter → FPS | 5.3% | 69.0% | 8.97 |
| FPS → Shooter | 5.3% | 69.0% | 8.97 |
| Roguelike → Roguelite | 5.8% | 68.8% | 8.10 |
| Roguelite → Roguelike | 5.8% | 68.8% | 8.10 |
| Genre=Casual → Casual | 6.4% | 77.4% | 5.96 |
| Base Building → Crafting | 7.2% | 51.9% | 4.77 |
| Crafting → Base Building | 7.2% | 65.9% | 4.77 |
| JRPG → RPG | 6.1% | 95.8% | 4.46 |
| City Builder → Strategy | 5.0% | 79.2% | 4.45 |
| Crafting → Survival | 6.1% | 56.1% | 4.41 |

The rules describe co-occurrence. They do not show that one tag causes another, or that a tag bundle causes attention.

---

# 9. New-Game Decision Cases

## 9.1 Case definitions

| Case | Concept | Price | Discount | Genre | Key tags |
|---|---|---:|---:|---|---|
| A | Co-op survival crafting | $29.99 | 10% | Action | Multiplayer, Co-op, Survival, Crafting, Open World, Base Building |
| B | Premium cinematic action RPG | $59.99 | 0% | Action | Singleplayer, Action, Adventure, Action RPG, Story Rich, Open World, RPG |
| C | Cozy management simulation | $19.99 | 0% | Simulation | Simulation, Management, Strategy, Singleplayer, Sandbox, Building, Casual |

## 9.2 Tag mapping limitation

Only Top-10 tags enter the classifier.

- Case A: only Multiplayer and Open World are encoded; Co-op, Survival, Crafting, and Base Building are absent.
- Case B: Action RPG and Story Rich are absent.
- Case C: Management, Strategy, Sandbox, Building, and Casual are absent.

Case A's result should therefore be interpreted as incomplete evidence about the full concept.

## 9.3 Results

| Case | Tree probability | Prediction | Nearest persona | Historical high share |
|---|---:|---|---|---:|
| A | 0.419 (41.9%) | Lower | Multiplayer co-op action | 52.3% |
| B | 0.832 (83.2%) | High | Single-player action-adventure | 37.1% |
| C | 0.331 (33.1%) | Lower | Simulation & casual management | 22.4% |

## 9.4 Recommendations

- **Case B:** advance to validation.
- **Case A:** run a controlled concept test; do not reject solely on the tree score.
- **Case C:** reposition and retest; low price alone is not supported.

These are screening decisions, not launch forecasts.

---

# 10. Discussion

## 10.1 Price

Premium bands over-index in this snapshot, but price is not randomly assigned. Higher-priced games may have larger budgets, stronger IP, or different audience expectations. The result is descriptive.

## 10.2 Tags

Multiplayer, Open World, and First-Person over-index; Simulation is below baseline. Tags are user-generated and reflect existing perceptions, not controlled positioning levers.

## 10.3 Attention and quality

C0 has the highest median review score but a low high-attention share. C1 has the lowest median score but the highest attention share. High evaluation and high engagement are distinct outcomes.

## 10.4 Model tradeoff

The Decision Tree is better for screening because recall and F1 are higher and rules are readable. KNN has higher accuracy and AUC but lower recall.

## 10.5 Association rules

Rules are coherent but mostly semantically obvious. Their value is in describing content grammar and supporting cluster interpretation.

---

# 11. Limitations and Ethics

1. **Top-1000 selection bias:** no long-tail failures; findings do not generalise to all Steam games.
2. **Snapshot bias:** price, discount, and reviews are from March 2026, not necessarily launch.
3. **Review proxy:** attention is not sales, retention, or creative quality.
4. **Owner proxy:** owner estimates repeat review counts and are excluded.
5. **Free-to-play data quality:** many free games have zero recorded reviews despite real activity.
6. **Cluster subjectivity:** k = 4 is chosen for interpretability; cluster boundaries overlap.
7. **Small support:** some rules and tree regions contain few games.
8. **Non-causality:** associations and tree rules do not prove causal effects.
9. **Public data:** no personal data are used; the ethical risk is overclaiming commercial certainty.
10. **Transparency:** source, cleaning steps, exclusions, and modelling choices are documented.

---

# 12. Findings and Conclusion

## Three findings

1. **Price and tags carry a snapshot signal.** Premium bands and multiplayer/open-world tags over-index relative to the 33.4% baseline.
2. **High quality is not high attention.** C0 has the highest median score but lower high-attention share; C1 shows the reverse.
3. **Model choice is a tradeoff.** The Decision Tree has better recall/F1 and readable rules; KNN has higher accuracy/AUC but lower recall.

## Conclusion

Within a March-2026 Top-1000 snapshot of 377 paid games, price, genre, and tags contain useful but limited signal for attention. The project demonstrates a disciplined workflow: a bounded head-market question, auditable cleaning, leakage-safe target construction, three course-level methods, honest evaluation, and cautious concept screening.

The output is a **screening lens**, not a promise of commercial success.

---

# References

Ali, W. (2026). *Top 1000 Steam Games (2024–2026)* [Data set]. Kaggle. https://www.kaggle.com/datasets/waddahali/top-1000-steam-games-20242026

Lingnan University. (2025). *CDS3004 Data Mining course syllabus and group project rubric*. https://www.ln.edu.hk/sds/dai/ds/f/page/105561/CDS3004%20Data%20Mining%20%28Required%29.190825.pdf

Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830. https://scikit-learn.org/stable/

Raschka, S. (2024). *Mlxtend: A Python library of useful tools for day-to-day data science tasks*. https://rasbt.github.io/mlxtend/

Carless, S. (2020). How that game sold on Steam, using the “NB number.” *GameDiscoverCo*. https://newsletter.gamediscover.co/p/how-that-game-sold-on-steam-using

---

# Appendix A. Reproducibility

- `src/data_prep.py` — Step 1 cleaning and target construction.
- `src/validate_step1.py` — independent Step 1 checks.
- `src/analysis.py` — Step 2 analyses.
- `src/validate_step2.py` — independent Step 2 checks.
- `src/figures.py` — Step 3 figures.
- `src/validate_step3.py` — figure and number checks.
- `outputs/tables/step3_figure_numeric_crosswalk.csv` — figure-to-number crosswalk.
- All splits use `random_state=42`.
- All preprocessing is fitted inside training pipelines.

---

# Appendix B. AI Use Disclosure

AI assistance was used for:

- drafting and debugging Python analysis scripts;
- generating figures and checking figure-number consistency;
- drafting the report structure and presentation speaker notes;
- checking alignment with the course rubric and simplified project plan.

The group remains responsible for verifying the data, explaining every method, checking all reported numbers against saved outputs, rewriting text in its own voice where needed, and complying with the course's AI-use policy.
