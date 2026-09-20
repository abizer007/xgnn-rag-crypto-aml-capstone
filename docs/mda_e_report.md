# MDA-E Report — Elliptic2 Native Feature Activation

**Status:** `BLOCKED_COMPUTE`
**Decision:** `E-PATH-4 — DATA_OR_COMPUTE_BLOCKED`
**Phase 9B:** remains evidence-gated and was not started

## Outcome

The native-feature and bounded-context data path is implemented and verified on the full registered
Elliptic2 sources. Development execution produced the feature-only result, the node-only result,
and the real node+edge result for all three preregistered seeds. The required no-edge and
shuffled-topology controls did not finish. Therefore no configuration was frozen, the reserved test
partition was never opened, and graph utility is not claimed.

## Validation-only evidence

| Role | Control | Seed | PR-AUC | ROC-AUC | F1 | Training seconds |
|---|---|---:|---:|---:|---:|---:|
| feature_only | none | 42 | 0.478628 | 0.936481 | 0.256391 | 92.6 |
| node_only | real | 42 | 0.616125 | 0.983121 | 0.434261 | 2889.4 |
| node_edge | real | 42 | 0.746985 | 0.989284 | 0.549266 | 1746.4 |
| node_edge | real | 123 | 0.735312 | 0.987443 | 0.428802 | 1674.1 |
| node_edge | real | 3407 | 0.775999 | 0.989542 | 0.565186 | 2226.7 |

These values are development evidence only. They must not be described as canonical test results.
At seed 42, node+edge minus feature-only validation PR-AUC is
`0.268358`, and node+edge minus node-only is
`0.130861`. The median real node+edge validation PR-AUC across seeds is
`0.746985`. Without the matched no-edge and shuffled controls, these
deltas cannot establish topology utility.

## Canonical test and firewall

- Test accessed: **false**
- Canonical test evaluations: **0**
- Frozen configurations: **none**
- Feature-only test metrics: **UNAVAILABLE**
- Real graph test metrics: **UNAVAILABLE**
- No-edge test metrics: **UNAVAILABLE**
- Shuffled-topology test metrics: **UNAVAILABLE**

## Native data and graph context

The streaming audit confirmed 49,299,864 background-node rows with 43 native fields and
196,215,606 background-edge rows with 95 native fields. Identifiers and `ccLabel` are excluded from
model inputs. The deterministic disk-backed one-hop view covers 121,810 source-defined component
prediction units, with at most 16 added nodes and 64 incident edges per component. Cache labels are
absent, endpoint integrity checks passed, and preprocessing was fit on training data only.

## Limitations and gate

Native field meanings remain `SEMANTICS_UNVERIFIED`, dataset terms remain
`PENDING_VERIFICATION`, portable peak RSS was not formally instrumented, and the complete control
matrix is unavailable. HME.1-HME.5 are therefore `BLOCKED_COMPUTE`; HME.6 is
`SUPPORTED_SINGLE_SEED` based on the completed index and context builds. This checkpoint authorizes
no graph explainer, Phase 10 work, calibrated deployment claim, retrieval system, report generator,
or dashboard.

## Completion after compute optimization

The historical `BLOCKED_COMPUTE` checkpoint above remains preserved. The completion sprint verified CUDA, measured the repeated host-side transformation bottleneck, introduced an exact-parity bounded memmap fast path, and completed every missing no-edge and shuffled validation control.

### Completed matched controls

| Seed | Real PR-AUC | No-edge PR-AUC | Shuffled PR-AUC | Real - no-edge | Real - shuffled | Real ROC-AUC | No-edge ROC-AUC | Shuffled ROC-AUC | Real F1 | No-edge F1 | Shuffled F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 0.746985 | 0.795601 | 0.728649 | -0.048616 | +0.018336 | 0.989284 | 0.990850 | 0.984941 | 0.549266 | 0.627608 | 0.465984 |
| 123 | 0.735312 | 0.789835 | 0.697940 | -0.054524 | +0.037372 | 0.987443 | 0.991074 | 0.984410 | 0.428802 | 0.520283 | 0.433921 |
| 3407 | 0.775999 | 0.815295 | 0.716379 | -0.039296 | +0.059621 | 0.989542 | 0.990863 | 0.986942 | 0.565186 | 0.552448 | 0.467983 |

Real-minus-no-edge was negative for all seeds (mean `-0.047478`, median `-0.048616`). Real-minus-shuffled was positive for all seeds (mean `+0.038443`, median `+0.037372`), but relative improvements were `2.5%`, `5.4%`, and `8.3%`, all below the frozen 10% floor.

### Stability outcome

Decision: **E-PATH-2 — FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED**. The exact registered rule failed because real topology scored below no-edge in every seed and did not reach the relative materiality floor over shuffled topology. `GRAPH_VALUE_NOT_SUPPORTED` is the authoritative graph conclusion.

### Freeze, firewall, and test

- Frozen configurations: **none** (`NOT_FROZEN_GATE_FAILED`).
- Test accessed before freeze: **false**.
- Canonical test evaluations: **0**.
- Invalidations: **0**.

The locked Elliptic2 test was not accessed. Phase 9B is **CLOSED**: high validation PR-AUC reflects useful native attributes/context/representation, but real topology is not supported under the preregistered matched-control rule. The next project path is **NEXT-PATH-B — FEATURE-FIRST GOVERNANCE**, beginning with Phase 11 calibration and uncertainty work on supported feature-first predictors; Phase 9B and Phase 10 graph-explanation work remain deferred.
