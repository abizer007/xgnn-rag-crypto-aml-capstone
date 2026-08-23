# CETRA-AML

**Explainable Graph Intelligence and Evidence-Grounded Investigation Support for Cryptocurrency Anti-Money Laundering**

> **Current checkpoint: Phase 9A — Feature-Level Explainability / Partial, Evidence-Gated**<br>
> **Ledger:** 40 complete · 4 partial · 156 planned · P001–P200 represented exactly once<br>
> **Supported explainee:** `mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa`<br>
> **Current decision:** `XAI-PATH-2 — SHORTCUT-DOMINATED`<br>
> **Next evidence gate:** MDA-E must establish useful Elliptic2 native-feature and bounded-context graph evidence before graph explainers proceed.

CETRA-AML is a research software program for temporally robust, uncertainty-aware cryptocurrency
anti-money-laundering (AML) analysis. Cryptocurrency transactions form evolving networks rather
than independent rows: laundering behavior may depend on counterparties, ordering, recurring
motifs, and subgraph context. The same setting brings severe class imbalance, label ambiguity,
temporal leakage risk, scalability constraints, and a need to explain model behavior without
turning a score into a legal conclusion.

The implemented repository currently covers research contracts, dataset adapters and readiness
registries, immutable splits, leakage-safe graph and temporal features, classical and neural
baselines, static and temporal GNN experiments, the CETRA-MoTIF and CETRA-RARE research candidates,
multi-dataset activation studies, and reproducible feature-level TreeSHAP evidence for one frozen
Ethereum account classifier. The longer-term direction adds graph explanation, calibration and
abstention governance, AML evidence retrieval, grounded report generation, and an investigator
interface. Those later capabilities are planned—not present system functionality.

## Research problem

Tabular AML classifiers can miss relational and time-dependent behavior. Graph models can represent
that structure, but they also introduce difficult questions: which topology was visible at a
prediction time, whether graph context contributes beyond strong source features, how rare positives
are handled, whether explanations are stable and faithful, and how an investigator can use a result
without overclaiming causality or guilt. CETRA-AML treats these as reproducible research gates rather
than assuming that a technically implementable architecture is scientifically supported.

## Research objectives

| Objective | Current position |
|---|---|
| Leakage-safe graph and temporal AML modeling | Implemented and experimentally exercised on registered benchmarks |
| Minority-class and rare-event learning | Implemented through Phase 8; threshold collapse remains unresolved |
| Motif, relation, subgraph, and typology modeling | Implemented in CETRA-MoTIF with mixed single-seed evidence |
| Static, temporal, tabular, and cross-dataset benchmarking | Implemented through MDA-D, with task-specific boundaries |
| Feature-level explainability | Implemented for the frozen Ethereum HGB through Phase 9A |
| Graph/node/edge/subgraph explainability | Evidence-gated; no canonical graph explanation exists |
| Confidence calibration and abstention governance | Planned |
| Versioned AML corpus and explanation-conditioned retrieval | Planned |
| Grounded reports, hallucination controls, and analyst interface | Planned |
| Multi-seed, cross-dataset, statistical, and publication evaluation | Planned |

## End-to-end architecture

```mermaid
flowchart TD
    A[Blockchain and AML datasets] --> B[Validation and leakage-safe preparation]
    B --> C[Graph, temporal, feature and motif representations]
    C --> D[Classical, neural and graph detection models]
    D --> E[Research risk prediction]
    E --> F[Phase 9A feature-level explanation]
    F -. evidence gate .-> G[Graph / node / edge / subgraph explanation]
    G -. planned .-> H[Calibration, abstention and decision governance]
    H -. planned .-> I[Versioned AML evidence retrieval]
    I -. planned .-> J[Grounded investigation report]
    J -. planned .-> K[Investigator dashboard]

    classDef current fill:#d9f2e6,stroke:#257a54,color:#163d2d;
    classDef partial fill:#fff1bf,stroke:#9a6b00,color:#4a3500;
    classDef future fill:#f1f3f5,stroke:#7b8794,color:#3b4652,stroke-dasharray:5 5;
    class A,B,C,D,E current;
    class F partial;
    class G,H,I,J,K future;
```

The solid green path is implemented. Phase 9A is the current yellow checkpoint. Dashed boxes are
future research and must not be read as completed product capabilities. See the
[architecture and roadmap](docs/architecture_and_roadmap.md) for interface and gate details.

