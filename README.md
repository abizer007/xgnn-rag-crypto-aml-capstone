# CETRA-AML

CETRA-AML is a 24-phase research and engineering program for **Contrastive,
Explainable, Temporal and Retrieval-Aligned Graph Learning for Cryptocurrency
Anti-Money Laundering**.

This repository has completed the **Phase 1 research contract**, retains the Phase 2
adapter contracts, and implements **Phase 3 P015-P019**. Local files are discovered
through role-aware aliases, checksummed without modifying raw data, and assigned only
the operations their observed schemas support. AMLSim has a validated real-local
end-to-end Phase 3 artifact chain. Other datasets remain honestly partial, blocked, or
unsupported where licences, labels, schemas, or required files are unresolved. No model
training, retrieval index, generated investigation report, dashboard, or Phase 4 work
has begun.

## Datasets

This table is synchronized with `data_registry/datasets.yaml`,
`data_registry/dataset_roles.yaml`, local `Source.txt` files, and prepared manifests.
“Prepared” means a validated real-local artifact, not a fixture.
The deterministic full role/source view is [generated here](docs/dataset_catalog.md).

| Dataset | Role | Domain / origin | Local status | Source | Documentation |
|---|---|---|---|---|---|
| Elliptic Data Set | Primary transaction-node benchmark | Bitcoin AML / real | Raw discovered + checksummed; preparation partial (licence pending) | [Kaggle](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set?resource=download) | [card](data_registry/dataset_cards/elliptic.md) |
| Elliptic++ | Secondary multi-view benchmark | Bitcoin AML / real | Nine data tables discovered + checksummed; preparation partial | [GitHub](https://github.com/git-disl/EllipticPlusPlus) | [card](data_registry/dataset_cards/elliptic_plus_plus.md) |
| AMLSim Example Dataset | Motif/scenario benchmark | Financial AML / simulated | Raw validated; real-local preparation and Phase 3 pass | [Kaggle](https://www.kaggle.com/datasets/anshankul/ibm-amlsim-example-dataset), [upstream](https://github.com/IBM/AMLSim) | [card](data_registry/dataset_cards/amlsim.md) |
| IBM Transactions for Anti Money Laundering (AML) | Laundering-pattern benchmark | Financial AML / synthetic | Six variants discovered + checksummed; scalable preparation pending | [Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml) | [card](data_registry/dataset_cards/ibm_aml_synthetic.md) |
| Elliptic2 | Large-scale subgraph benchmark | Bitcoin AML / real | Blocked schema: only one zero-byte, misnamed partial file | Source link missing locally | [card](data_registry/dataset_cards/elliptic2.md) |
| Detection of illicit accounts over the Ethereum blockchain | Account robustness benchmark | Ethereum fraud / real | Blocked validation: duplicate IDs include one contradictory label | [Dataverse](https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/GKAQYN) | [card](data_registry/dataset_cards/ethereum_fraud.md) |
| AMLworld | Conditional external benchmark | Financial AML / synthetic | Blocked access; no local folder or verified release | Source link unavailable | [card](data_registry/dataset_cards/amlworld.md) |
| IEEE-CIS Fraud Detection | Tabular transfer benchmark | Payment fraud / real benchmark | Blocked schema: submission template only | [Kaggle](https://www.kaggle.com/competitions/ieee-fraud-detection/data) | [card](data_registry/dataset_cards/ieee_cis.md) |
| PaySim | Transaction/graph robustness benchmark | Mobile-money fraud / synthetic | Raw discovered + checksummed; preparation partial | [Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1) | [card](data_registry/dataset_cards/paysim.md) |
| YelpChi | Cross-domain graph robustness | Review spam / real benchmark | MAT graph discovered + schema profiled; licence pending | [GitHub](https://github.com/YingtongDou/CARE-GNN/tree/master) | [card](data_registry/dataset_cards/yelpchi.md) |
| Amazon Fraud | Cross-domain graph robustness | Review fraud / real benchmark | MAT graph discovered + schema profiled; licence pending | [GitHub](https://github.com/YingtongDou/CARE-GNN/tree/master) | [card](data_registry/dataset_cards/amazon_fraud_graph.md) |

### Auxiliary data

| Dataset | Role | Domain / origin | Local status | Source | Documentation |
|---|---|---|---|---|---|
| Elliptic Illegal Address Inputs | Auxiliary transaction-input/address enrichment | Bitcoin / curated | Discovered + checksummed; linkage and implicit label semantics pending | [Kaggle](https://www.kaggle.com/datasets/hexuezhi/elliptic-illegal-address) | [role analysis](docs/dataset_role_analysis.md#auxiliary-sources) |
| Labelled Ethereum Addresses | Auxiliary entity/category enrichment | Ethereum / curated | Discovered + checksummed; not fraud ground truth | [Kaggle](https://www.kaggle.com/datasets/hamishhall/labelled-ethereum-addresses) | [role analysis](docs/dataset_role_analysis.md#auxiliary-sources) |

## Scientific focus

The research investigates whether contrastive temporal graph pretraining improves
rare illicit-class detection under scarce labels and future-time evaluation;
whether jointly constrained explanatory subgraphs outperform independent post-hoc
explainers; and whether explanation-conditioned retrieval yields more relevant,
defensible evidence than weaker query baselines.

The dashboard is a downstream engineering deliverable, not the scientific
contribution.

## Phase 3 quick start

Python 3.11 is required. CUDA is not required.

```bash
python -m pip install -e ".[dev]"
make format-check
make lint
make typecheck
make test
make validate-plan
make validate-datasets
make validate-evidence
make validate-data-contracts
make validate-data-fixtures
make test-data
make dataset-cards
make phase2-report
make validate-phase2
make smoke
```

On Windows without GNU Make, run the command bodies from the `Makefile` directly.

Inspect and operate on local data without downloading anything:

```bash
python -m cetra_aml.data list
python -m cetra_aml.data status
python -m cetra_aml.data describe elliptic
python -m cetra_aml.data discover
python -m cetra_aml.data inspect-sources
python -m cetra_aml.data verify-raw
python -m cetra_aml.data build-splits --dataset amlsim
python -m cetra_aml.data build-graph --dataset amlsim
python -m cetra_aml.data build-structural-features --dataset amlsim
python -m cetra_aml.data build-temporal-features --dataset amlsim
python -m cetra_aml.data detect-motifs --dataset amlsim
python -m cetra_aml.data validate-phase3
```

See `docs/dataset_acquisition.md` and `data/README.md` before placing any source file.

## Sources and authority

The authoritative implementation backlog is
`docs/canonical_200_point_plan.md`. Original paper PDFs are primary academic
evidence, `research_sources/references_sheet.pdf` is a secondary synthesis, and
`research_sources/capstone_scope.pdf` is the approved framing document. Source
conflicts are recorded in `research_registry/source_audit.yaml`.

## Safety boundary

Outputs are risk-prioritization aids for human investigation. They are not proof
of criminal conduct, legal conclusions, regulatory certification, identity claims,
or authorization for enforcement action.
