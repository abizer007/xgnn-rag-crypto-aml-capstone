# Phase 25E dataset-specific result tables

These tables are generated from registered evidence. They must not be pooled across datasets.

## Elliptic validation evidence

| Family | Mean AP | Evidence boundary |
|---|---:|---|
| Feature MLP | 0.909190 | validation only |
| GraphSAGE (real) | 0.834790 | validation only |
| GCN (real) | 0.709006 | validation only |
| GCN (no edge) | 0.909782 | validation only |
| GCN (shuffled) | 0.560324 | validation only |

## AMLSim loss evidence

| Loss/training budget | Mean transaction AP | Evidence boundary |
|---|---:|---|
| BCE, 200 epochs | 0.632233 | synthetic development |
| Inverse-frequency BCE, 200 epochs | 0.667736 | synthetic development |
| CETRA-RARE, 200 epochs | 0.727044 | synthetic development |
| Inverse-frequency BCE, extended | 0.711952 | synthetic development; five patience stops |
| CETRA-RARE, extended | PENDING | no completed matched runs in frozen Phase 25D evidence |

## Graph explanation evidence

| Diagnostic | Mean |
|---|---:|
| Edge-deletion fidelity | 0.074902 |
| Random-baseline deletion fidelity | 0.060955 |
| Edge-insertion fidelity | 0.095445 |
| Deletion advantage over random | 0.013947 |
| Perturbation top-k Jaccard | 0.900000 |
| Cross-seed top-k Jaccard | 0.854762 |

## Scientific evidence status

| Capability | Status | Missing evidence |
|---|---|---|
| Extended CETRA-RARE | INCONCLUSIVE | Five matched extended runs |
| Retrieval effectiveness | BLOCKED | Genuine blinded human qrels |
| Generated investigation reports | BLOCKED | Authorized real provider outputs |
| Semantic grounding | BLOCKED | Real reports plus claim-level review |
| Graph explanation | PARTIAL | Independent cases and human usefulness |
| Operational calibration | PARTIAL | Independent positive-class validation |
