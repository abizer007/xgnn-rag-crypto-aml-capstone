# CETRA-AML Architecture and Research Roadmap

> **Historical snapshot:** This page records the Phase 9A-era roadmap and is retained for provenance. It is not the current implementation status. Use the [current system overview](architecture/SYSTEM_OVERVIEW.md), [project status](../PROJECT_STATUS.md), and [project evolution](PROJECT_EVOLUTION.md) for the Phase 25 release state.

## Current implemented architecture

```mermaid
flowchart LR
    R[Versioned registries and schemas] --> D[Dataset adapters and validation]
    D --> S[Immutable splits and leakage audits]
    S --> F[Feature, graph, temporal and motif views]
    F --> M[Classical / MLP / static GNN / temporal candidates]
    M --> E[Frozen metrics, firewalls and artifact lineage]
    E --> X[Phase 9A feature-level TreeSHAP]

    classDef current fill:#d9f2e6,stroke:#257a54,color:#163d2d;
    class R,D,S,F,M,E current;
    classDef partial fill:#fff1bf,stroke:#9a6b00,color:#4a3500;
    class X partial;
```

The implementation preserves task-specific prediction units: AMLSim transactions and alert
subgraphs, Elliptic transaction nodes, Ethereum account rows, and Elliptic2 connected-component
subgraphs are not interchangeable. Preprocessing is fitted only on permitted training data;
temporal state follows registered causal cutoffs; split and model fingerprints remain immutable.

Phase 9A consumes a frozen MDA-D Ethereum HGB, verifies exact prediction parity, constructs a
deterministic 512-account train-only background, and emits privacy-preserving probability-space
TreeSHAP evidence. It does not add a graph explainer or downstream investigator product.

## Planned end-to-end direction

```mermaid
flowchart TD
    A[Blockchain / AML datasets] --> B[Validation and leakage-safe preparation]
    B --> C[Graph + temporal + motif representation]
    C --> D[Detection models]
    D --> E[Risk prediction]
    E --> F[Post-hoc / intrinsic explanation]
    F --> G[Calibration + uncertainty + abstention]
    G --> H[AML evidence retrieval]
    H --> I[Grounded report with citation controls]
    I --> J[Investigator dashboard and feedback]
    J --> K[Unified evaluation and audits]

    classDef implemented fill:#d9f2e6,stroke:#257a54,color:#163d2d;
    classDef partial fill:#fff1bf,stroke:#9a6b00,color:#4a3500;
    classDef planned fill:#f1f3f5,stroke:#7b8794,color:#3b4652,stroke-dasharray:5 5;
    class A,B,C,D,E implemented;
    class F partial;
    class G,H,I,J,K planned;
```

Future interfaces are contracts, not claims of current implementation:

- **Detection → explanation:** frozen model, task, split, feature order, prediction, and lineage.
- **Explanation → governance:** non-causal feature/subgraph evidence plus stability and uncertainty.
- **Governance → retrieval:** calibrated/abstained decision context and privacy-safe query features.
- **Retrieval → report:** versioned AML evidence with source, jurisdiction, date, and citation lineage.
- **Report → UI:** bounded claims, uncertainty, analyst controls, and auditable human feedback.

## 24-phase map

| Phase | Tasks | Purpose | State | Evidence |
|---:|---|---|---|---|
| 1 | P001–P005 | Research foundation and contracts | ✅ Complete | [Research contract](research_contract.md) |
| 2 | P006–P014 | Dataset integration and readiness | 🟡 Partial / Evidence-Gated | [Phase 2](phase_2_report.md) |
| 3 | P015–P019 | Graph/split pipeline, causal features, motifs | ✅ Complete | [Phase 3](phase_3_report.md) |
| 4 | P020–P021 | Classical, MLP, and hybrid baselines | ✅ Complete | [Phase 4](phase_4_report.md) |
| 5 | P022–P025 | Static sparse GNNs | ✅ Complete | [Phase 5](phase_5_report.md) |
| 6 | P026–P028 | Temporal models and contrastive learning | ✅ Complete | [Phase 6](phase_6_report.md) |
| 7 | P029–P033 | CETRA-MoTIF | ✅ Complete | [Phase 7](phase_7_report.md) |
| 8 | P034–P042 | CETRA-RARE and scarcity controls | ✅ Complete | [Phase 8](phase_8_report.md) |
| 9 | P043–P051 | Post-hoc explanations | 🟡 Partial / Evidence-Gated | [Phase 9A](phase_9a_report.md) |
| 10 | P052–P059 | Intrinsic masks and explanation evaluation | ⏳ Planned | [Plan](master_execution_plan.md#phase-10) |
| 11 | P060–P068 | Calibration and decision governance | ⏳ Planned | [Plan](master_execution_plan.md#phase-11) |
| 12 | P069–P078 | AML corpus | ⏳ Planned | [Plan](master_execution_plan.md#phase-12) |
| 13 | P079–P083 | Corpus processing | ⏳ Planned | [Plan](master_execution_plan.md#phase-13) |
| 14 | P084–P093 | Retrieval infrastructure | ⏳ Planned | [Plan](master_execution_plan.md#phase-14) |
| 15 | P094–P102 | Explanation-conditioned retrieval | ⏳ Planned | [Plan](master_execution_plan.md#phase-15) |
| 16 | P103–P108 | Retrieval evaluation | ⏳ Planned | [Plan](master_execution_plan.md#phase-16) |
| 17 | P109–P115 | Grounded LLM/report evaluation | ⏳ Planned | [Plan](master_execution_plan.md#phase-17) |
| 18 | P116–P126 | Hallucination and report controls | ⏳ Planned | [Plan](master_execution_plan.md#phase-18) |
| 19 | P127–P137 | Full CETRA-AML integration | ⏳ Planned | [Plan](master_execution_plan.md#phase-19) |
| 20 | P138–P150 | Investigator platform | ⏳ Planned | [Plan](master_execution_plan.md#phase-20) |
| 21 | P151–P168 | Unified research evaluation | ⏳ Planned | [Plan](master_execution_plan.md#phase-21) |
| 22 | P169–P185 | Ablations and comparisons | ⏳ Planned | [Plan](master_execution_plan.md#phase-22) |
| 23 | P186–P193 | Publication and reproduction assets | ⏳ Planned | [Plan](master_execution_plan.md#phase-23) |
| 24 | P194–P200 | Final audits, paper, report, presentation, demo | ⏳ Planned | [Plan](master_execution_plan.md#phase-24) |

## Evidence-gated progression

The next step is MDA-E, not automatic implementation of a technically available graph explainer.
MDA-E must activate Elliptic2's 43 native background-node fields and 95 native background-edge
fields, provide a disk-backed background index and deterministic bounded one-hop context, and run
matched feature, no-edge, and shuffled-topology utility controls. A supported predictor is a
prerequisite for Phase 9B graph explanation evidence.

Phase 10 and later boxes remain planned. In particular, there is no intrinsic explanation mask,
calibration/abstention layer, AML retrieval corpus or index, report generator, or investigator UI.
