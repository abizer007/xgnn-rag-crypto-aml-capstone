# Phase 25A Elliptic GPU Convergence Pilot

## Result

The full-graph Elliptic GCN pilot succeeded on CUDA and was reproduced by a same-seed replay after
enabling the deterministic CuBLAS workspace. Both runs used configuration fingerprint
`f603b8cd98677972e2f35f69942225d016df23fe729565a803245d39c87b731f`, selected epoch 105, stopped
at epoch 125 after patience 20, obtained validation AP 0.6826727774560222, and produced identical
checkpoint and validation-prediction SHA-256 hashes. The restored checkpoint score delta was zero.

This is validation-only development evidence. The test partition was not loaded, and the result does
not establish test performance or superiority over another model.

## Configuration and convergence

- Dataset: Elliptic prepared transaction view, SHA-256
  `7b7fd1864f0f7e948d38ddd06850514ef43382f605dc7367663bb9575265f5f1`.
- Split: `elliptic_temporal_v1`, fingerprint
  `e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04`.
- Training: seed 13, weighted BCE, positive weight 7.634893, AdamW, learning rate 0.003,
  hidden width 64, two GCN layers, dropout 0.2, FP32.
- Data: 203,769 nodes, 234,355 causal edges, 29,894 train labels, 7,829 validation labels,
  157,205 unknown labels retained only as context.

| Epoch | Train loss | Validation loss | Validation AP |
|---:|---:|---:|---:|
| 1 | 1.302135 | 0.954828 | 0.258772 |
| 5 | 0.902649 | 0.785674 | 0.543812 |
| 12 | 0.667760 | 0.705530 | 0.540313 |
| 50 | 0.468007 | 0.550119 | 0.612606 |
| 75 | 0.414417 | 0.570913 | 0.651950 |
| 100 | 0.371839 | 0.541315 | 0.664856 |
| 105 | 0.375038 | 0.564844 | **0.682673** |
| 125 | 0.344099 | 0.527067 | 0.658801 |

The best epoch being 105 directly demonstrates why a 12-epoch cap is not adequate for this
configuration. Validation loss and AP do not have identical optima, supporting AP-based model
selection for the imbalanced task.

## Validation operating metrics

The validation-only F1-maximizing threshold was 0.942051. At that threshold: F1 0.668688,
precision 0.684783, recall 0.653333, and ROC-AUC 0.937794. The uncalibrated Brier score was 0.136343
and ten-bin ECE was 0.201734, so ranking quality must not be described as calibrated probability.

At fixed review budgets, precision/recall were 0.84/0.0311 for 25 alerts, 0.94/0.1393 for 100,
and 0.736/0.5452 for 500. These are validation diagnostics, not operational performance claims.

## GPU evidence and replay

The replay reached 94% maximum and 92.75% p95 GPU utilization, with 53.5% mean utilization. Peak
Torch allocation/reservation was 806.336/844 MiB. The device reached at most 54 C and 51.3 W, with
no OOM. Both runs produced checkpoint SHA-256
`611360a812e456fcbe97b6f4d3293bc2e4adbea20e4d17f22c14571ce9ce9d62` and prediction SHA-256
`ecb1153c0dbeff72e354269c3a603ad03d61f0131e62ed95ce9a0b14f7e75b0b`.

The first run remains preserved. The replay adds source checksums and removed the observed CuBLAS
workspace warning. Cross-machine bitwise reproducibility is not claimed.
