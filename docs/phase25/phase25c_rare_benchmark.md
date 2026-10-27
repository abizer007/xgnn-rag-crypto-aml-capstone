# Phase 25C Matched CETRA-RARE Benchmark

## Experimental contract

The required arms are unweighted BCE, inverse-frequency BCE, and the registered CETRA-RARE loss.
All use the same full corrected CETRA-MoTIF backbone, active channels, auxiliary heads and
coefficients, AMLSim train/validation tensors, seeds, initialization policy, AdamW settings,
200-epoch ceiling, early stopping, and evaluation. Only the intended transaction-loss terms differ.
The inverse-frequency evidence is the scientifically identical full-model MoTIF arm and is reused,
not retrained under a reporting-only alias.

Five-seed benchmark complete: **True**.

| Loss | Runs | Transaction AP mean ± SD | ROC-AUC mean ± SD | Selected F1 mean | Fixed-0.5 F1 mean | Brier mean | ECE mean | Mean seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BCE | 5 | 0.632233 ± 0.284063 | 0.987275 ± 0.021557 | 0.632149 | 0.575632 | 0.000867 | 0.003159 | 498.773444 |
| Inverse-frequency BCE | 5 | 0.667736 ± 0.030825 | 0.995452 ± 0.001525 | 0.632788 | 0.159913 | 0.011380 | 0.013469 | 833.908942 |
| CETRA-RARE | 5 | 0.727044 ± 0.014646 | 0.993618 ± 0.002081 | 0.779567 | 0.011357 | 0.178688 | 0.364393 | 302.240100 |

## Decision evidence

- CETRA-RARE vs inverse-frequency BCE: mean paired AP difference 0.059308, sample SD 0.035233; descriptive seed-bootstrap 95% interval [0.031088, 0.087572]; LEFT_HIGHER_ALL_MATCHED_SEEDS.
- CETRA-RARE vs unweighted BCE: mean paired AP difference 0.094811, sample SD 0.276340; descriptive seed-bootstrap 95% interval [-0.040628, 0.344548]; MIXED_SEED_DIRECTIONS.

The machine summary preserves per-seed AP, ROC-AUC, selected and fixed-threshold metrics,
alert-budget precision/recall, score distributions, uncalibrated Brier/ECE diagnostics, runtime,
and convergence status through the source run records. The final superiority classification is
withheld until all five matched seeds are present; originality is not treated as evidence.
