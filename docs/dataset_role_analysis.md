# Dataset Role Analysis

The machine-readable authority is `data_registry/dataset_roles.yaml`. Roles below are
derived from local headers, source files, MATLAB metadata and source documentation; they
are not assigned from folder names alone.

| Dataset | Natural unit | Selected role | Supported emphasis | Explicit exclusion |
|---|---|---|---|---|
| Elliptic | Bitcoin transaction node | Primary node-classification benchmark | chronological snapshots, partial labels | no named raw amount or address identity |
| Elliptic++ | transaction and wallet address | Multi-view secondary benchmark | transaction, address and bipartite views | never auto-concatenate with Elliptic |
| AMLSim example | simulated transaction edge / alert subgraph | Phase 3 real-local execution benchmark | splits, graphs, causal windows, motifs | not a newly executed commit-pinned simulator run |
| IBM AML | bank-account transaction edge | Synthetic laundering-pattern benchmark | timestamps, currencies and source pattern files | variants are not interchangeable |
| Elliptic2 | labelled cluster subgraph | Intended large-scale subgraph benchmark | disjoint-subgraph research | blocked by zero-byte partial acquisition |
| Ethereum fraud | account row | Ethereum account robustness benchmark | stratified/inductive account classification | no native graph or event timeline |
| AMLworld | unknown locally | Conditional external benchmark | none until access is resolved | never substitute IBM AML |
| IEEE-CIS | payment transaction row | Tabular financial-fraud transfer benchmark | relative-time/grouped splits when training files exist | no cryptocurrency or native graph claim |
| PaySim | simulated payment edge | Synthetic pipeline robustness | temporal and derived account-graph views | no real or cryptocurrency claim |
| YelpChi | review node | Cross-domain graph robustness | multi-relation camouflage/imbalance tests | labels are not AML labels |
| Amazon Fraud | user node | Cross-domain graph robustness | multi-relation camouflage/imbalance tests | labels are not AML labels |

## Auxiliary sources

`Elliptic Illegal Address Inputs` contains Bitcoin input records with spent-output and
address fields. It may enrich a verified linked graph, but folder-level selection is not
accepted as an independent prediction label. `Labelled Ethereum Addresses` contains
entity names, categories and tags; these are descriptive annotations, not illicitness
ground truth. Both retain independent provenance and are excluded from benchmark counts.

Operations absent from a natural representation are `UNSUPPORTED`; operations that
would apply but lack reliable local fields are `BLOCKED_SCHEMA` or `BLOCKED_LABELS`.
