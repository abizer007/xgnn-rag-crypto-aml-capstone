# Phase 3 Completion Report

## Scope and integrity statement

This report covers Phase 2 real-data closure and Phase 3 P015–P019 only. Every number
labelled “local” is derived from the 2026-08-02 filesystem or a generated artifact whose
checksum is recorded. Source-paper expectations are not substituted for local counts.
Raw files were read only and were neither renamed, moved, deleted nor edited. No model
was trained. Phase 4 was not started.

## P001–P019 status

| Task | Status | Evidence / blocker |
|---|---|---|
| P001–P006 | complete | Existing Phase 1 and unified adapter artifacts remain valid |
| P007 Elliptic | PARTIAL | Real three-table source checksummed and schema observed; licence/full preparation pending |
| P008 Elliptic++ | PARTIAL | Nine substantive tables checksummed; scalable preparation/licence pending |
| P009 AMLSim | PARTIAL | Example data prepared and Phase 3 complete; not a new commit-pinned simulator execution, data terms pending |
| P010 IBM AML | PARTIAL | Six variants plus account/pattern files checksummed; full scalable preparation pending |
| P011 Elliptic2 | BLOCKED_SCHEMA | Only one zero-byte, misnamed file; required tables and source.txt absent |
| P012 Ethereum | BLOCKED_VALIDATION | Five duplicate addresses; one has contradictory illicit/licit labels |
| P013 additional datasets | PARTIAL | PaySim and both CARE-GNN graphs present; IEEE-CIS incomplete; AMLworld unavailable |
| P014 validation/cards | PARTIAL | Complete raw integrity and role registries; not every dataset can pass preparation |
| P015 split registry | complete | Fixture gates plus full real-local AMLSim random/temporal artifacts and validation |
| P016 disjoint/typology splits | complete | Generic disjoint validators plus source ALERT_TYPE holdout; AMLSim inductive split blocked by connectivity |
| P017 graph/structural features | complete | Full AMLSim graph and 12 structural features; role-aware fixture views pass |
| P018 temporal features/windows | complete | 1,323,234 causal feature rows; adversarial future-record test passes |
| P019 motif library | complete | 18 definitions, fixture positives/negatives, 1,003 real-local alert-subgraph matches |

P020–P200 remain `planned`. Nothing in this phase changes their status.

## Local-folder mapping

| Local folder | Canonical identifiers | Classification |
|---|---|---|
| AMLSim | `amlsim` | dataset |
| CARE-GNN | `yelpchi`, `amazon_fraud_graph` | two independent benchmarks in one folder |
| Elliptic | `elliptic` | dataset |
| Elliptic++ | `elliptic_plus_plus` | dataset |
| Elliptic2 | `elliptic2` | partial/invalid acquisition |
| Ethereum | `ethereum_fraud` | dataset |
| IBM AML | `ibm_aml_synthetic` | multi-variant dataset family |
| IEEE-CIS | `ieee_cis` | incomplete competition download |
| PaySim | `paysim` | dataset |
| Elliptic Illegal address | `elliptic_illegal_address` | auxiliary enrichment |
| Labelled Ethereum Addresses | `labelled_ethereum_addresses` | auxiliary enrichment |
| manifests | none | infrastructure; not a dataset |

AMLworld has no local folder and remains `BLOCKED_ACCESS`.

## Dataset role and capability matrix

