# CETRA-AML

**Explainable graph intelligence and evidence-grounded investigation support for cryptocurrency anti-money laundering research.**

> **Current checkpoint — Phase 21: `EVAL-PATH-2 — PARTIAL_PREDICTIVE_EVALUATION_COMPUTE_OR_DATA_BLOCKED`**
>
> 46 checksum-verified prediction/checkpoint pairs replayed; seven five-seed studies completed; five paired statistical comparisons; six missing-measurement robustness cells. Full scientific readiness is **false**. P160 (retrieval evaluation) and P161 (generated-report evaluation) remain dependency-blocked. See the [Phase 21 report](docs/phase_21_report.md) and [verification record](evaluation_registry/phase21_verification.json).

CETRA-AML is a reproducible research system for temporally robust, uncertainty-aware cryptocurrency AML analysis. It treats graph prediction, explanation, evidence retrieval, report generation, and investigator tooling as separate evidence gates so that an implemented component is never presented as scientifically validated by default.

## What exists now

The repository currently contains:

- typed Python contracts and versioned JSON schemas;
- dataset cards, provenance records, source audits, role registries, and immutable split metadata;
- leakage-safe graph, temporal, feature, motif, subgraph, and topology-free views;
- classical, neural, temporal, CETRA-MoTIF, CETRA-RARE, MDA-E, and MDA-F research candidates;
- calibration, abstention, escalation, and governance contracts from Phase 11;
- versioned knowledge-corpus, parsing, retrieval, grounded-report, and investigator-dashboard infrastructure;
- phase-specific validators, experiment records, firewalls, evidence manifests, and CPU-compatible tests;
- Phase 21 unified evaluation artifacts covering predictive metrics, temporal limits, bootstrap intervals, significance tests, robustness, resource receipts, and failure states.

These are research artifacts and contracts. They are not a deployed AML product, legal or sanctions decision system, or proof of criminal conduct.

## Current evidence snapshot

Phase 21 is the authoritative current checkpoint. Its headline evidence is:

- 46 eligible saved prediction/checkpoint pairs were replayed across Elliptic, Elliptic++, Ethereum Fraud, Elliptic2, and AMLSim views.
- Seven five-seed studies were completed: 28 new fits plus seven reused seed-42 artifacts. New neural runs mix historical CPU and CUDA execution, so the spread is not pure seed uncertainty.
- AP is the primary predictive metric; ROC-AUC, minority precision/recall/F1, MCC, Brier, ECE, prevalence, and positive counts are also recorded.
- Five paired statistical comparisons used frozen seed-42 predictions, grouped bootstrap intervals, 2,000 score permutations, and Holm correction.
- Six Ethereum missing-measurement robustness cells were evaluated with train-mean replacement and preserved parent bindings.
- Inductive, transfer, Bitcoin-to-Ethereum, full latency, human usefulness, demographic fairness, and complete RAG/report evaluation remain unavailable or not scientifically evaluable under the current evidence.
- The Phase 21 decision is deliberately partial. No Phase 22 execution is authorized by the evidence.

For exact metrics, artifact identifiers, limitations, and commands, use the [Phase 21 report](docs/phase_21_report.md), [verification](evaluation_registry/phase21_verification.json), and [current project status](PROJECT_STATUS.md).

## Research boundaries

CETRA-AML is designed around the following non-negotiable rules:

- Unknown labels are never silently mapped to benign.
- Test or validation statistics cannot influence training preprocessing.
- Normalization, imputation, feature selection, and semantic-neighbor views are fit only on permitted training data.
- Synthetic samples are generated only after splitting and only from permitted training anchors.
- Strict temporal protocols cannot access future nodes, edges, features, or statistics.
- Split indices are immutable, versioned, and checksum-tracked.
- Accuracy is not the primary model-selection metric for imbalanced AML tasks.
- Dataset presence is not licence approval, semantic validation, or scientific readiness.
- Model scores and feature attributions describe model behaviour; they do not establish causality, ownership, guilt, or legal status.

See the [responsible-use contract](docs/responsible_use.md), [leakage controls](docs/leakage_controls.md), [data protocol](docs/data_protocol.md), and [research contract](docs/research_contract.md).

## Architecture at a glance

```mermaid
flowchart TD
    A[Registered datasets and sources] --> B[Validation and provenance]
    B --> C[Immutable splits and leakage-safe views]
    C --> D[Features, graphs, temporal state and motifs]
    D --> E[Task-specific model candidates]
    E --> F[Evaluation, calibration and governance]
    F --> G[Evidence corpus and retrieval]
    G --> H[Grounded reports]
    H --> I[Investigator console]

    classDef implemented fill:#d9f2e6,stroke:#257a54,color:#163d2d;
    classDef partial fill:#fff1bf,stroke:#9a6b00,color:#4a3500;
    classDef gated fill:#f1f3f5,stroke:#7b8794,color:#3b4652,stroke-dasharray:5 5;
    class A,B,C,D,E,F implemented;
    class G partial;
    class H,I gated;
```

