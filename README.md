# CETRA-AML

**Contrastive, Explainable, Temporal and Retrieval-Aligned Graph Learning for Cryptocurrency Anti-Money Laundering**

CETRA-AML is an academic research system for studying cryptocurrency AML prediction under temporal shift, severe class imbalance, uncertain labels, and graph-dependent modeling choices. The repository combines dataset contracts, leakage-aware preparation, classical and graph models, CETRA-MoTIF, CETRA-RARE, CETRA-GUARD, explainability, evidence retrieval, and an investigator-facing dashboard. It separates implemented software from validated findings and incomplete research.

The broad capstone investigated an end-to-end evidence pipeline. The focused technical manuscript asks a narrower question on the Elliptic Bitcoin transaction graph: **when does message passing add predictive value beyond node-local features, and how does that answer change over time?**

> **Permanent scientific qualification**
>
> The final Elliptic assessment is classified as `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`. Earlier phases had already observed information from the later evaluation period. Freezing 31 models and their protocol prevented further selection against that period, but it cannot recreate a prospectively untouched test set. The results are therefore reproducible retrospective evidence, not pristine prospective confirmation.

## Key verified findings

The final assessment contains 31 frozen model runs across seven model families, five matched seeds for each neural family, 8,841 labeled transactions, 408 illicit positives, and native Elliptic steps 42–49. Metrics were independently recomputed from preserved predictions with no retraining or inference.

| Model | Mean assessment AP |
|---|---:|
| Histogram Gradient Boosting | 0.536940 |
| Feature-only MLP | 0.512858 |
| GCN — no edge | 0.502709 |
| GCN — real edges | 0.372351 |
| GCN — shuffled edges | 0.158399 |
| GraphSAGE — no edge | 0.489940 |
| GraphSAGE — real edges | 0.504007 |

AP is average precision. Neural values are means over the five registered seeds; HGB is one deterministic fit.

The paired topology effects resolve two different questions:

- **Net message-passing utility:** GCN real minus no-edge is **−0.130358 AP**; neighbor aggregation is harmful for this matched GCN setting.
- **Topology-information value:** GCN real minus shuffled is **+0.213953 AP**; genuine connectivity is substantially better than the registered degree-and-time-controlled shuffle.
- **Architecture dependence:** GraphSAGE real minus no-edge is **+0.014068 AP** and positive in all five assessment seeds, reversing its negative development direction.

These observations are not contradictory. Real edge identity can be informative while a particular aggregation operator still performs worse than a node-local version. HGB is strongest in pooled AP, but model rankings vary across time; real-edge GCN ranks first at step 43 and real-edge GraphSAGE ranks first at steps 48 and 49. Step prevalence ranges from 0.281% to 11.765%, and some steps contain only two or five positives.

![Development and assessment AP by model family](publication/phase25h/figures/development_to_assessment_ap.svg)

Detailed evidence: [research results](docs/research/RESEARCH_RESULTS.md), [independent verification](docs/phase25/phase25h_post_assessment_verification.md), [paired effects](publication/phase25h/paired_topology_analysis.md), and [temporal analysis](publication/phase25h/temporal_analysis.md).

## System architecture

```mermaid
flowchart LR
    A[Versioned sources and dataset registry] --> B[Dataset-specific adapters]
    B --> C[Leakage checks and immutable splits]
    C --> D[Tabular, graph, temporal and motif views]
    D --> E1[Feature baselines]
    D --> E2[GCN / GraphSAGE / temporal models]
    D --> E3[CETRA-MoTIF / CETRA-RARE / CETRA-GUARD]
    E1 --> F[Evaluation and evidence registries]
    E2 --> F
    E3 --> F
    F --> G[Feature and bounded graph explanations]
    F --> H[Versioned retrieval corpus]
    G --> I[Investigator dashboard]
    H --> I

    classDef implemented fill:#d9f2e6,stroke:#257a54,color:#163d2d;
    classDef partial fill:#fff1bf,stroke:#9a6b00,color:#4a3500;
    class A,B,C,D,E1,E2,E3,F implemented;
    class G,H,I partial;
```

The diagram shows repository relationships, not a fully validated production workflow. Retrieval has structural provenance but no completed human relevance set; real report generation produced no usable reports; dashboard scientific-result binding is partial and read-only. See the [current architecture](docs/architecture/SYSTEM_OVERVIEW.md).

## Research components

