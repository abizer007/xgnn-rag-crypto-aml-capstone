# Phase 2 Implementation Report

## 30.1 Executive summary

Phase 2 is **IMPLEMENTATION COMPLETE / DATA BLOCKED**. P006 provides an eleven-adapter, capability-aware dataset layer with configurable paths, metadata-first discovery, bounded inspection, streaming SHA-256 verification, schema/semantic validation, typed canonical handoffs, fixture testing, and CLI operations. All eleven datasets have dedicated adapters and cards. Real-local scientific integration remains partial because licences, incomplete acquisitions, source conflicts, or scalable preparation block ten datasets. The downloaded AMLSim example is the only real-local dataset with a validated prepared artifact, and it retains an explicit provenance/terms warning.

This phase does not concatenate datasets or implement new split, graph, feature, motif, model, retrieval, report-generation, or dashboard logic. The repository already contained later-phase artifacts before this audit; Phase 2 changes do not extend them.

## 30.2 Task status

| Task | Status | Major artifacts | Tests/evidence | Data availability and blocker |
|---|---|---|---|---|
| P006 | COMPLETE | `src/cetra_aml/data/{base,models,registry,adapters,validation,integrity,__main__}.py` | strict typing, 11-adapter registry, fixture and CLI tests | Common implementation complete |
| P007 | PARTIAL | Elliptic adapter/card/registry | real raw schema and SHA-256 profile; fixture/parser tests | Raw present; licence and scalable preparation pending |
| P008 | PARTIAL | Elliptic++ adapter/card/compatibility record | nine-table bounded inspection and fixture tests | Raw present; exact snapshot/licence and scalable preparation pending |
| P009 | PARTIAL | AMLSim adapter, configs, card, prepared manifest | real-local preparation/validation plus bounded iterator tests | Example present; generator commit and data terms unresolved |
| P010 | PARTIAL | IBM AML adapter/card | duplicate-header-safe parser and fixture tests | Six variants present; scalable multi-variant preparation pending |
| P011 | BLOCKED_SCHEMA | Elliptic2 adapter/card | bounded node/edge/subgraph iterator tests | Provenance present; sole data CSV is zero-byte and all required tables are absent |
| P012 | BLOCKED_VALIDATION | Ethereum adapter/card/source audit | fixture parser and failed-closed real validation | Five duplicate addresses; one contradictory label; licence pending |
| P013 | PARTIAL | five dedicated additional-dataset adapters/cards | fixture tests, PaySim/CARE-GNN real schema profiles | AMLworld absent; IEEE-CIS incomplete; remaining three require licence/preparation work |
| P014 | PARTIAL | validation contracts, cards, checksum registry, this report | registry/card/report validators and real-local integrity checks | Dataset-specific real validation passes only for the AMLSim example |

P015-P200 are outside this Phase 2 implementation report. No final splits are created or altered here.

## 30.3 Dataset matrix

| Dataset | Role / type | Raw availability | Source verified | Licence verified | Checksum | Adapter / fixture | Schema / real-data validation |
|---|---|---|---|---|---|---|---|
| Elliptic Data Set | primary Bitcoin node AML | present | yes | no | SHA-256 verified | implemented / pass | schema profiled / not prepared |
| Elliptic++ | Bitcoin multi-view temporal | present | yes | no | SHA-256 verified | implemented / pass | nine tables profiled / not prepared |
| AMLSim example | synthetic scenario/typology graph | present | yes | software only; data no | SHA-256 verified | implemented / pass | prepared and validated with provenance warning |
| IBM Transactions for Anti Money Laundering (AML) | synthetic bank transaction graph | six variants present | yes | data CDLA-Sharing-1.0 | SHA-256 verified | implemented / pass | schema profiled / scalable preparation pending |
| Elliptic2 | Bitcoin subgraph AML | invalid partial | yes | no | provenance registered; zero-byte data flagged | implemented / pass | `BLOCKED_SCHEMA` |
| Detection of illicit accounts over the Ethereum blockchain | account-level Ethereum tabular | present | yes | no | SHA-256 verified | implemented / pass | failed closed on contradictory duplicate label |
| AMLworld | conditional synthetic benchmark | absent | paper-derived expectation only | no | unavailable | implemented contract / pass | `BLOCKED_ACCESS` |
| IEEE-CIS Fraud Detection | real tabular payment fraud | submission template only | yes | governed by competition rules | present file verified | implemented / pass | required training tables absent |
| PaySim | synthetic mobile-money tabular | present | yes | simulator only; data no | SHA-256 verified | implemented / pass | schema profiled / not prepared |
| YelpChi | real cross-domain fraud graph | present | yes | no | SHA-256 verified | implemented / pass | MAT metadata profiled / not prepared |
| Amazon Fraud | real cross-domain fraud graph | present | yes | no | SHA-256 verified | implemented / pass | MAT metadata profiled / not prepared |

## 30.4 Real filesystem observations

