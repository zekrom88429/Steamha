# CDS3004 Steam 项目·简化高分版
## 2 人小组 / 2 小时做 PPT / 只用课堂方法

> 这份是最终执行版。  
> 旧的 `CDS3004_Steam_Project_Master_Plan.md` 只留作参考，不要再照它做，因为里面有多余的 SVM、Random Forest、nested CV、repeated CV、PR-AUC、Ward、PCA、敏感性分析等，超出本次时间和小组规模。

---

# 0. 一句话定题

## 推荐题目

> **What Separates High-Attention Games in Steam's Top 1000?**  
> **A data-mining study of price, tags, and positioning**

中文：

> **Steam Top 1000 中，哪些价格、标签和内容组合与更高关注度相关？**

## 核心立场

我们不是预测“所有 Steam 游戏会不会成功”，而是：

> **在已经进入 Top 1000 的头部游戏内部，比较高关注和较低关注游戏的定位差异。**

这句话解决三个问题：

1. 数据只有成功游戏，不能预测全市场。
2. 研究问题与数据范围一致。
3. 结论可以谨慎、专业、不过度。

---

# 1. 只保留三个方法

## 方法 1：K-Means 聚类

**回答：**

> 头部游戏可以分成哪些内容定位类型？

**输入：**

- Top 10 tags 的 0/1 变量
- `Primary_Genre` one-hot

**做法：**

- k = 2–6
- 看 elbow + silhouette
- 选 k = 4
- 用 cluster profile 命名四个 group

**为什么不加 Ward / DBSCAN：**

- rubric 不要求用越多算法越好。
- K-Means 已经能回答“有哪些定位类型”。
- 多一个算法只会多一页解释，不会明显加分。

---

## 方法 2：Decision Tree + KNN

**回答：**

> 价格、折扣、类型、标签能不能区分高关注和较低关注？

**模型：**

- Dummy baseline
- Decision Tree
- KNN

**评估：**

- 80/20 stratified train/test split
- 训练集 5-fold CV
- Decision Tree 只调 `max_depth` 和 `min_samples_leaf`
- KNN 只调 `k`
- 指标：Accuracy、Precision、Recall、F1、Confusion Matrix
- AUC 只作为补充，不需要 PR-AUC

**为什么保留两个模型：**

- Decision Tree：规则最清楚，适合讲 interpretation。
- KNN：很容易解释，提供一个“模型比较”。
- 两个模型已经足够展示 model comparison，不需要 SVM / RF。

**为什么不用 SVM / Random Forest：**

- 不是不会，而是没有必要。
- 你们只有两个人、两小时做 PPT。
- 老师评的是“方法是否合适、流程是否正确、解释是否清楚”，不是模型数量。

---

## 方法 3：Apriori 关联规则

**回答：**

> 哪些标签和类型经常一起出现？

**做法：**

- 每个游戏一个 transaction
- items = tags + `Genre=...`
- `min_support` 试 0.03 / 0.05 / 0.08
- `min_confidence = 0.5`
- 看 support、confidence、lift
- 选 5 条容易解释的规则

**解释方式：**

- 这些规则是 co-occurrence，不是因果。
- 它们帮助说明“内容组合是否自然”，不是推荐系统。

---

## 最后：3 个新游戏案例

用 Decision Tree 预测 high / lower，再用 K-Means 找最近 cluster。

**输出：**

- predicted class
- 最近 cluster
- cluster 历史 high-attention share
- 一句业务建议

这是 rubric 的“apply the learnt models for decision making on new examples”。

---

# 2. 明确砍掉的内容