| Component | What is implemented | Evidence boundary |
|---|---|---|
| **CETRA-MoTIF** | Motif-Temporal Interaction Fusion with causal event, local-subgraph, motif-role, and relation channels plus gated fusion and auxiliary heads | Corrected five-seed AMLSim development experiments; synthetic, validation-only evidence |
| **CETRA-RARE** | Rare-Event Adaptive Reweighting and Ranking Enhancement using rarity-aware focal terms, bounded hard negatives, ranking preservation, and optional separation | Original five-seed comparison completed; extended matched comparison remains inconclusive |
| **CETRA-GUARD** | Feature-anchored, bounded graph correction with cross-fitted reliability gating and exact feature fallback | Development evidence did not show reliable topology benefit or superiority over the feature expert |
| **Graph learning** | GCN, GraphSAGE, temporal candidates, real/no-edge/shuffled controls, causal graph visibility | Final focused evidence is Elliptic-only and architecture-dependent |
| **Explainability** | TreeSHAP feature evidence and bounded GraphSAGE occlusion/sensitivity diagnostics | Anonymous features and weak per-case deletion advantage limit semantic/fidelity claims |
| **Retrieval and RAG** | Versioned corpus, structured/semantic retrieval, source/chunk lineage, citation controls, report schemas | No completed human qrels and zero real generated reports; semantic grounding remains blocked |
| **Investigator dashboard** | Loopback-only Streamlit UI for saved cases, risk, graph/timeline, evidence, feedback, export, and scientific-status sidecars | No authentication, real-time monitoring, autonomous investigation, or completed usability study |

Read the [component guide](docs/components/CETRA_COMPONENTS.md) and [dashboard guide](docs/components/INVESTIGATOR_DASHBOARD.md) for implementation details and limitations.

## Dataset scope

The project registers 11 datasets because prediction units and research roles differ. Registration does not mean acquisition, preparation, redistribution permission, experimental use, or scientific validation.

| Dataset | Prediction unit / role | Current repository status |
|---|---|---|
| Elliptic | Bitcoin transaction node; primary chronological benchmark | Acquired, checksum-verified, prepared, experimentally used; final focused assessment |
| Elliptic++ | Bitcoin transaction/address/entity views | Transaction view ready and used in supporting evaluation; other views remain incomplete |
| Elliptic2 | Labeled Bitcoin cluster subgraph | Full five-table acquisition; subgraph-ready; large-scale feature engineering remains bounded |
| AMLSim | Synthetic account/transaction graph | Example prepared; used for controlled MoTIF/RARE studies; not real-world AML evidence |
| IBM AML Synthetic | Synthetic bank-account transactions | Six variants acquired and profiled; preparation and immutable splits incomplete |
| Ethereum Fraud | Ethereum account row | Prepared after duplicate/conflict quarantine; used for account-level modeling and TreeSHAP |
| AMLworld | Expected synthetic transaction graph | Access, schema, and licence blocked/unverified |
| IEEE-CIS Fraud Detection | Card-not-present transaction row | Only submission template present; required training tables unavailable |
| PaySim | Synthetic mobile-money transaction | Raw file present; preparation incomplete and dataset terms pending |
| YelpChi | Review-node fraud graph | Acquired and technically model-ready; cross-domain robustness role only |
| Amazon Fraud Graph | User-node review graph | Acquired and technically model-ready; cross-domain robustness role only |

The final paper focuses on Elliptic because the other datasets use incompatible targets, graph semantics, temporal support, and licensing conditions. See the [dataset guide](docs/research/DATASET_GUIDE.md) and [machine-readable registry](data_registry/datasets.yaml).

## Other completed and incomplete research

- Corrected CETRA-MoTIF development experiments completed 35 successful runs. The full model mean validation AP was 0.667736 on the controlled AMLSim split; component effects varied and do not establish cross-dataset superiority.
- The original matched CETRA-RARE study reached mean validation AP 0.727044 versus 0.667736 for inverse-frequency BCE, positive in all five matched seeds. Its extended five-run comparison remains pending and must not be presented as confirmed superiority.
- Bounded graph explanation used 20 GraphSAGE validation cases. Mean deletion advantage over a same-size random baseline was 0.013947, but it was positive in only 2/20 cases.
- Retrieval executed 228 method/query records over 48 queries with complete structural citation lineage. Human relevance metrics remain unavailable because the judgment set is incomplete.
- Six canonical report cases produced zero real reports; local generation was resource-blocked and API execution lacked authorized credentials/rights.

These results span different tasks and datasets. They are not one leaderboard. The [project evolution](docs/PROJECT_EVOLUTION.md) records objectives, corrections, evidence, and remaining limitations by milestone.

## Publications and project artifacts

