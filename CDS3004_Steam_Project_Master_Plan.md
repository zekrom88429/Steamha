# CDS3004 Steam 项目高分可执行总纲（v2）

> 目标：在 **Steam Top 1000** 数据上，做一个 **课堂内容范围内、逻辑严密、可复现、严格对齐 rubric** 的小组项目。  
> 核心策略：不追求“预测爆款”的夸张结论，而是研究 **“在已经进入 Top 1000 的头部游戏里，哪些定价、标签、类型和内容组合与高关注度相关”**。  
> 结论先行：现有草稿的骨架是对的，但要做 7 个关键修订，尤其是 **样本口径、未来日期、免费游戏审计、目标定义、模型选择叙事、关联规则与决策交付**。

---

## 0. 一句话项目定位

**题目建议：**

> **What Distinguishes High-Attention Games Within Steam's Top 1000? A Data Mining Study of Price, Tags, and Positioning**  
> 中文：**Steam Top 1000 头部游戏的高关注度定位分析：价格、标签与内容组合的数据挖掘**

这个题目比 “What makes a Steam hit?” 更严谨，因为数据本身只包含头部游戏，不能代表全部 Steam 市场。

---

## 1. 先把 rubric 拆开：老师到底在看什么

### 1.1 Group Project Rubric（项目评分）

| Rubric criterion | 老师要看到的证据 | 我们的对应设计 |
|---|---|---|
| Problem definition | 清楚说明问题、限制、替代方案 | 明确“Top 1000 内部的高关注度差异”，列出自变量限制、快照限制、幸存者偏差；比较单分类、销量回归、全样本目标等替代方案 |
| Solution design | 方案与问题强相关，方法解释清楚，有一定新意 | “聚类 + 分类 + 关联规则 + 新案例决策”三视角，不是堆模型；每个方法回答不同问题 |
| Collect/load data, feature characteristics, missing/noisy data (LO5) | 数据来源、字段类型、缺失/噪声处理 | 1000 行原始数据、数据字典、清洗日志、免费游戏审计、未来日期审计、异常评论数审计 |
| Feature selection (LO5) | 选相关特征、删无关特征 | 删除 ID/名称、常数 `Steam_Deck_Status`、泄漏字段；保留价格、折扣、类型、Top 15 标签；用方差/相关性/模型重要性做检查 |
| Feature transformation (LO5) | 合理变换、生成新特征、设置正确 | `log1p(Price)`、标签 0/1 指示变量、`Tag_Count`、类型合并、标准化、One-Hot |
| Data visualization (LO5) | 图正确、标题/单位/图例完整 | 8–10 张图：清洗流程、目标定义、价格/标签 EDA、聚类、模型评估、关联规则 |
| Apply different data mining techniques (LO3) | 对数据一致地使用合适方法 | K-Means + Ward、Decision Tree + KNN + SVM + Random Forest、Apriori |
| Learn models from data (LO4) | 流程和参数正确，模型有效 | Pipeline、分层划分、5 折 CV、网格搜索、固定随机种子 |
| Evaluate performance (LO6) | 正确划分 train/test/validation，合适指标 | 80/20 分层留出、5×10 repeated stratified CV、ROC-AUC、PR-AUC、F1、混淆矩阵、Dummy baseline |
| Interpret results (LO7) | 解释正确、有洞察、限制评估到位 | 价格/折扣关联、聚类画像、标签规则；明确指出相关不等于因果 |
| Deliver learned models (LO7) | 对新案例做决策 | 3 个假设游戏概念，输出模型分数、最近 cluster、历史高关注比例、敏感性建议 |

### 1.2 Presentation Rubric（展示评分）

| 评分点 | 高分做法 |
|---|---|
| 时间分配与节奏 | 15 分钟版：16 页左右，每页 45–60 秒；提前排练 2 次 |
| 逻辑清晰、内容相关 | 一条主线：问题 → 数据 → 目标 → EDA → 聚类 → 分类 → 关联 → 决策 → 限制 |
| 工具使用 | 一页一个 message；大数字、清晰标题、统一配色；避免大段文字 |
| 肢体语言/眼神/声音 | 不照读稿；每页只记 3 个关键词；组员之间自然衔接 |
| 吸引注意力 | 开头用“Top 1000 不是全部 Steam”制造认知冲突；结尾用“模型能排序，但不能保证爆款”收束 |
| 着装/语法/发音 | 正式、简洁；提前核对术语发音（Apriori, silhouette, stratified, leakage） |

---

## 2. 当前草稿最值得修正的 7 个点

### 修正 1：不要把“Top 1000”说成“全部 Steam”

现有数据是 **March 2026 top-1000 snapshot**，不是全市场随机样本。  
正确说法：

> “2024–2026 releases within a March 2026 top-1000 Steam snapshot”

不要说：

> “the top 1000 games released in 2024–2026”

因为数据里还有 2006–2023 的游戏，且所有行都是头部游戏。这个边界会直接影响结论的外部效度。

### 修正 2：未来日期必须单独处理

数据里有 5 个发布日期晚于 2026-03-31 的记录，例如 Forza Horizon 6、PRAGMATA、007 First Light。  
这些是 pre-order/announcement 性质，评论数为 0，不应进入“已发布游戏”的分析样本。  
做法：保留在审计表，主分析排除。

### 修正 3：免费游戏要单独审计，不要直接混入 paid-game 模型

在 2024–2026 已发布样本中，37 个免费游戏里有 30 个 `Total_Reviews = 0`，但其中一些 24h peak 很高：

- Marvel Rivals：0 reviews，106,611 peak
- IdleOn：0 reviews，11,081 peak
- Palia：0 reviews，5,140 peak

这说明免费游戏的评论量字段存在系统性缺失/口径问题，不是“真的没人关注”。  
因此主模型限定为 **paid games with valid review volume**，免费游戏只做 audit，不混入目标。

### 修正 4：付费游戏里 0 评论也不能简单当作“低关注”

付费样本中也有 12 个 `Total_Reviews = 0` 但 `Review_Score_Pct > 0` 的记录。  
评论数为 0 却有评分，说明评论量字段不完整，而不是真正的 0。  
做法：主模型排除这些记录；清洗日志中说明原因。

### 修正 5：`Estimated_Owners` 不能作为独立变量

