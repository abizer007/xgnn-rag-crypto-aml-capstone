# Phase 25C Completion Report

## Executive scientific findings

Phase 25C is **IN PROGRESS / PARTIAL** under the explicit
acceptance gates below. It implements and executes a native AMLSim CUDA adapter for the repaired
CETRA-MoTIF, a matched CETRA-RARE loss comparison, an independent audit of the anomalously strong
Elliptic no-edge result, bounded Elliptic2/Ethereum consistency checks, and a Phase 25D graph-XAI
handoff. No favorable outcome was forced; incomplete arms remain incomplete.

The Phase 25B no-edge result survives independent feature, split, alignment, preprocessing,
unknown-label, prediction, learning-curve, gradient, degree, time, and representation checks. The
five-seed GCN real-minus-no-edge AP effect remains
-0.200776. No concrete leakage
path explaining the score was found. A real firewall implementation gap was found: Phase 25B
tensorized 36,824 feature rows after the validation cutoff. It nevertheless had zero directed
future-to-development or future-to-training edges under its monotone causal topology, and no-edge
has no inter-node path at all. The gap does not explain the AP, but Phase 25C controls correct it.
The narrow result supports harmful GCN neighbor aggregation under this feature/split/architecture
contract, not universal graph inferiority.

## Acceptance gates

| Gate | State |
|---|---|
| C-GATE-01 | PASS |
| C-GATE-02 | PASS |
| C-GATE-03 | PASS |
| C-GATE-04 | PASS |
| C-GATE-05 | PASS |
| C-GATE-06 | PASS |
| C-GATE-07 | PASS |
| C-GATE-08 | PASS |
| C-GATE-09 | PASS |
| C-GATE-10 | PASS |
| C-GATE-11 | PASS |
| C-GATE-12 | INCOMPLETE |

## Implementation and evidence package

The Phase 25C repository subtree is:

```text
configs/models/phase25c/
  native_motif_and_rare.yaml
  elliptic_graph_audit.yaml
src/cetra_aml/evaluation/phase25c.py
src/cetra_aml/evaluation/phase25c_graph.py
src/cetra_aml/schemas/phase25c_experiment.schema.json
scripts/
  run_phase25c.py
  audit_phase25c_graph.py
  audit_phase25c_datasets.py
  freeze_phase25c_handoff.py
  summarize_phase25c.py
  validate_phase25c.py
  build_phase25c_completion.py
  run_phase25c_verification.py
tests/test_phase25c.py
evaluation_registry/phase25c/
  execution_registry.yaml
  phase25ab_preservation_manifest.json
  benchmark_summary.json
  elliptic_graph_audit.json
  dataset_consistency.json
  runs/*.json
artifacts/phase25c/<experiment-id>/
docs/phase25/phase25c_*.md
```

Large checkpoints, predictions, learning curves, and GPU samples remain under `artifacts/phase25c`;
they are checksum-bound by run records and are not presented as source files. Phase 25A/25B
preservation covers 151 files, including referenced artifacts.

The key scientific correction is the temporal subgraph view: the legacy Phase 7 subgraph-disjoint
assignment contained 93 nominal training records ending after the AMLSim validation cutoff. Phase
25C does not silently reuse them. It registers 521 train records ending at step 139, 122 validation
records spanning 140-169, excludes 139 future/test records, and verifies zero train/validation
transaction overlap.

## Executed matrix and convergence

| Arm | Runs | Transaction AP mean | Sample SD |
|---|---:|---:|---:|
| motif_full | 5 | 0.667736 | 0.030825 |
| motif_without_relation | 5 | 0.557832 | 0.205315 |
| motif_without_motif | 5 | 0.489332 | 0.097786 |
| motif_temporal_only | 5 | 0.473956 | 0.089963 |
| motif_without_auxiliary_losses | 5 | 0.605487 | 0.153529 |
| rare_bce | 5 | 0.632233 | 0.284063 |
| rare_inverse_frequency_bce | 5 | 0.667736 | 0.030825 |
| rare_cetra_rare | 5 | 0.727044 | 0.014646 |

Successful native identities: 35; failure records:
0. Primary MoTIF complete: True.
Secondary MoTIF complete: True. RARE complete:
True. Elliptic MLP/GraphSAGE controls complete:
True.

