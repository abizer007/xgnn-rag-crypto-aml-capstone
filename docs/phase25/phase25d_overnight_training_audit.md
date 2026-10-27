# Phase 25D Overnight Training Audit

## Outcome

The scheduler is no longer running. It produced 6 complete records and 1 interrupted, unregistered run before disappearing after 1.991 hours of an 8-hour budget. The existing validator passes the six finalized records, but does not identify the orphaned checkpoint directory.

## Authoritative experiment history

| Experiment | Architecture | Variant | Loss | Seed | Epochs | Best epoch | AP | ROC-AUC | Selected F1 | F1@0.5 | Convergence | Runtime s | GPU mean/peak % | VRAM MiB | Checkpoint | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---:|---|---|
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s101-4857ad0d44c4 | cetra_motif | full | inverse_frequency_bce | 101 | 393/1000 | 353 | 0.708559 | 0.994345 | 0.662813 | 0.256490 | CONVERGED_WITH_EVIDENCE | 1168.57 | 55.28/95.00 | 2982 | `9e16825c3ae24c564d98e12d901358428950ec3276af6a7a86399e46f4378290` | COMPLETE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s13-e463d55f3373 | cetra_motif | full | inverse_frequency_bce | 13 | 355/1000 | 315 | 0.697014 | 0.996855 | 0.646421 | 0.191664 | CONVERGED_WITH_EVIDENCE | 1121.58 | 52.11/96.00 | 2982 | `9e8caef7d58b037654236edfb9832edfeceecc166040252c0d22ca16f527ca73` | COMPLETE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s29-87f5387deb38 | cetra_motif | full | inverse_frequency_bce | 29 | 360/1000 | 320 | 0.716833 | 0.995071 | 0.670611 | 0.218366 | CONVERGED_WITH_EVIDENCE | 1045.71 | 55.80/95.00 | 2982 | `ad3f3a50d42cabbef2e497f9f1c92553d6517c21a3b2698342c81e7ccfdbec4a` | COMPLETE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s42-b65464e136f0 | cetra_motif | full | inverse_frequency_bce | 42 | 537/1000 | 497 | 0.796152 | 0.997586 | 0.760504 | 0.285065 | CONVERGED_WITH_EVIDENCE | 1560.41 | 56.06/96.00 | 2982 | `9f114ab1fa936a1c710b78a6943a44b26350e1478b08cd90984ebef6240d3502` | COMPLETE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s71-282808101cb4 | cetra_motif | full | inverse_frequency_bce | 71 | 234/1000 | 194 | 0.641203 | 0.992932 | 0.615984 | 0.176630 | CONVERGED_WITH_EVIDENCE | 684.73 | 55.83/95.00 | 2982 | `da26000331693a26f2c40010fb8d93a41d63d13f32f1ac58cd572d5f34b40b5a` | COMPLETE |
| phase25o-amlsim-rare_benchmark-full-bce-s13-50002d1e8c85 | cetra_motif | full | bce | 13 | 487/1000 | 447 | 0.833147 | 0.997525 | 0.804082 | 0.787645 | CONVERGED_WITH_EVIDENCE | 1429.90 | 54.99/96.00 | 2982 | `62a716c956491bb484b332a896d9adef9eef12c84498fae31e1abc347923aca1` | COMPLETE |
| phase25o-amlsim-rare_benchmark-full-bce-s29-cb4a8887c0af | cetra_motif | full | bce | 29 | 43/1000 | 43 | 0.302779 | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE | INCOMPLETE | 128.70 | 21.77/92.00 | 2982 | `9934705519940fa3b2ae5005294aa1fb9cf14e3e773f64dd397fb5ee2edaea8f` | PARTIAL_UNREGISTERED_INTERRUPTION |

## Totals and preservation

- Eligible: 22; complete: 6; partial: 1; pending: 15; failed: 0; skipped: 0; historical reuses: 0.
- Successful training time: 1.947 hours; total executed epochs including the orphan: 2409.
- Completed-run device-wide telemetry: mean GPU utilization 55.02%, peak 96.00%, maximum VRAM 2982 MiB.
- No Phase 25C checkpoint was resumed. Complete overnight records are fresh seeded restarts with identity-bound optimizer/RNG checkpoints for their own later resumption.
- The BCE seed-29 directory contains a periodic checkpoint and learning curve through epoch 40; scheduler progress proves execution through epoch 43. The three later epochs are not checkpointed. The run has no finalized record or predictions and is preserved as interrupted evidence, not called converged.

## Scientific implication

The five complete inverse-frequency runs patience-stopped after 234-537 epochs. Completion at a larger ceiling is not itself convergence proof; the classification is based on restored best checkpoints, finite histories, and forty validation epochs without a meaningful improvement. The abrupt orphan remained strongly improving and is `INCOMPLETE`.

- All Phase 25D model results are exploratory development/validation evidence.
- No locked Elliptic test indices or AMLSim test labels are loaded.
- One temporal split and synthetic AMLSim data do not establish real-world generalization.
- Validation-selected checkpoints and thresholds are not independent test confirmation.