数据里 `Estimated_Owners = Total_Reviews × 30` 完全成立。  
它不是独立销量，而是评论数的线性变换。  
做法：从预测变量中删除，只在限制部分说明 Boxleiter proxy 的问题。

### 修正 6：目标不要用全局 review count

全局 review count 会被发行年份/曝光时间严重混淆。2024 的游戏比 2026 的游戏多积累了两年评论。  
做法：**within-release-year upper third**：

\[
HighAttention_i = 1\left[TotalReviews_i > Q_{2/3}(TotalReviews \mid ReleaseYear_i)\right]
\]

这样 2024、2025、2026 各自内部比较，类别约为 1:2，既平衡又公平。

### 修正 7：模型叙事要围绕“排序/筛选”，不要围绕“预测爆款”

即使 SVM 的 holdout AUC 不错，也不能说“能预测爆款”。  
正确叙事：

> “The model provides a relative screening score within the observed top-title cohort. It is not a guarantee of commercial success.”

这样既符合数据限制，也能拿到 interpretation / limitations 的高分。

---

## 3. 最终研究边界

### 3.1 数据范围

- 原始数据：1,000 行，12 列，March 2026 snapshot。
- 主分析：2024–2026 已发布、付费、评论量有效的游戏。
- 最终建模样本：**377 个 paid games**。
- 高关注组：126 个（33.4%）；低关注组：251 个（66.6%）。
- 免费游戏：37 个，单独 audit，不进入主模型。
- 未来日期：5 个，单独 audit，不进入主模型。

### 3.2 清洗流水账（建议直接放报告/PPT）

| Step | Rows before | Rows after | Reason |
|---|---:|---:|---|
| Raw CSV | 1,000 | 1,000 | Loaded as-is |
| Valid/usable release date | 1,000 | 998 | 1 missing date + 1 ambiguous “April 2026” |
| Release year 2024–2026 | 998 | 431 | Recency window |
| Observed by 2026-03-31 | 431 | 426 | Remove 5 future-dated/pre-order records |
| Paid games | 426 | 389 | Remove 37 free-to-play records (audited separately) |
| Valid review volume | 389 | 377 | Remove 12 paid records with `Total_Reviews = 0` but inconsistent review score |

> 说明：旧草稿的 cleaning log 是 1000 → 999 → 432 → 394 → 377。  
> v2 的差异来自：把 “April 2026” 视为 ambiguous date，并在 paid filter 前先删除未来日期。两种都可以解释，但 v2 更干净、更容易 defend。

### 3.3 关键限制

- Top-1000 survivor/head-title bias：没有长尾失败游戏。
- Snapshot bias：价格、折扣、标签是抓取时点状态，不是首发状态。
- Review count ≠ sales；`Estimated_Owners` 只是 30× reviews。
- Free-to-play review data 不完整。
- `Primary_Genre` 只是第一个 genre，不是完整类型。
- Tags 是用户标签，最多 10 个，存在 platform/user bias。
- 聚类是 exploratory personas，不是自然市场分区。
- 关联规则是 co-occurrence，不是因果。
- 模型分数是 screening score，不是 calibrated probability。

---

## 4. 核心逻辑链：为什么这样，下一步为什么

### Step 1：先定决策问题，不要先定模型

**问题：** 一个游戏团队/发行商在已有头部市场里，如何判断新概念的定位是否有机会获得较高关注？

**为什么不是“预测成功/失败”？**  
因为数据只有 Top 1000，没有失败游戏。用这个数据预测“成功”会产生 selection bias，也无法代表全市场。

**所以：** 把问题改成“在 Top 1000 内部，哪些定位特征区分高关注与较低关注”。这是数据能回答的问题。

### Step 2：先定义样本，再定义目标

**为什么？**  
如果先把所有游戏混在一起，免费游戏的缺失评论、未来日期、0 评论记录会污染目标。  
所以先做 cohort：

> 2024–2026 已发布、付费、评论量有效。

**为什么 paid-only？**  
免费游戏的 review count 字段不可靠；如果混入，Marvel Rivals 这种高活跃游戏会被误标为低关注。  
这不是“歧视 free-to-play”，而是**测量口径不一致**。

### Step 3：目标用 within-year upper third

**为什么？**  
Review count 随时间累积。2024 的游戏天然比 2026 的游戏有更多评论。  
Within-year percentile 让每年内部比较，减少 exposure time 混淆。

**为什么 upper third？**  
- 类别约 1:2，不会像 top 10% 那样极端不平衡。
- “高关注”有明确业务含义。
- 仍然保留足够多的正类（126 个）用于分类和评估。

### Step 4：先 EDA，再建模

**为什么？**  
EDA 先告诉你：
- review count / price 的偏态 → 需要 log transform。
- price band 与 attention 不是简单线性 → 需要分箱图。
- tags 是高维 multi-label → 需要 indicator / transaction 两种表示。
- free games 和 0-review records 的异常 → 需要清洗决策。

没有 EDA 直接建模，容易把异常值和泄漏变量带进去。

### Step 5：先聚类，再分类

**为什么先聚类？**  
聚类不使用 label，先发现内容定位结构；它为后面的分类结果提供“segment context”。

**为什么再分类？**  
分类回答“这些定位特征是否能区分高/低关注”，并给出可评估的 predictive performance。

**两者关系：**  
聚类回答“有哪些定位类型”，分类回答“这些类型/特征是否有区分力”。不要把它们混成一个模型。

### Step 6：关联规则用来解释“内容组合”

**为什么？**  
分类模型告诉你价格/折扣/类型更重要，但不告诉你哪些 tag 经常一起出现。  
Apriori 可以给出：
- 内容语法：`Simulation + Strategy → City Builder`
- 高关注组合：`Souls-like → High Attention`（探索性）

**注意：** 规则是 co-occurrence，不是因果，也不是推荐系统的“买了 A 就买 B”。

### Step 7：最后做新案例决策

**为什么放在最后？**  
因为决策需要同时用到：
- 分类模型的 score
- 最近 cluster 的历史高关注比例
- 关联规则的内容组合
- 价格/折扣敏感性

这正好对应 rubric 的 “Apply the learnt models for decision making on new examples”。

### Step 8：最后写限制，不要最后才想限制

