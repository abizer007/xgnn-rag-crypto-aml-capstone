# Multi-Dataset Activation D Report

## 1. Sprint status

MDA-D implementation and canonical single-seed execution are complete. Ethereum account-risk
development and four exactly-once tests completed. Elliptic2 core-only subgraph development,
topology controls and four exactly-once principal tests completed. CUDA was used for every neural
run on the RTX 4050 Laptop GPU; classical models ran on CPU. Eight configurations were frozen
before any test access, eight canonical tests executed once, and zero tests were invalidated.

The scientific decision is `D-PATH-4 — INCONCLUSIVE`. Ethereum strongly supports feature-first
external validation, but the source-faithful Elliptic2 core topology produces only weak ranking
lift and tiny validation deltas over topology controls. The registered graph conclusion is
`SUBGRAPH_TOPOLOGY_VALUE_NOT_SUPPORTED`. CETRA-SHAPE was not implemented because its gate did not
pass. Phase 9, calibration and RAG have not begun.

## 2. Scientific motivation from MDA-C

Frozen MDA-C evidence reports mean rolling future-fold PR-AUC of 0.948054 for the feature expert,
0.616847 for the temporal expert and 0.946494 for CETRA-GUARD. Graph controls were 0.945096 without
edges, 0.946467 with shuffled topology and 0.946494 with real topology. Real minus shuffled was
0.000027 and real beat both controls on one of four folds. The immutable MDA-C conclusion remains
`GRAPH_STRUCTURE_VALUE_NOT_SUPPORTED` for that transaction-node protocol.

## 3. Literature audit

The focused primary-source audit is in `evaluation_registry/mda_d_literature_audit.yaml`.
Elliptic2 defines AML as suspicious connected-subgraph classification. RevTrack/RevClassify makes
sender/receiver and boundary emphasis clear prior art. GLASS, SubGNN and Sub2Vec establish broader
subgraph-representation precedents. The selected Ethereum source paper defines an account-history
feature task. Recent Ethereum graph work is relevant only when a real transaction topology source
exists; it does not authorize graph fabrication for this release.

No MDA-D implementation is an exact reproduction. Boundary GIN is
`LITERATURE_ADAPTED_REVCLASSIFY_STYLE`; GIN and GraphSAGE are literature-standard; DeepSets is a
standard architecture; and the classical models are repository baselines. GNNSeg bibliographic
identity remains `PENDING_VERIFICATION`, so no claim or architecture was derived from it.

## 4. Granularity-aware task contract

The authoritative contract is `docs/granularity_aware_aml_contract.md`.

| Dataset | Blockchain | Target unit | Native graph in selected view? | Primary evidence family |
|---|---|---|---|---|
| Elliptic | Bitcoin | transaction node | yes | frozen feature-first MDA-C |
| Ethereum | Ethereum | account/address | no | account-feature HGB |
| Elliptic2 | Bitcoin | labelled connected subgraph | yes, directed core | summary/set/graph ladder |

These probabilities have different target semantics and remain separate. No transfer learning or
common target mapping was performed.

## 5. Test-firewall state

Machine records showed zero prior scientific test access for Ethereum and Elliptic2, so both were
`PRISTINE_TEST_AVAILABLE` before freeze. Every tested model records its development trial, selection
metric, selected configuration, configuration fingerprint, freeze timestamp, pre-freeze access
flag, canonical test count and invalidation count. Final state: 8 frozen models, 8 exactly-once
tests, 0 invalidations, and `test_accessed_before_freeze: false`.

## 6. Ethereum dataset and protocol

The account view contains 4,671 unique non-ambiguous supervised accounts: 2,178 positive and 2,493
negative. Ten source rows belonging to five duplicate identifiers remain quarantined, including
one contradictory-label identifier. The immutable split contains 3,269 train, 699 validation and
703 locked-test accounts. Thirty-four of 45 numeric fields are train-available and nonconstant.
Imputation, field availability and scaling were fit on training rows only. The selected source has
no authoritative edge table, so no graph, transaction-node view or temporal event sequence was
constructed.

