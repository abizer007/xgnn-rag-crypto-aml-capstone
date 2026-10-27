# Validation model comparison

| Model | Fits | AP mean | AP sample SD | ROC-AUC mean | ROC-AUC sample SD |
|---|---:|---:|---:|---:|---:|
| Histogram gradient boosting | 1 | 0.924415 | — | 0.978930 | — |
| Feature-only MLP | 5 | 0.909190 | 0.001874 | 0.970973 | 0.001438 |
| GCN — real edges | 5 | 0.709006 | 0.023931 | 0.937996 | 0.002607 |
| GCN — no edges | 5 | 0.909782 | 0.002633 | 0.970526 | 0.001718 |
| GCN — shuffled edges | 5 | 0.560324 | 0.016117 | 0.858399 | 0.005766 |
| GraphSAGE — real edges | 5 | 0.834790 | 0.016811 | 0.953386 | 0.006107 |
| GraphSAGE — no edges | 5 | 0.908956 | 0.003317 | 0.970106 | 0.002183 |

HGB is one deterministic frozen fit; its dash is not zero variance. Neural summaries use matched seeds 13, 29, 42, 71, and 101.