**为什么？**  
限制不是“扣分项”，而是 interpretation 的一部分。  
主动写清楚 Top-1000 bias、snapshot bias、review proxy、cluster subjectivity、rule support 小，反而会显得更专业。

---

## 5. 变量、特征工程与防泄漏

### 5.1 字段角色表

| Column | Type | Role | Treatment |
|---|---|---|---|
| `AppID` | Identifier | 唯一 ID | 不进入模型 |
| `Name` | Text | 游戏名 | 不进入模型；仅用于案例/错误分析 |
| `Release_Date` | Date | 发行日期 | 用于 cohort、release year；不进入分类模型 |
| `Primary_Genre` | Categorical | 主类型 | One-Hot；稀有类型合并为 Other |
| `All_Tags` | Multi-label text | 社区标签 | 拆分为 Top 15 indicator；Apriori 用完整 transaction |
| `Price_USD` | Numerical | 价格 | `Log_Price = log1p(Price_USD)` |
| `Discount_Pct` | Numerical | 当前折扣 | 进入主模型；但明确是 concurrent signal，不是 pre-launch causal variable |
| `Review_Score_Pct` | Numerical | 好评率 | 仅描述性分析；不进入预测变量 |
| `Total_Reviews` | Numerical | 评论数 | 只用于构造 target；不进入预测变量 |
| `Steam_Deck_Status` | Categorical | Deck 兼容性 | 本快照全部 Unknown，删除 |
| `Estimated_Owners` | Numerical proxy | 拥有量估计 | 删除：恰好 30×Total_Reviews |
| `24h_Peak_Players` | Numerical | 24h 峰值 | 仅描述性；不进入预测变量 |

### 5.2 目标变量

\[
HighAttention_i =
\begin{cases}
1, & TotalReviews_i > Q_{2/3}(TotalReviews \mid ReleaseYear_i)\\
0, & otherwise
\end{cases}
\]

建议在报告中同时给出：
- 每年 threshold
- 每年 high/low 数量
- overall high share
- 与全局 top-third 的对比（说明为什么 within-year 更合理）

### 5.3 特征工程

1. **Log price**  
   \[
   LogPrice = \ln(1 + PriceUSD)
   \]
   原因：价格右偏，距离模型（KNN/SVM）对尺度敏感。

2. **Tag indicators**  
   取 cohort 内出现频率最高的 15 个 tag，生成 0/1 变量。  
   注意：频率选择不使用 label，不构成 label leakage；但要在报告中说明。

3. **Tag count**  
   \[
   TagCount = \text{number of non-empty tags}
   \]
   表示 store-page 信息丰富度。

4. **Genre grouping**  
   保留 Action, Adventure, Indie, RPG, Casual, Simulation, Strategy, Racing, Massively Multiplayer；其余归为 Other。

5. **Standardization / One-Hot**  
   在 Pipeline 内完成；绝不能在全数据上先 fit 再 split。

6. **Apriori transaction**  
   每个游戏是一个 transaction：tags + `Genre=...`；可选的扩展版本加入 `High_Attention` 作为 outcome item，仅用于探索性规则。

### 5.4 防泄漏铁律

- `Total_Reviews` 不能作为 predictor，因为 target 由它构造。
- `Estimated_Owners` 不能作为 predictor，因为它是 30×Total_Reviews。
- `Review_Score_Pct` 不能作为 predictor，因为它是发布后的结果。
- `24h_Peak_Players` 不能作为 predictor，因为它是发布后的结果，而且大量为 0。
- `Steam_Deck_Status` 是常数，删除。
- `AppID` / `Name` 是 identifier/text，不进入模型。
- 所有 imputer/scaler/encoder 只在训练 fold 内 fit。
- 不在 test set 上调 threshold 或选模型。

### 5.5 Feature selection 的写法

不要只写“we selected features”。建议写成四层：

1. **Domain filter**：删除 ID、名称、常数、泄漏字段。
2. **Variance filter**：`Steam_Deck_Status` 在本快照没有方差；`Is_Free` 在 paid-only 样本中也是常数。
3. **Redundancy filter**：检查数值变量相关性；不要同时放 `Price_USD` 和 `Log_Price`。
4. **Model-based check**：用 Random Forest / Decision Tree importance 做 post-hoc 解释；若某个 tag importance 接近 0，说明它更多是描述性信号，而不是增量预测信号。

---

## 6. 三个分析视角 + 决策交付

### View 1：Clustering —— 有哪些内容定位画像？

**目的：** 不借助 label，发现 Top paid games 的内容定位结构。

**特征：**
- Top 15 tag indicators
- `Primary_Genre` one-hot
- 可选：`Tag_Count`（建议不加，避免 cluster 被信息量而非内容主导）

**方法：**
- K-Means，k = 2…6
- 记录 inertia、silhouette
- Ward hierarchical clustering 作为 robustness check，计算 ARI
- PCA 2D 仅用于 visualization，不用于 clustering

**建议选择 k=4 的理由：**
- 轮廓系数在 k=2–5 之间比较平，没有唯一最优 k。
- k=4 给出 4 个可解释、非空、业务上可命名的 segment。
- 与 Ward 的 ARI 约 0.45，说明结构有一定一致性。
- 不要声称“自然市场分区”；写 “exploratory content personas”。

**当前预跑画像：**

| Cluster | n | High-attention share | Median price | Median score | Dominant content |
|---|---:|---:|---:|---:|---|
| Story-rich RPG / fantasy | 65 | 16.9% | $24.99 | 87 | RPG, Adventure, Story Rich, Singleplayer, Fantasy |
| Action / action-adventure | 130 | 40.0% | $26.79 | 85 | Action, Singleplayer, Adventure, RPG, Action-Adventure |
| Multiplayer co-op / open-world | 81 | 49.4% | $23.99 | 84 | Multiplayer, Online Co-Op, Co-op, Open World, Survival |
| Simulation / strategy / casual | 101 | 22.8% | $19.99 | 86 | Simulation, Strategy, Singleplayer, Sandbox, Management |

**关键洞察：**  
高关注 ≠ 高评价。Story-rich RPG 的 median review score 最高（87），但 high-attention share 只有 16.9%；Multiplayer co-op 的 attention 最高（49.4%），但 median score 84。  
这个对比非常适合放在 PPT，能体现“interpretation 有洞察”。

---

### View 2：Classification —— 能否区分高关注？

