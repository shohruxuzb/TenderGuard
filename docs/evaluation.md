# TenderGuard - honest evaluation

Each test planting hides about 350 synthetic cartel relationships (60 buyers per pattern) among 12,729 real customer-supplier pairs. "Caught" means scored above the top-2% line: the 98th percentile of real pairs, where an inspector's top-2% list starts. Real pairs are unlabelled, so these are conservative estimates.

## 1. Stability over 3 independent plantings (mean ± spread)

| method | ROC-AUC | above the top-2% line | dominance | rotation | cover bid | subtle |
|---|---|---|---|---|---|---|
| Rules | 0.887 ± 0.003 | 51% ± 1 | 81% | 63% | 36% | 1% |
| Isolation Forest | 0.905 ± 0.003 | 50% ± 2 | 77% | 63% | 39% | 0% |
| XGBoost | 0.995 ± 0.001 | 93% ± 2 | 100% | 91% | 99% | 86% |
| Hybrid | 0.977 ± 0.006 | 90% ± 2 | 99% | 88% | 98% | 78% |

## 2. A cartel pattern the model never saw (leave one pattern out)

XGBoost is retrained without one pattern, then tested on that pattern only.

| pattern left out | XGBoost trained with it | XGBoost without it | Hybrid without it | Rules | Isolation Forest |
|---|---|---|---|---|---|
| dominance | 100% | 94% | 94% | 81% | 77% |
| rotation | 91% | 18% | 65% | 63% | 63% |
| cover bid | 99% | 48% | 46% | 36% | 39% |
| subtle | 86% | 2% | 0% | 1% | 0% |

## 3. Hybrid weights

Weights were searched in steps of 0.1 on a separate validation planting and judged on the test plantings, which the search never saw. Scores are the average share caught over the four patterns: *known* = XGBoost trained on all patterns; *unseen* = each pattern tested with an XGBoost that never saw it; *robust* = the average of the two.

| mix | rules | XGBoost | Isolation Forest | known (test) | unseen (test) | robust (test) |
|---|---|---|---|---|---|---|
| previous expert mix | 0.5 | 0.3 | 0.2 | 81% | 51% | 66% |
| best on known patterns only | 0.0 | 1.0 | 0.0 | 94% | 40% | 67% |
| best robust mix | 0.0 | 0.8 | 0.2 | 93% | 52% | 73% |
| best robust mix, rules ≥ 0.4 | 0.4 | 0.6 | 0.0 | 93% | 52% | 72% |
| **chosen mix (in use)** | 0.4 | 0.5 | 0.1 | 91% | 51% | 71% |

How we chose: a model trained only on our planted examples looks best on known patterns but loses most of a pattern it never saw (section 2), so we judge mixes on both. The rules keep at least 40% because an inspector must be able to defend a flag with reasons they can check. Within that, the search's best mix gives Isolation Forest no weight; we keep 10% for it on purpose, because it is the only detector that learns nothing from our planted examples and so is the one this test cannot fully measure. That costs about one point here.