## Current capabilities and boundary

The repository can validate versioned research/data contracts, prepare supported local views,
build immutable splits and graph artifacts, run registered model suites, freeze schema-valid
evidence, and reproduce the current feature-explanation checks. Phase 9A explains the exact frozen
Ethereum histogram-gradient-boosting classifier using interventional TreeSHAP in probability space.
All 703 test accounts were explained; committed detailed cases use hashed identifiers.

Phase 9 is nevertheless **partial**. No graph, attention, node, edge, or subgraph explanation has
been canonically executed. There is no Phase 10 intrinsic mask, calibrated probability layer,
uncertainty/abstention policy, retrieval index, AML knowledge base, generated investigation report,
dashboard, regulator validation, or deployment claim.

## Phase-by-phase progress

### Phase 1 — research foundation

P001–P005 established the research and non-goal contracts, repository structure, reproducible
environment, dataset strategy, evidence matrix, and experiment/artifact registry. This historical
contract phase did not claim real dataset integration, trained models, retrieval, reports, or a
dashboard.

### Phase 2 — dataset integration

The project implemented a unified, capability-aware adapter architecture for 11 logical datasets,
with provenance, schema/integrity checks, cards, bounded inspection, and fail-closed validation.
Later multi-dataset work legitimately improved some technical readiness states, but licensing,
scale, access, and semantic blockers remain. Adapter presence and local files do not by themselves
mean a dataset is scientifically model-ready or redistributable.

### Phase 3 — graph, split, feature, and motif pipeline

Immutable random, temporal, subgraph-disjoint, and typology-held-out split metadata is versioned and
checksum-tracked. The AMLSim prepared view contains 1,323,234 synthetic transactions, 10,000
accounts, 391 source-defined alert subgraphs, and 1,719 source-defined alert-linked transactions.
Graph construction, causal temporal features, leakage controls, and a 20-definition motif library
were implemented. AMLSim alert membership is synthetic source evidence, not independently
adjudicated criminal conduct.

### Phase 4 — classical, MLP, and hybrid baselines

Phase 4 implemented train-only preprocessing, classical models, MLP feature views, hybrid
baselines, readiness contracts, and bounded smoke evidence. Its smoke-subset results establish
functionality and are not promoted into final model rankings.

### Phase 5 — static sparse GNNs

GCN, GraphSAGE, GAT, GIN, and Skip-GCN were evaluated under common sparse AMLSim contracts across
random and temporal splits. These are canonical single-seed baseline runs, not final comparative
or statistical conclusions.

### Phase 6 — causal temporal models

Phase 6 added a predict-before-update temporal GNN, bounded-history transformer, causal Haar-wavelet
model, and contrastive temporal pretraining. The temporal GNN reached PR-AUC `0.039350` and ROC-AUC
`0.965618`, yet predicted no illicit transactions at threshold 0.5. Ranking quality and operating
decision quality therefore diverged.

### Phase 7 — CETRA-MoTIF

CETRA-MoTIF is a repository research candidate combining bounded subgraphs, causal temporal state,
motif roles, heterogeneous relation channels, transaction/subgraph/typology heads, camouflage
consistency, a test firewall, and held-out typology stress. Its temporal AMLSim transaction PR-AUC
was `0.333865` (ROC-AUC `0.974215`) in one seed, while precision, recall, and F1 at threshold 0.5
remained zero. Component findings were mixed; this is ranking improvement over the frozen Phase 6
reference, not proof of superiority.

### Phase 8 — CETRA-RARE

Phase 8 compared weighted BCE, inverse-frequency BCE, effective-number BCE, focal and asymmetric
focal losses, SMOTE, SMOTE-Tomek, graph-aware adapted oversampling, bounded causal augmentation,
and CETRA-RARE. CETRA-RARE reached temporal PR-AUC `0.489978` and ROC-AUC `0.968111`, but again
predicted zero positives at threshold 0.5. Real LLM-guided synthesis remained
`EXECUTION_BLOCKED_NO_PROVIDER`; deterministic compiler fixtures are not real LLM-generated
training evidence.

### Multi-Dataset Activation (MDA-A through MDA-D)

