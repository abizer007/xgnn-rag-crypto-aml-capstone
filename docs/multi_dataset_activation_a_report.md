# Multi-Dataset Activation A Report

Sprint identity: `MULTI_DATASET_ACTIVATION_A` (`MDA-A`). Audit and execution date:
2026-08-16. This is an intermediate dataset activation sprint after Phase 8 and before
Phase 9; it does not renumber P001–P200 and implements no Phase 9 explainability,
calibration, threshold selection, or scientific cross-dataset model benchmark.

## 1. Sprint status

MDA-A met the strong technical success gate. In addition to the existing AMLSim prepared
example, Elliptic, the Elliptic++ transaction view, Elliptic2's connected-component
subgraph view, Ethereum's quarantined unique-address view, YelpChi, and Amazon are now
technically model-ready. Every new ready view has real local artifact/checksum evidence,
an immutable split with locked test data, an explicit target, a leakage audit, and a
validation-only/non-scientific forward/backward smoke. IEEE-CIS and AMLworld remain
acquisition-blocked; PaySim and IBM AML are locally available but not prepared in this
sprint.

Task promotions are evidence-backed: P007, P008, P011, and P012 move from `PARTIAL`,
`PARTIAL`, `BLOCKED_SCHEMA`, and `BLOCKED_VALIDATION` respectively to `complete`. P009,
P010, P013, and P014 remain `PARTIAL`. The ledger therefore contains 38 complete, 4
partial, 158 planned, and zero blocked tasks (case-normalized status counts).

The final offline gate passed: Ruff format (100 files), Ruff lint, strict mypy (62 source
files), 198 pytest tests (4 environment/library warnings), master-plan/render, dataset,
evidence, Phase 2–8, fixture-safe MDA-A, real-local MDA-A, graph smoke, and `git diff
--check`. No check is represented as successful unless it was actually run. A first full
pytest attempt correctly failed four stale inventory/status assertions (195 passed, 4
failed); those contracts and the custom-root isolation bug were corrected before the final
198/198 pass. The worktree remains unstaged and uncommitted, including preserved pre-existing
Phase 8 changes.

## 2. Dataset readiness matrix

| Dataset | Raw | Integrity | Schema | Prepared | Target contract | Split | Leakage | Loader smoke | Technical readiness | Terms | Blocker |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AMLSim | present | SHA-256 verified | valid | yes | valid edge target | random + temporal | pass | existing Phase 4 pass | `TECHNICALLY_MODEL_READY` | generated-data terms pending | none technical |
| Elliptic | present | SHA-256 verified | valid | transaction view | valid node target | random + temporal | pass | pass | `TECHNICALLY_MODEL_READY` | pending | none technical |
| Elliptic++ | nine tables | SHA-256 verified | transaction view valid | transaction view | valid transaction target | random + temporal | pass for transaction view | pass | `TECHNICALLY_MODEL_READY_TRANSACTION_VIEW` | pending | address/bipartite audits |
| IBM AML | six variants | SHA-256 verified | profiled | no | valid edge target | no | not run | not run | `SCALE_PREPARATION_READY` | CDLA-Sharing-1.0 recorded | scalable per-variant prep |
| Elliptic2 | five tables | SHA-256 + rows verified | valid | subgraph view | valid subgraph target | component split | pass with shared-background disclosure | pass | `SUBGRAPH_READY` | pending | full background engineering only |
| Ethereum | present | SHA-256 verified | valid with source conflict | quarantined account view | valid account target | unique-address split | pass after quarantine | pass | `TECHNICALLY_MODEL_READY_WITH_QUARANTINED_SOURCE_CONFLICT` | pending | no technical blocker; contradiction unresolved |
| AMLworld | absent | unavailable | blocked access | no | pending verification | no | not run | not run | `BLOCKED_ACCESS` | unavailable | no authoritative lawful release |
| IEEE-CIS | template only | present files verified | required train tables absent | no | valid if acquired | no | not run | not run | `BLOCKED_ACQUISITION` | rule acceptance required | `train_transaction.csv` and `train_identity.csv` |
| PaySim | present | SHA-256 verified | valid | no | valid transaction target | no | not run | not run | `RAW_VALID_PREPARATION_PENDING` | pending | streaming prep/split |
| YelpChi | recovered | SHA-256 verified | native MAT valid | sparse native view | valid review target | node-inductive | pass | pass | `TECHNICALLY_MODEL_READY` | data scope pending | none technical |
| Amazon | recovered | SHA-256 verified | native MAT valid | sparse native view | valid user target | node-inductive | pass | pass | `TECHNICALLY_MODEL_READY` | data scope pending | none technical |

Technical readiness does not imply permission to redistribute data or publication-ready
evidence. Terms are intentionally a separate registry dimension.