- **Focused technical manuscript — author review required:** [PDF](paper/springer_final/CETRA_AML_Research_Paper.pdf), [LaTeX source](paper/springer_final/source/sn-article.tex), [reproduction notes](paper/springer_final/REPRODUCE.md). It is technically compiled but not submitted, accepted, or published.
- **Broad capstone report:** [Markdown report](capstone_report/report.md) and [LaTeX source](capstone_report/report.tex). University-submission DOCX/PDF files are intentionally excluded from the public release because they contain student identifiers and unresolved signature/approval fields.
- **Presentation:** [slide source](presentation/final_presentation.md) and tracked presentation assets.
- **Literature evidence:** [evidence matrix](research_registry/evidence_matrix.yaml) and [source audit](research_registry/source_audit.yaml). No separate, verified literature-review manuscript was located; the evidence audits must not be described as a submitted review paper.

Publication status and contents are summarized in [docs/publications/README.md](docs/publications/README.md).

## Installation

Python 3.11 is the supported clean-clone baseline (`>=3.11,<3.13`). The default test suite is designed for CPU/offline execution.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev,ml,graph]"
```

Optional interfaces:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dashboard,rag,knowledge]"
```

Raw data, private predictions, checkpoints, vector indexes, and restricted source PDFs are not distributed. Follow the [dataset acquisition guide](docs/dataset_acquisition.md) and verify local checksums before real-data execution.

## Validation and exploration

```powershell
# Repository quality gates
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest -q

# Required registries and generated plan
.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_dataset_cards.py
.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check

# CPU smoke
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
```

The independent Phase 25H verifier is read-only with respect to training/inference, but it requires the lawfully preserved, checksum-matching assessment bundle:

```powershell
.\.venv\Scripts\python.exe scripts\verify_phase25h_post_assessment.py --no-write
```

Without those local artifacts, numerical reproduction is correctly `UNAVAILABLE`; do not substitute synthetic data. See the [reproducibility guide](docs/research/REPRODUCIBILITY.md).

## Investigator dashboard

Validate fixture packages without starting a server:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --validate
```

Launch the local, loopback-only dashboard:

```powershell
.\.venv\Scripts\python.exe scripts\run_phase20_dashboard.py --fixture --serve
```

The dashboard displays saved research artifacts. It does not connect to a live blockchain, make legal determinations, or autonomously investigate cases.

## Repository structure

```text
.
├── configs/                 # Versioned dataset, model, evaluation and UI configuration
├── data_registry/           # Eleven dataset records, cards, checksums and split metadata
├── docs/                    # Contracts, research guides, phase reports and release records
├── evaluation_registry/     # Hypotheses, metrics, firewalls and checksum-bound evidence
├── knowledge_registry/      # Versioned corpus, source, query and case metadata
├── paper/                   # Historical manuscript plus focused Springer-format package
├── publication/             # Public tables, figures and scientific summaries
├── planning/                # Authoritative P001–P200 YAML ledger
├── research_registry/       # Evidence matrix and explicit source-conflict audit
├── scripts/                 # Generators, runners and fail-closed validators
├── src/cetra_aml/           # Typed implementation and versioned schemas
└── tests/                   # Offline CPU-compatible contract and regression tests
```

The immutable canonical ledger covers P001–P200 with 117 `complete`, 4 `PARTIAL`, 58 `partial`, and 21 `planned` entries. Phase 25 is a later corrective/publication program outside that original 200-task numbering; it does not rewrite historical task states.

## Limitations and responsible use

- One Bitcoin graph, one contiguous retrospective interval, and five neural initialization seeds limit generalization.
- Historical exposure prevents a pristine confirmatory interpretation.
- The shuffled GCN control can introduce artificial self-edges.
- Dataset access and redistribution rights remain dataset-specific and sometimes pending.
- Anonymous features limit semantic explanation; occlusion is model sensitivity, not causality.
- Retrieval lacks complete human relevance judgments; report generation lacks real outputs and human quality evaluation.
- The dashboard is a local research interface, not a production AML platform.
- Predictions and explanations are not proof of ownership, intent, criminal conduct, sanctions status, or legal liability.

Independent replication on new graphs, prospective periods, stronger topology controls, human retrieval/report evaluation, and operational false-positive-cost studies remain future work. Read the [responsible-use contract](docs/responsible_use.md).

## Citation and licence

Use [CITATION.cff](CITATION.cff) for the current neutral software citation. Human manuscript authorship and submission metadata remain pending approval. Repository software is licensed under [Apache License 2.0](LICENSE); datasets, literature, Springer assets, institutional material, and other third-party artifacts retain their own terms.

For a concise navigation index, start at the [documentation hub](docs/README.md).