| Dataset | Role | Prepared | Random | Temporal | Inductive | Subgraph | Typology | Graph view | Temporal features | Motifs |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| Elliptic | Primary Bitcoin node benchmark | Partial | Supported | Supported | Blocked IDs | Unsupported | Blocked labels | transaction-as-node | native step | Limited |
| Elliptic++ | Bitcoin multi-view transfer benchmark | Partial | Supported | Supported | Supported | Unsupported | Blocked labels | transaction/address/bipartite | supported | Supported |
| AMLSim example | Scenario/motif benchmark | Yes | Yes | Yes | Blocked connectivity | Grouped alert | Yes | account transaction multigraph | Yes | Yes |
| IBM AML | Synthetic laundering-pattern benchmark | Partial | Supported | Supported | Supported | Pattern groups | Supported | bank-account multigraph | Supported | Supported |
| Elliptic2 | Large-scale subgraph benchmark | No | Unsupported | Blocked schema | Blocked schema | Blocked schema | Blocked labels | blocked | Blocked | Blocked |
| Ethereum fraud | Account robustness benchmark | No | Blocked validation | Unsupported timeline | Supported conceptually | Unsupported | Unsupported | no native graph | aggregate only | Unsupported |
| AMLworld | Conditional external benchmark | No | Blocked access | Blocked access | Blocked access | Blocked access | Blocked access | blocked | Blocked | Blocked |
| IEEE-CIS | Tabular fraud transfer benchmark | No | Blocked schema | Blocked schema | Blocked schema | Unsupported | Unsupported | derived only, not built | Blocked schema | Unsupported |
| PaySim | Synthetic robustness benchmark | Partial | Supported | Supported | Supported | Unsupported | Blocked labels | derived account multigraph | Supported | Heuristics only |
| YelpChi | Cross-domain graph robustness | Partial | Supported | Unsupported | Supported | Unsupported | Unsupported | native multi-relation | Unsupported | Unsupported for AML |
| Amazon Fraud | Cross-domain graph robustness | Partial | Supported | Unsupported | Supported | Unsupported | Unsupported | native multi-relation | Unsupported | Unsupported for AML |

## Source coverage

Ten `Source.txt` files contain eleven syntactically valid URLs and no malformed lines.
All valid URLs appear in the root README. AMLSim has two URLs. Elliptic2 and AMLworld
have no local source file; this is displayed rather than repaired with an invented URL.
The two auxiliary sources appear in a separate README subsection. No absolute Windows
path appears in the README tables.

## Raw integrity

The complete checksum registry has 53 dataset-folder file records totaling **45,515,849,967 bytes**.
There are no detected archives and no HTML-disguised CSV/MAT/JSON files. The only
zero-byte file is `Elliptic2/background_edges-selected-columns.csv`.

| Canonical dataset/source | Files | Bytes |
|---|---:|---:|
| Elliptic | 4 | 697,459,577 |
| Elliptic++ | 10 | 2,206,089,583 |
| AMLSim | 4 | 61,461,465 |
| IBM AML | 19 | 41,608,549,746 |
| Elliptic2 | 1 | 0 |
| Ethereum fraud | 4 | 1,017,037 |
| IEEE-CIS | 2 | 6,080,375 |
| PaySim | 2 | 493,534,831 |
| YelpChi | 2 | 207,676,427 |
| Amazon Fraud | 2 | 222,634,467 |
| Elliptic illegal-address auxiliary | 2 | 9,361,695 |
| Labelled Ethereum-address auxiliary | 2 | 1,984,815 |

Shared CARE-GNN `Source.txt` bytes are counted under both logical roles in the per-role
table, while the physical 53-file total counts every dataset-folder file once. The raw registry is the
authority for individual SHA-256 values.

## Prepared artifacts

AMLSim's real-local manifest records 1,323,234 transaction rows, 10,000 accounts/nodes,
1,323,234 edges, 391 unique alert subgraphs represented by 1,719 alert rows, zero unknown
labels, and native timestamps 0–199. The class distribution is 1,719 fraud and 1,321,515
non-fraud transactions. Prepared output checksums are recorded in
`data/prepared/amlsim/manifest.json`.

Ethereum preparation was attempted and failed closed at duplicate address 3221. A full
audit found five duplicate addresses; `0xd624…a3c` has source labels 1 and 0. No prepared
Ethereum artifact is claimed.

## Split artifacts