## 3. Elliptic

- 203,769 transaction nodes; 234,355 directed edges; 49 native time steps.
- 93 source-local features, 72 source aggregated-neighbour features, and one separate
  native time field. Prepared feature tensors contain 165 modeled source values; the raw
  source has 166 values including time plus `txId`.
- Labels: 4,545 illicit, 42,019 licit, 157,205 unknown, zero ambiguous. Unknown nodes stay
  graph context and never become negative training examples.
- Alignment: zero duplicate transaction IDs, duplicate label IDs, missing feature/label
  rows, missing edge endpoints, duplicate edges, self-loops, or non-finite feature cells.
- Graph: 49 weak components; largest weak component has 7,880 nodes.
- Random known-label split: train 32,594 (3,181/29,413 positive/negative), validation
  6,983 (681/6,302), locked test 6,987 (683/6,304).
- Temporal split: steps 1–34 train with 29,894 labeled nodes (3,462/26,432), steps 35–41
  validation with 7,829 (675/7,154), steps 42–49 locked test with 8,841 (408/8,433).
- Train-only mean/std preprocessing uses the 93 local fields. Source aggregates are classed
  `SOURCE_AGGREGATED_TRANSDUCTIVE_TEMPORAL_SAFETY_UNVERIFIED` and excluded from the strict
  temporal view. No future or validation/test labels enter preprocessing.
- Leakage reports pass; the readiness smoke used 64 train and 64 validation rows, completed
  a finite forward/backward pass, and did not access test data.
- Prepared checksum: `7b7fd1864f0f7e948d38ddd06850514ef43382f605dc7367663bb9575265f5f1`.
  Dataset fingerprint: `bb192dcb841cc4c52bbe330fc720e2b189f755586f6b1367c40fc064c3d9b02e`.

## 4. Elliptic++

All nine source tables were inventoried: transaction features/classes/edges; wallet
features/classes; address-address, address-transaction, transaction-address relations;
and the combined wallet table. The source supports distinct transaction, address, and
bipartite entities/relations; they are not merged into Elliptic or into one artificial
target.

The ready transaction view has the same 203,769 source transaction IDs, 234,355 directed
transaction edges, 49 time steps, and label counts 4,545/42,019/157,205. It contains 93
local, 72 aggregate, and 17 behavioral feature columns. Exactly 16,405 non-finite/missing
feature cells are preserved; strict preprocessing uses training data only and the 93 local
fields. Random/temporal split counts match Elliptic and have independent fingerprints.
The validation-only smoke passes without test access.

`TRANSACTION_VIEW` is technically model-ready. `ADDRESS_VIEW` remains blocked on exact
entity-level duplicate/missingness and temporal audits. `BIPARTITE_VIEW` relations are
present but not model-ready. Stable address identifiers support a future inductive
contract, but no inductive readiness claim is made here. Prepared checksum:
`712698f25285f07447ce45c9379372505f3540ac39756a18d80160d154062f87`;
dataset fingerprint:
`5c4c0b58fde0eb470dff28ba123ed132f8818b250f8efb2f8f3e91659855d696`.

## 5. Elliptic2

`FULL REAL ACQUISITION VALIDATED`. The old zero-byte state is retained as historical source
audit evidence but no longer describes the folder.

| File | Bytes | Data rows | SHA-256 |
|---|---:|---:|---|
| `background_edges.csv` | 82,877,432,755 | 196,215,606 | `3871afda709936eecaf7c39381be5120098db0e12392c4e7c9c1cb3c263f46a7` |
| `background_nodes.csv` | 5,347,932,879 | 49,299,864 | `e8f40badc710e2dfd207edfa86ebe5f3e802a4df5ebad0ede8ae69518c3dd313` |
| `connected_components.csv` | 1,610,070 | 121,810 | `79511c49f76110d0feae7feda7e85279bc442efe31f5e7a9f53b2caf0019062b` |
| `edges.csv` | 11,356,690 | 367,137 | `cd5706110242ddb5505074f65287c45f1ff7dbfb52a0ef1c2e6a45da569e3ad0` |
| `nodes.csv` | 7,470,115 | 444,521 | `c39fe3ac90da31b0684ec2c55d52225aa41a8fa1edccff8aff5ae1fd8817de18` |

The bounded prepared view contains 121,810 source-defined connected-component targets:
2,763 suspicious and 119,047 licit, with 444,521 member nodes and 367,137 member edges.
There are zero duplicate memberships, missing components, missing edge endpoints,
cross-component labeled edges, or duplicate labeled edges. The largest component has 296
nodes and 353 edges. A deterministic component split freezes 85,266/18,271/18,273
train/validation/locked-test subgraphs. The background graph is neither densified nor
copied; its shared source context is disclosed and is not claimed entity-disjoint.
Prepared checksum: `91f556eb35bcb696bb201aacd45c72bdc95f878ddb0d39ece47182bf17f4d7d0`.

