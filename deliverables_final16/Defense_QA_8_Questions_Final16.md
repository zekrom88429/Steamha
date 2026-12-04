# Defence Q&A — Revised Version

**Project:** What Separates High-Attention Games in Steam's Top 1000?  
**Rule:** answer briefly and avoid causal claims.

---

## Q1. Why study Steam's Top 1000 instead of all Steam games?

**Answer:** The Kaggle dataset contains only Top-1000 games. It has no long-tail failure group, so it cannot support a market-wide hit prediction. We therefore study a different question: within this already-successful head market, which price, genre, and tag positions are associated with higher attention? That is a defensible use of the data.

**Short version:** We study differences inside success, not the probability of success.

---

## Q2. Where does the data come from, and what does it contain?

**Answer:** It is the Kaggle dataset *Top 1000 Steam Games (2024–2026)* by Waddah Ali, scraped in March 2026. The raw file has 1,000 games and 12 columns covering release date, primary genre, community tags, price, discount, review score, review count, Deck status, an owner estimate, and 24-hour peak players.

---

## Q3. Why exclude free-to-play games?

**Answer:** Their review coverage is incomplete. In the released 2024–2026 cohort, 30 of 37 free games have zero recorded reviews, while seven have positive 24-hour peaks. *Marvel Rivals*, for example, has zero recorded reviews but a peak of 106,611. Zero reviews therefore does not mean low attention for free games, so they are audited separately and excluded from the paid-game model.

---

## Q4. Why define `HighAttention` within each release year?

**Answer:** Review counts accumulate with time. A global threshold would give older games an advantage simply because they have been available longer. We define high attention as the upper third of review counts within the same release year. That produces 126 HighAttention and 251 LowerAttention games, with roughly one-third high attention in each year.

---

## Q5. Why can't you use owner estimates or post-release metrics as predictors?

**Answer:** Several fields leak the outcome. `Total_Reviews` directly creates the label. `Estimated_Owners` is exactly 30 times `Total_Reviews`. `Review_Score_Pct` and `24h_Peak_Players` are measured after release. Using them would describe the outcome rather than test observable positioning features. We exclude all of them.

---

## Q6. Why cluster without the target?

**Answer:** Using the label in K-Means would make the segments partly reflect the outcome we want to evaluate. We cluster only on Top-10 tags and primary genre, so the four personas describe content structure. We then compare their observed attention rates after clustering. This gives an independent descriptive check.

---

## Q7. Why choose the Decision Tree when KNN has higher accuracy?

**Answer:** Accuracy is dominated by the majority class. The Dummy baseline already reaches 67.1% by predicting every game as lower attention. KNN has 72.4% accuracy and 0.792 AUC, but recall is only 40.0%, so it misses 15 of 25 high-attention test cases. The Decision Tree has 65.8% accuracy but 64.0% recall and 55.2% F1. For screening and explanation, the tree is more useful.

---

## Q8. What do the three new-game cases show?

**Answer:** Case B is the strongest at 83.2% and should advance to validation. Case C is weakest at 33.1% and should be repositioned before retesting. Case A is **41.9% (0.419)**, just below the threshold; its nearest cluster has a 52.3% historical share, but several of its key tags are not in the Top-10 encoding. We therefore recommend a controlled concept test, not rejection.

---

# Quick Answers

| Question | Short answer |
|---|---|
| Why Top 1000? | Head-market comparison, not whole-market prediction. |
| Data source? | Kaggle, Waddah Ali, March-2026 Top-1000 snapshot, 1,000 × 12. |
| Why exclude free games? | 30/37 have zero reviews despite real activity. |
| Why yearly target? | Reviews accumulate with age; compare within year. |
| Why exclude owners? | Exactly 30 × reviews; target leakage. |
| Why cluster without label? | To describe content independently of the outcome. |
| Tree vs KNN? | Tree: recall/F1; KNN: accuracy/AUC but lower recall. |
| Case A? | **41.9% / 0.419**, borderline and incomplete due to tag mapping. |