The MDA studies activated and audited additional real-local views without rewriting historical
phase reports. MDA-B tested portability on Elliptic, MDA-C used forward-only graph-utility controls,
and MDA-D separated Ethereum account classification from Elliptic2 subgraph classification. The
Ethereum tabular HGB performs strongly on its source-constructed benchmark. Elliptic2 topology
evidence is weak with native background attributes still inactive. The former does not validate a
GNN-based AML architecture, and the latter does not justify graph explainer execution.

### Phase 9A — SHAP / TreeSHAP

Phase 9A completed P046 and P050 only. Exact prediction parity was reproduced for the frozen
Ethereum HGB, and interventional TreeSHAP generated stable probability-space feature explanations
for all 703 test accounts. No direct label proxy was identified, but the top three correlated
transaction features account for 55.31% of attribution mass and nearly reproduce full validation
performance. The supported interpretation is strong low-dimensional benchmark concentration with
substantial correlated redundancy—not proven leakage, not proof of leakage absence, and not general
Ethereum AML capability. See the [Phase 9A report](docs/phase_9a_report.md).

## Key experimental results

Results below are separated by dataset and prediction unit. PR-AUC values from different tables
are not a common leaderboard.

### AMLSim synthetic transaction-risk progression

| Stage | Model | Split | PR-AUC | ROC-AUC | F1 @ 0.5 | Evidence scope |
|---|---|---|---:|---:|---:|---|
| Phase 6 | Temporal GNN | Temporal | 0.039350 | 0.965618 | 0.000000 | Single-seed frozen AMLSim reference |
| Phase 7 | CETRA-MoTIF | Temporal | 0.333865 | 0.974215 | 0.000000 | Single-seed candidate result |
| Phase 8 | CETRA-RARE | Temporal | 0.489978 | 0.968111 | 0.000000 | Single-seed imbalance benchmark |

All three rows use a fixed 0.5 threshold and predicted zero positives on their temporal test
evidence. AMLSim is synthetic; these values do not establish real-world AML performance.

### Ethereum account-level frozen explainee

| Model / task | Test rows | PR-AUC | ROC-AUC | Precision | Recall | F1 | Confusion matrix |
|---|---:|---:|---:|---:|---:|---:|---|
| Frozen HGB / source-labelled Ethereum accounts | 703 | 0.997612 | 0.997894 | 0.984709 | 0.981707 | 0.983206 | TN 370 · FP 5 · FN 6 · TP 322 |

This is a source-constructed tabular benchmark with quarantined source conflicts and partly
unverified feature semantics. It is not a general Ethereum AML or guilt-detection result.

### Elliptic2 connected-component subgraph evidence

| Model | Test PR-AUC | Test ROC-AUC | Evidence boundary |
|---|---:|---:|---|
| Summary HGB | 0.025740 | 0.547731 | Structural/core summaries only |
| DeepSets (no edges) | 0.026651 | 0.559192 | Permutation-invariant core-node baseline |
| GraphSAGE subgraph | 0.027617 | 0.553965 | Core topology, single seed |
| Boundary GIN | 0.027494 | 0.553827 | Core topology, single seed |

Validation graph controls produced real/no-edge/shuffled PR-AUC `0.027245` / `0.026810` /
`0.025891`; the registered conclusion is `SUBGRAPH_TOPOLOGY_VALUE_NOT_SUPPORTED`.

### Phase 9A feature explanations

| Item | Frozen value |
|---|---|
| Explainee | `mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa` |
| Method | Interventional TreeSHAP, probability space, 512 train-only background accounts |
| Prediction parity | Exact; maximum probability difference `0.0` |
| Accounts explained | 703 (322 TP, 370 TN, 5 FP, 6 FN) |
| Maximum / mean reconstruction error | `0.000830564` / `0.000001185` at tolerance `0.01`; 0 violations |
| Background stability | Kendall's W `0.992778`; mean pairwise Spearman `0.992398` |
| Top-3 attribution mass | `55.31%` |
| Canonical CPU runtime | `6.127968 s` (`114.72` accounts/s); CUDA intentionally unused |
| Decision | `XAI-PATH-2 — SHORTCUT-DOMINATED` |

The 34-input HGB excludes `Index`, `Address`, `FLAG`, categorical token names,
training-all-missing fields, and constant fields. The strongest registered univariate signal is
`ERC20_min_val_rec` (ROC-AUC `0.862025`), below the configured strong-signal threshold. The top
three SHAP-ranked features reproduce validation PR-AUC `0.992795` versus `0.999640` for all
features; removing those three still yields `0.999309`, indicating correlated redundancy.

