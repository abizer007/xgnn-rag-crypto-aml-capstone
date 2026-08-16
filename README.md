# CETRA-AML

### Contrastive, Explainable, Temporal and Retrieval-Aligned Graph Learning for Cryptocurrency Anti-Money Laundering

CETRA-AML is a 24-phase research program for leakage-safe anti-money-laundering analysis
over cryptocurrency and financial transaction graphs. It studies classical baselines, static and
causal temporal GNNs, laundering motifs, multi-resolution subgraph learning, class imbalance,
explainability, calibrated decision support, and—at later stages—evidence-grounded regulatory
retrieval and investigator-oriented reporting.

The verified repository boundary is **Phase 7 / P033**. The implemented system currently provides
the data, graph, benchmark, temporal-learning, and CETRA-MoTIF candidate-architecture foundation.
Class-imbalance treatment, formal explanation benchmarks, calibration, RAG, generated reports,
and the investigator dashboard remain planned.

> **Research progress and phase reports:** [`docs/phases/`](docs/phases/README.md)
>
> **Current project status:** [`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md)
>
> **Latest authoritative handoff:** [`docs/phase_7_report.md`](docs/phase_7_report.md)

## Abstract

Cryptocurrency AML detection is a rare-event graph-learning problem in which pseudonymous
entities, multi-transaction dependencies, evolving laundering behavior, incomplete labels, and
operational false-positive costs complicate ordinary supervised classification. CETRA-AML builds
a reproducible research stack around immutable data partitions, train-visible graph views, causal
event processing, motif-aware subgraphs, rare-event metrics, and machine-readable experiment
lineage. Phases 1–7 establish and evaluate classical, static-graph, causal-temporal, wavelet,
contrastive, and dual-resolution motif-temporal models on the validated local AMLSim example.
Phase 7's CETRA-MoTIF candidate records stronger single-seed transaction ranking than its frozen
Phase 6 reference, while still exhibiting zero illicit recall at a fixed 0.5 threshold. This
negative decision-level result is retained explicitly and motivates Phase 8 rather than supporting
a deployment claim.

## Research problem and objectives

The research addresses rare illicit events embedded in dependent, temporal transaction networks.
It treats leakage, label uncertainty, class imbalance, changing behavior, graph opacity, and human
interpretability as first-class methodological constraints.

The program asks:

1. Can graph models improve transaction-risk ranking over feature-only baselines?
2. Does predict-before-update causal temporal modeling improve chronological evaluation?
3. Can motif-aware subgraph learning capture laundering structure missed by event-only models?
4. Which imbalance mechanisms recover actionable minority-class decisions without test leakage?
5. Can stable graph explanations support investigator-relevant evidence review?
6. Can calibrated graph outputs drive grounded regulatory retrieval and reporting?

The first three questions have implementation evidence through Phase 7, but only within the stated
single-seed and AMLSim limitations. Questions 4–6 remain future work.

## Current research contributions

- A capability-aware dataset registry that fails closed on absent, contradictory, or legally
  unresolved evidence.
- Immutable random, temporal, subgraph-disjoint, and typology-held-out split manifests with
  fingerprints and leakage audits.
- Sparse GCN, GraphSAGE, GAT, GIN, and Skip-GCN benchmarks under a common transaction-risk
  contract.
- Predict-before-update temporal GNN and bounded-history transformer implementations with causal
  event ordering.
- A causal Haar wavelet-temporal representation and label-free NT-Xent pretraining pipeline.
- **CETRA-MoTIF**, an in-house candidate architecture for bounded motif-temporal, heterogeneous,
  transaction/subgraph dual-resolution learning and camouflage stress testing.
- Schema-validated experiment lineage covering configs, splits, seeds, fingerprints, checkpoints,
  metrics, failures, elapsed time, and resource peaks.

These are repository contributions, not claims of global algorithmic novelty or state-of-the-art
performance.

## Current key findings

All values below are frozen AMLSim test evidence from a single configured seed. PR-AUC is the
primary ranking metric because illicit events are extremely rare. Precision, recall, and F1 use
the fixed threshold 0.5; no statistical-significance test has been performed.

### Static vs temporal foundation

| Phase | Model | Split | PR-AUC | ROC-AUC | Illicit precision | Illicit recall | Illicit F1 |
|---:|---|---|---:|---:|---:|---:|---:|
| 5 | GIN | Random | 0.005941 | 0.756509 | 0.000000 | 0.000000 | 0.000000 |
| 5 | GAT | Temporal | 0.007390 | 0.832625 | 0.000000 | 0.000000 | 0.000000 |
| 6 | Temporal GNN | Random | 0.010383 | 0.920664 | 0.000000 | 0.000000 | 0.000000 |
| 6 | Temporal GNN | Temporal | 0.039350 | 0.965618 | 0.000000 | 0.000000 | 0.000000 |
| 6 | Temporal transformer | Temporal | 0.036221 | 0.966189 | 0.000000 | 0.000000 | 0.000000 |
| 6 | Wavelet-temporal | Temporal | 0.010736 | 0.871015 | 0.000000 | 0.000000 | 0.000000 |
| 6 | Contrastively pretrained temporal | Temporal | 0.012244 | 0.930180 | 0.000000 | 0.000000 | 0.000000 |

### Phase 7 candidate architecture

| Model | Split | PR-AUC | ROC-AUC | Illicit precision | Illicit recall | Illicit F1 |
|---|---|---:|---:|---:|---:|---:|
| CETRA-MoTIF | Random | 0.193767 | 0.959235 | 0.000000 | 0.000000 | 0.000000 |
| Frozen Phase 6 Temporal GNN | Random | 0.010383 | 0.920664 | 0.000000 | 0.000000 | 0.000000 |
| CETRA-MoTIF | Temporal | 0.333865 | 0.974215 | 0.000000 | 0.000000 | 0.000000 |
| Frozen Phase 6 Temporal GNN | Temporal | 0.039350 | 0.965618 | 0.000000 | 0.000000 | 0.000000 |

The recorded Phase 7 temporal run produced a PR-AUC increase of 0.294515 over its frozen Phase 6
reference. This is a single-seed observation, not evidence of statistical significance. Both
models predict no illicit transactions at threshold 0.5. Phase 7 subgraph classification also
shows weak temporal discrimination (PR-AUC 0.488109; ROC-AUC 0.436667) and near-all-positive
threshold behavior. The evidence therefore motivates imbalance and decision-governance research
rather than a final performance claim. Full metrics and negative findings remain in the
[Phase 7 report](docs/phase_7_report.md).

## Implemented and planned architecture

```mermaid
flowchart LR
    A["AML data sources"] --> B["Validation and immutable splits"]
    B --> C["Graph and causal temporal features"]
    C --> D["Classical and hybrid baselines"]
    C --> E["Static sparse GNNs"]
    C --> F["Causal temporal models"]
    E --> G["CETRA-MoTIF candidate — Phase 7"]
    F --> G
    G --> H["Future — imbalance benchmark"]
    H --> I["Future — explainability"]
    I --> J["Future — calibration and governance"]
    J --> K["Future — regulatory RAG"]
    K --> L["Future — investigation reports and platform"]
```

## Leakage-control methodology

Financial graph evaluation can be invalidated when future transactions influence training
features, graph topology, preprocessing, or model state. CETRA-AML therefore enforces:

- immutable, versioned, checksum-tracked split manifests;
- random, chronological, subgraph-disjoint, and typology-held-out protocols;
- train-only fitted normalization, imputation, feature selection, and semantic views;
- split-visible topology and train-edge-only message passing where applicable;
- native event ordering by timestamp and then transaction ID;
- prediction before temporal state update;
- bounded past-only histories and causal feature construction;
- no full-future structural statistics in strict temporal runs;
- adversarial tests that append future records and require earlier outputs to remain unchanged;
- a Phase 7 test firewall that permits development selection on validation evidence only.

Unknown labels are never mapped to benign automatically, and test or validation statistics never
influence training preprocessing.

## Datasets and availability

Raw presence does not imply model readiness or redistribution permission. The status below follows
the [dataset registry](data_registry/datasets.yaml), [dataset cards](data_registry/dataset_cards/),
and current source audit.

| Dataset | Research role | Current status | Source / blocker |
|---|---|---|---|
| Elliptic | Primary Bitcoin transaction-node benchmark | `PARTIAL` | [Source](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set?resource=download); licence and scalable preparation pending |
| Elliptic++ | Multi-view transfer benchmark | `PARTIAL` | [Source](https://github.com/git-disl/EllipticPlusPlus); snapshot/licence and scalable preparation pending |
| AMLSim Example Dataset | Canonical motif/scenario benchmark | Model-ready with provenance caveat | [Kaggle](https://www.kaggle.com/datasets/anshankul/ibm-amlsim-example-dataset), [upstream](https://github.com/IBM/AMLSim); downloaded example is not a new commit-pinned simulation |
| IBM Transactions for AML | Synthetic laundering-pattern benchmark | `PARTIAL` | [Source](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml); multi-variant preparation pending |
| Elliptic2 | Large-scale suspicious-subgraph benchmark | `BLOCKED_SCHEMA` | [Source](https://www.kaggle.com/datasets/ellipticco/elliptic2-data-set); required tables absent locally |
| Ethereum illicit accounts | Account robustness benchmark | `BLOCKED_VALIDATION` | [Source](https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/GKAQYN); contradictory duplicate label |
| AMLworld | Conditional external synthetic benchmark | `BLOCKED_ACCESS` | Authoritative downloadable release and licence unavailable |
| IEEE-CIS | Tabular transfer benchmark | `BLOCKED_SCHEMA` | [Source](https://www.kaggle.com/competitions/ieee-fraud-detection/data); training tables absent |
| PaySim | Mobile-money robustness benchmark | `PARTIAL` | [Source](https://www.kaggle.com/datasets/ealaxi/paysim1); preparation pending |
| YelpChi | Cross-domain graph robustness | `PARTIAL` | [Source](https://github.com/YingtongDou/CARE-GNN/tree/master); licence/prepared export pending |
| Amazon Fraud | Cross-domain graph robustness | `PARTIAL` | [Source](https://github.com/YingtongDou/CARE-GNN/tree/master); licence/prepared export pending |
| Elliptic Illegal Address Inputs | Auxiliary transaction/address enrichment | `PARTIAL` | [Source](https://www.kaggle.com/datasets/hexuezhi/elliptic-illegal-address); linkage and label semantics pending |
| Labelled Ethereum Addresses | Auxiliary entity/category enrichment | `PARTIAL` | [Source](https://www.kaggle.com/datasets/hamishhall/labelled-ethereum-addresses); not fraud ground truth |

> **Data availability:** Raw datasets are not redistributed by this repository unless
> redistribution is explicitly permitted. Users must obtain data from original sources and comply
> with applicable licences and terms. See the [dataset catalog](docs/dataset_catalog.md) and
> [acquisition guidance](docs/dataset_acquisition.md).

## Repository structure

```text
.
├── .github/                 # Continuous-integration workflows
├── configs/                 # Versioned data, feature, motif, and model configurations
├── data_registry/           # Dataset cards, roles, checksums, and immutable split metadata
├── docs/                    # Research reports, methods, status, and phase landing pages
│   └── phases/              # GitHub-facing Phase 1–7 index
├── evaluation_registry/     # Frozen metrics, artifacts, hypotheses, and failure evidence
├── planning/                # Authoritative machine-readable P001–P200 ledger
├── research_registry/       # Literature evidence matrix and source-conflict audit
├── scripts/                 # Generators, freezing utilities, and fail-closed validators
├── src/cetra_aml/           # Typed data, evaluation, model, and schema packages
├── tests/                   # Offline CPU-compatible contract and regression tests
├── README.md
└── pyproject.toml
```

Local raw data, generated arrays, checkpoints, environments, caches, and third-party paper copies
are intentionally outside the publication surface.

## Reproducibility

Python 3.11 is the primary supported environment. CUDA is not required for the default tests.

```powershell
git clone https://github.com/abizer007/xgnn-rag-crypto-aml-capstone.git
cd xgnn-rag-crypto-aml-capstone
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[phase4,phase5,phase6,phase7,dev]"
```

Run the complete offline regression gate:

```powershell
.\.venv\Scripts\python.exe -m ruff format --check src tests scripts
.\.venv\Scripts\python.exe -m ruff check src tests scripts
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check
.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts\validate_phase3.py
.\.venv\Scripts\python.exe scripts\validate_phase4.py
.\.venv\Scripts\python.exe scripts\validate_phase5.py
.\.venv\Scripts\python.exe scripts\validate_phase6.py
.\.venv\Scripts\python.exe scripts\validate_phase7.py
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
```

On systems with GNU Make, `make all` runs the corresponding repository gate. Real-data commands
require lawfully obtained local inputs and are documented in
[`docs/dataset_acquisition.md`](docs/dataset_acquisition.md). Smoke model execution can be started
with `python -m cetra_aml.models train ... --profile smoke`; frozen canonical Phase 7 tests must
remain behind the documented test firewall.

## Experiment reproducibility

Each registered run records its configuration and feature fingerprints, dataset/split identifiers,
seed, environment, hardware, metrics, elapsed time, resource peaks, artifact paths, and failure
state. Frozen evidence is under [`evaluation_registry/`](evaluation_registry/). The artifact writers
validate before publication and fail closed on incomplete lineage.

## Development roadmap

The canonical backlog contains 200 tasks across 24 phases. The table is intentionally concise;
see the [generated master plan](docs/master_execution_plan.md) and
[`planning/master_work_breakdown.yaml`](planning/master_work_breakdown.yaml) for task-level detail.

| Phase | Tasks | Theme | Status |
|---:|---|---|---|
| 1 | P001–P005 | Research foundation and contracts | Complete |
| 2 | P006–P014 | Dataset integration | Mixed / documented blockers |
| 3 | P015–P019 | Leakage-safe graph pipeline | Complete |
| 4 | P020–P021 | Classical and hybrid baselines | Complete |
| 5 | P022–P025 | Static sparse GNN benchmark | Complete |
| 6 | P026–P028 | Causal temporal and contrastive learning | Complete |
| 7 | P029–P033 | CETRA-MoTIF candidate architecture | Complete |
| 8 | P034–P042 | Class imbalance and data scarcity | Next / planned |
| 9 | P043–P051 | Post-hoc graph explainability | Planned |
| 10 | P052–P059 | Joint explanatory graph masks | Planned |
| 11 | P060–P068 | Confidence and decision governance | Planned |
| 12 | P069–P078 | AML knowledge-corpus definition | Planned |
| 13 | P079–P083 | Corpus parsing and chunking | Planned |
| 14 | P084–P093 | Embedding and retrieval infrastructure | Planned |
| 15 | P094–P102 | Explanation-conditioned retrieval | Planned |
| 16 | P103–P108 | Retrieval evaluation | Planned |
| 17 | P109–P115 | Grounded LLM evaluation | Planned |
| 18 | P116–P126 | Report grounding and claim safety | Planned |
| 19 | P127–P137 | Full CETRA-AML integration | Planned |
| 20 | P138–P150 | Investigator platform | Planned |
| 21 | P151–P168 | Unified research evaluation | Planned |
| 22 | P169–P185 | Ablation and comparative studies | Planned |
| 23 | P186–P193 | Publication artifacts and delivery | Planned |
| 24 | P194–P200 | Final audits and release | Planned |

## Current limitations

- AMLSim is synthetic and is the only fully model-ready dataset.
- The local AMLSim example is not evidence of a newly executed, commit-pinned simulator release.
- Other datasets retain acquisition, licence, schema, scale, or label blockers.
- Phase 5–7 canonical evidence is single-seed; no confidence interval or significance study exists.
- Severe class imbalance causes negative-class transaction collapse at threshold 0.5.
- Phase 7 subgraph and typology heads show their own opposite/class-collapse failure modes.
- Explainability benchmarks, calibration, abstention, governance, RAG, LLM reporting, and the
  investigator dashboard are not implemented.
- No current output is validated for deployment or autonomous decision-making.

## Documentation and evidence

- [Documentation portal](docs/README.md)
- [Phase index](docs/phases/README.md)
- [Project status](docs/PROJECT_STATUS.md)
- [Phase 7 report](docs/phase_7_report.md)
- [CETRA-MoTIF architecture](docs/cetra_motif_architecture.md)
- [Dataset catalog](docs/dataset_catalog.md)
- [Evidence matrix](research_registry/evidence_matrix.yaml)
- [Experiment evidence](evaluation_registry/)
- [Master execution plan](docs/master_execution_plan.md)

Third-party literature PDFs are not distributed in the current repository tree. Citation metadata,
DOIs where verified, source references, and original evidence notes are retained in the
[evidence matrix](research_registry/evidence_matrix.yaml). Historical Git objects may still contain
earlier paper copies; any complete history purge is a separate, explicitly destructive operation.

## Responsible use

Model scores are investigative risk indicators. A suspicious motif or high model score is not
proof of money laundering, identity, intent, criminal conduct, or regulatory non-compliance.
Outputs must not independently determine criminal or legal conclusions. Human analyst review,
source verification, documented uncertainty, due process, privacy controls, and dataset licensing
obligations remain necessary.

## Citation

The project does not claim a published paper or DOI. Cite the software using
[`CITATION.cff`](CITATION.cff) or the following neutral entry:

```bibtex
@software{cetra_aml,
  author  = {{CETRA-AML Research Team}},
  title   = {CETRA-AML: Contrastive, Explainable, Temporal and Retrieval-Aligned Graph Learning for Cryptocurrency Anti-Money Laundering},
  version = {0.7.0},
  url     = {https://github.com/abizer007/xgnn-rag-crypto-aml-capstone}
}
```

## Licence

Repository software is provided under the [Apache License 2.0](LICENSE). Dataset, literature,
corpus, and third-party artefact licences apply separately and may impose additional restrictions.
