# Dataset and split contract

| Partition | Native time steps | Labeled rows | Positives | Role |
|---|---:|---:|---:|---|
| Training | 1-34 | 29,894 | 3,462 | Fitting and train-only preprocessing |
| Validation | 35-41 | 7,829 | 675 | Development, checkpoint and threshold selection |
| Frozen retrospective assessment | 42-49 | registered, not opened in Phase 25G | registered, not opened in Phase 25G | NOT EXECUTED |

Feature view: `STRICT_SOURCE_LOCAL_93`. Transaction identity, native time, and 72 source-provided aggregate fields are excluded from model input. Unknown labels remain context only and are excluded from supervision and metrics.