**目的：** 用价格、折扣、类型、标签预测 `High_Attention`，并比较模型。

**候选模型：**
- Dummy baseline（多数类）
- Decision Tree（可解释规则）
- KNN（局部相似）
- SVM（RBF kernel，非线性边界）
- Random Forest（ensemble，feature importance；syllabus 有覆盖）

**预处理：**
- 数值：median impute + StandardScaler
- 类别：One-Hot
- 标签：0/1 indicator
- 全部放在 `Pipeline` 中

**评估设计：**
1. 80/20 stratified train/test split，`random_state=42`。
2. 训练集内 5-fold stratified CV + GridSearchCV 调参。
3. 用 **5×10 repeated stratified CV** 报告稳定性能（mean ± SD）。
4. 在 untouched test set 上报告最终指标。
5. 报告：Accuracy、Balanced Accuracy、Precision、Recall、F1、ROC-AUC、PR-AUC、Confusion Matrix。
6. 与 Dummy baseline 比较。
7. 可选：5×3 nested CV 作为 robustness check；如果结果更低，要诚实报告 split sensitivity。

**当前预跑结果（需在正式 notebook 重跑确认）：**

| Model | Repeated CV AUC | Repeated CV Accuracy | Repeated CV F1 | Test Accuracy | Test F1 | Test AUC |
|---|---:|---:|---:|---:|---:|---:|
| Decision Tree | 0.661 ± 0.050 | 0.618 ± 0.045 | 0.529 ± 0.056 | 0.632 | 0.548 | 0.714 |
| KNN | 0.669 ± 0.054 | 0.705 ± 0.033 | 0.483 ± 0.068 | 0.711 | 0.421 | 0.774 |
| SVM | **0.704 ± 0.057** | 0.663 ± 0.048 | **0.565 ± 0.057** | **0.724** | **0.604** | **0.790** |
| Random Forest | 0.700 ± 0.053 | 0.647 ± 0.053 | 0.532 ± 0.076 | 0.671 | 0.561 | 0.725 |

**SVM holdout 细节：**
- n = 76；high = 25；low = 51
- Accuracy = 0.724
- Precision = 0.571
- Recall = 0.640
- F1 = 0.604
- Balanced Accuracy = 0.702
- ROC-AUC = 0.790
- PR-AUC = 0.641
- Confusion matrix：`[[39, 12], [9, 16]]`
- Dummy baseline accuracy = 0.671

**叙事：**
- KNN 的 accuracy 很高，但 F1 低，因为它偏向多数类；不适合“找出高关注候选”。
- SVM 的 AUC/F1 最好，适合 ranking/screening。
- RF 与 SVM 接近，feature importance 更直观。
- Decision Tree 弱一些，但规则最容易解释。
- 不要只报 accuracy；要解释为什么用 AUC/F1。

**Feature importance（RF，预跑）：**

| Feature | Importance |
|---|---:|
| `Log_Price` | 0.375 |
| `Discount_Pct` | 0.372 |
| `Primary_Genre_Action` | 0.150 |
| `Primary_Genre_Adventure` | 0.087 |
| Top 15 tag indicators | 接近 0 |

**解释：**  
在 conditional model 中，价格、折扣、类型已经解释了大部分可解释信号；标签的 marginal association 仍然存在于 EDA/association rules，但增量预测力弱。这是一个很好的“多层证据”讨论点。

---

### View 3：Association Rules —— 哪些内容组合常一起出现？

**目的：**
- 发现 tag/genre 的内容语法。
- 探索哪些 tag bundle 与 high attention 共现。
- 做 threshold sensitivity，而不是只报一组规则。

**Transaction 设计：**
- 每款游戏一个 transaction。
- Items：所有 tags + `Genre=...`。
- 可选：加入 `High_Attention` / `Lower_Attention` 作为 outcome item，用于 exploratory rules。

**参数：**
- `min_support`：0.02, 0.03, 0.05, 0.08
- `min_confidence`：0.4, 0.5, 0.6
- `max_len`：2–3
- 过滤 `lift > 1.2`
- 去除语义重复/过于显然的规则（如 `Action → Genre=Action`）

**当前预跑的高关注规则：**

| Rule | Support | Confidence | Lift |
|---|---:|---:|---:|
| `Souls-like → High_Attention` | 2.65% | 76.9% | 2.30 |
| `Action RPG → High_Attention` | 5.31% | 57.1% | 1.71 |
| `Hack and Slash → High_Attention` | 2.39% | 56.3% | 1.68 |
| `PvP → High_Attention` | 3.45% | 52.0% | 1.56 |
| `Shooter → High_Attention` | 3.98% | 51.7% | 1.55 |

**规则数量敏感性：**
- support 0.02, confidence 0.5：约 10 条 high-attention rules
- support 0.05, confidence 0.5：约 1 条
- support 0.08, confidence 0.5：0 条

**解释：**
- 这些规则的 support 很小（2%–5%），不能当成普遍规律。
- `Souls-like` 的 76.9% high-attention 很吸引人，但只有约 10 个游戏；必须标注 small support。
- 这些规则用于 hypothesis generation，不是 causal proof。

**内容语法示例：**
- `Simulation + Strategy → City Builder`
- `FPS → Shooter`
- `Roguelite → Roguelike`
- `Co-op → Multiplayer`

这些规则本身不“惊艳”，但能说明 tag 结构是合理的，也帮助解释 cluster。

---

### View 4：New Concept Decision —— 真正交付模型

**3 个假设新游戏：**

| Case | Concept | Price | Discount | Genre | Key tags |
|---|---|---:|---:|---|---|
| A | Co-op survival crafting | $29.99 | 10% | Action | Multiplayer, Co-op, Survival, Crafting, Open World, Base Building, Exploration, Online Co-Op, PvE, First-Person |
| B | Premium cinematic action RPG | $59.99 | 0% | Action | Singleplayer, Action, Adventure, Action RPG, Story Rich, Open World, RPG, Third Person, Atmospheric, Fantasy |
| C | Cozy management simulation | $19.99 | 0% | Simulation | Simulation, Management, Strategy, Singleplayer, Sandbox, Building, Casual, Relaxing, Cozy, Economy |

**决策表（SVM 预跑，score 不是 calibrated probability）：**