| 旧版内容 | 处理 | 原因 |
|---|---|---|
| SVM | 删除 | 多一个模型，解释成本高 |
| Random Forest | 删除 | 不是必需；feature importance 可用 Decision Tree 替代 |
| Nested CV | 删除 | 5-fold CV + holdout 足够 |
| 5×10 repeated CV | 删除 | 对本科小组展示过重 |
| PR-AUC | 删除 | 增加术语，不增加核心说服力 |
| Ward hierarchical clustering | 删除 | K-Means 足够 |
| PCA 2D scatter | 删除 | 不是必需；用 cluster profile heatmap 更直观 |
| Rule threshold grid（4×3） | 简化为 3 个 support | 保留敏感性，不做过密表格 |
| 价格/折扣 case sensitivity | 删除 | 主案例表足够 |
| 多个 target 定义比较 | 删除 | 只保留 within-year top third |
| 多组模型调参细节 | 放 appendix | 主 PPT 只讲核心设置 |

**原则：**

> Rubric 奖励的是“合适、正确、解释清楚”，不是“方法越多越难越好”。

---

# 3. 数据与清洗：主 PPT 只讲 3 个决定

## 最终样本

- 原始：1,000 games
- 2024–2026、已发布、付费、有效评论量：**377 games**
- High attention：**126**
- Lower attention：**251**
- High share：**33.4%**

## 清洗流水账

| Step | Rows | Decision |
|---|---:|---|
| Raw CSV | 1,000 | 原始快照 |
| Usable release date | 998 | 删除 1 个缺失 + 1 个模糊日期 |
| 2024–2026 release | 431 | 聚焦近期市场 |
| Released by 2026-03-31 | 426 | 删除 5 个未来/pre-order 记录 |
| Paid games | 389 | 免费游戏 review 数据不完整，单独 audit |
| Valid review volume | 377 | 删除 12 个 review=0 但 score 不一致的记录 |

## 主 PPT 只讲 3 句

1. **保留 2024–2026 已发布的付费游戏。**
2. **免费游戏和未来日期游戏单独 audit，不进入模型。**
3. **`Estimated_Owners` 是 `Total_Reviews × 30`，所以不能当独立变量。**

## Appendix 再放

- 14 个 missing tags → 视为空 tag set
- `Steam_Deck_Status` 全部 Unknown → 删除
- 无重复 AppID
- 1 个 missing date + 1 个 “April 2026”
- 5 个未来日期
- 37 个 free games
- 12 个 paid zero-review records

---

# 4. 目标变量：一句话解释

## 定义

> **High attention = 在同一发行年份的 paid games 中，review count 位于前 1/3。**

## 为什么

Review count 会随发行时间累积。  
2024 的游戏比 2026 的游戏有更长的曝光期。  
所以不能直接用全局 review count 排名。

## 主 PPT 只放这张表

| Release year | n | High attention | 66.7th percentile reviews |
|---|---:|---:|---:|
| 2024 | 110 | 37 | 26,504 |
| 2025 | 181 | 60 | 15,399 |
| 2026 | 86 | 29 | 2,742 |

**一句话：**

> “We compare games with other games released in the same year.”

---

# 5. 变量与防泄漏

## 进入模型的变量

| 变量 | 处理 |
|---|---|
| `Price_USD` | Decision Tree 用原价；KNN 用 `log1p` + scaling |
| `Discount_Pct` | 直接用；解释为 snapshot signal |
| `Primary_Genre` | One-hot |
| Top 10 tags | 0/1 indicator |
| `Tag_Count` | 可选，建议删除，避免增加解释成本 |

## 明确排除

| 变量 | 原因 |
|---|---|
| `AppID` | identifier |
| `Name` | text / identifier |
| `Total_Reviews` | 用来定义 target，不能做 predictor |
| `Estimated_Owners` | 等于 `Total_Reviews × 30` |
| `Review_Score_Pct` | 发布后的 outcome |
| `24h_Peak_Players` | 发布后的 outcome，且大量为 0 |
| `Steam_Deck_Status` | 本快照全部 Unknown |
| `Release_Year` | target 已按年定义；不进分类模型 |

## 特征变换

- `Log_Price = log1p(Price_USD)`：只给 KNN 用
- Top 10 tags：0/1
- Genre：one-hot
- KNN 的 numeric features：StandardScaler
- Decision Tree：不标准化，保留原始价格，方便解释

