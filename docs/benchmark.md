# TenderGuard - benchmark on planted cartels

We inserted **350** synthetic cartel relationships (4 patterns: dominance, rotation, cover bidding, subtle) into the **real** procurement data, mixed in with **12,729** real customer-supplier pairs. The XGBoost model was trained on a *different* random planting, so these are unseen cases.

Recall columns = share of each pattern scored above the 98th percentile of real pairs (i.e., in the top 2% an inspector would review).

| method | ROC-AUC | PR-AUC | precision in top N | caught in top 2% | dominance | rotation | cover bid | subtle |
|---|---|---|---|---|---|---|---|---|
| **rules** | 0.888 | 0.447 | 47% | 43% | 77% | 67% | 28% | 2% |
| **iforest** | 0.901 | 0.468 | 46% | 37% | 77% | 67% | 32% | 0% |
| **xgb** | 0.994 | 0.875 | 80% | 67% | 100% | 88% | 98% | 82% |
| **hybrid** | 0.964 | 0.709 | 64% | 57% | 97% | 79% | 93% | 52% |

Hybrid = 0.5 × rules + 0.3 × XGBoost + 0.2 × Isolation Forest.

**Caveat:** real pairs are 'unlabelled', not proven clean, so some real pairs above the threshold may be genuine cartels. That makes these numbers a conservative estimate.