| Case | Model score | Decision @ 0.5 | Nearest cluster | Cluster historical high share | Business reading |
|---|---:|---|---|---:|---|
| A | 0.416 | Lower / borderline | Multiplayer co-op / open-world | 49.4% | 模型略低于阈值，但 cluster 很强；建议做 controlled test，不要直接判定失败 |
| B | 0.518 | High | Action / action-adventure | 40.0% | 定位与高关注 segment 一致，建议推进 |
| C | 0.191 | Lower | Simulation / strategy / casual | 22.8% | 需要差异化，不要只靠低价；generic cozy management 的 attention 证据弱 |

**敏感性：**
- Case A 在 0% discount 时 score 约 0.510；10%/20% discount 时更低。  
  但不要把它解释为“折扣导致低关注”；这更可能是 reverse causality（低关注游戏更常打折）。  
  正确写法：*“Discount is a concurrent promotional signal; we do not interpret it causally.”*
- Case B 在 $48–$72、0–20% discount 下都接近或高于 0.5，说明较稳健。
- Case C 在所有价格/折扣组合下都低，说明不是价格问题，而是定位问题。

---

## 7. 详细执行计划（7 天版）

### Day 1：冻结 scope + 数据审计

**产出：**
- `data_dictionary.csv`
- `cleaning_log.csv`
- `free_to_play_audit.csv`
- `future_dated_records.csv`

**Checkpoint：**
- 1000 → 998 → 431 → 426 → 389 → 377
- 能解释每一个删除理由
- 能说出 3 个免费游戏异常例子

### Day 2：清洗 + EDA

**产出：**
- `steam_analysis_cohort.csv`
- `fig01_pipeline.png`
- `fig02_target_definition.png`
- `fig03_price_attention.png`
- `fig04_tag_attention.png`

**Checkpoint：**
- 每张图有标题、轴单位、n、baseline line
- 能解释 price band 的 U-shape（<$10 不差，$10–19.99 最弱，$30+ 最强）
- 能解释 discount 的负关联不是因果

### Day 3：Clustering

**产出：**
- `table_cluster_selection.csv`
- `table_cluster_profiles.csv`
- `fig05_cluster_selection.png`
- `fig06_cluster_pca.png`

**Checkpoint：**
- k=2–6 的 inertia/silhouette 都记录
- 说明为什么选 k=4
- 说明 silhouette 不高，所以是 exploratory personas
- 报告 ARI vs Ward

### Day 4：Classification

**产出：**
- `table_model_comparison.csv`
- `table_holdout_metrics.csv`
- `table_confusion_matrices.csv`
- `fig07_model_comparison.png`
- `fig08_confusion_roc_pr.png`
- `fig09_feature_importance.png`

**Checkpoint：**
- 80/20 stratified split
- 5-fold CV + 5×10 repeated CV
- Dummy baseline
- 所有 preprocessing 在 Pipeline 内
- 不在 test set 上调参/调 threshold

### Day 5：Association Rules + Sensitivity

**产出：**
- `table_association_rules.csv`
- `table_rule_sensitivity.csv`
- `fig10_association_rules.png`

**Checkpoint：**
- support/confidence/lift 都解释
- 规则数量随阈值变化
- 至少 2 条 small-support 但 high-lift 的规则
- 明确“不是因果”

### Day 6：决策案例 + 报告草稿

**产出：**
- `table_new_case_predictions.csv`
- `table_price_discount_sensitivity.csv`
- 报告初稿（10–12 页）

**Checkpoint：**
- 3 个案例都有 score、cluster、historical share、建议
- Case A 写成 borderline，不要写成确定
- Case C 写成 reposition，不要写成“价格不够低”

### Day 7：PPT + 排练 + 提交检查

**产出：**
- 16 页 PPT
- 12–15 分钟讲稿
- Q&A 10 问准备
- GitHub/README/AI log

**Checkpoint：**
- 两次计时排练
- 每页只留一个 message
- 所有数字与 notebook 输出一致
- 所有图表在报告中至少被引用一次

---

## 8. 图表与表格清单

### 8.1 主图（放 PPT）

1. `fig01_pipeline.png`：1000 → 377 的清洗流水账 + 每步原因。
2. `fig02_target_definition.png`：按年份的 review distribution + 66.7% threshold + high/low counts。
3. `fig03_price_attention.png`：price band vs high-attention share，标 n 和 baseline。
4. `fig04_tag_attention.png`：Top 15 tags 的 high-attention rate dot plot，baseline 33.4%。
5. `fig05_cluster_selection.png`：elbow + silhouette，k=2–6。
6. `fig06_cluster_pca.png`：PCA 2D scatter，cluster colors + centroids + explained variance。
7. `fig07_model_comparison.png`：repeated CV AUC/F1 with error bars + Dummy baseline。
8. `fig08_confusion_roc_pr.png`：SVM confusion matrix + ROC + PR curve。
9. `fig09_feature_importance.png`：RF/DT importance，标出 price/discount/genre。
10. `fig10_association_rules.png`：support vs confidence，color=lift；旁边放 top rules table。

### 8.2 附表（放 appendix / 报告）

- T1 Data dictionary
- T2 Cleaning log
- T3 Free-to-play audit
- T4 Future-dated records
- T5 Target thresholds by year
- T6 Price/discount/tag attention rates
- T7 Cluster profiles
- T8 Model comparison
- T9 Holdout metrics
- T10 Confusion matrices
- T11 Feature importance
- T12 Association rules
- T13 Rule sensitivity
- T14 New case predictions
- T15 Discount robustness

---

## 9. PPT 逐页大纲（15 分钟版）

> 设计原则：一页一个 message；标题就是结论；图表占 60% 面积；每页最多 3 个 bullet。  
> 如果老师要求 10 分钟：合并第 7–8 页、第 9–10 页、第 12–13 页。  
> 如果老师要求 20 分钟：加一页“alternative solutions / why not regression”，加一页“cluster robustness”。