The leading global features are:

| Rank | Feature | Mean \|SHAP\| | Attribution mass |
|---:|---|---:|---:|
| 1 | `Total_ERC20_tnxs` | 0.175897 | 32.46% |
| 2 | `ERC20_min_val_rec` | 0.077973 | 14.39% |
| 3 | `Time_Diff_between_first_and_last_(Mins)` | 0.045906 | 8.47% |
| 4 | `Unique_Received_From_Addresses` | 0.033654 | 6.21% |
| 5 | `avg_val_received` | 0.030720 | 5.67% |
| 6 | `total_transactions_(including_tnx_to_create_contract)` | 0.030454 | 5.62% |
| 7 | `total_ether_received` | 0.022017 | 4.06% |
| 8 | `ERC20_max_val_rec` | 0.013388 | 2.47% |
| 9 | `ERC20_avg_val_sent` | 0.012167 | 2.25% |
| 10 | `Avg_min_between_received_tnx` | 0.011830 | 2.18% |

Agreement with features discussed in the source Ethereum paper is plausibility evidence only, not
an explanation-correctness proof. SHAP is reference-dependent and non-causal.

## Dataset portfolio

Technical readiness, licence/authority, and scientific role are separate fields. Raw data are not
redistributed by this repository.

| Dataset | ID | Role / domain | Prediction unit | Local / preparation status | Major blocker | Source |
|---|---|---|---|---|---|---|
| Elliptic | `elliptic` | Primary Bitcoin chronological benchmark | Transaction node | Checksummed / technically model-ready | Dataset terms; temporal safety of source aggregates | [Source](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set) |
| Elliptic++ | `elliptic_plus_plus` | Independent Bitcoin multi-view validation | Transaction/address/entity views | Checksummed / transaction view ready | Address/bipartite audit and terms | [Source](https://github.com/git-disl/EllipticPlusPlus) |
| AMLSim | `amlsim` | Controlled synthetic typology evidence | Transaction and source alert subgraph | Checksummed / prepared example | Simulator revision and generated-data terms | [Source](https://github.com/IBM/AMLSim) |
| IBM AML | `ibm_aml_synthetic` | Synthetic bank-pattern benchmark | Transaction | Checksummed / partial | Scalable preparation and immutable splits | [Source](https://github.com/IBM/AML-Data) |
| Elliptic2 | `elliptic2` | Bitcoin connected-component subgraph study | Subgraph | Checksummed / subgraph-ready | 43 node and 95 edge fields, background indexing/context, terms | [Source](https://github.com/MITIBMxGraph/Elliptic2) |
| Ethereum Fraud | `ethereum_fraud` | Ethereum account stress test | Account row | Checksummed / technically ready with quarantine | Source conflicts, feature semantics, terms | [Source](https://doi.org/10.34894/GKAQYN) |
| AMLworld | `amlworld` | Conditional synthetic external benchmark | Pending verification | Not local / blocked access | No authoritative obtainable release or licence | [Source](https://doi.org/10.1007/s44196-024-00720-4) |
| IEEE-CIS | `ieee_cis` | Non-crypto tabular fraud transfer benchmark | Transaction row | Incomplete / blocked schema | Competition access; training tables absent | [Source](https://www.kaggle.com/competitions/ieee-fraud-detection) |
| PaySim | `paysim` | Synthetic mobile-money pipeline benchmark | Transaction row | Checksummed / partial | Preparation and dataset terms | [Source](https://github.com/EdgarLopezPhD/PaySim) |
| YelpChi | `yelpchi` | Cross-domain relation/camouflage robustness | Review node | Checksummed / technically model-ready | Dataset-file terms; not AML labels | [Source](https://github.com/YingtongDou/CARE-GNN) |
| Amazon Fraud | `amazon_fraud_graph` | Cross-domain relation/camouflage robustness | User node | Checksummed / technically model-ready | Dataset-file terms; not AML labels | [Source](https://github.com/YingtongDou/CARE-GNN) |

Auxiliary Elliptic illegal-address and labelled-Ethereum-address sources are enrichment-only. They
are not automatically promoted to supervised ground truth. Current machine-readable state is in
[`data_registry/datasets.yaml`](data_registry/datasets.yaml), with cards under
[`data_registry/dataset_cards/`](data_registry/dataset_cards/).

### Locally recorded provenance URLs

The exact URLs retained by local `Source.txt` provenance notes are listed here so acquisition and
integrity validators can verify that no source was silently replaced. A URL records provenance; it
does not establish licence approval, dataset readiness, or endorsement.

- [Elliptic downloadable resource](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set?resource=download)
- [AMLSim example dataset](https://www.kaggle.com/datasets/anshankul/ibm-amlsim-example-dataset)
- [IBM AML Kaggle release](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml)
- [Elliptic2 Kaggle release](https://www.kaggle.com/datasets/ellipticco/elliptic2-data-set)
- [Ethereum Dataverse record](https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/GKAQYN)
- [IEEE-CIS data page](https://www.kaggle.com/competitions/ieee-fraud-detection/data)
- [PaySim dataset](https://www.kaggle.com/datasets/ealaxi/paysim1)
- [CARE-GNN source repository](https://github.com/YingtongDou/CARE-GNN/tree/master)
- [Elliptic illegal-address enrichment](https://www.kaggle.com/datasets/hexuezhi/elliptic-illegal-address)
- [Labelled Ethereum-address enrichment](https://www.kaggle.com/datasets/hamishhall/labelled-ethereum-addresses)

## 24-phase roadmap

Status is derived from the validated master ledger. “Complete” means the registered task contract
has artifact evidence; it does not erase the limitations of that evidence.

| Phase | Tasks | Purpose | State | Primary evidence |
|---:|---|---|---|---|
| 1 | P001–P005 | Research foundation, contracts, environment, evidence registry | ✅ Complete | [Contracts](docs/research_contract.md) |
| 2 | P006–P014 | Dataset adapters, provenance, readiness, validation | 🟡 Partial / Evidence-Gated | [Phase 2](docs/phase_2_report.md) |
| 3 | P015–P019 | Immutable splits, graph pipeline, temporal features, motifs | ✅ Complete | [Phase 3](docs/phase_3_report.md) |
| 4 | P020–P021 | Classical, MLP, and hybrid baselines | ✅ Complete | [Phase 4](docs/phase_4_report.md) |
| 5 | P022–P025 | Static sparse GNN benchmark | ✅ Complete | [Phase 5](docs/phase_5_report.md) |
| 6 | P026–P028 | Causal temporal models and contrastive pretraining | ✅ Complete | [Phase 6](docs/phase_6_report.md) |
| 7 | P029–P033 | CETRA-MoTIF motif/temporal/subgraph candidate | ✅ Complete | [Phase 7](docs/phase_7_report.md) |
| 8 | P034–P042 | CETRA-RARE, imbalance and scarcity benchmark | ✅ Complete | [Phase 8](docs/phase_8_report.md) |
| 9 | P043–P051 | Post-hoc feature and graph explainability | 🟡 Partial / Evidence-Gated | [Phase 9A](docs/phase_9a_report.md) |
| 10 | P052–P059 | Intrinsic explanation masks and matched evaluation | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-10) |
| 11 | P060–P068 | Calibration, uncertainty, abstention, governance | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-11) |
| 12 | P069–P078 | Versioned AML evidence corpus | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-12) |
| 13 | P079–P083 | Corpus parsing, normalization, and chunking | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-13) |
| 14 | P084–P093 | Embedding and retrieval infrastructure | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-14) |
| 15 | P094–P102 | Explanation-conditioned retrieval | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-15) |
| 16 | P103–P108 | Retrieval evaluation | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-16) |
| 17 | P109–P115 | Grounded LLM and report evaluation | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-17) |
| 18 | P116–P126 | Hallucination and report controls | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-18) |
| 19 | P127–P137 | Full CETRA-AML component integration | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-19) |
| 20 | P138–P150 | Investigator platform | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-20) |
| 21 | P151–P168 | Unified research evaluation | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-21) |
| 22 | P169–P185 | Ablations and comparative studies | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-22) |
| 23 | P186–P193 | Publication and reproducibility assets | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-23) |
| 24 | P194–P200 | Final audits, paper, report, presentation, and demo | ⏳ Planned | [Master plan](docs/master_execution_plan.md#phase-24) |

## Next evidence gate: MDA-E

Graph explanation progression is gated by graph-predictor evidence, not implementation
availability. MDA-E must activate Elliptic2's 43 native background-node fields and 95 native
background-edge fields, build a disk-backed background index, construct deterministic bounded
one-hop context, and compare feature utility with no-edge and shuffled-topology controls. Only a
supported graph predictor should advance to canonical graph explainer work.

## Repository structure

```text
.
├── .github/                 # Offline CPU CI and validator workflow
├── configs/                 # Versioned data, compute, model, and explanation configurations
├── data_registry/           # Dataset cards, roles, checksums, feature and immutable split metadata
├── docs/                    # Documentation hub, phase reports, methods, roadmap, and reproduction
├── evaluation_registry/     # Frozen metrics, hypotheses, firewalls, diagnostics, and evidence
├── planning/                # Authoritative machine-readable P001–P200 ledger
├── research_registry/       # Literature evidence matrix and explicit source-conflict audit
├── scripts/                 # Generators, evidence-freezing utilities, and fail-closed validators
├── src/cetra_aml/           # Typed data, model, evaluation, explanation, and schema packages
└── tests/                   # Offline CPU-compatible contract and regression tests
```

Start with the [documentation hub](docs/README.md), [current status](PROJECT_STATUS.md),
[results summary](docs/results_summary.md), and [generated master plan](docs/master_execution_plan.md).

## Reproducibility

Python `>=3.11,<3.13` is supported. Python 3.11 is the clean-clone baseline; the frozen Phase 9A
evidence records Python 3.12.13, SHAP 0.49.1, NumPy 1.26.4, and scikit-learn 1.9.0.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"
.\.venv\Scripts\python.exe scripts\validate_phase9a.py
.\.venv\Scripts\python.exe -m pytest
```

The validator and unit suite are offline. Reproducing the real explanation computation additionally
requires lawfully obtained, checksum-matching Ethereum source data, immutable split artifacts, the
frozen MDA-D model artifact, and the explainability dependencies. Raw data, checkpoints,
prediction arrays, local explanation matrices, caches, and environments are intentionally ignored.
See [reproducibility](docs/reproducibility.md) for the full gate.

## Research provenance

GCN, GraphSAGE, GAT, GIN, SHAP, TreeSHAP, focal loss, SMOTE, and contrastive learning are
established methodologies. Paper-inspired adaptations and repository implementations are recorded
separately in the [evidence matrix](research_registry/evidence_matrix.yaml),
[source audit](research_registry/source_audit.yaml), and model/evidence registries. CETRA-MoTIF and
CETRA-RARE are repository research candidates; no global novelty claim is made without explicit
registered support.

## Responsible use

Repository outputs are research risk scores, benchmark classifications, and explanations of model
behavior. They are **not** proof of criminal conduct, legal or sanctions determinations, evidence of
beneficial ownership, or substitutes for investigator judgment. Feature contributions describe
association with a model score relative to a reference population; they do not say that a feature
caused illicit behavior. See the [responsible-use contract](docs/responsible_use.md).

## Limitations

- Phase 5–9A canonical results are largely single-seed; no multi-seed significance claim exists.
- AMLSim is synthetic, and source alert membership is not legal proof.
- Ethereum Phase 9A covers one source-constructed dataset and one frozen tabular model family.
- Some Ethereum source-field semantics remain `SEMANTICS_UNVERIFIED`.
- SHAP is reference-dependent, correlational, and non-causal; no human usefulness study exists.
- Elliptic2 topology value is not supported with the currently activated features/context.
- Graph explanations, Phase 10 intrinsic masks, calibration, abstention governance, RAG, generated
  reports, and the dashboard are not implemented.
- Cross-dataset, cross-chain, multi-seed, generalization, and deployment validation remain future
  research.

## Documentation

- [Documentation hub](docs/README.md)
- [Current project status](PROJECT_STATUS.md)
- [Results summary](docs/results_summary.md)
- [Architecture and roadmap](docs/architecture_and_roadmap.md)
- [Reproducibility](docs/reproducibility.md)
- [Phase 9A report](docs/phase_9a_report.md)
- [Feature explanation contract](docs/feature_explanation_contract.md)
- [Dataset catalog](docs/dataset_catalog.md)
- [Master execution plan](docs/master_execution_plan.md)

## Citation and licence

The project does not claim a published paper or DOI. Use [`CITATION.cff`](CITATION.cff) for a
neutral software citation. Repository software is provided under the
[Apache License 2.0](LICENSE); dataset, literature, corpus, and third-party artifact terms apply
separately.
