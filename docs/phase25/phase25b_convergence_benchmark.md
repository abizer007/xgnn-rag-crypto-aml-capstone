# Phase 25B Five-Seed Convergence Benchmark

## Outcome

The CUDA-only Elliptic GCN loss matrix is complete for seeds 13, 29, 42, 71, and 101. One
scientifically identical CUDA replay from Phase 25A supplies weighted-BCE seed 13; 14 loss-arm runs
are new Phase 25B evidence. All arms use the immutable `elliptic_temporal_v1` split, the same
`STRICT_SOURCE_LOCAL_93` feature view, 200-epoch ceiling, 100-epoch diagnostic floor, patience 20,
and validation average precision selection. The locked test partition was not loaded.

## Aggregate validation results

| Loss | AP mean ± sample SD | ROC-AUC mean ± sample SD | Mean seconds | Mean GPU utilization |
|---|---:|---:|---:|---:|
| BCE | 0.697648 ± 0.009928 | 0.937593 ± 0.000702 | 9.910 | 75.7% |
| Weighted BCE | 0.709006 ± 0.023931 | 0.937996 ± 0.002607 | 15.737 | 66.2% |
| Effective-number BCE | 0.697828 ± 0.020776 | 0.937857 ± 0.003703 | 9.717 | 79.2% |

`weighted_bce - bce`: mean 0.011359, sample SD 0.021722, paired seed-bootstrap 95% interval [0.000036, 0.030758].

`weighted_bce - effective_number_bce`: mean 0.011178, sample SD 0.011074, paired seed-bootstrap 95% interval [0.002219, 0.019252].

The weighting comparisons are `SUPPORTED_WITH_LIMITATIONS`: weighted BCE has the highest mean AP,
but the five-seed effect is heterogeneous and remains validation-only. This does not establish a
universal loss advantage or held-out performance.

## Per-run evidence

| Loss | Topology | Seed | AP | ROC-AUC | Best/stop epoch | Seconds | GPU mean/p95 | Selected F1/F2 | Fixed-0.5 F1/F2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bce | real | 13 | 0.684567 | 0.937632 | 77/100 | 8.856 | 77.6/87.5 | 0.6582/0.6553 | 0.6261/0.5669 |
| bce | real | 29 | 0.711910 | 0.937754 | 91/111 | 10.114 | 71.9/83.2 | 0.6823/0.6728 | 0.6656/0.6389 |
| bce | real | 42 | 0.694155 | 0.937760 | 93/113 | 10.100 | 78.8/86.2 | 0.6733/0.6630 | 0.6624/0.6283 |
| bce | real | 71 | 0.700368 | 0.936449 | 82/102 | 9.284 | 75.5/86.4 | 0.6797/0.6727 | 0.6745/0.6524 |
| bce | real | 101 | 0.697238 | 0.938372 | 107/127 | 11.198 | 74.5/83.0 | 0.6611/0.6501 | 0.6427/0.6136 |
| effective_number_bce | real | 13 | 0.675419 | 0.932746 | 96/116 | 10.284 | 78.0/84.6 | 0.6274/0.6296 | 0.5659/0.6884 |
| effective_number_bce | real | 29 | 0.701097 | 0.938810 | 77/100 | 8.746 | 79.4/87.6 | 0.6839/0.6743 | 0.5780/0.7001 |
| effective_number_bce | real | 42 | 0.705670 | 0.939718 | 74/100 | 8.764 | 78.4/83.0 | 0.6780/0.6801 | 0.5877/0.7077 |
| effective_number_bce | real | 71 | 0.680149 | 0.935711 | 95/115 | 10.136 | 80.5/87.8 | 0.6403/0.6785 | 0.5777/0.6913 |
| effective_number_bce | real | 101 | 0.726805 | 0.942301 | 100/120 | 10.656 | 79.5/87.3 | 0.6764/0.6381 | 0.5675/0.7022 |
| weighted_bce | real | 13 | 0.682673 | 0.937794 | 105/125 | 17.561 | 53.5/92.8 | 0.6687/0.6594 | 0.4495/0.6427 |
| weighted_bce | real | 29 | 0.713100 | 0.937908 | 104/124 | 18.866 | 49.7/82.7 | 0.6804/0.6676 | 0.4714/0.6554 |
| weighted_bce | real | 42 | 0.700177 | 0.938989 | 90/110 | 10.269 | 70.9/81.0 | 0.6831/0.7031 | 0.4547/0.6469 |
| weighted_bce | real | 71 | 0.701957 | 0.934046 | 150/170 | 15.408 | 77.7/83.0 | 0.6397/0.5981 | 0.4890/0.6631 |
| weighted_bce | real | 101 | 0.747124 | 0.941244 | 171/191 | 16.581 | 78.9/88.0 | 0.7054/0.6972 | 0.4673/0.6503 |

Every best epoch is far beyond the historical 12-epoch ceiling. The undertraining criticism is
therefore `SUPPORTED_BY_VALIDATION_EVIDENCE` for this configuration. Each run stopped only after
the diagnostic floor and patience condition; reaching an epoch count alone was not treated as proof
of convergence. Complete per-epoch loss, AP, ROC-AUC, gradient norm, timing, checkpoint, prediction,
and GPU samples are checksum-bound from each experiment record.

## Operational metrics and limitations

Each record contains the historical 0.5 operating point, validation-F1-selected threshold, F1, F2,
precision, recall, confusion matrix, calibration diagnostics, and alert budgets 25/100/500. These
are development results. The five seeds are repeated initializations over one split, and graph nodes
are dependent; the paired bootstrap intervals summarize seed variability and are not node-level
significance tests. Python 3.12.14 remains a deviation from the Python 3.11 convention.