## 防泄漏

- 先 split，再在 Pipeline 内 fit scaler / encoder
- 不在 test set 上调参
- 不在 test set 上选 threshold
- 不在 test set 上选模型

---

# 6. 三个分析结果

## 6.1 EDA：价格

| Price band | n | High-attention share |
|---|---:|---:|
| <$10 | 64 | 32.8% |
| $10–19.99 | 113 | 16.8% |
| $20–29.99 | 88 | 30.7% |
| $30–39.99 | 39 | 53.8% |
| $40+ | 73 | 52.1% |

**解释：**

- 不是“越贵越好”。
- <$10 不差。
- $10–19.99 最弱。
- $30+ 明显更高。

**不要写：**

> “Higher price causes higher attention.”

**要写：**

> “In this snapshot, premium-priced games are more often in the high-attention group. This is association, not causation.”

---

## 6.2 EDA：Top tags

| Tag | High-attention rate |
|---|---:|
| First-Person | 49.3% |
| Open World | 47.4% |
| Multiplayer | 46.6% |
| Online Co-Op | 40.8% |
| Action | 41.3% |
| Singleplayer | 36.1% |
| RPG | 35.8% |
| Adventure | 33.3% |
| Exploration | 27.5% |
| Simulation | 26.4% |

Baseline = 33.4%。

**解释：**

- Multiplayer / Open World / First-Person 高于 baseline。
- Simulation / Exploration 低于 baseline。
- Tags 是多标签，比例不是互斥的。

---

## 6.3 K-Means：四个内容 personas

| Cluster | Name | n | High share | Median price | Median score | Main content |
|---|---|---:|---:|---:|---:|---|
| 0 | RPG / strategy / builder | 99 | 21.2% | $19.99 | 88 | RPG, Strategy, Singleplayer, Fantasy, Base Building |
| 1 | Multiplayer co-op action | 86 | 52.3% | $24.99 | 84 | Multiplayer, Online Co-Op, Co-op, Action, Open World |
| 2 | Single-player action-adventure | 116 | 37.1% | $24.99 | 86 | Action, Adventure, Singleplayer, Action-Adventure, RPG |
| 3 | Simulation & casual management | 76 | 22.4% | $19.99 | 83 | Simulation, Sandbox, Management, Building, Strategy |

**方法：**

- K-Means k=2–6
- elbow + silhouette
- k=4 for interpretability
- silhouette around 0.15 → clusters overlap, so call them **exploratory personas**

**最重要的一句：**

> **High attention ≠ high review score.**  
> RPG cluster has the highest median score (88), but only 21.2% high attention.  
> Multiplayer co-op has the lowest median score (84), but 52.3% high attention.

这是很好的 discussion point，而且不复杂。

---

## 6.4 Decision Tree vs KNN

| Model | Accuracy | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
| Dummy baseline | 0.671 | 0.000 | 0.000 | 0.000 | 0.500 |
| Decision Tree | 0.658 | 0.485 | 0.640 | **0.552** | 0.700 |
| KNN | **0.724** | **0.611** | 0.440 | 0.512 | **0.807** |

**Confusion matrices：**

- Decision Tree: `[[34, 17], [9, 16]]`
- KNN: `[[44, 7], [14, 11]]`

**解释：**

- KNN has higher accuracy and AUC.
- Decision Tree has higher recall and F1.
- For “finding potential high-attention candidates”, Decision Tree is preferred because it catches more positives and gives readable rules.
- Dummy accuracy is 67.1%, but it predicts everyone as lower attention; accuracy alone is misleading.

**Decision Tree 规则示例：**

- Price > about $30.74 → high attention
- Price < about $30.74 and discount > 5% → lower attention
- Lower price + Action genre + no discount → mixed, but rules still show price and genre interaction

> 不需要在 PPT 里解释每一个 split。只讲 2–3 条主要规则。

---

## 6.5 Apriori：tag combinations