## 7. Ethereum development results

| Model | Features | Validation PR-AUC | ROC-AUC | F1 | MCC | Train seconds | Device |
|---|---:|---:|---:|---:|---:|---:|---|
| Logistic regression | 34 | 0.832988 | 0.854936 | 0.701005 | 0.365390 | 0.406 | CPU |
| Random forest | 34 | 0.999020 | 0.999145 | 0.978528 | 0.959761 | 0.920 | CPU |
| Histogram gradient boosting | 34 | **0.999640** | **0.999679** | **0.987730** | **0.977006** | 3.286 | CPU |
| MLP | 34 | 0.961231 | 0.959226 | 0.923077 | 0.856247 | 2.177 | CUDA |

The validation-selected `ETH_FEATURE_CANDIDATE` is histogram gradient boosting. It is not branded
as CETRA.

## 8. Ethereum locked-test result

| Model | PR-AUC | PR lift | ROC-AUC | Precision | Recall | F1 | MCC | Runtime s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic regression | 0.862861 | 1.849 | 0.872675 | 0.608696 | 0.853659 | 0.710660 | 0.391963 | 0.084 |
| Random forest | 0.996220 | 2.135 | 0.996886 | 0.960843 | 0.972561 | 0.966667 | 0.937239 | 0.062 |
| Histogram gradient boosting | **0.997612** | **2.138** | **0.997894** | **0.984709** | **0.981707** | **0.983206** | **0.968563** | 0.846 |
| MLP | 0.956489 | 2.050 | 0.954244 | 0.920000 | 0.911585 | 0.915773 | 0.842766 | 0.104 |

Test prevalence was 0.466572. HGB produced 327 positives with confusion matrix TN=370, FP=5,
FN=6, TP=322. This is cross-chain/cross-task external validation, not parameter transfer.

## 9. Elliptic2 dataset and leakage audit

The local manifest is authoritative: 121,810 labelled subgraphs, 444,521 core member nodes and
367,137 core member edges; 2,763 subgraphs are suspicious and 119,047 are licit. The background
contains 49,299,864 nodes and 196,215,606 edges but was not materialized in the primary regime.
The source inventory found 43 background-node fields and 95 background-edge fields; they remain
`CONTEXT_REGIME_ONLY` and were not silently treated as labelled-core attributes.

| Partition | Subgraphs | Suspicious | Licit | Prevalence |
|---|---:|---:|---:|---:|
| Train | 85,266 | 1,934 | 83,332 | 0.022682 |
| Validation | 18,271 | 414 | 17,857 | 0.022659 |
| Locked test | 18,273 | 415 | 17,858 | 0.022711 |

Subgraph-ID, core-node and core-edge overlaps are zero for every partition pair. Component IDs and
node memberships have zero duplicates. There are 23,945 repeated directed endpoint pairs when
transaction IDs are ignored, reflecting source-valid multi-edges; the prepared manifest reports
zero duplicate `(source,target,transaction)` tuples. Background overlap remains source-inherent and
unmaterialized. Split fingerprint:
`f558075bbacfe9c3f8360cc3bdf26d020569cf5ab72ebfcf9c3cb4492a94da6c`.

## 10. Elliptic2 feature baseline

The mandatory 27-field deterministic structural summary HGB achieved validation PR-AUC 0.024866
and canonical PR-AUC 0.025740 (1.133× prevalence). Canonical ROC-AUC was 0.547731, precision
0.027812, recall 0.378313, F1 0.051815 and MCC 0.022893.

## 11. Elliptic2 set baseline

DeepSets used identical train-fit structural node fields but no edges. It achieved validation
PR-AUC 0.026746 and canonical PR-AUC 0.026651 (1.173× prevalence). Canonical ROC-AUC was 0.559192,
precision 0.026810, recall 0.595181, F1 0.051309 and MCC 0.027744. It has 7,393 parameters.