| # | Slide title | Key message | Visual | Time |
|---|---|---|---|---:|
| 1 | Steam Top 1000: What Separates High-Attention Games? | 我们研究的是头部游戏内部的差异，不是全市场爆款预测 | Title + 3 numbers (1,000 / 377 / 126) | 0:30 |
| 2 | The decision problem | 游戏团队需要在价格、类型、标签上做定位决策 | 3-step decision diagram | 0:45 |
| 3 | Scope: top-1000 snapshot, not all Steam | 数据是 March 2026 snapshot；不能推断全市场 | Scope box + “survivor bias” warning | 0:45 |
| 4 | Cleaning: from 1,000 to 377 | 每一步删除都有理由 | `fig01_pipeline` | 1:15 |
| 5 | Target: high attention within release year | 避免 2024 vs 2026 的曝光时间不公平 | `fig02_target_definition` | 0:45 |
| 6 | Features and leakage control | 价格/标签/类型可解释；review/owner/peak 不能做 predictor | Pipeline diagram + red “leakage” labels | 1:00 |
| 7 | EDA 1: price is not a simple line | <$10 不差，$10–19.99 最弱，$30+ 最强 | `fig03_price_attention` | 0:45 |
| 8 | EDA 2: co-op/open-world over-index | Multiplayer/Co-op/Open World 高于 baseline；Casual/Simulation 低于 baseline | `fig04_tag_attention` | 0:45 |
| 9 | Clustering: four content personas | K-Means k=4 给出可解释的 4 群 | `fig05_cluster_selection` + k=4 rationale | 0:45 |
| 10 | The four personas | Multiplayer co-op 最高 attention；Story-rich RPG 最高 score | `fig06_cluster_pca` + profile table | 1:15 |
| 11 | Classification design | DT/KNN/SVM/RF + Dummy；CV + holdout；no leakage | Pipeline + model cards | 0:45 |
| 12 | SVM is the best screening model | Repeated CV AUC 0.704；holdout AUC 0.790；accuracy 0.724 vs baseline 0.671 | `fig07_model_comparison` + metric bars | 1:15 |
| 13 | Errors and importance | 12 false positives / 9 false negatives；price/discount dominate | `fig08` + `fig09` | 0:45 |
| 14 | Association rules: content bundles | Souls-like/Action RPG over-index; small support | `fig10` + top rules table | 0:45 |
| 15 | New concept decisions | B green；A amber；C red | 3-case decision table | 1:15 |
| 16 | What we can and cannot conclude | 能排序/描述；不能保证爆款/因果 | 2-column “can / cannot” + limitations | 0:45 |

**Total：约 14–15 分钟**，留 1 分钟缓冲。

### 9.1 每页讲稿关键词

1. “Top 1000 是已成功样本；所以我们问的是 head-market 内部差异。”
2. “决策问题是 price + genre + tags，而不是预测整个 Steam 市场。”
3. “March 2026 snapshot；5 个未来日期单独审计。”
4. “1,000 → 998 → 431 → 426 → 389 → 377；每次删除都有理由。”
5. “Within-year upper third，避免 release age 混淆。”
6. “Total reviews、owners、review score、peak players 全部不做 predictor。”
7. “Price band 不是单调的；$10–19.99 最弱，$30+ 最强。”
8. “Co-op/Open World 高于 baseline；Casual 低于 baseline。”
9. “Silhouette 不高，所以 k=4 是 exploratory，不是自然分区。”
10. “最高 attention 的是 Multiplayer co-op；最高 review score 的是 Story-rich RPG。”
11. “四种模型 + Dummy；repeated CV + untouched holdout。”
12. “SVM AUC/F1 最好；KNN accuracy 高但 recall 差。”
13. “False positive = 被高估；false negative = 被低估。”
14. “Souls-like 只有 10 个游戏，support 2.65%，不能外推。”
15. “B 可以推进；A 需要 controlled test；C 需要 reposition。”
16. “模型是 screening tool，不是 hit predictor。”

---

## 10. 报告大纲（10–12 页）

1. **Executive Summary**（半页）
   - 研究问题、数据、方法、三个主要发现、限制。

2. **1. Introduction**（1 页）
   - Steam 头部市场背景。
   - 为什么“Top 1000 内部差异”比“预测爆款”更合理。
   - 研究问题 RQ1–RQ3。

3. **2. Data and Scope**（1.5 页）
   - 数据来源、snapshot、license。
   - 1000 → 377 流水账。
   - 免费游戏/未来日期/0 评论审计。
   - 变量角色表。

4. **3. Methodology**（2 页）
   - Target definition。
   - Feature engineering。
   - K-Means + Ward。
   - DT/KNN/SVM/RF。
   - Apriori。
   - Evaluation design。

5. **4. Results**（3 页）
   - EDA：price/discount/tag。
   - Clustering profiles。
   - Classification comparison + confusion matrix + feature importance。
   - Association rules + sensitivity。

6. **5. Decision Scenarios**（1 页）
   - 3 个新案例。
   - Score + cluster + recommendation。
   - Price/discount sensitivity。

7. **6. Discussion**（1 页）
   - 价格/折扣关联 vs 因果。
   - 标签 marginal signal vs conditional importance。
   - Attention ≠ quality。
   - Cluster subjectivity。

8. **7. Limitations and Ethics**（1 页）
   - Top-1000 bias, snapshot bias, review proxy, free-game data, small support, AI disclosure.

9. **8. Conclusion**（半页）
   - 三句话总结。

10. **References + Appendix**
   - 数据源、syllabus、sklearn、mlxtend、Boxleiter。
   - Data dictionary、cleaning log、hyperparameters、extra figures、AI log。

---

## 11. Rubric 对照表（可直接放进 report appendix）

| Rubric criterion | Our evidence | Where |
|---|---|---|
| Problem definition | RQ + scope + 3 constraints + 3 alternatives | Slide 2–3; Report §1 |
| Solution design | Three-view design + decision layer + why not single model | Slide 2, 9, 11; Report §3 |
| Collect/load data | Raw 1,000 rows; data dictionary; source/license | Slide 3–4; Report §2 |
| Feature characteristics | Numeric/categorical/ordinal/multi-label/identifier table | Report Table 1 |
| Missing/noisy data | 2 dates, 5 future, 37 free, 12 zero-review, 14 missing tags | Slide 4; Report §2 |
| Feature selection | ID/leakage/constant removal; Top 15 tags; variance/correlation/importance | Slide 6; Report §3 |
| Feature transformation | log price, tag indicators, tag count, genre grouping, scaling | Slide 6; Report §3 |
| Visualization | 8–10 labeled figures with n, units, baseline | Slides 7–10, 12–14 |
| Different techniques | K-Means, Ward, DT, KNN, SVM, RF, Apriori | Slides 9–14 |
| Model learning | Pipeline, grid search, random seed | Slide 11; Report §3 |
| Evaluation | 80/20 holdout + 5-fold CV + 5×10 repeated CV + Dummy | Slide 12–13; Report §4 |
| Interpretation | price/discount, cluster vs quality, tag rules, limitations | Slides 10, 13–16 |
| New examples | 3 cases + score + cluster + sensitivity | Slide 15 |
| Presentation | 15-min timing, one message/slide, rehearsal | Full deck |

