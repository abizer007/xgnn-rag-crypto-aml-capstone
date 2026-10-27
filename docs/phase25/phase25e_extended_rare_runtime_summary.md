# Phase 25 Overnight Training Summary

Updated: `2026-10-25T03:21:30.042393+00:00`

All results in this report are **exploratory development evidence**. Validation average precision selects checkpoints; no test metric selects or schedules an experiment.

## Queue status

- Completed experiments: 0
- Pending experiments: 5
- Partial, safely resumable experiments: 0
- Failed experiments: 0
- Completed training time: 0.000 hours
- GPU telemetry samples: 0

## Experiment evidence

| Experiment | Status | Best/final epoch | Best validation AP | AP vs Phase 25C | Convergence |
|---|---:|---:|---:|---:|---|
| _No overnight experiment has completed yet_ | — | — | — | — | — |

## Paired full-model comparisons

Only same-seed, successfully completed loss arms appear below.

| Seed | Left | Right | AP difference (left - right) |
|---:|---|---|---:|
| — | _No complete pair yet_ | — | — |

## Scientific and operational limitations

- All results are exploratory development evidence selected on validation AP.
- No locked Elliptic test partition or AMLSim test labels are accessed.
- Phase 25C checkpoints were not exactly continued because optimizer/RNG state was absent.
- Incomplete runs are reported as PARTIAL and never counted as completed evidence.
- GPU utilization is descriptive device-wide telemetry, not an optimization target.
- A PARTIAL record has a valid resume checkpoint but is not completed evidence.