## 12. Elliptic2 graph baselines

GIN development PR-AUC was 0.027245 with real topology. GraphSAGE was the best ordinary graph
baseline at validation PR-AUC 0.027359. Its canonical PR-AUC was 0.027617 (1.216× prevalence),
ROC-AUC 0.553965, precision 0.026143, recall 0.604819, F1 0.050120 and MCC 0.024239. It has 14,353
parameters.

## 13. Boundary-aware model

Boundary GIN separately pooled deterministic source, sink and interior roles. It achieved
validation PR-AUC 0.026280, below ordinary GIN and GraphSAGE. Canonical PR-AUC was 0.027494
(1.211× prevalence), ROC-AUC 0.553827, precision 0.026400, recall 0.597590, F1 0.050566 and MCC
0.025468. It has 18,961 parameters. H-D4 and C-D4 are `NOT_SUPPORTED`.

## 14. CETRA-SHAPE

Not implemented. The gate required a meaningful real-topology advantage over shuffled topology
and/or the strong summary baseline. The small single-seed deltas were insufficient for a
defensible in-house architecture escalation.

## 15. Topology falsification

| Model | Partition | Real PR-AUC | No-edge PR-AUC | Shuffled PR-AUC | Real − none | Real − shuffled |
|---|---|---:|---:|---:|---:|---:|
| GIN | Validation | 0.027245 | 0.026810 | 0.025891 | 0.000435 | 0.001354 |

The controls preserve labels, node fields, component membership and shuffled edge count/degree
multisets. The deltas are positive but small, single-seed development diagnostics and not a clear
material topology gain. Registered conclusion: `SUBGRAPH_TOPOLOGY_VALUE_NOT_SUPPORTED`.

## 16. Background-context study

Not executed. A one-hop regime is preregistered with caps of 128 added nodes and 256 added edges,
but a deterministic disk-backed background index is required before safe execution. H-D5 and C-D5
are `INCONCLUSIVE`.

## 17. Primary Elliptic2 test table

| Method | Context | Topology? | Params | PR-AUC | PR lift | ROC-AUC | Precision | Recall | F1 | MCC | Predicted positives | Runtime s | Peak VRAM MiB |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Summary HGB | core | summaries only | 0 | 0.025740 | 1.133 | 0.547731 | 0.027812 | 0.378313 | 0.051815 | 0.022893 | 5,645 | 0.517 | 0.0 |
| DeepSets | core | no | 7,393 | 0.026651 | 1.173 | **0.559192** | 0.026810 | 0.595181 | **0.051309** | **0.027744** | 9,213 | 0.234 | 14.5 |
| GraphSAGE | core | yes | 14,353 | **0.027617** | **1.216** | 0.553965 | 0.026143 | **0.604819** | 0.050120 | 0.024239 | 9,601 | 0.345 | 24.5 |
| Boundary GIN | core | yes | 18,961 | 0.027494 | 1.211 | 0.553827 | 0.026400 | 0.597590 | 0.050566 | 0.025468 | 9,394 | 0.779 | 19.7 |

No model produced strong absolute ranking evidence. Accuracy is not used for selection or
headline interpretation.

## 18. Granularity comparison

| Dataset | Target | Feature PR-AUC | Graph PR-AUC | Graph utility supported? | Supported family |
|---|---|---:|---:|---|---|
| Elliptic | transaction node | 0.948054 | 0.946494 | no | feature-first |
| Ethereum | account/address | 0.997612 | unavailable | inapplicable | feature-first HGB |
| Elliptic2 | connected subgraph | 0.025740 | 0.027617 | no clear value | inconclusive weak graph ranking |

The raw values are descriptive and are not direct superiority comparisons because prevalence and
label semantics differ.

## 19. Failure cases and shape diagnostics

