# Phase 5 Completion Report

## Scope and status

This report is the authoritative handoff for Phase 5 P022-P025. The implementation and
the ten canonical single-seed AMLSim runs are complete. All runs used the complete
immutable random or temporal split, finished on CPU, and passed the leakage audit. No
compute blocker occurred. Phase 5 is a static-architecture baseline phase, not the final
five-seed comparison, and the tracked result scope is
`FULL_REGISTERED_AMLSIM_SINGLE_SEED_BASELINES`.

Phase 4 P020-P021 was audited before implementation and preserved. Its validator passed
with 11 readiness records, F0-F7, AMLSim eligibility and 19 schema-valid experiment
records. Phase 3 validation and its 25 focused tests also passed before Phase 5 changes.

## Task status

| Task | Status | Architecture | Major evidence | Real-data status | Blocker |
|---|---|---|---|---|---|
| P022 | complete | GCN | `SparseGCNLayer`, common harness, full evidence | random + temporal complete | none |
| P023 | complete | GraphSAGE mean | `SparseSAGELayer`, registered aggregation | random + temporal complete | none |
| P024 | complete | sparse GAT | destination-segment sparse attention | random + temporal complete | none |
| P025 | complete | GIN and Skip-GCN | GIN MLP update and explicit residual projection | four runs complete | none |

## Architecture and compute matrix

All models use two layers, hidden width 16, dropout 0.2, layer normalization, an
uncalibrated transaction head, unweighted `BCEWithLogitsLoss`, AdamW, seed 42 and CPU.
The head concatenates source and destination account embeddings, their absolute
difference and product, plus direct transaction features. Runtime is end-to-end for the
random / temporal full run; best epoch was 3 for every run.

| Model | Aggregation / skip | Heads | Parameters | Graph policy | Features | Runtime random / temporal (s) |
|---|---|---:|---:|---|---|---:|
| GCN | directed normalized sum | - | 1,521 | strict train edges | train-snapshot account + direct edge | 15.425 / 8.859 |
| GraphSAGE | incoming mean + root | - | 1,841 | strict train edges | same | 6.309 / 6.004 |
| GAT | sparse destination attention, concatenate | 2 | 1,585 | strict train edges | same | 37.753 / 37.128 |
| GIN | neighbor sum + MLP, learned epsilon | - | 2,067 | strict train edges | same | 6.113 / 6.510 |
| Skip-GCN | normalized sum + learned projection after each layer | - | 1,841 | strict train edges | same | 9.231 / 8.897 |

No dense node-by-node adjacency is constructed. GAT's slowest run was the random run
at 37.753 seconds. Python `tracemalloc` peaks ranged from 21.327 to 73.115 MiB; these are
Python-allocation observations, not whole-process resident memory. Peak VRAM was 0 MiB
because CUDA was unavailable. The recorded CPU identifier is `Intel64 Family 6 Model 186
Stepping 2, GenuineIntel`; PyTorch was 2.8.0+cpu and Python was 3.12.13.

## Full random-split results

These are exact full-data test results at the fixed 0.5 threshold. AP is illicit-class
average precision / PR-AUC. Accuracy remains diagnostic only and is not used for model
selection.

| Model | AP | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + | Actual + |
|---|---:|---:|---:|---:|---:|---:|---:|
| GCN | 0.001006 | 0.407753 | 0.000874 | 0.185328 | 0.001740 | 54,920 | 259 |
| GraphSAGE | 0.001132 | 0.423680 | 0.001095 | 0.023166 | 0.002091 | 5,479 | 259 |
| GAT | 0.003426 | 0.753793 | 0.000000 | 0.000000 | 0.000000 | 1 | 259 |
| GIN | 0.005941 | 0.756509 | 0.000000 | 0.000000 | 0.000000 | 0 | 259 |
| Skip-GCN | 0.001515 | 0.547236 | 0.001309 | 1.000000 | 0.002614 | 197,930 | 259 |

The fixed-threshold behavior shows severe majority collapse for GAT/GIN and near-total
positive prediction for Skip-GCN. Ranking metrics and threshold metrics therefore tell
different stories; this phase does not tune a threshold to hide that behavior.

## Full temporal-split results