---

## 12. 预跑结果的正确使用方式

下面的数字来自当前 CSV 的一次可行性预跑，**不是最终提交数字**。正式提交前必须用最终 notebook 重跑，并把所有数字自动导出到表格，避免手抄错误。

### 12.1 样本

- 377 paid games
- 126 high-attention / 251 lower-attention
- High share = 33.4%

### 12.2 价格 band

| Price band | n | High-attention share |
|---|---:|---:|
| <$10 | 64 | 32.8% |
| $10–19.99 | 113 | 16.8% |
| $20–29.99 | 88 | 30.7% |
| $30–39.99 | 39 | 53.8% |
| $40+ | 73 | 52.1% |

**正确解读：**  
不是“越贵越好”。<$10 并不差，$10–19.99 最弱，$30+ 最强。  
这是一个 **U-shape / premium over-index** 的模式，不是线性因果。

### 12.3 Discount band

| Discount | n | High-attention share |
|---|---:|---:|
| 0% | 239 | 42.7% |
| 1–19% | 19 | 10.5% |
| 20–49% | 76 | 22.4% |
| 50%+ | 43 | 11.6% |

**正确解读：**  
折扣与高关注负相关，但很可能是 reverse causality：低关注游戏更常打折，或者高关注游戏不需要打折。  
不要写“discount causes lower attention”。

### 12.4 Top tags

| Tag | n | High-attention rate |
|---|---:|---:|
| First-Person | 69 | 49.3% |
| Co-op | 67 | 47.8% |
| Open World | 78 | 47.4% |
| Multiplayer | 118 | 46.6% |
| Horror | 43 | 46.5% |
| Survival | 48 | 45.8% |
| Action | 121 | 41.3% |
| Online Co-Op | 71 | 40.8% |
| Crafting | 41 | 39.0% |
| Singleplayer | 119 | 36.1% |
| RPG | 81 | 35.8% |
| Story Rich | 57 | 35.1% |
| Simulation | 91 | 26.4% |
| Strategy | 67 | 25.4% |
| Casual | 49 | 16.3% |

Baseline = 33.4%。  
注意：tags 是多标签，比例不是互斥的。

### 12.5 聚类

| Cluster | n | High share | Median price | Median score | Content |
|---|---:|---:|---:|---:|---|
| Story-rich RPG / fantasy | 65 | 16.9% | $24.99 | 87 | RPG, Adventure, Story Rich, Singleplayer, Fantasy |
| Action / action-adventure | 130 | 40.0% | $26.79 | 85 | Action, Singleplayer, Adventure, RPG, Action-Adventure |
| Multiplayer co-op / open-world | 81 | 49.4% | $23.99 | 84 | Multiplayer, Online Co-Op, Co-op, Open World, Survival |
| Simulation / strategy / casual | 101 | 22.8% | $19.99 | 86 | Simulation, Strategy, Singleplayer, Sandbox, Management |

Silhouette ≈ 0.132；ARI vs Ward ≈ 0.446。  
不要声称“自然分区”；写 exploratory personas。

### 12.6 模型

| Model | Repeated CV AUC | Repeated CV Accuracy | Repeated CV F1 |
|---|---:|---:|---:|
| Decision Tree | 0.661 ± 0.050 | 0.618 ± 0.045 | 0.529 ± 0.056 |
| KNN | 0.669 ± 0.054 | 0.705 ± 0.033 | 0.483 ± 0.068 |
| SVM | 0.704 ± 0.057 | 0.663 ± 0.048 | 0.565 ± 0.057 |
| Random Forest | 0.700 ± 0.053 | 0.647 ± 0.053 | 0.532 ± 0.076 |

SVM holdout：
- Accuracy 0.724
- F1 0.604
- ROC-AUC 0.790
- PR-AUC 0.641
- Baseline accuracy 0.671
- Confusion `[[39, 12], [9, 16]]`

### 12.7 Association rules

| Rule | Support | Confidence | Lift |
|---|---:|---:|---:|
| Souls-like → High_Attention | 2.65% | 76.9% | 2.30 |
| Action RPG → High_Attention | 5.31% | 57.1% | 1.71 |
| Hack and Slash → High_Attention | 2.39% | 56.3% | 1.68 |
| PvP → High_Attention | 3.45% | 52.0% | 1.56 |
| Shooter → High_Attention | 3.98% | 51.7% | 1.55 |

再次强调：support 很小，不能外推；规则是 exploratory。

---

## 13. Q&A 预演（老师最可能问的 10 个问题）

### Q1. 为什么只用 Top 1000？这不是 survivorship bias 吗？

是，而且是主动承认的限制。  
我们不是估计“所有 Steam 游戏的成功概率”，而是研究“已经进入头部的游戏内部，哪些定位差异与更高关注相关”。  
Top 1000 提供了可比较的头部样本；但结论不能外推到长尾市场。

### Q2. 为什么排除免费游戏？

因为 free-to-play 的 review count 字段在本数据中明显不完整：37 个免费游戏里 30 个 review=0，但 Marvel Rivals 有 106,611 peak。  
如果把 review=0 当成低关注，会把高活跃游戏误标。  
所以免费游戏只做 audit，主模型限定 paid games。

### Q3. 为什么排除 0 review 的付费游戏？

因为其中一些游戏 `Review_Score_Pct > 0` 但 `Total_Reviews = 0`，评论量字段不一致。  
把 0 当成真实低关注会污染标签。  
我们把它当作 invalid review volume，记录在 cleaning log。

### Q4. 为什么用 upper third，不用 top 10%？

Top 10% 只有约 38 个正类，分类不稳定；upper third 给出约 126 个正类，类别约 1:2，适合 CV 和 F1。  
同时 upper third 仍有明确的“高关注”业务含义。