**参数：**

- min_support = 0.05
- min_confidence = 0.5
- lift > 1.2
- max_len = 2

**Top rules：**

| Rule | Support | Confidence | Lift |
|---|---:|---:|---:|
| FPS → Shooter | 5.3% | 69.0% | 8.97 |
| Roguelite → Roguelike | 5.8% | 68.8% | 8.10 |
| Base Building → Crafting | 7.2% | 51.9% | 4.77 |
| JRPG → RPG | 6.1% | 95.8% | 4.46 |
| City Builder → Strategy | 5.0% | 79.2% | 4.45 |

**阈值敏感性：**

| min_support | frequent itemsets | rules |
|---:|---:|---:|
| 0.03 | 285 | 67 |
| 0.05 | 131 | 34 |
| 0.08 | 49 | 7 |

**解释：**

- 阈值越高，规则越少。
- 高-lift 规则大多是语义相近的 tags。
- 这说明 tag 结构是合理的，也帮助解释 cluster。
- 这些规则是 co-occurrence，不是因果。

---

# 7. 新案例决策

| Case | Concept | Price | Discount | Genre | Key tags |
|---|---|---:|---:|---|---|
| A | Co-op survival crafting | $29.99 | 10% | Action | Multiplayer, Co-op, Survival, Crafting, Open World, Base Building |
| B | Premium cinematic action RPG | $59.99 | 0% | Action | Singleplayer, Action, Adventure, Action RPG, Story Rich, Open World, RPG |
| C | Cozy management simulation | $19.99 | 0% | Simulation | Simulation, Management, Strategy, Singleplayer, Sandbox, Building, Casual |

## 决策表

| Case | Decision Tree score | Predicted class | Nearest cluster | Cluster high share | Recommendation |
|---|---:|---|---|---:|---|
| A | 0.419 | Lower / borderline | Multiplayer co-op action | 52.3% | Model and cluster disagree. Treat as a testable concept, not a guaranteed hit. |
| B | 0.832 | High | Single-player action-adventure | 37.1% | Strongest case. Proceed to further validation. |
| C | 0.331 | Lower | Simulation & casual management | 22.4% | Reposition or differentiate; do not rely on low price alone. |

**展示时的解释：**

> Case A is interesting because the model says lower but the cluster says high.  
> This shows why we use both prediction and exploration: the decision is not automatic.

这就是“有 insight”而不需要复杂模型。

---

# 8. 11 页 PPT 最终结构

> 目标时长：10–12 分钟。  
> A 讲 1–6 页；B 讲 7–11 页。  
> 每页一个 message，最多 3 个 bullet。

## Slide 1 — Title

**On slide:**

> **What Separates High-Attention Games in Steam's Top 1000?**  
> A data-mining study of price, tags, and positioning  
> CDS3004 Group Project  
> [Name 1] · [Name 2]

**Speaker A（20 秒）：**

> “We study the top 1000 Steam games. Our question is what distinguishes games that receive high attention from other games in the same head-market.”

**Visual：**

- 1,000 / 377 / 126 三个大数字

---

## Slide 2 — Problem and scope

**Title:**

> **We study differences inside the top 1000, not the whole Steam market**

**On slide:**

- Data: March 2026 top-1000 snapshot
- Scope: paid games released 2024–2026
- Constraint: no long-tail failures; reviews are a proxy for attention
- Alternative rejected: global “hit prediction” and sales regression

**Speaker A（60 秒）：**

> “A common mistake is to say this data can predict Steam success. It cannot, because every game is already a top-1000 title. Instead, we compare high-attention and lower-attention games inside this head-market. We also reject a sales regression because estimated owners are just 30 times reviews.”

**Visual：**

- 3 boxes: “Cannot study failure” / “Cannot use owner as independent sales” / “Can compare within top 1000”

---

## Slide 3 — Data preparation

**Title:**

> **From 1,000 raw games to 377 paid games**

**On slide:**