## 6. Ethereum

The source contains 4,681 rows and 4,676 unique case-insensitive addresses. Five addresses
occur twice. There are no exact duplicate extra rows: one duplicated address has conflicting
0/1 labels and four have the same label but different feature values. All ten rows belonging
to duplicate identifiers are retained raw and excluded from the prepared supervised view;
the contradictory identifier is recorded as `SOURCE_CONFLICT_QUARANTINED`, not fixed.

The remaining 4,671 unique supervised addresses contain 2,178 positive and 2,493 negative
labels. Their random split is 3,269 train (1,524/1,745), 699 validation (326/373), and 703
locked test (328/375). The view supplies 45 numeric account KPI columns, of which 34 are
training-available/non-constant; two categorical token fields are recorded but not encoded.
The source has no native edges or event timeline. Leakage and validation-only loader smoke
pass. Prepared checksum:
`579918e231fc5f16cda386b5ccb1a2188626ea576f490ae005ee8f9eee35dcf1`.

## 7. Secondary datasets

- IBM AML: all six variants are locally present and integrity-registered across 41.61 GB;
  CDLA-Sharing-1.0 is recorded. Variants remain separate. Streaming preparation and splits
  are pending, so it is scale-preparation-ready but not model-ready.
- PaySim: the 493,534,791-byte source CSV is present and schema-valid. Target and feature
  contracts are defined; streaming preparation and frozen splits remain pending. It is
  synthetic mobile-money fraud, never real crypto AML evidence.
- YelpChi: official `YelpChi.mat` recovered; 45,954 nodes, 32 sparse features, labels
  6,677/39,277, and three native relations are prepared. Its split/smoke pass. It is review
  spam/fraud robustness, not AML.
- Amazon: official `Amazon.mat` recovered; 11,944 nodes, 25 sparse features, labels
  821/11,123, and three native relations are prepared. Its split/smoke pass. It is generic
  fraud robustness, not AML.
- IEEE-CIS: only `sample_submission.csv` exists. Official training tables require human
  rule acceptance and authenticated acquisition; no preparation was attempted.
- AMLworld: no authoritative lawful release, verified schema, or dataset terms were found;
  it remains blocked and was not substituted.

## 8. Canonical target contracts

The machine-readable registry preserves transaction-edge (AMLSim/IBM AML), transaction-node
(Elliptic/Elliptic++), subgraph (Elliptic2), account (Ethereum), transaction-row
(PaySim/IEEE-CIS), review-node (YelpChi), and user-node (Amazon) targets. AMLworld remains
pending verification. Every contract records identifier, positive/negative/unknown/ambiguous
semantics, source/provenance, graph unit, temporal unit, and allowed context. Prediction-task
files exist for every currently model-ready MDA-A view. Unknown is never mapped to negative;
ambiguous entities are never supervised.

## 9. Cross-dataset feature matrix

`data_registry/multi_dataset_feature_matrix.yaml` distinguishes `NATIVE`,
`DERIVABLE_CAUSAL`, `DERIVABLE_TRANSDUCTIVE`, `UNAVAILABLE`, and `UNVERIFIED` for 14
candidate features across all eleven datasets. It separately registers Elliptic local versus
aggregate features, Elliptic++ local/aggregate/behavioral features, Ethereum account/ERC20
KPIs, PaySim transaction/balance fields, and CARE-GNN sparse features/relations. Missing or
unavailable features never become numerical zero by contract, and preprocessing statistics
are never pooled across datasets.

## 10. Immutable split matrix

| Split | Train / validation / locked test rows | Fingerprint |
|---|---|---|
| `elliptic_stratified_random_v1` | 32,594 / 6,983 / 6,987 | `ba6e9b66812229e33ca993ccd2e4f36b919b890f13ee303aec49c7cca4984563` |
| `elliptic_temporal_v1` | 29,894 / 7,829 / 8,841 | `e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04` |
| `elliptic_plus_plus_stratified_random_v1` | 32,594 / 6,983 / 6,987 | `b7d2ba9da35079bdbde7e2de19ac1c879c6f10eda7c6fc8a71e000163ee4b337` |
| `elliptic_plus_plus_temporal_v1` | 29,894 / 7,829 / 8,841 | `177aa4b97b0db3dae69ae9647a0e563f3ebf86c19b8325402f33f7d5c430b21b` |
| `elliptic2_subgraph_random_v1` | 85,266 / 18,271 / 18,273 | `f558075bbacfe9c3f8360cc3bdf26d020569cf5ab72ebfcf9c3cb4492a94da6c` |
| `ethereum_fraud_stratified_address_v1` | 3,269 / 699 / 703 | `dead8de6bb63e8e4598eb86cb5689868f9ff37157608765f93e92381f5e1ea91` |
| `yelpchi_inductive_node_v1` | 32,166 / 6,892 / 6,896 | `fee731689e7c52c17893167f10b414a7df321fe69c822f38bb155188ced9d9d9` |
| `amazon_fraud_graph_inductive_node_v1` | 8,360 / 1,791 / 1,793 | `27c167cb06b8e0ee6f883116810056f0f3ae81cfd12182241197a7b906df7e15` |