Best and stopping epochs for every run are in the convergence report and machine summary. A run
stopping by patience is distinguished from a 200-epoch ceiling hit. A ceiling hit, especially when
the best epoch is 200, is not called converged. Best checkpoints are restored and prediction parity
is independently checked.

## CETRA-MoTIF component conclusions

- Full vs without relation: COMPLETE_FIVE_SEED; mean paired AP 0.109904; MIXED_SEED_DIRECTIONS.
- Full vs temporal-only: COMPLETE_FIVE_SEED; mean paired AP 0.193780; LEFT_HIGHER_ALL_MATCHED_SEEDS.
- Full vs without motif: COMPLETE_FIVE_SEED; mean paired AP 0.178404; LEFT_HIGHER_ALL_MATCHED_SEEDS.
- Full vs without auxiliary losses: COMPLETE_FIVE_SEED; mean paired AP 0.062249; MIXED_SEED_DIRECTIONS.

These are architecture-component effects under one synthetic split. They do not prove that an
information source is intrinsically useful or useless. Transaction, source-alert subgraph, and
source-supported typology metrics remain separate. Alert/subgraph labels are not legal findings.

## CETRA-RARE conclusion

CETRA-RARE vs inverse-frequency BCE: COMPLETE_FIVE_SEED; mean paired AP 0.059308; LEFT_HIGHER_ALL_MATCHED_SEEDS.
CETRA-RARE vs BCE: COMPLETE_FIVE_SEED; mean paired AP 0.094811; MIXED_SEED_DIRECTIONS. The inverse-frequency arm is the
scientifically identical five-seed full MoTIF arm and is reused rather than rerun under an alias.
Ranking, fixed/selected threshold metrics, alert budgets, score distributions, Brier/ECE diagnostics,
runtime, and convergence evidence are preserved per run. Incremental superiority remains unsupported
until the complete matched matrix demonstrates a consistent positive effect.

## Graph-value and explainability findings

Phase 25C minimal controls complete: True. Control aggregates and paired
effects are in `elliptic_graph_audit.json`. The 93 inputs are source-local anonymous fields; ID,
native time, and 72 source aggregate fields are not model inputs. Native time only constrains causal
topology. Indirect structural signal in anonymous fields remains `PENDING_VERIFICATION`.

The best no-edge model is eligible for feature explanation but cannot support an edge-explanation
claim. Phase 25D's graph-dependent explainee is `phase25c-elliptic-graphsage-real-weighted_bce-s101-e562beb619-20261024T154721523508Z`: a reproducible
real-edge `graphsage` on `elliptic_temporal_v1` with `STRICT_SOURCE_LOCAL_93`. It
genuinely consumes directed inter-node edges. Bounded TP/FP/FN/TN examples,
checkpoint/prediction interfaces, candidate methods, and
fidelity/stability requirements are recorded. Attention or gate weights are not causal explanations.

## Dataset corrections and statistical validity

MDA-F's six archived prediction arrays were checksum-verified and AP/ROC-AUC recomputed. MDA-E did
not retain prediction arrays, so its development metrics remain registry-backed. MDA-F edge
isolation reuses three MDA-E node-edge/no-edge trials; they are aliases, not independent experiments.
The Elliptic2 split is random component-level, neural development used three epochs, and
`TOPOLOGY_FREE_NOT_GRAPH_FREE` remains the correct semantic label.

Ethereum has 3,269/699/703 train/validation/test rows and 1,524/326/328 positives. Test prevalence
is 46.6572%; it is not a rare-event benchmark.
The frozen HGB result is feature-only and cannot support graph explanation.

Five seeds are repeated initializations on one split, not five independent datasets. Connected
events invalidate naive observation-level bootstrap inference. Reported seed-bootstrap intervals are
descriptive; validation-selected checkpoints and thresholds are exploratory. Calibration values are
uncalibrated diagnostics.

## GPU use and Phase 25 elapsed time

Recorded native training time is
4.058
hours; maximum native torch allocation is
1513.6 MiB.
Across available successful Phase 25A/B/C records, the completed-run timestamp span is
8.894 hours and recorded training time is
4.168 hours. This leaves
16.106 hours against the 25-hour
record-span accounting, with the explicit limitation that setup and idle work outside run records is
not measured. The single-GPU queue forbids concurrent canonical jobs and CPU fallback.

## Test firewall