The solid path describes repository capabilities and registered evidence, not blanket scientific validation. Graph explanations remain evidence-gated because the current Elliptic2 topology controls do not support material real-topology value.

## Phase status

Status is derived from the authoritative machine-readable ledger in [`planning/master_work_breakdown.yaml`](planning/master_work_breakdown.yaml). The generated human-readable view is [`docs/master_execution_plan.md`](docs/master_execution_plan.md). The current Phase 21 coverage is:

| Ledger status | Tasks |
|---|---:|
| Complete | 99 |
| `PARTIAL` | 4 |
| `partial` | 44 |
| Planned | 53 |
| Total | 200 |

The major current boundary is:

- P151–P153 and P166–P168: completed with registered evidence.
- P154–P159 and P160–P165: partial or dependency-limited evaluation lanes.
- P160: retrieval evaluation is blocked by the missing frozen human relevance set and canonical retriever selection.
- P161: generated-report evaluation is blocked by the absence of real generated reports and human quality assessment.
- P169–P200: not executed.

See the [phase reports](docs/), especially the [Phase 20 handoff](docs/phase_20_report.md) and [Phase 21 handoff](docs/phase_21_report.md).

## Repository layout

```text
.
├── configs/                 # Versioned data, model, retrieval and dashboard configuration
├── data_registry/           # Dataset cards, roles, checksums and split metadata
├── docs/                    # Contracts, methods, phase reports and verification records
├── evaluation_registry/    # Metrics, hypotheses, firewalls, manifests and experiment evidence
├── knowledge_registry/     # Versioned source, corpus, query and case records
├── planning/               # Authoritative P001–P200 ledger
├── research_registry/      # Evidence matrix and explicit source-conflict audit
├── scripts/                # Generators, runners and fail-closed validators
├── src/cetra_aml/          # Typed implementation packages and schemas
└── tests/                  # Offline CPU-compatible contract and regression tests
```

Start with the [documentation hub](docs/README.md), [current status](PROJECT_STATUS.md), [results summary](docs/results_summary.md), and [generated master plan](docs/master_execution_plan.md).

## Reproduce the offline checks

Python 3.11 is the clean-clone baseline (`>=3.11,<3.13`). The default checks are designed to run offline and on CPU. Use the project’s existing environment or create a fresh one:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"
.\.venv\Scripts\python.exe -m pytest
```

Phase-specific validation is explicit. For the current checkpoint:

```powershell
.venv\Scripts\python.exe -m pytest tests/test_phase21.py -q
.venv\Scripts\python.exe scripts\validate_phase21.py --real-local
```

Reproducing real-data experiments additionally requires lawfully obtained, checksum-matching local data, splits, checkpoints, and prediction artifacts. Raw or proprietary data, large model artifacts, caches, and environments are intentionally excluded from version control. See [reproducibility](docs/reproducibility.md) and [data acquisition](docs/dataset_acquisition.md).

## Documentation map

- [Documentation hub](docs/README.md)
- [Current project status](PROJECT_STATUS.md)
- [Phase 21 report](docs/phase_21_report.md)
- [Phase 21 verification](evaluation_registry/phase21_verification.json)
- [Results summary](docs/results_summary.md)
- [Architecture and roadmap](docs/architecture_and_roadmap.md)
- [Dataset catalog](docs/dataset_catalog.md)
- [Research evidence matrix](research_registry/evidence_matrix.yaml)
- [Source audit and unresolved conflicts](research_registry/source_audit.yaml)
- [Generated master execution plan](docs/master_execution_plan.md)
- [Responsible-use contract](docs/responsible_use.md)

Historical phase handoffs remain in `docs/phase_*_report.md` and `docs/phase_*_verification.md`. They retain the conclusions and limitations that were valid at the time of each phase; the root status and Phase 21 report are authoritative for the current checkpoint.

## Provenance, citation and licence

The project makes no global novelty, state-of-the-art, deployment, cross-chain success, or universal graph-benefit claim. Paper-inspired adaptations and repository implementations are separated in the [evidence matrix](research_registry/evidence_matrix.yaml) and [source audit](research_registry/source_audit.yaml). Use [`CITATION.cff`](CITATION.cff) for a neutral software citation.

Repository software is provided under the [Apache License 2.0](LICENSE). Dataset, literature, corpus, and third-party artifact terms apply separately.