The binary index arrays remain ignored local artifacts; versioned JSON manifests and leakage
reports record their checksums and fingerprints.

## 11. Leakage audit

All eight new split audits pass: partition indices are disjoint; supervised labels are only
0/1; unknown and ambiguous labels are absent from supervised indices; test is locked and was
not used by the smoke; and fitted preprocessing uses training indices only. Elliptic strict
temporal work excludes source aggregate/behavioral fields with unverified causal safety.
Elliptic2 discloses its shared background context. Ethereum's five duplicate identifiers are
absent from supervision. Address/bipartite Elliptic++ views, IBM AML, PaySim, IEEE-CIS, and
AMLworld have no passing split claim and remain explicitly not ready for those views.

## 12. Compute/storage

Raw inventory: 60 registered files, 133,805,755,486 bytes, no zero-byte or HTML-disguised
files. D: retained 101,068,046,336 free bytes at the measured post-preparation point.
Prepared-directory totals are: Elliptic 49,704,113 bytes; Elliptic++ 51,975,922;
Elliptic2 9,050,011; Ethereum 329,804; YelpChi 8,270,037; Amazon 13,261,610 (132,591,497
bytes total).

Recorded view-preparation wall times were 78.027451 s (Elliptic; 2,611.504 rows/s),
31.203074 s (Elliptic++; 6,530.412 rows/s), 9.420564 s (Elliptic2 labeled view),
39.294449 s (Ethereum including runtime import/smoke), 10.891782 s (YelpChi), and
6.629647 s (Amazon). These timings are operational observations,
not benchmark results.
Peak RSS was not measured portably and is explicitly `NOT_MEASURED_PORTABLY`. Elliptic2
label tables were streamed and the 88.23 GB background tables were integrity-streamed once,
then referenced without dense adjacency or duplicate prepared storage.

## 13. Manual actions

Only three human-dependent categories remain: accept/authenticate and download official
IEEE-CIS training files; establish an authoritative AMLworld release before creating a data
folder; and document dataset-file terms for the local research datasets before publication
or redistribution claims. Exact placement and rerun commands are in
`docs/MANUAL_DATA_ACTIONS.md`. Elliptic2 requires no acquisition action now.

For a clean clone, install Python 3.11 dependencies, place lawfully obtained raw files under
the dataset folders without committing them, verify their checksums against the registry,
then run:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.data readiness --all
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_a.py
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_a.py --real-local
.\.venv\Scripts\python.exe -m pytest
```

Prepared NPZ/index payloads are reproducible local artifacts and remain ignored by Git;
versioned manifests alone do not make a clean clone real-local ready without the source data.

## 14. Multi-Dataset Activation B readiness

The next sprint can consume AMLSim; Elliptic's strict transaction-node view; the independent
Elliptic++ transaction view; Elliptic2's labeled subgraph view; Ethereum's quarantined
account-tabular view; and the YelpChi/Amazon robustness views. The preferred first scientific
external ladder is Elliptic: classical, static GNN, temporal GNN, CETRA-MoTIF, and CETRA-RARE.
It must preserve the frozen AMLSim evidence (CETRA-MoTIF temporal PR-AUC 0.333865;
CETRA-RARE 0.489978; both zero illicit recall/F1 at threshold 0.5) without interpreting
MDA-A readiness as generalization. No MDA-B experiment was executed here.

Source/target incompatibilities remain deliberate: transaction-edge AMLSim/IBM models cannot
be applied unchanged to transaction-node Elliptic, subgraph Elliptic2, or account-tabular
Ethereum; CARE-GNN labels are not AML labels; Ethereum has no native graph/timeline;
Elliptic++ address/bipartite views are not ready; and PaySim/IEEE/AMLworld cannot yet enter a
frozen evaluation ladder. MDA-B must adapt models to these contracts rather than concatenate
datasets or redefine targets.

Historical boundary reminder: Phase 1 itself implemented no real data integration, training,
retrieval index, generated report, or dashboard. MDA-A adds real data integration contracts
and technical smokes only; it still implements no scientific external training, retrieval
index, generated investigation report, dashboard, Phase 9 explanation, or calibration.
