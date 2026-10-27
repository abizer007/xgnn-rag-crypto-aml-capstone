# Phase 25 Corrective Training Protocol

## Scientific boundary

Training, early stopping, checkpoint selection, threshold selection, calibration fitting, and alert
policies may use training and validation data only. Held-out test indices and labels are forbidden
until a configuration and claim are independently frozen. Unknown labels remain graph context and
never become benign supervision.

## Standard

| Field | Phase 25 contract |
|---|---|
| Maximum epochs | 200 |
| Extended diagnostic | 100 epochs where feasible; a shorter run must record failure or justified convergence |
| Early stopping | Validation AP, patience 20 by default, activated after the diagnostic floor when requested |
| Checkpoint | Best validation AP, atomically preserved and restored before scoring |
| Seeds | 13, 29, 42, 71, 101 target |
| Device | CUDA for compatible neural workloads; explicit requests fail closed |
| Losses | BCE, training-derived weighted BCE, effective-number BCE; alternatives require a registered rationale |
| Metrics | Average precision primary; ROC-AUC, F1, precision, recall, Brier, ECE, alert budgets |
| Threshold | Selected on validation only and frozen before any held-out assessment |
| Curves | Per-epoch training loss, validation loss, validation AP, gradient norm, timing |
| Evidence | Config fingerprint, source/checkpoint/prediction/curve hashes, environment, GPU telemetry, failure state |

## Controlled graph comparisons

`real` preserves the registered causal graph. `no_edge` is a literal empty edge tensor, leaving only
model self-loop/root behavior. `shuffled` deterministically permutes destinations under a recorded
seed. These names are not interchangeable with historical self-message controls. Every paired run
must share all settings except the registered topology variable.

## GPU execution

Static graph tensors remain resident on GPU. Initial host tensors may be pinned and transferred
nonblocking. AMP is opt-in and must reproduce FP32 ranking and checkpoint behavior within a frozen
tolerance before adoption. The single-GPU lock rejects concurrent Phase 25 jobs. OOM is a recorded
failure that requires a new configuration fingerprint; it is never followed by a silent CPU run.

## Reproducibility and artifacts

Each run writes a schema-valid JSON record to `evaluation_registry/phase25a/runs/`. Large
checkpoints, predictions, curves, and raw telemetry remain under ignored `artifacts/phase25a/` and
are checksum-bound from the record. A repeated run receives a new identifier and cannot overwrite
earlier evidence. The record includes the dirty Git revision and source-file hashes because the
current scientific overlay is not fully committed.

## Priority architecture caveats

- GCN is the first validated pilot and graph-control baseline.
- The Phase 6 `temporal_gnn` must be described as a GRU history encoder.
- CETRA-MoTIF cannot enter contribution testing until inactive channels are excluded from gate inputs
  and gradients, not merely masked at the final softmax.
- The strongest feature-only HGB comparator remains CPU-bound and must not be reported as a GPU run.
- CETRA-RARE requires independently initialized backbones per seed for a valid five-seed contribution
  comparison.
