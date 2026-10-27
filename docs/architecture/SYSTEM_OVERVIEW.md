# System overview

## Design principle

CETRA-AML keeps data, prediction, explanation, evidence retrieval, report generation, and investigator presentation as separate artifact contracts. A downstream interface may display a capability as unavailable; it must not invent the missing result.

```mermaid
flowchart TD
    R[Source audit + dataset registry] --> A[Dataset-specific adapters]
    A --> P[Training-fitted preprocessing]
    P --> S[Immutable task-specific splits]
    S --> V1[Node-local feature view]
    S --> V2[Causal graph and temporal views]
    S --> V3[Motif and subgraph views]
    V1 --> M1[Classical + MLP baselines]
    V2 --> M2[GCN + GraphSAGE + temporal models]
    V3 --> M3[CETRA-MoTIF + CETRA-RARE]
    M1 --> G[CETRA-GUARD controls]
    M2 --> G
    M1 --> E[Metrics + calibration + evidence registry]
    M2 --> E
    M3 --> E
    G --> E
    E --> X[Feature and bounded graph sensitivity]
    E --> K[Versioned AML knowledge corpus]
    K --> Q[Structured + semantic retrieval]
    X --> D[Investigator dashboard]
    Q --> D
```

## Implemented paths

- Eleven dataset adapters and cards preserve task-specific prediction units and source status.
- Preprocessing, imputation, normalization, feature selection, semantic-neighbor views, and synthetic sampling are bound to permitted training evidence.
- Graph construction supports real, literal no-edge, and registered shuffled interventions.
- Classical, MLP, GCN, GraphSAGE, temporal, motif-aware, rare-event, and guarded model candidates exist with versioned configuration.
- Evaluation records capture seed, configuration, dataset/split identity, environment, metrics, runtime, artifacts, and failure state.
- TreeSHAP and bounded graph occlusion produce model-behavior evidence under explicit limits.
- Retrieval records preserve source/chunk identity and structural citation provenance.
- A local Streamlit dashboard presents saved packages and read-only scientific-status sidecars.

## Partial or blocked connections

- Retrieval has no complete human relevance set, so MRR, nDCG, recall, and precision are unavailable.
- Real report generation produced zero usable reports; semantic grounding and report-quality evaluation remain blocked.
- Dashboard result integration is read-only and not bound to every saved Phase 19 case.
- Human usability, operational workload, investigation capacity, and production security are not validated.
- No real-time blockchain ingestion or autonomous decision loop exists.

## Scientific evidence flow

The final Elliptic study uses a narrower path:

```mermaid
flowchart LR
    E[Elliptic raw tables] --> C[Checksum + schema checks]
    C --> T[Steps 1–34 train]
    C --> V[Steps 35–41 validation]
    C --> A[Steps 42–49 frozen retrospective assessment]
    T --> F[93 source-local features]
    T --> G[Causal directed graph]
    F --> H[HGB / MLP]
    F --> N[No-edge controls]
    G --> R[Real-edge GCN / GraphSAGE]
    G --> S[Registered shuffled GCN]
    H --> P[Preserved predictions]
    N --> P
    R --> P
    S --> P
    P --> I[Independent metric recomputation]
    I --> U[Public tables, figures and manuscript]
```

Historical test exposure is disclosed at the assessment node. The freeze prevents later selection but does not erase that history.

## Primary implementation locations

- Data: `src/cetra_aml/data/`, `data_registry/`, `configs/data/`
- Models: `src/cetra_aml/models/`, `configs/models/`
- Evaluation: `src/cetra_aml/evaluation/`, `evaluation_registry/`
- Explainability: `src/cetra_aml/explainability/` and Phase 25D/E evidence
- Knowledge/retrieval: `src/cetra_aml/knowledge/`, `knowledge_registry/`
- Dashboard: `src/cetra_aml/dashboard/`, `dashboard/streamlit_app.py`
- Schemas: `src/cetra_aml/schemas/`
- Reproducibility and validators: `scripts/` and `tests/`

## Boundaries

Architecture diagrams describe software and artifact relationships. They do not imply that every box has completed scientific validation, that datasets share labels, or that a production AML system is deployed.