- 1,000 → 998 valid dates → 431 recent → 426 released → 389 paid → 377 valid reviews
- Free games and future releases kept in audit, not in model
- 30/37 free games have zero review count but some have high player peaks

**Speaker A（60 秒）：**

> “We do not just clean data by deleting rows. Each step has a reason. Free-to-play review data is especially incomplete, so we audit it separately instead of treating zero reviews as low attention.”

**Visual：**

- horizontal pipeline with 6 boxes
- small callout: “Marvel Rivals: 0 reviews, 106k peak”

---

## Slide 4 — Target and leakage

**Title:**

> **High attention is defined within each release year**

**On slide:**

- High attention = top third of review count among paid games in the same release year
- Target: 126 high / 251 lower
- Excluded predictors: reviews, owners, review score, peak players
- Transformation: log price, tag indicators, one-hot genre

**Speaker A（60 秒）：**

> “We compare games released in the same year because review count grows with time. We also remove variables that are either created from the target or measured after release.”

**Visual：**

- year threshold table
- small red “leakage” icons over Total_Reviews, Estimated_Owners, Review_Score, 24h_Peak

---

## Slide 5 — EDA: price and tags

**Title:**

> **Premium price and multiplayer tags over-index on high attention**

**On slide:**

- Price band: $30+ highest; $10–19.99 lowest
- Tags: First-Person, Open World, Multiplayer above 33.4% baseline
- Simulation and Exploration below baseline

**Speaker A（75 秒）：**

> “Price is not a simple line. The cheapest group is not the worst, but the $10–19.99 group is weakest, while premium games are more often in the high-attention group. For tags, multiplayer and open-world games are above the baseline.”

**Visual：**

- left: price band bar chart
- right: top tag dot plot with baseline line

---

## Slide 6 — Clustering

**Title:**

> **K-Means finds four interpretable content personas**

**On slide:**

- K-Means on top-10 tags + genre
- k=2–6; choose k=4 for interpretability
- Four personas: RPG/strategy, multiplayer co-op, single-player action, simulation/casual
- Multiplayer co-op: 52.3% high attention; RPG/strategy: 21.2%

**Speaker A（75 秒）：**

> “K-Means does not use the high-attention label. It groups games by content only. The four groups are easy to name. The most interesting result is that the group with the highest review score is not the group with the highest attention.”

**Visual：**

- heatmap: 4 clusters × top tags
- right side: high-attention share bars

**End of Speaker A.**

---

## Slide 7 — Classification design

**Title:**

> **Decision Tree vs KNN: a simple, fair comparison**

**On slide:**

- 80/20 stratified split
- 5-fold CV on training set
- Decision Tree: tune depth and leaf size
- KNN: tune k
- Numeric scaling only for KNN
- Compare with Dummy baseline

**Speaker B（60 秒）：**

> “We compare two models that are both taught in the course. The Decision Tree is for readable rules. KNN is a simple distance-based benchmark. All preprocessing is fitted inside the training pipeline.”

**Visual：**

- simple 4-step pipeline: split → preprocess → CV → test

---

## Slide 8 — Classification results

**Title:**

> **Decision Tree is better for screening; KNN has higher accuracy**

**On slide:**

- Dummy accuracy 67.1%, F1 0
- Decision Tree: accuracy 65.8%, F1 55.2%, recall 64.0%
- KNN: accuracy 72.4%, F1 51.2%, recall 44.0%
- Decision Tree selected for interpretation and balanced detection

**Speaker B（75 秒）：**

> “Accuracy alone is misleading because the majority class is 67%. KNN has higher accuracy, but it misses more high-attention games. The Decision Tree has better F1 and recall, and its rules are easier to explain. We therefore use the tree for the new-concept decisions.”

**Visual：**

- grouped bar: accuracy / precision / recall / F1
- small confusion matrix for Decision Tree

---

## Slide 9 — Decision Tree rules

**Title:**

> **The tree highlights price, discount, and genre**

**On slide:**