| Model | AP | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + | Actual + |
|---|---:|---:|---:|---:|---:|---:|---:|
| GCN | 0.001108 | 0.428398 | 0.000404 | 0.014599 | 0.000786 | 9,905 | 274 |
| GraphSAGE | 0.001185 | 0.392522 | 0.001328 | 0.018248 | 0.002476 | 3,764 | 274 |
| GAT | 0.007390 | 0.832625 | 0.000000 | 0.000000 | 0.000000 | 1 | 274 |
| GIN | 0.006504 | 0.842221 | 0.000000 | 0.000000 | 0.000000 | 0 | 274 |
| Skip-GCN | 0.001276 | 0.493524 | 0.001371 | 1.000000 | 0.002739 | 199,792 | 274 |

No claim of a best model, generalization, significance or state of the art follows from
one seed. The full confusion matrices, losses, support and checkpoint checksums are in
`evaluation_registry/phase5_evidence.json`.

## Experiment identifiers and fingerprints

| Model | Random experiment | Temporal experiment |
|---|---|---|
| GCN | `phase5-full-gcn-amlsim_stratified_random_v1-s42-85a53a9fe6` | `phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37` |
| GraphSAGE | `phase5-full-graphsage-amlsim_stratified_random_v1-s42-efc7e4887b` | `phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4` |
| GAT | `phase5-full-gat-amlsim_stratified_random_v1-s42-14b3f72af8` | `phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69` |
| GIN | `phase5-full-gin-amlsim_stratified_random_v1-s42-9aa955cae8` | `phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0` |
| Skip-GCN | `phase5-full-skip_gcn-amlsim_stratified_random_v1-s42-388a8101d6` | `phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447` |

The common feature fingerprint is
`86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6`.
Random split fingerprint is
`2449508fb73f45fe96b0a1fed908971d54b6e05c3e10d5d1786c2d076f6aca3b`;
temporal split fingerprint is
`9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3`.

## Leakage and feature-safety audit

Every run reports `STRICT_TRAIN_EDGES_ONLY`. The message-passing graph contains only
training transactions: validation and test edges are never visible to the encoder. For
the temporal split, the static graph ends at native timestamp 139; validation 140-169
and test 170-199 remain prediction edges only. This is not dynamic graph updating or a
Temporal GNN.

Node inputs are recomputed from permitted message edges as log in/out degree and log
weighted in/out degree. Phase 3's full-public-graph PageRank, components and structural
statistics are not used. Direct transaction amount, timestamp and type are transformed
with fixed log where specified and standardized using training rows only. No label,
alert ID, motif, split assignment or future-derived feature is an input. Automated tests
reject held-out topology, a timestamp beyond 139, full-graph temporal feature views,
missing features and missing endpoints. The final leakage tests passed.

## Data coverage and blockers

AMLSim is the only dataset with complete local Phase 3 artifacts and remains the sole
authoritative Phase 5 execution target. Existing states are unchanged: Elliptic,
Elliptic++ and IBM AML are partial; Elliptic2 is `BLOCKED_SCHEMA`; Ethereum fraud is
`BLOCKED_VALIDATION`; AMLworld is blocked on access; IEEE-CIS lacks required tables;
PaySim preparation/terms remain partial; YelpChi and Amazon Fraud await prepared export
and licence resolution. Auxiliary address sources remain enrichment-only.

Unresolved source issues also remain unchanged: the local AMLSim example is synthetic,
its terms and simulator commit are pending verification, and alert membership is not
independently adjudicated laundering ground truth. No model compute blocker occurred.

## Verification and commands

Pre-implementation checks actually run:

```powershell
.\.venv\Scripts\python.exe scripts\validate_phase4.py
.\.venv\Scripts\python.exe -m pytest tests\test_phase4.py -q
.\.venv\Scripts\python.exe scripts\validate_phase3.py
.\.venv\Scripts\python.exe -m pytest tests\test_phase3.py -q
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check
```