`evaluation_registry/mda_d_failure_cases.yaml` contains hashed-ID-only false positives, false
negatives, family disagreements, summary/graph disagreements and boundary-sensitive cases.
Real-vs-shuffled case lists are unavailable because development-control predictions were not
exported; their metrics and checksums are available. Background-sensitive cases are not executed.

Descriptive shape diagnostics show similar small cores: licit/suspicious mean node counts are
3.646/3.788 and mean edge counts are 3.014/3.023. Median source and sink counts are one in both
classes. Suspicious cores have slightly lower mean directed density (0.389 vs 0.420) and slightly
greater mean DAG depth when defined (2.142 vs 1.939). These are exploratory correlations, not
causal explanations.

## 20. Compute

The environment used Python 3.12.13, NumPy 1.26.4, scikit-learn 1.9.0 and PyTorch 2.8.0+cu128.
Neural models ran FP32 on the NVIDIA GeForce RTX 4050 Laptop GPU; HGB/RF/logistic models ran on
CPU. Recorded development training time totals 73.394 seconds across 11 trials. Maximum allocated
VRAM was 28.917 MiB and maximum reserved VRAM was below 50 MiB. OOM count was zero. Exact per-run
runtime, throughput and memory values are in `evaluation_registry/mda_d_compute.json`.

## 21. Hypothesis results

| Hypothesis | Status | Evidence summary |
|---|---|---|
| H-D1 | SUPPORTED_SINGLE_SEED | Ethereum HGB canonical PR-AUC 0.997612 without a graph |
| H-D2 | SUPPORTED_SINGLE_SEED | GraphSAGE PR-AUC 0.027617 exceeds summary HGB 0.025740, but absolute signal is weak |
| H-D3 | SUPPORTED_DEVELOPMENT | real GIN exceeds shuffled by 0.001354 on validation only |
| H-D4 | NOT_SUPPORTED | boundary pooling underperformed ordinary GIN/GraphSAGE on validation |
| H-D5 | INCONCLUSIVE | background context not executed |
| H-D6 | NOT_SUPPORTED | material granularity-dependent topology value was not established |

## 22. Candidate publication claims

C-D1 is `SUPPORTED_SINGLE_SEED`. C-D2, C-D3 and C-D4 are `NOT_SUPPORTED`. C-D5 is
`INCONCLUSIVE`. No statistical-significance language is used. Current evidence supports strong
feature-first Ethereum account validation and only weak/inconclusive Elliptic2 structural ranking;
it does not support the full granularity-dependent graph-utility thesis.

## 23. Candidate novelty

No novelty claim is made. Subgraph classification, GIN, GraphSAGE, DeepSets and boundary-role ideas
have clear prior art. The potentially narrower consumer-GPU/falsification contribution remains a
candidate protocol contribution pending broader audit and stronger evidence. CETRA-SHAPE remains
an unimplemented candidate.

## 24. Limitations

- One canonical seed was used; no statistical significance or multi-seed uncertainty is claimed.
- Ethereum and Elliptic2 dataset reuse terms remain `PENDING_VERIFICATION`.
- Transaction, account and subgraph labels have different semantics.
- The Ethereum source has no native graph.
- Elliptic2 uses a random component split and core-only structural fields; native background node
  and edge attributes and bounded background context were not activated.
- The no-edge control intentionally preserves real-topology-derived structural node fields, making
  its diagnostic conservative rather than topology-free in an absolute semantic sense.
- No calibration, explainability evaluation, transfer learning, generated investigation report,
  dashboard or RAG was performed.

## 25. Phase 9 decision and recommendation

Decision: `D-PATH-4 — INCONCLUSIVE`. Proceed to Phase 9 only for the clearly supported Ethereum
HGB family using TreeSHAP/SHAP. Do not yet run GNNExplainer, PGExplainer or GraphLIME as primary
paper evidence on Elliptic2; first resolve the native-background-feature/context protocol and
repeat a preregistered development study. GraphSAGE, boundary GIN, DeepSets, summary HGB and the
historical Temporal GNN, CETRA-MoTIF and CETRA-GUARD remain comparison baselines.