- Price > about $30.74 → high-attention branch
- Low price + discount > 5% → lower-attention branch
- Action genre strengthens the high-attention branch
- Price/discount are snapshot associations, not causal effects

**Speaker B（60 秒）：**

> “The tree is easy to read. It first splits on price, then discount, then Action genre. We do not claim that raising price causes attention. The tree describes the observed snapshot.”

**Visual：**

- small decision tree diagram with only 2–3 levels
- no need to show all leaves

---

## Slide 10 — Association rules and new concepts

**Title:**

> **Tag bundles are coherent; the model gives a practical decision table**

**On slide:**

- Strong rules: FPS→Shooter, Roguelite→Roguelike, JRPG→RPG
- Threshold sensitivity: 67 → 34 → 7 rules as support rises
- Case A: borderline
- Case B: high
- Case C: lower

**Speaker B（90 秒）：**

> “Apriori confirms that tags form coherent content bundles. We then apply the tree and clusters to three hypothetical games. Case B is strongest. Case A is interesting because the model says lower but the nearest cluster has a high historical share, so we treat it as a concept to test. Case C needs repositioning.”

**Visual：**

- left: top-5 rule table
- right: 3-case decision table

---

## Slide 11 — Limitations and conclusion

**Title:**

> **The model is a screening tool, not a hit predictor**

**On slide:**

- Top-1000 selection bias
- Snapshot price/discount; review count is a proxy
- Clusters overlap; rules have small support
- Main takeaway: price, discount, genre, and tags contain useful but limited signal
- Simple methods + careful data handling are enough to support a decision

**Speaker B（45 秒）：**

> “The data cannot predict a market-wide hit. But within this head-market, our workflow turns three simple techniques into a practical screening process. The value is in the data discipline and the clear decision logic, not in using the most complex model.”

**Visual：**

- 2-column “Can / Cannot” table
- final one-line takeaway

---

# 9. 2 小时做 PPT 的时间表

> 假设：所有 figures/tables 已从 notebook 导出。  
> 不要在 2 小时内重新跑复杂模型；PPT 阶段只做整理与排版。

| Time | Task | Output |
|---|---|---|
| 0:00–0:10 | 定 11 页结构，分配 A/B | 一页 outline |
| 0:10–0:25 | 建统一模板、标题、第 1–4 页 | 前 4 页 |
| 0:25–0:45 | 放 EDA + cluster 图，写第 5–6 页 | 前 6 页 |
| 0:45–1:05 | 放 model comparison + tree，写第 7–9 页 | 前 9 页 |
| 1:05–1:20 | 放 Apriori + case table，写第 10–11 页 | 完整 deck |
| 1:20–1:35 | 每人写 5 句 speaker notes | 讲稿 |
| 1:35–1:50 | 计时排练一次 | 时间调整 |
| 1:50–2:00 | 检查数字、标题、拼写、文件名 | 可提交版本 |

## 2 小时内的分工

**A：**
- Slides 1–6
- 数据清洗、目标、EDA、clustering
- 负责把“为什么”讲清楚

**B：**
- Slides 7–11
- 分类、规则、案例、限制
- 负责把“结果怎么用”讲清楚

## 不要做

- 不要给 11 页都加动画。
- 不要每页超过 3 个 bullet。
- 不要把 notebook code 截图放上去。
- 不要在 PPT 里解释所有超参数。
- 不要加 SVM / RF / nested CV。
- 不要临时改 target 或重做模型。

---

# 10. 2 人 10 分钟讲法

## Speaker A：约 5 分钟

1. 题目与问题（20s）
2. 范围与限制（60s）
3. 清洗（60s）
4. Target + leakage（60s）
5. EDA（75s）
6. Clustering（75s）

## Speaker B：约 5 分钟

7. Classification design（60s）
8. Results（75s）
9. Tree rules（60s）
10. Apriori + cases（90s）
11. Limitations + conclusion（45s）

**总时长：约 10 分钟 30 秒，留 30 秒缓冲。**

