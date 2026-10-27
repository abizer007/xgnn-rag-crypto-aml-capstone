# Development-validation results

| Family | Runs | Mean AP | Sample SD | Mean ROC-AUC |
|---|---:|---:|---:|---:|
| Histogram gradient boosting | 1 | 0.924 | not applicable | 0.979 |
| Feature-only MLP | 5 | 0.909 | 0.002 | 0.971 |
| GCN — real edges | 5 | 0.709 | 0.024 | 0.938 |
| GCN — no edges | 5 | 0.910 | 0.003 | 0.971 |
| GCN — shuffled edges | 5 | 0.560 | 0.016 | 0.858 |
| GraphSAGE — real edges | 5 | 0.835 | 0.017 | 0.953 |
| GraphSAGE — no edges | 5 | 0.909 | 0.003 | 0.970 |

AP values are development-validation evidence from steps 35-41, not final assessment results.
