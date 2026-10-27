# Phase 25H temporal analysis

AP is shown with the actual labeled support for each Elliptic time step. Family values are five-seed means except the single deterministic HGB result.

| Step | Rows | Illicit | Prevalence | Highest mean AP | Runner-up mean AP |
|---:|---:|---:|---:|---|---|
| 42 | 2,154 | 239 | 11.096% | Histogram gradient boosting (0.884776) | Feature-only MLP (0.879018) |
| 43 | 1,370 | 24 | 1.752% | GCN — real edge (0.031556) | Histogram gradient boosting (0.025638) |
| 44 | 1,591 | 24 | 1.508% | Histogram gradient boosting (0.058877) | GraphSAGE — real edge (0.034043) |
| 45 | 1,221 | 5 | 0.410% | Histogram gradient boosting (0.024200) | GraphSAGE — real edge (0.013727) |
| 46 | 712 | 2 | 0.281% | Histogram gradient boosting (0.181373) | GraphSAGE — real edge (0.033949) |
| 47 | 846 | 22 | 2.600% | Histogram gradient boosting (0.040352) | GCN — real edge (0.037418) |
| 48 | 471 | 36 | 7.643% | GraphSAGE — real edge (0.187019) | Histogram gradient boosting (0.168798) |
| 49 | 476 | 56 | 11.765% | GraphSAGE — real edge (0.243536) | Histogram gradient boosting (0.233659) |

Step 42 contributes 239 of the 408 illicit labels and has 11.096% prevalence; all leading models have high AP there. Steps 45 and 46 contain only five and two illicit labels, respectively, so individual rank changes and alert-budget recall are especially unstable. At step 43, real-edge GCN ranks first at AP 0.031556, but the step has only 24 positives and 1.752% prevalence. This is a descriptive historical observation, not evidence that a causal event favored GCN. At steps 48 and 49, real-edge GraphSAGE ranks first (0.187019 and 0.243536) with 36 and 56 positives and higher prevalence (7.643% and 11.765%).

The verified alert-budget table reports mean precision and recall at 100 and 500 reviews for every family and step. When a step contains fewer than 500 labeled rows, the effective budget is the full step; such values are coverage summaries rather than selective ranking performance.

Source table: `publication/phase25h/tables/temporal_results.csv`. Alert-budget source table: `publication/phase25h/tables/temporal_alert_budgets.csv`.