---

# 11. Rubric 覆盖检查

| Rubric item | 本方案如何覆盖 |
|---|---|
| Problem definition | Slide 2：问题、约束、替代方案 |
| Solution design | 三方法 + decision layer；不是堆模型 |
| Collect/load data | Raw 1,000 + cleaning pipeline |
| Feature characteristics | appendix data dictionary |
| Missing/noisy data | missing dates, future records, free games, zero reviews |
| Feature selection | remove IDs/leakage/constant；Top 10 tags |
| Feature transformation | log price, indicator, one-hot, scaling for KNN |
| Visualization | cleaning, target, price, tags, cluster, model, tree, rules |
| Different techniques | K-Means, Decision Tree, KNN, Apriori |
| Model learning | Pipeline, 5-fold CV, small grid |
| Evaluation | holdout + CV + Dummy + confusion matrix + F1 |
| Interpretation | price/discount association, attention≠score, cluster overlap |
| New examples | 3-case decision table |
| Presentation | 11 pages, 2 speakers, timed rehearsal |

---

# 12. 老师可能问的 8 个问题

## Q1：为什么只用 top 1000？

因为数据只提供 top-1000 snapshot。我们明确不把结论外推到长尾市场，而是在头部市场内部比较定位差异。这是 scope，不是缺陷。

## Q2：为什么不预测销量？

因为 `Estimated_Owners = Total_Reviews × 30`，它不是独立销量。用它做回归会循环。

## Q3：为什么用 top third？

因为它给出约 1:2 的类别比例，正类有 126 个，足够做分类和评估；top 10% 会太小且不稳定。

## Q4：为什么不用 SVM / Random Forest？

因为本项目要比较“可解释的简单模型”，而不是追求模型数量。Decision Tree + KNN 已能回答研究问题，而且课堂已经覆盖。

## Q5：为什么 KNN accuracy 更高，却选 Decision Tree？

因为 KNN 漏掉更多高关注游戏；Decision Tree 的 recall/F1 更高，而且规则可解释。我们的目标是筛选候选，不是最大化多数类 accuracy。

## Q6：为什么 silhouette 不高还做 clustering？

因为 clusters 有重叠。我们不声称发现自然市场分区，只把它们当作 exploratory content personas。

## Q7：association rules 能说明因果吗？

不能。它们只说明 tags 经常一起出现。我们用它描述内容结构，不做因果推断。

## Q8：这个模型能预测爆款吗？

不能。它只能在 Top-1000 cohort 内给 relative screening score。真正的爆款预测需要更多变量和全市场样本。

---

# 13. 最终提交清单

## 数据/分析

- [ ] 377 个 paid games
- [ ] high = 126，lower = 251
- [ ] within-year top third 写清楚
- [ ] 删除 leakage variables
- [ ] 80/20 split + 5-fold CV
- [ ] Dummy baseline
- [ ] DT/KNN 指标 + confusion matrix
- [ ] K-Means k selection + profiles
- [ ] Apriori 3 个 support 阈值
- [ ] 3 个新案例

## PPT

- [ ] 11 页以内
- [ ] A 讲 1–6，B 讲 7–11
- [ ] 每页 1 个 message
- [ ] 图表有标题、轴、单位、n
- [ ] 10–12 分钟
- [ ] 至少排练 1 次
- [ ] 不出现 SVM/RF/nested CV/PR-AUC

## 合规

- [ ] Kaggle dataset 引用
- [ ] CC BY-NC-SA 4.0 license
- [ ] AI 使用披露
- [ ] 不把 correlation 写成 causation
- [ ] 不把 top-1000 写成全部 Steam

---

# 14. 一句话总结

> **这个项目不需要“更难的模型”，需要的是：一个诚实的问题、一个干净的样本、三个课堂方法、一个清楚的决策表。**  
> 做到这四点，就已经完整覆盖 rubric，而且比同学的项目更稳、更容易讲清楚。