### Q5. 为什么用 within-year？

Review count 随发行时间累积。2024 的游戏比 2026 的游戏有更长曝光期。  
Within-year percentile 让每年内部比较，减少 release age 混淆。

### Q6. 为什么不用 `Estimated_Owners`？

因为它等于 `Total_Reviews × 30`，不是独立销量。  
用它做 predictor 会泄漏 target；用它做 target 也只是 review count 的线性变换。

### Q7. 为什么 SVM 的 accuracy 不是最高？

KNN accuracy 更高，但 F1/recall 差，偏向多数类。  
我们的任务是 screening high-attention candidates，所以更重视 AUC/F1，而不是单看 accuracy。

### Q8. 为什么 silhouette 只有 0.13 还做 clustering？

Silhouette 低说明 clusters 有重叠，不是“自然分区”。  
我们把它定位为 exploratory personas，用来组织内容结构，而不是宣称发现真实市场边界。  
k=4 的选择还基于可解释性、cluster size、Ward ARI。

### Q9. 关联规则 support 只有 2%–5%，可信吗？

它不能外推为普遍规律。  
我们明确标注 small support，并做 threshold sensitivity；规则只用于 hypothesis generation。

### Q10. 这个模型能预测爆款吗？

不能。  
它只能在同一 Top-1000 cohort 内给出 relative screening score。  
真正的爆款预测需要全市场样本、时间序列、营销预算、wishlist、发行商、IP 等变量，不在本数据范围内。

---

## 14. 常见错误（一定要避免）

1. 说 “top 1000 games released in 2024–2026” —— 错。  
   正确： “2024–2026 releases within a top-1000 snapshot”。

2. 用 `Estimated_Owners` 做 predictor —— 错。  
   它和 `Total_Reviews` 完全共线。

3. 用 `Review_Score_Pct` 做 predictor —— 错。  
   它是发布后的 outcome。

4. 用 `24h_Peak_Players` 做 predictor —— 错。  
   发布后变量，且大量为 0。

5. 把免费游戏 0 review 当成低关注 —— 错。  
   数据不完整，先 audit。

6. 在 test set 上调 threshold —— 错。  
   在 training CV 内选 threshold，test 只评估一次。

7. 只报 accuracy —— 不够。  
   要报 AUC、F1、precision、recall、confusion matrix。

8. 说 cluster 是“natural market segments” —— 过度。  
   说 “exploratory content personas”。

9. 说 association rule 是“recommendation”或“causal” —— 错。  
   说 co-occurrence / hypothesis。

10. PPT 每页塞太多字 —— 展示分会低。  
    一页一个 message，图表优先。

---

## 15. 提交前检查清单

### 数据与代码

- [ ] Raw CSV 不被覆盖
- [ ] `data/processed/steam_analysis_cohort.csv` 可复现
- [ ] Cleaning log 每一步都有原因
- [ ] 所有 split 使用 `random_state=42`
- [ ] 所有 preprocessing 在 Pipeline 内
- [ ] 没有 `Total_Reviews` / `Estimated_Owners` / `Review_Score_Pct` / `24h_Peak_Players` 进入 predictor
- [ ] 图表和表格由 notebook 自动导出
- [ ] 没有手抄数字

### 分析

- [ ] Target 定义写清楚
- [ ] 每年 threshold/high count 写清楚
- [ ] K-Means k 选择有理由
- [ ] Ward ARI 有报告
- [ ] 模型比较有 Dummy baseline
- [ ] CV + holdout 都有
- [ ] Confusion matrix + ROC/PR 都有
- [ ] Association rule sensitivity 有
- [ ] 3 个新案例有 score + cluster + recommendation
- [ ] 限制和 ethics 有

### PPT

- [ ] 16 页以内
- [ ] 每页一个 message
- [ ] 图表标题/轴/单位/图例完整
- [ ] 统一配色
- [ ] 15 分钟排练 2 次
- [ ] 每人都能解释自己的部分
- [ ] Q&A 10 问准备

### 合规

- [ ] 引用 Kaggle dataset + license
- [ ] 引用 course syllabus/rubric
- [ ] AI 使用披露
- [ ] 没有个人数据/隐私问题
- [ ] 不把 correlation 写成 causation

---

## 16. 参考链接

- CDS3004 syllabus / group project rubric:  
  https://www.ln.edu.hk/sds/dai/ds/f/page/105561/CDS3004%20Data%20Mining%20%28Required%29.190825.pdf
- Kaggle dataset:  
  https://www.kaggle.com/datasets/waddahali/top-1000-steam-games-20242026
- scikit-learn Pipeline:  
  https://scikit-learn.org/stable/modules/compose.html
- scikit-learn cross-validation:  
  https://scikit-learn.org/stable/modules/cross_validation.html
- scikit-learn grid search:  
  https://scikit-learn.org/stable/modules/grid_search.html
- scikit-learn Random Forest:  
  https://scikit-learn.org/stable/modules/ensemble.html#forest
- scikit-learn SVM:  
  https://scikit-learn.org/stable/modules/svm.html
- scikit-learn K-Means:  
  https://scikit-learn.org/stable/modules/clustering.html#k-means
- scikit-learn silhouette:  
  https://scikit-learn.org/stable/modules/clustering.html#silhouette-coefficient
- mlxtend Apriori:  
  https://rasbt.github.io/mlxtend/user_guide/frequent_patterns/apriori/
- mlxtend association rules:  
  https://rasbt.github.io/mlxtend/user_guide/frequent_patterns/association_rules/
- mlxtend TransactionEncoder:  
  https://rasbt.github.io/mlxtend/user_guide/preprocessing/TransactionEncoder/
- Boxleiter method / owner estimate context:  
  https://newsletter.gamediscover.co/p/how-that-game-sold-on-steam-using

---

## 17. 最终建议：先做哪三件事

如果今天只做三件事：

1. **冻结 377 的 cohort**，把 cleaning log 和 free-game audit 做出来。  
2. **重跑 SVM + DT + KNN + RF 的 repeated CV + holdout**，把数字导出到表。  
3. **按 16 页 PPT 大纲搭骨架**，先放图，不要先写满文字。

这样你会先拿到一个“逻辑闭环 + 可复现证据”的版本，再逐步润色，而不是一开始就陷入模型调参。