AMLSim test transactions were excluded from Phase 25C development tensors; no test labels were used.
Elliptic locked-test indices were never loaded. The Phase 25B audit nevertheless found unnecessary
full-container feature tensorization after the validation cutoff; it found zero causal message paths
back into development predictions. New Phase 25C controls use train-only forward tensors for fitting
and development-only tensors for validation. The dataset consistency audit reads already-frozen
historical MDA-F test predictions only for metric/identity verification and performs no new inference
or selection. All Phase 25C run records declare `test_partition_accessed=false`.

## Commands actually run and exact results

| Command | Exit | Result |
|---|---:|---|
| `.venv/Scripts/python.exe -m ruff format --check src tests scripts` | 1 | unformatted: File would be reformatted<br>   --> src\cetra_aml\dashboard\app.py:71:24<br>    \|<br>70  \|             exc,<br>    -             debug=bool(st.session_state.get("debug", False) and not st.session_state.get("presentation", False)),<br>71  +             debug=bool(<br>72  +                 st.session_state.get("debug", False)<br>73  +                 and not st.session_state.get("presentation", False)<br>74  +             ),<br>75  \|         )<br>----------------------------------- |
| `.venv/Scripts/python.exe -m ruff check src tests scripts` | 1 | I001 [*] Import block is un-sorted or un-formatted<br>  --> src\cetra_aml\dashboard\export.py:3:1<br>   \|<br> 1 \|   """Deterministic formatting of approved evidence; no generated report or new prose."""<br> 2 \|<br> 3 \| / from __future__ import annotations<br> 4 \| \|<br> 5 \| \|<br> 6 \| \| import csv<br> 7 \| \|<br> 8 \| \| import io<br> 9 \| \|<br>10 \| \| import json<br>11 \| \|<br>12 \| \| from datetime import UTC, datetime<br>13 \| \|<br>14 \| \| from typing import Any<br>15 \| \|<br>16 |
| `.venv/Scripts/python.exe -m mypy src` | 0 | Success: no issues found in 186 source files |
| `.venv/Scripts/python.exe -m pytest` | 0 | ============================= test session starts =============================<br>platform win32 -- Python 3.12.14, pytest-9.1.1, pluggy-1.6.0<br>rootdir: D:\Capstone<br>configfile: pyproject.toml<br>testpaths: tests<br>plugins: cov-7.1.0, anyio-4.15.1<br>collected 745 items<br><br>tests\test_dashboard_productization.py .                                 [  0%]<br>tests\test_data_integration.py ............                              [  1%]<br>tests\test_data_phase2.py ........................ |
| `.venv/Scripts/python.exe scripts/validate_master_plan.py` | 0 | Master plan valid: P001-P200 exactly once; 24 phases; references and artifacts resolve. |
| `.venv/Scripts/python.exe scripts/render_master_plan.py --check` | 0 | Generated master documentation matches the YAML ledger. |
| `.venv/Scripts/python.exe scripts/validate_dataset_registry.py` | 0 | Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed. |
| `.venv/Scripts/python.exe scripts/validate_evidence_matrix.py` | 0 | Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy verified; local source and duplicate hashes verified where files are lawfully present. |
| `.venv/Scripts/python.exe -m pytest tests/test_smoke_graph.py -q` | 0 | ...                                                                      [100%]<br>3 passed in 0.12s |
| `.venv/Scripts/python.exe scripts/validate_phase25a.py --real-local` | 0 | {<br>  "checkpoint_sha256": "611360a812e456fcbe97b6f4d3293bc2e4adbea20e4d17f22c14571ce9ce9d62",<br>  "configuration_fingerprint": "f603b8cd98677972e2f35f69942225d016df23fe729565a803245d39c87b731f",<br>  "maximum_epochs": 200,<br>  "prediction_sha256": "ecb1153c0dbeff72e354269c3a603ad03d61f0131e62ed95ce9a0b14f7e75b0b",<br>  "real_local": true,<br>  "run_count": 2,<br>  "status": "PASS"<br>} |
| `.venv/Scripts/python.exe scripts/validate_phase25b.py --real-local --require-complete` | 0 | {<br>  "failure_record_count": 0,<br>  "feature_fingerprint": "55ff981e010f3270e6ada2a498b080b1cf462cb8178850bf9a406b2860d68dc0",<br>  "gpu_name": "NVIDIA GeForce RTX 4050 Laptop GPU",<br>  "matrix_identity_count": 25,<br>  "motif_cuda_smoke": "PASS",<br>  "new_run_count": 24,<br>  "phase25a_preserved_file_count": 10,<br>  "real_local": true,<br>  "require_complete": true,<br>  "split_fingerprint": "e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04",<br>  "status": "PASS",<br>  "t |
| `.venv/Scripts/python.exe scripts/validate_phase25c.py --require-complete` | 0 | {"failure_records": 0, "graph_identities": 15, "matrix": {"graph_controls_complete": true, "native_failure_record_count": 0, "native_successful_run_count": 35, "primary_motif_complete": true, "rare_complete": true, "secondary_motif_complete": true}, "native_identities": 35, "preserved_phase25ab_files": 151, "require_complete": true, "status": "PASS", "successful_records": 50} |

## Immutable plan coverage and registered datasets

P001-P200 remain exactly once and were not edited for Phase 25 corrective work. Current immutable
ledger status counts: `{"PARTIAL": 4, "complete": 117, "partial": 58, "planned": 21}`. Registered datasets (11):
`amazon_fraud_graph, amlsim, amlworld, elliptic, elliptic2, elliptic_plus_plus, ethereum_fraud, ibm_aml_synthetic, ieee_cis, paysim, yelpchi`.

Historical Phase 1 implements no real data integration, training, retrieval index, generated report,
or dashboard. Phase 25C does not retroactively rewrite that Phase 1 contract.

## Unresolved source issues and known limitations

- Elliptic and Elliptic2 native field semantics remain unavailable/semantics-unverified.
- Ethereum reuse terms remain `PENDING_VERIFICATION`; its selected population and global aggregates
  limit external validity.
- AMLSim is synthetic and its alert labels are not adjudicated criminal-conduct labels.
- Phase 25C is validation-only; historical exposure prevents relabeling old test evidence as pristine
  confirmation.
- Mechanisms such as heterophily and oversmoothing remain descriptive hypotheses unless the measured
  controls isolate them.
- CUDA evidence used Python 3.12 rather than the repository's Python 3.11 convention.

## Exact Phase 25D requirements and blockers

1. Load the recorded real-edge GCN checkpoint without retraining or test access.
2. Generate node, edge, feature, and bounded-subgraph explanations for the registered examples.
3. Measure deletion/insertion fidelity, perturbation and seed stability, sparsity, and runtime.
4. Compare explanation quality against the strongest feature-only/no-edge predictor without calling
   it graph-dependent.
5. Run retrieval relevance judgments over versioned AML evidence.
6. Generate genuine grounded investigation reports, verify citations and unsupported claims, and
   retain bounded human review.
7. Integrate only verified outputs into the investigator dashboard.

The experimental matrix is complete. The only remaining Phase 25C acceptance blocker is C-GATE-12: repository-wide Ruff format/lint failures in pre-existing Phase 20 dashboard working-tree changes. Those unrelated files were not rewritten by Phase 25C.

## Clean-clone reproduction

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8]"
.\.venv\Scripts\python.exe scripts\validate_phase25a.py --real-local
.\.venv\Scripts\python.exe scripts\validate_phase25b.py --real-local --require-complete
.\.venv\Scripts\python.exe scripts\run_phase25c.py --suite prepare
.\.venv\Scripts\python.exe scripts\run_phase25c.py --suite motif-primary
.\.venv\Scripts\python.exe scripts\run_phase25c.py --suite motif-all
.\.venv\Scripts\python.exe scripts\run_phase25c.py --suite rare
.\.venv\Scripts\python.exe scripts\run_phase25c.py --suite graph
.\.venv\Scripts\python.exe scripts\audit_phase25c_graph.py
.\.venv\Scripts\python.exe scripts\audit_phase25c_datasets.py
.\.venv\Scripts\python.exe scripts\summarize_phase25c.py
.\.venv\Scripts\python.exe scripts\build_phase25c_completion.py
.\.venv\Scripts\python.exe scripts\validate_phase25c.py --require-complete
```

Real-local reproduction additionally requires the lawfully held ignored source files with registered
checksums and an RTX 4050-compatible CUDA environment. No raw/proprietary data, checkpoints, or
other large binaries should be committed.