## 26. Repository and plan coverage

MDA-D added the workflow, sparse subgraph models, registries, schemas, validator, tests, report and
granularity contract. No raw source data, split membership or frozen Phase 5–MDA-C evidence was
modified. P001–P200 were not renumbered. Ledger coverage remains 38 `complete`, 4 `PARTIAL` and
158 `planned`; P043–P051 remain all `planned` and were not begun. Registered datasets remain:
Elliptic, Elliptic++, AMLSim, IBM AML synthetic, Elliptic2, Ethereum fraud, AMLworld, IEEE-CIS,
PaySim, YelpChi and Amazon fraud graph.

## 27. Authoritative handoff and reproduction

This report and `docs/granularity_aware_aml_contract.md` are authoritative. No
`docs/cetra_shape_architecture.md` exists because CETRA-SHAPE was not justified.

Clean-clone reproduction requires lawful local Ethereum/Elliptic2 source acquisition matching the
registered checksums, the existing MDA-A preparation step, and then the MDA-D CLI sequence:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.models develop --sprint mda-d --dataset ethereum_fraud --model histogram_gradient_boosting
.\.venv\Scripts\python.exe -m cetra_aml.models freeze --sprint mda-d --dataset ethereum_fraud --model histogram_gradient_boosting
.\.venv\Scripts\python.exe -m cetra_aml.models test --sprint mda-d --dataset ethereum_fraud --model histogram_gradient_boosting
.\.venv\Scripts\python.exe -m cetra_aml.models develop --sprint mda-d --dataset elliptic2 --model gin_subgraph --context core_only --graph-control real
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_d.py --real-local
```

Canonical test commands are intentionally non-repeatable after successful exactly-once execution.
All work remains unstaged and uncommitted.

## 28. Verification results

Commands actually run after final synthesis:

| Command | Exact result |
|---|---|
| `.\.venv\Scripts\python.exe -m ruff format --check src tests scripts` | PASS; 120 files already formatted |
| `.\.venv\Scripts\python.exe -m ruff check src tests scripts` | PASS; all checks passed |
| `.\.venv\Scripts\python.exe -m mypy src` | PASS; no issues in 72 source files |
| `.\.venv\Scripts\python.exe -m pytest` | PASS; 245 passed, 4 warnings, 35.90 s |
| `.\.venv\Scripts\python.exe scripts\validate_master_plan.py` | PASS; P001–P200 exactly once, 24 phases |
| `.\.venv\Scripts\python.exe scripts\render_master_plan.py --check` | PASS; generated documentation matches ledger |
| `.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py` | PASS; 11 sources valid |
| `.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py` | PASS; P1–P26 and S1 present under exclusion policy |
| `validate_phase3.py` through `validate_phase8.py` | PASS; all six historical validators |
| `validate_multi_dataset_activation_a.py` | PASS; 11 target/readiness records |
| `validate_multi_dataset_activation_b.py` | PASS; 34 trials, 18 freezes/tests, 0 invalidations |
| `validate_multi_dataset_activation_c.py` | PASS; 4 folds, max timestep 41, legacy test not accessed |
| `validate_multi_dataset_activation_d.py` | PASS; 8 results, 11 compute runs, 3 controls, 8 firewall methods |
| `validate_multi_dataset_activation_d.py --real-local` | PASS; 4,671 accounts and 121,810 subgraphs audited |
| `.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q` | PASS; 3 passed in 0.18 s |
| `git diff --check` | PASS; no whitespace errors; Windows line-ending warnings only |

The final safety audit repeated `git status`, `git status --short`, `git diff --stat`, and
`git diff --check`. The pre-existing dirty worktree was preserved. No file was staged, committed,
pushed, reset, cleaned or discarded.
