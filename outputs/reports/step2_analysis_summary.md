# Step 2 Analysis Summary

## Sample
- Analysis cohort: **377 paid games**
- HighAttention: **126**
- LowerAttention: **251**
- Baseline high-attention share: **33.4%**

## EDA
### Price bands
| Price band | n | HighAttention share |
|---|---:|---:|
| <$10 | 64 | 32.8% |
| $10-19.99 | 113 | 16.8% |
| $20-29.99 | 88 | 30.7% |
| $30-39.99 | 39 | 53.8% |
| $40+ | 73 | 52.1% |

### Top-10 tags
| Tag | n | HighAttention share | Delta vs baseline |
|---|---:|---:|---:|
| First-Person | 69 | 49.3% | +15.9% |
| Open World | 78 | 47.4% | +14.0% |
| Multiplayer | 118 | 46.6% | +13.2% |
| Action | 121 | 41.3% | +7.9% |
| Online Co-Op | 71 | 40.8% | +7.4% |
| Singleplayer | 119 | 36.1% | +2.7% |
| RPG | 81 | 35.8% | +2.4% |
| Adventure | 99 | 33.3% | -0.1% |
| Exploration | 80 | 27.5% | -5.9% |
| Simulation | 91 | 26.4% | -7.0% |

## K-Means
Chosen **k = 4** for interpretability.

| Cluster | Name | n | HighAttention share | Median price | Median score |
|---|---|---:|---:|---:|---:|
| 0 | RPG / strategy / builder | 99 | 21.2% | $19.99 | 88 |
| 1 | Multiplayer co-op action | 86 | 52.3% | $24.99 | 84 |
| 2 | Single-player action-adventure | 116 | 37.1% | $24.99 | 86 |
| 3 | Simulation & casual management | 76 | 22.4% | $19.99 | 83 |

## Classification
80/20 stratified hold-out; 5-fold stratified CV on training data only;
fixed threshold = 0.50; test set not used for tuning.

| Model | Accuracy | Precision | Recall | F1 | AUC |
|---|---:|---:|---:|---:|---:|
| Dummy baseline | 67.1% | 0.0% | 0.0% | 0.0% | 0.500 |
| Decision Tree | 65.8% | 48.5% | 64.0% | 55.2% | 0.700 |
| KNN | 72.4% | 62.5% | 40.0% | 48.8% | 0.792 |

## Apriori
Threshold sensitivity (confidence >= 0.50, lift > 1.2, max_len = 2):

| Min support | Frequent itemsets | Rules after lift filter |
|---:|---:|---:|
| 0.03 | 350 | 103 |
| 0.05 | 166 | 53 |
| 0.08 | 70 | 19 |

## New-game cases
| Case | Decision-tree probability | Predicted label | Nearest cluster | Cluster high share |
|---|---:|---|---|---:|
| A | 0.419 | LowerAttention | Multiplayer co-op action | 52.3% |
| B | 0.832 | HighAttention | Single-player action-adventure | 37.1% |
| C | 0.331 | LowerAttention | Simulation & casual management | 22.4% |

## Interpretation limits
- This is a top-1000 head-market sample, not the full Steam market.
- Price and discount are snapshot associations, not causal effects.
- Clusters overlap; report them as exploratory personas.
- Association rules are co-occurrence patterns, not causal rules.
- The tree score is a relative screening score, not a calibrated hit forecast.
