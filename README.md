# CETRA-AML

CETRA-AML is a 24-phase research and engineering program for **Contrastive,
Explainable, Temporal and Retrieval-Aligned Graph Learning for Cryptocurrency
Anti-Money Laundering**.

This repository has completed the **Phase 1 research contract**, retains the documented
mixed Phase 2 real-data state, implements **Phase 3 P015-P019**, preserves the non-GNN
**Phase 4 P020-P021** baseline system, completes **Phase 5 P022-P025** with sparse
static GNN baselines, implements **Phase 6 P026-P028** causal temporal, paper-inspired
wavelet-temporal, and contrastively pretrained transaction-risk models, and completes
**Phase 7 P029-P033** with the in-house CETRA-MoTIF research candidate. Local files are discovered
through role-aware aliases, checksummed without modifying raw data, and assigned only
the operations their observed schemas support. AMLSim has a validated real-local
end-to-end Phase 3 artifact chain. Other datasets remain honestly partial, blocked, or
unsupported where licences, labels, schemas, or required files are unresolved. AMLSim
is the only current model-ready dataset. The full Phase 5 single-seed random and temporal
AMLSim matrix is recorded with strict train-edge-only message passing. Phase 6 preserves
the account-embedding to transaction-edge-risk contract and orders native simulator events
by timestamp then transaction ID with prediction before state update. Phase 7 adds bounded
source-alert subgraphs, verified account↔transaction-event relations, causal motif roles,
camouflage consistency, transaction/subgraph risk, and source-verified typology supervision.
No retrieval index, generated investigation report or dashboard is implemented.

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
| Elliptic2 | Large-scale subgraph benchmark | Bitcoin AML / real | Blocked schema: only one zero-byte, misnamed partial data file | [Kaggle](https://www.kaggle.com/datasets/ellipticco/elliptic2-data-set) | [card](data_registry/dataset_cards/elliptic2.md) |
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

## Phase 7 quick start

Python 3.11 is required. CUDA is not required.

```bash
python -m pip install -e ".[phase4,phase5,phase6,phase7,dev]"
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
make validate-phase4
make test-phase4
make validate-phase5
make test-phase5
make validate-phase6
make test-phase6
make validate-phase7
make test-phase7
```

On Windows without GNU Make, run the command bodies from the `Makefile` directly.

Inspect and operate on local data without downloading anything:

```bash
python -m cetra_aml.data list
python -m cetra_aml.data status
python -m cetra_aml.data describe elliptic
python -m cetra_aml.data inspect elliptic --max-rows 5
python -m cetra_aml.data discover
python -m cetra_aml.data inspect-sources
python -m cetra_aml.data verify-raw
python -m cetra_aml.data build-splits --dataset amlsim
python -m cetra_aml.data audit-splits --dataset amlsim
python -m cetra_aml.data build-graph --dataset amlsim
python -m cetra_aml.data validate-graph --dataset amlsim
python -m cetra_aml.data build-structural-features --dataset amlsim
python -m cetra_aml.data build-temporal-features --dataset amlsim
python -m cetra_aml.data detect-motifs --dataset amlsim
python -m cetra_aml.data validate-phase3
python -m cetra_aml.evaluation run --profile smoke --model logistic_regression --feature-view F1 --split stratified_random
python -m cetra_aml.evaluation run-suite --profile smoke
python -m cetra_aml.models list
python -m cetra_aml.models train --dataset amlsim --model gcn --split amlsim_stratified_random_v1 --profile smoke
python -m cetra_aml.models artifacts --validate
python -m cetra_aml.models train --dataset amlsim --model temporal_gnn --split amlsim_temporal_v1 --profile smoke
python -m cetra_aml.models train --dataset amlsim --model temporal_transformer --split amlsim_temporal_v1 --profile smoke
python -m cetra_aml.models train --dataset amlsim --model wavelet_temporal --split amlsim_temporal_v1 --profile smoke
python -m cetra_aml.models pretrain --dataset amlsim --model contrastive_temporal --split amlsim_temporal_v1 --profile smoke
python -m cetra_aml.models build-subgraphs --dataset amlsim
python -m cetra_aml.models train --dataset amlsim --model cetra_motif --split amlsim_temporal_v1 --profile smoke
python -m cetra_aml.models evaluate-camouflage --dataset amlsim --model cetra_motif --split amlsim_temporal_v1
```

On a host with the validated local AMLSim example, `make phase3-amlsim` is the bounded,
deterministic CPU reproduction command for preparation through leakage auditing. Use
`make phase3-check` for the complete Phase 1–4 regression gate.

Phase 4 resource profiles are versioned under `configs/models/phase4/`; Phase 5 smoke
and full profiles are under `configs/models/phase5/`. Smoke and
development outputs are explicitly subsampled and must not be reported as full-data
results. See `docs/phase_4_model_readiness.md`, `docs/phase_4_baselines.md`, and the
Phase 5 handoff in `docs/phase_5_report.md`. Phase 6 profiles are under
`configs/models/phase6/`; its authoritative handoff is `docs/phase_6_report.md`. Phase 7
profiles and the frozen test firewall are under `configs/models/phase7/`; its architecture
and authoritative handoff are `docs/cetra_motif_architecture.md` and `docs/phase_7_report.md`.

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
