# Phase 25C Native CETRA-MoTIF Convergence

## Outcome

The native CUDA adapter trains the repaired Phase 7 `CetraMotifModel` on the immutable
`amlsim_temporal_v1` development split. It preserves causal predict-before-update GRU histories,
subgraph context, motif roles, relation features, four-channel fusion, transaction/subgraph heads,
and the two source-supported typologies (`cycle`, `fan_in`). The temporal encoder is a causal GRU
history encoder, not ordinary temporal graph message passing. The transaction target is source alert
membership, not adjudicated criminal conduct.

Primary five-seed completion: **True**. All native runs completed so
far: 35. Each uses a 200-epoch ceiling, validation AP selection, patience 20, a 20-epoch
minimum diagnostic period, AdamW, gradient clipping, restored best checkpoint, and CUDA with no CPU
fallback. Test transactions were excluded from the cached development tensors.

| Variant | Loss | Seed | Transaction AP | Subgraph AP | Typology macro-F1 | Best/stop | Seconds | GPU mean/p95 | Params |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full | inverse_frequency_bce | 13 | 0.655666 | 1.000000 | 0.898041 | 137/157 | 571.52 | 46.9/92.0 | 6,826 |
| full | inverse_frequency_bce | 29 | 0.690450 | 1.000000 | 0.898041 | 188/200 | 1059.14 | 36.7/88.0 | 6,826 |
| full | inverse_frequency_bce | 42 | 0.709657 | 1.000000 | 0.714976 | 200/200 | 843.81 | 42.5/92.0 | 6,826 |
| full | inverse_frequency_bce | 71 | 0.641203 | 0.995751 | 0.710074 | 194/200 | 1008.91 | 38.7/90.0 | 6,826 |
| full | inverse_frequency_bce | 101 | 0.641703 | 1.000000 | 0.793706 | 189/200 | 686.15 | 48.8/92.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 13 | 0.436323 | 0.854294 | 0.321839 | 5/25 | 50.67 | 40.5/89.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 29 | 0.520581 | 0.935376 | 0.390018 | 148/168 | 337.63 | 39.9/90.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 42 | 0.607499 | 0.698878 | 0.116359 | 115/135 | 272.49 | 39.4/90.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 71 | 0.422583 | 0.866055 | 0.344444 | 3/23 | 46.61 | 39.7/90.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 101 | 0.382794 | 0.334981 | 0.344444 | 3/23 | 46.45 | 38.9/89.0 | 6,826 |
| without_relation | inverse_frequency_bce | 13 | 0.702681 | 1.000000 | 0.915157 | 192/200 | 583.99 | 50.1/91.0 | 6,826 |
| without_relation | inverse_frequency_bce | 29 | 0.619857 | 1.000000 | 0.754167 | 118/138 | 423.23 | 49.5/91.0 | 6,826 |
| without_relation | inverse_frequency_bce | 42 | 0.220722 | 0.987195 | 0.321839 | 1/21 | 59.56 | 50.7/91.0 | 6,826 |
| without_relation | inverse_frequency_bce | 71 | 0.727029 | 0.999444 | 0.879134 | 194/200 | 568.88 | 50.9/92.0 | 6,826 |
| without_relation | inverse_frequency_bce | 101 | 0.518871 | 1.000000 | 0.829282 | 120/140 | 396.92 | 51.2/91.0 | 6,826 |

## Convergence adequacy

The first full-model seed-42 pilot measured a complete epoch and bounded GPU memory before the
queue expanded. Early stopping is permitted after epoch 20; continuation to 200 is not required.
Run-level status distinguishes a validation-patience stop from a ceiling hit and whether the best
epoch itself reached the ceiling. Therefore, a ceiling hit is reported as unresolved convergence,
not rehabilitation by duration alone. Learning curves preserve finite objective, AP, ROC-AUC,
subgraph AP, typology macro-F1, gradient norms, epoch timing, and loss-component diagnostics.

Subgraph AP and source-typology scores are prediction-unit-specific. Unsupported typology examples
remain excluded. Consolidation independently recomputes AP plus cycle/fan-in per-class F1 and the
2x2 typology confusion matrix from checksum-bound prediction artifacts.

## Runtime and limitations

Native training seconds recorded so far: 14610.45;
maximum observed torch allocation: 1513.6
MiB. The preparation cache contains train and validation tensors only; 200,118 locked-test
transactions were excluded. AMLSim remains synthetic, alert labels are source-defined, the
historical Phase 7 subgraph split crossed temporal cutoffs, and Phase 25C therefore uses a separately
fingerprinted temporal subgraph view (521 train, 122 validation, 139 future records excluded).