The bounded offline inventory currently contains **54 dataset-folder files totaling 45,515,850,028 bytes**. All are accounted for by the role registry. It contains eleven `Source.txt` files with twelve valid URLs and no malformed URL. The only zero-byte file is `Elliptic2/background_edges-selected-columns.csv`.

Measured per-role storage includes: Elliptic 697,459,577 bytes; Elliptic++ 2,206,089,583 bytes; AMLSim 61,461,465 bytes; IBM AML 41,608,549,746 bytes; Ethereum 1,017,037 bytes; PaySim 493,534,831 bytes; YelpChi 207,676,427 bytes; and Amazon 222,634,467 bytes. Source/provenance files are included in those totals. Raw data remain ignored by Git.

## 30.5 Adapter architecture

`BaseDatasetAdapter` standardizes `dataset_id`, `metadata`, `discover`, `validate_raw`, bounded `inspect`, canonical `load`, checksums, status, fingerprints, preparation gates, and typed non-applicable results. Dataset capabilities preserve graph, tabular, subgraph, temporal, typology, unknown-label, synthetic, and streaming distinctions.

Dataset-specific behaviour remains explicit: Elliptic preserves directed edges/time/unknowns; Elliptic++ exposes independent table views; AMLSim exposes bounded accounts/transactions/alerts; IBM preserves both duplicate source `Account` columns by position; Elliptic2 provides bounded node/edge/subgraph iteration and storage estimation; Ethereum remains account-level; IEEE-CIS remains tabular; PaySim does not fabricate a graph; YelpChi and Amazon retain native relation semantics.

Eager canonical JSON preparation is capped at 256 MiB. Larger sources return `BLOCKED_SCALE` and require a dataset-specific streaming preparation pipeline.

## 30.6 Validation findings

The AMLSim real-local prepared manifest records 1,323,234 transactions, 10,000 accounts, 1,323,234 directed edges, 391 alert subgraphs represented by 1,719 alert rows, and native timestamps 0–199. No other card promotes fixture counts to real observations.

Elliptic, Elliptic++, IBM AML, PaySim, YelpChi, and Amazon pass bounded source-structure profiling but remain only partial integrations. IEEE-CIS lacks both required training tables. Elliptic2 has none of its five required tables. Ethereum fails closed before a prepared artifact is claimed.

## 30.7 Data-quality findings

- Elliptic unknown labels and precomputed neighbourhood aggregates require later temporal/leakage controls.
- IBM AML uses the duplicate header `Account` for sender and receiver accounts; the adapter reports the duplication and disambiguates by source position.
- Ethereum contains five duplicate address identifiers; one address has both illicit and normal labels. No automatic adjudication or deduplication is performed.
- Elliptic2's data file is zero bytes and cannot support schema or subgraph measurements.
- IEEE-CIS contains only `sample_submission.csv`.
- CARE-GNN MAT profiles expose 45,954 YelpChi nodes and 11,944 Amazon nodes; their labels are generic fraud/spam labels, not AML labels.

## 30.8 Provenance and licence findings

Local provenance text is preserved rather than replaced. Elliptic2 now has a recorded Kaggle provenance URL, but provenance does not cure its invalid acquisition. IBM AML data terms are recorded as CDLA-Sharing-1.0. AMLSim's software licence is Apache-2.0, while downloaded example-data terms remain pending. IEEE-CIS remains governed by competition rules. Dataset-specific terms for Elliptic, Elliptic++, Elliptic2, Ethereum, PaySim, YelpChi, and Amazon remain unresolved. AMLworld has no verified authoritative release.

## 30.9 Compute and storage risks

IBM AML dominates local storage at 41.6 GB and must remain variant-specific and streaming. Elliptic/Elliptic++/PaySim exceed the eager preparation cap. Elliptic2 full-scale processing remains explicitly gated by metadata-only defaults, row bounds, storage estimation, and required-table validation; no default command can load the complete graph into memory or GPU memory.

## 30.10 Phase 3 readiness

For a clean Phase 2 handoff, only the AMLSim downloaded example has a validated prepared representation suitable for downstream P015-P019 work, and it must retain its provenance warning. Elliptic, Elliptic++, IBM AML, PaySim, YelpChi, and Amazon have verified raw integrity but still need licence resolution and scalable preparation. Ethereum requires authoritative label adjudication. Elliptic2 and IEEE-CIS require complete acquisition. AMLworld requires an authoritative lawful release.

## 30.11 Remaining blockers

- unresolved dataset terms for seven locally present benchmarks;
- unpinned AMLSim generator/reproduction provenance and unresolved example-data terms;
- scalable preparation for large CSV/MAT sources, especially the 41.6 GB IBM family;
- Elliptic2 missing/zero-byte required data and full-scale resource approval;
- Ethereum contradictory source labels and duplicate headers;
- IEEE-CIS missing training tables and required competition access;
- AMLworld source, licence, and schema unavailable.

Authoritative machine-readable state lives in `data_registry/datasets.yaml`, `data_registry/dataset_roles.yaml`, and `data_registry/checksums/raw/`. This report is the authoritative human-readable Phase 2 handoff.