They passed with Phase 4 19/19 records, Phase 4 tests 8/8, Phase 3 12 artifacts and 25/25
tests, and a valid rendered P001-P200 ledger. The bounded smoke matrix and full matrix
were then executed with:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.models train-suite --profile smoke
.\.venv\Scripts\python.exe -m cetra_aml.models train-suite --profile full
.\.venv\Scripts\python.exe scripts\freeze_phase5_evidence.py
```

Both matrices completed 10/10. Final verification passed with these exact results:

- Ruff format check: 73 files already formatted; Ruff lint: all checks passed.
- Strict mypy: no issues in 48 source files.
- Full pytest: 112 passed with one non-failing joblib physical-core warning in 138.54 s.
- Focused Phase 5 pytest: 18 passed in 13.20 s; CPU graph smoke: 3 passed in 1.26 s.
- Master plan: P001-P200 exactly once across 24 phases; generated Markdown matched.
- Dataset registry: all 11 sources valid; evidence matrix P1-P26 and S1 valid.
- Phase 2 contracts: 11 adapters and 20 schemas; 11/11 fixtures, 11/11 cards,
  report and generated catalog all passed.
- Phase 3: 13 roles, 54 raw records, four immutable splits, six features and 12
  artifacts passed. Phase 4: 11 readiness records and 19 experiment records passed.
- Phase 5: five sparse architectures, ten full AMLSim runs and P022-P025 passed.
- `git diff --check`: exit 0; only Windows LF-to-CRLF notices were emitted.

GNU Make was not installed on this Windows host (`make --version` returned command not
found), so the versioned `phase5-check` and `phase5-amlsim` command bodies were executed
directly. No check was silently skipped.

## P001-P200 coverage and repository tree

P001-P006 and P015-P025 are complete; P007-P010 and P013-P014 retain partial states; P011
is `BLOCKED_SCHEMA`; P012 is `BLOCKED_VALIDATION`; P026-P200 remain planned. Exact ledger
counts are 17 complete, six partial, one `BLOCKED_SCHEMA`, one `BLOCKED_VALIDATION`, and
175 planned. Phase 1
itself remains contract-only and made no real-data integration, training, retrieval
index, generated report or dashboard claim.

```text
configs/models/phase5/{models,smoke,full}.yaml
evaluation_registry/{phase5_artifact_registry.yaml,phase5_evidence.json}
src/cetra_aml/models/{gnn.py,__main__.py}
src/cetra_aml/evaluation/{gnn_data.py,phase5.py}
src/cetra_aml/schemas/{phase5_experiment,phase5_evidence}.schema.json
scripts/{freeze_phase5_evidence.py,validate_phase5.py}
tests/test_phase5.py
docs/phase_5_report.md
```

Supporting changes update the package metadata, model exports, Make/CI gates, README,
master YAML ledger and generated execution plan. Raw data and immutable Phase 3 split
manifests were not modified by Phase 5. Large checkpoints and prediction arrays remain
ignored and reproducible; only compact checksummed evidence is tracked.

## Phase 6 readiness and limitations

P026 can consume the common `TransactionGNN` contract, sparse graph loader, account
embeddings, edge head, strict topology audits and checkpoint metadata, but must add its
own causal temporal message-passing contract. P027 can reuse the same split-visible
features, manifests, encoder/head boundary and metrics while adding only its approved
wavelet-temporal implementation. P028 can reuse account embeddings, sparse topology,
split fingerprints and checkpoint/artifact machinery, but strict temporal pretraining
must independently prove it cannot observe future nodes, edges, features or statistics.

Known limitations are the single seed, three-epoch conservative budget, unweighted loss,
fixed untuned threshold, synthetic AMLSim target, no neighbor sampling, and Python-only
RAM measurement. No P026 temporal model, P027 wavelet model, P028 contrastive learner,
imbalance benchmark, calibration, uncertainty, explanation, retrieval, LLM reporting,
dashboard, confidence interval, significance test or final ablation was implemented.

## Clean-clone reproduction

After lawful placement and checksum verification of the same AMLSim source snapshot:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5]"
.\.venv\Scripts\python.exe -m cetra_aml.data prepare --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-splits --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.data build-graph --dataset amlsim
.\.venv\Scripts\python.exe -m cetra_aml.models train-suite --profile full
.\.venv\Scripts\python.exe scripts\freeze_phase5_evidence.py
.\.venv\Scripts\python.exe scripts\validate_phase5.py
```