AMLSim stratified random counts are 926,263 train, 198,484 validation and 198,487 test.
Temporal counts are 923,579 / 199,537 / 200,118 with non-overlapping native ranges
0–139 / 140–169 / 170–199. IDs and assignment codes are stored in typed NPZ,
with small metadata JSON. A source-typology holdout uses `ALERT_TYPE`; detector matches
are never treated as typology labels. A three-way fully inductive account split is
`BLOCKED_ENTITY_CONNECTIVITY`, not fabricated.

## Graph and structural features

The selected AMLSim view is a directed, weighted account-as-node transaction multigraph
with 10,000 nodes and 1,323,234 edges. The full descriptive artifact contains in/out/total
degree, weighted in/out degree, unique predecessor/successor counts, weak component ID,
component size, PageRank and fan-in/out scores. Full-public-graph features are explicitly
barred from temporal model use; the API supports allowed-edge recomputation.

## Temporal features

All 1,323,234 AMLSim transactions have causal native-step features for windows 1, 6, 24,
48 and 168: previous incoming/outgoing interval plus rolling incoming/outgoing counts.
Tie order is timestamp then TX_ID. No calendar field is derived from the simulator index.
The artifact checksum is `5ce4d15976dc0eb4001b6009804f3d6bdf4a83d20c8dd61997b55aac18d8a8aa`.

## Motifs and auxiliary usage

The 18-definition library separates exact, threshold, temporal, domain heuristic and
placeholder motifs. On all AMLSim source alert subgraphs it produced 1,003 overlapping
risk indicators: 183 cycles, 196 fan-in, 190 hub-and-spoke and 434 rapid pass-through.
The local source exposes only `cycle` and `fan_in` alert typologies. Bridge-hop and
cross-chain transition remain inactive placeholders.

Auxiliary Bitcoin and Ethereum address sources are checksum-registered and documented,
but neither is used as independent training ground truth. No unverified linkage or label
promotion occurred.

## Verification results

Final offline results on 2026-08-02:

- Ruff formatting: 52 files already formatted.
- Ruff lint: all checks passed.
- Strict mypy: no issues in 33 source files.
- Full pytest: 71 passed, 0 skipped, 0 failed.
- Master-plan, generated-plan, dataset-registry, evidence-matrix, Phase 2 contract,
  fixture, card, report, generated-catalog, and Phase 3 validators: all passed.
- CPU graph smoke: 3 passed.
- Independent raw SHA-256 verification: 53 checked, 0 issues, valid; 684.5 seconds.

Commands actually executed:

```powershell
.\.venv\Scripts\python.exe -m ruff format --check src tests scripts
.\.venv\Scripts\python.exe -m ruff check src tests scripts
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check
.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts\validate_data_contracts.py
.\.venv\Scripts\python.exe scripts\validate_data_fixtures.py
.\.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.\.venv\Scripts\python.exe scripts\validate_phase2_report.py
.\.venv\Scripts\python.exe scripts\generate_dataset_catalog.py --check
.\.venv\Scripts\python.exe scripts\validate_phase3.py
.\.venv\Scripts\python.exe -m cetra_aml.data verify-raw
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
```

## Known limitations and blockers

- Licence terms remain pending for most public datasets; raw presence is not permission.
- Only AMLSim and its local example role have full Phase 3 generated artifacts.
- IBM's 41.6 GB multi-variant family is fully checksummed but not fully prepared.
- Elliptic/Elliptic++/PaySim/CARE-GNN are schema-profiled and checksummed but remain partial.
- Elliptic2, IEEE-CIS, Ethereum and AMLworld have precise blockers described above.
- AMLSim's full structural artifact excludes expensive strong-component, clustering,
  HITS, bridge and two-hop features; the general CPU contract and fixture tests cover them.
- Motif matches are risk indicators and may have legitimate explanations.

No models were trained. No preprocessing used validation/test statistics. No retrieval
index, generated investigation report or dashboard was built. Phase 4 was not started.
