# Dataset guide

## Why the project registers multiple datasets

CETRA-AML uses a multi-dataset registry to keep acquisition, prediction unit, graph semantics, preparation, rights, and evidence status explicit. The datasets are not interchangeable. A Bitcoin transaction node, an Ethereum address row, a laundering subgraph, a synthetic transaction, and a review-spam node represent different targets. Their metrics must not be pooled into one leaderboard.

The authoritative source is [`data_registry/datasets.yaml`](../../data_registry/datasets.yaml). Dataset cards provide detailed provenance and leakage contracts. The labels below describe distinct lifecycle facts:

- **Registered:** metadata and adapter contract exist.
- **Acquired:** expected raw files are locally present and checksum-recorded.
- **Prepared:** a model-ready or bounded prepared view exists.
- **Experimentally used:** a recorded experiment consumed that view.
- **Scientifically validated:** the repository has an artifact-backed result for the stated task.
- **Blocked/incomplete:** a required access, schema, licensing, preparation, or evidence step remains open.

## Inventory

| Dataset | Official source recorded in registry | Prediction unit and project role | Lifecycle and evidence | Redistribution / limitations |
|---|---|---|---|---|
| **Elliptic** | [Kaggle dataset](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set) | Bitcoin transaction node; primary chronological, scarcity, topology, and explanation benchmark | Registered, acquired, checksum-verified, prepared, experimentally used; final focused assessment independently verified | Dataset terms remain pending; raw data and assessment arrays are not redistributed; unknown labels dominate |
| **Elliptic++** | [git-disl/EllipticPlusPlus](https://github.com/git-disl/EllipticPlusPlus) | Transaction/address/entity multi-view validation | Registered and acquired; transaction view prepared and used in supporting evaluation; address and bipartite audits incomplete | Dataset terms pending; views are not automatically combined with Elliptic |
| **Elliptic2** | [MITIBMxGraph/Elliptic2](https://github.com/MITIBMxGraph/Elliptic2) | Labeled Bitcoin cluster subgraph in a large background graph | Five tables acquired and verified; subgraph view prepared and used in bounded experiments | Approximately 88 GB raw; shared-background and temporal semantics limit claims; data terms pending |
| **AMLSim** | [IBM/AMLSim](https://github.com/IBM/AMLSim) | Synthetic account/transaction graph for typology, motif, and rare-event controls | Example data prepared; used for CETRA-MoTIF and CETRA-RARE development studies | Synthetic; official simulator scenario was not locally generated; generated-data terms pending |
| **IBM AML Synthetic** | [IBM/AML-Data](https://github.com/IBM/AML-Data) | Synthetic bank-account transaction multigraph | Six variants acquired and checksum-recorded; schema profiled; preparation/splits incomplete | CDLA-Sharing-1.0 recorded for data; roughly 41.6 GB local raw material is excluded |
| **Ethereum Fraud** | [Dataverse DOI](https://doi.org/10.34894/GKAQYN) | Ethereum account row for cross-domain account-level modeling and feature explanation | Acquired, prepared after registered duplicate/conflict quarantine, experimentally used | Licence pending; no native transaction-edge/timeline contract; five conflicting duplicate addresses remain quarantined |
| **AMLworld** | [Publisher DOI](https://doi.org/10.1007/s44196-024-00720-4) | Expected synthetic transaction-node graph for conditional contrastive-pretraining validation | Registered only; access, exact schema, acquisition, and preparation blocked | No authoritative obtainable release or licence verified |
| **IEEE-CIS Fraud Detection** | [Kaggle competition](https://www.kaggle.com/competitions/ieee-fraud-detection) | Card-not-present transaction baseline; not cryptocurrency AML | Registered; only submission template present; training tables unavailable | Credentials and competition rules required; no native graph |
| **PaySim** | [PaySim repository](https://github.com/EdgarLopezPhD/PaySim) | Synthetic mobile-money transaction baseline | Raw CSV present and profiled; preparation and immutable split incomplete | Synthetic non-crypto domain; dataset terms pending |
| **YelpChi** | [CARE-GNN](https://github.com/YingtongDou/CARE-GNN) | Review-node multi-relational graph for camouflage/imbalance robustness | Acquired, schema-verified, technically model-ready; cross-domain role only | Not AML labels; no temporal support; dataset-file terms pending |
| **Amazon Fraud Graph** | [CARE-GNN](https://github.com/YingtongDou/CARE-GNN) | User-node multi-relational review graph for camouflage/imbalance robustness | Acquired, schema-verified, technically model-ready; cross-domain role only | Generic fraud benchmark, not AML ground truth; no temporal support; terms pending |

## Why the technical paper focuses on Elliptic

Elliptic is the only registered dataset used for the final seven-family, topology-controlled chronological assessment. It provides a stable transaction-node definition, directed edges, native time steps, source features, and a preserved model/evaluation history that can be frozen and independently recomputed.

Other datasets answer different questions:

- AMLSim supports controlled synthetic motif and imbalance experiments.
- Ethereum Fraud supports account-level tabular modeling and TreeSHAP, not transaction-graph replication.
- Elliptic2 supports subgraph classification, not transaction-node ranking.
- Elliptic++ contains multiple views requiring view-specific audit.
- YelpChi and Amazon are cross-domain robustness references.
- IBM AML Synthetic and PaySim need further scalable preparation.
- AMLworld and IEEE-CIS remain access/schema blocked.

Combining their scores would erase target and protocol differences. The paper therefore narrows its main empirical claim instead of presenting an artificial multi-dataset benchmark.

## Acquisition and restoration

Raw files are deliberately excluded from Git. Use [dataset acquisition guidance](../dataset_acquisition.md), preserve source terms, and verify checksums through the repository tools. A source URL demonstrates provenance, not redistribution permission.

Do not map unknown labels to benign, infer graph edges that are absent from the selected release, or claim scientific readiness from file presence alone.
