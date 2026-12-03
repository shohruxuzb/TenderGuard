# TenderGuard - benchmark on planted cartels

We inserted **347** synthetic cartel relationships (4 patterns: dominance, rotation, cover bidding, subtle) into the **real** procurement data, mixed in with **12,749** real customer-supplier pairs. The XGBoost model was trained on a *different* random planting, so these are unseen cases.

Recall columns = share of each pattern scored above the 98th percentile of real pairs (i.e., in the top 2% an inspector would review).

| method | ROC-AUC | PR-AUC | precision in top N | caught in top 2% | dominance | rotation | cover bid | subtle |
|---|---|---|---|---|---|---|---|---|
| **rules** | 0.892 | 0.430 | 48% | 39% | 83% | 65% | 52% | 0% |
| **iforest** | 0.907 | 0.443 | 44% | 37% | 75% | 65% | 45% | 0% |
| **xgb** | 0.994 | 0.867 | 78% | 68% | 100% | 89% | 100% | 83% |
| **hybrid** | 0.976 | 0.769 | 74% | 60% | 98% | 83% | 98% | 72% |

Hybrid = 0.4 × rules + 0.5 × XGBoost + 0.1 × Isolation Forest.

**Caveat:** real pairs are 'unlabelled', not proven clean, so some real pairs above the threshold may be genuine cartels. That makes these numbers a conservative estimate.