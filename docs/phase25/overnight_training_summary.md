# Phase 25 Overnight Training Summary

Updated: `2026-10-24T20:34:01.486599+00:00`

All results in this report are **exploratory development evidence**. Validation average precision selects checkpoints; no test metric selects or schedules an experiment.

## Queue status

- Completed experiments: 6
- Pending experiments: 16
- Partial, safely resumable experiments: 0
- Failed experiments: 0
- Completed training time: 1.947 hours
- GPU telemetry samples: 6543

## Experiment evidence

| Experiment | Status | Best/final epoch | Best validation AP | AP vs Phase 25C | Convergence |
|---|---:|---:|---:|---:|---|
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s13-e463d55f3373 | SUCCEEDED | 315/355 | 0.6970136364259286 | 0.041347993775343594 | EARLY_STOPPED_BY_VALIDATION_PATIENCE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s29-87f5387deb38 | SUCCEEDED | 320/360 | 0.7168333289717475 | 0.026383533114862634 | EARLY_STOPPED_BY_VALIDATION_PATIENCE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s42-b65464e136f0 | SUCCEEDED | 497/537 | 0.79615173399859 | 0.08649434286851032 | EARLY_STOPPED_BY_VALIDATION_PATIENCE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s71-282808101cb4 | SUCCEEDED | 194/234 | 0.6412027331417253 | 0.0 | EARLY_STOPPED_BY_VALIDATION_PATIENCE |
| phase25o-amlsim-motif_ablation-full-inverse_frequency_bce-s101-4857ad0d44c4 | SUCCEEDED | 353/393 | 0.7085585901511195 | 0.06685539759490311 | EARLY_STOPPED_BY_VALIDATION_PATIENCE |
| phase25o-amlsim-rare_benchmark-full-bce-s13-50002d1e8c85 | SUCCEEDED | 447/487 | 0.8331472052014965 | 0.10320610582250034 | EARLY_STOPPED_BY_VALIDATION_PATIENCE |

## Paired full-model comparisons

Only same-seed, successfully completed loss arms appear below.

| Seed | Left | Right | AP difference (left - right) |
|---:|---|---|---:|
| 13 | inverse_frequency_bce | bce | -0.136134 |

## Scientific and operational limitations

- All results are exploratory development evidence selected on validation AP.
- No locked Elliptic test partition or AMLSim test labels are accessed.
- Phase 25C checkpoints were not exactly continued because optimizer/RNG state was absent.
- Incomplete runs are reported as PARTIAL and never counted as completed evidence.
- GPU utilization is descriptive device-wide telemetry, not an optimization target.
- A PARTIAL record has a valid resume checkpoint but is not completed evidence.
