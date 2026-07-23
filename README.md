# Explainable GNNs with Retrieval-Augmented Intelligence for Cryptocurrency AML

An investigation-oriented research platform for detecting, explaining, and contextualizing suspicious cryptocurrency transactions.

**Domains:** Graph machine learning, explainable AI, retrieval-augmented generation, blockchain analytics, and financial crime detection  
**Status:** Research prototype and capstone implementation blueprint  
**Python:** 3.10+  
**License:** To be determined

> [!IMPORTANT]
> This project is a research prototype. Model predictions are decision-support signals only. They are not proof of criminal activity, legal conclusions, or a basis for autonomous enforcement. Human review is required.

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Objectives](#objectives)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Datasets](#datasets)
- [Methodology](#methodology)
- [Models](#models)
- [Explainability](#explainability)
- [Retrieval-Augmented Generation](#retrieval-augmented-generation)
- [Evaluation Metrics](#evaluation-metrics)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Expected Outputs](#expected-outputs)
- [Research Novelty](#research-novelty)
- [Roadmap](#roadmap)
- [Limitations and Responsible Use](#limitations-and-responsible-use)
- [References](#references)
- [Citation](#citation)
- [License](#license)

## Overview

Cryptocurrency transaction networks are naturally represented as graphs. Transactions and wallets can be modeled as nodes, while transfers become directed edges. This representation makes Graph Neural Networks (GNNs) suitable for identifying relational laundering patterns such as:

- Fan-in and fan-out behavior
- Rapid multi-hop transfers
- Burst transactions
- Mixer-like interactions
- Layering structures
- Circular flows
- Suspicious subgraphs

Detection alone is insufficient for high-stakes Anti-Money Laundering (AML) workflows. Investigators also need to understand why a transaction was flagged, which neighboring entities influenced the prediction, what historical or regulatory context may be relevant, and what investigative action may follow.

This project proposes an end-to-end investigation platform combining graph-based detection, explainability, retrieval-augmented intelligence, structured reporting, and human review.

| Capability | Purpose |
|---|---|
| Graph Neural Networks | Detect illicit or suspicious transactions using structural and transactional evidence |
| Explainable AI | Identify influential nodes, edges, features, and subgraphs |
| Retrieval-Augmented Generation | Retrieve relevant AML regulations, threat intelligence, advisories, and historical cases |
| Investigation report generation | Produce structured, evidence-backed summaries |
| Interactive dashboard | Support graph exploration, path analysis, and analyst review |

## Problem Statement

Cryptocurrency enables fast, decentralized, and borderless finance, but these properties can also be exploited for:

- Money laundering and sanctions evasion
- Ransomware and extortion payments
- Dark-market transactions
- Fraud and scam proceeds
- Terrorism financing
- Cross-chain obfuscation
- Mixer- and bridge-assisted laundering

Traditional AML systems often rely on fixed rules, isolated transaction features, and manual review. These approaches struggle when illicit funds are divided among many wallets, routed across multiple hops, moved in short temporal bursts, or obscured within large transaction networks.

GNNs can learn from transaction attributes and network topology, but they are frequently treated as black boxes. In financial crime investigations, a high-risk prediction without an auditable explanation has limited operational value.

The proposed platform addresses this research gap as follows:

| Research requirement | Proposed response |
|---|---|
| Detect relational laundering patterns | Graph Neural Networks |
| Explain model predictions | GNNExplainer, PGExplainer, and feature attribution |
| Add regulatory and threat context | Retrieval-Augmented Generation |
| Support human investigation | Interactive graph dashboard |
| Produce auditable outputs | Evidence-backed investigation reports |
| Evaluate beyond accuracy | Detection, explanation, calibration, robustness, and usability metrics |

## Objectives

The project aims to develop an intelligent cryptocurrency AML investigation platform that detects suspicious transactions, explains its predictions, retrieves relevant external intelligence, generates evidence-backed reports, and presents the results through an investigator-oriented dashboard.

The research objectives are to:

- Convert cryptocurrency transaction datasets into graph representations.
- Train and compare GCN, GraphSAGE, and GAT-based detection models.
- Compare graph models against classical and hybrid baselines.
- Mitigate severe class imbalance and temporal data leakage.
- Explain predictions using influential nodes, edges, features, and subgraphs.
- Retrieve relevant AML regulations, sanctions information, threat reports, and historical cases.
- Generate structured, evidence-backed investigation summaries.
- Evaluate predictive performance, explanation quality, robustness, calibration, and investigator usefulness.

## Key Features

### Graph Construction

The proposed graph-construction pipeline supports:

- Transaction-centric graphs
- Wallet-centric graphs
- Wallet–transaction heterogeneous graphs
- Directed fund-flow edges
- Temporal snapshots and event streams
- Node and edge attributes
- Multi-hop neighborhoods
- Structural features and graph motifs

### AML Risk Detection

The proposed benchmark covers multiple model categories:

| Category | Candidate models |
|---|---|
| Classical baselines | Logistic Regression, Random Forest, XGBoost, LightGBM |
| Graph models | GCN, GraphSAGE, GAT |
| Hybrid models | MLP with GNN, graph embeddings with an ensemble classifier |
| Planned extensions | Temporal GNNs, heterogeneous GNNs, self-supervised graph learning |

### Investigation Reporting

The target report format includes:

- Predicted class and confidence
- Calibrated risk score
- Influential nodes, edges, features, and subgraphs
- Suspicious transaction paths
- Retrieved regulatory or threat context
- Evidence references
- Suggested investigative next steps

### Interactive Investigation

The planned dashboard will support:

- Wallet and transaction exploration
- Suspicious-path highlighting
- Timeline analysis
- Neighborhood expansion
- Confidence inspection
- Explanation visualization
- Similar-case retrieval
- Analyst notes and feedback

## System Architecture

```mermaid
flowchart TD
    A["Cryptocurrency data<br/>Elliptic · Elliptic2 · AMLSim"] --> B["Ingestion and validation"]
    B --> C["Preprocessing and feature engineering"]
    C --> D["Graph construction pipeline"]

    D --> E1["GCN"]
    D --> E2["GraphSAGE"]
    D --> E3["GAT"]
    D --> E4["Classical and hybrid baselines"]

    E1 --> F["Risk prediction"]
    E2 --> F
    E3 --> F
    E4 --> F

    F --> G["Explainability layer"]
    G --> G1["Important nodes"]
    G --> G2["Important edges"]
    G --> G3["Important features"]
    G --> G4["Important subgraphs"]

    H["AML knowledge base<br/>Regulations · Reports · Cases · Advisories"] --> I["Document processing"]
    I --> J["Embeddings and vector store"]
    J --> K["Context retrieval"]

    F --> L["Investigation report generator"]
    G --> L
    K --> L

    L --> M["Investigator dashboard"]
    M --> N["Human review and feedback"]
```

The target investigation flow is:

1. Ingest raw cryptocurrency transaction data.
2. Validate and normalize the data.
3. Construct a temporal graph.
4. Run GNN or baseline inference.
5. Calculate an illicit-risk probability.
6. Extract a model explanation.
7. Retrieve relevant AML context.
8. Generate an evidence-backed analyst report.
9. Present the result for human review and feedback.

## Datasets

| Dataset | Role | Graph unit | Purpose | Important considerations |
|---|---|---|---|---|
| Elliptic Bitcoin Dataset | Primary benchmark | Transactions as nodes | Provides a real Bitcoin transaction graph with labels, features, edges, and temporal steps | Extreme imbalance, many unknown labels, and a need for temporal splitting |
| Elliptic2 | Secondary validation | Subgraphs or transaction structures | Supports laundering-pattern and subgraph learning | Schema adaptation and access terms must be checked |
| AMLSim | Synthetic robustness testing | Accounts and transactions | Generates controlled laundering scenarios and typologies | Synthetic behavior may not fully represent real blockchain activity |

### Elliptic Dataset Characteristics

The Elliptic Bitcoin Dataset contains approximately:

- 203,769 transaction nodes
- 234,355 directed edges
- 49 temporal steps
- 166–167 transaction and aggregated graph features, depending on the preprocessing convention
- A very small illicit class relative to licit and unknown nodes

> [!WARNING]
> Accuracy alone can be misleading under extreme class imbalance. Evaluation should prioritize illicit-class recall, F-scores, PR-AUC, calibration, and false-positive burden.

### Data Governance

- Download datasets only from official or otherwise authorized sources.
- Do not commit raw or restricted datasets to Git.
- Record the dataset version, checksum, provenance, preprocessing version, and split metadata.
- Respect dataset licensing and redistribution restrictions.
- Do not include proprietary exchange data or personal information without authorization.

## Methodology

### 1. Data Ingestion and Validation

The proposed ingestion process will:

- Load features, edge lists, labels, and timestamps.
- Validate schemas, node identifiers, edge direction, missing values, and duplicates.
- Record dataset versions and checksums.
- Separate known labels from unknown or unlabeled nodes.

### 2. Graph Construction

The default design is a transaction-centric directed graph.

| Component | Representation |
|---|---|
| Node | Transaction |
| Edge | Flow of funds between transactions |
| Node features | Transaction, temporal, and aggregated neighborhood attributes |
| Label | Licit, illicit, or unknown |

Potential extensions include:

- Wallet-centric graphs
- Wallet–transaction heterogeneous graphs
- Temporal event graphs
- Cross-chain graphs with bridge and asset semantics

### 3. Feature Engineering

| Category | Example features |
|---|---|
| Transaction | Amount, fee, input count, output count, transaction size |
| Temporal | Timestamp, burst score, inter-transaction time, active-window statistics |
| Structural | In-degree, out-degree, total degree, density, connected components |
| Centrality | PageRank, betweenness, closeness, eigenvector centrality |
| Behavioral | Fan-in, fan-out, velocity, address turnover, repeated routing patterns |
| Risk context | Proximity to known illicit nodes, mixer interaction, service attribution |

> [!NOTE]
> Feature normalization, selection, and threshold tuning must be fitted on training data only to prevent leakage.

### 4. Training, Validation, and Testing

The preferred experimental protocol uses:

- Temporal or rolling-window splits
- A strict future-period holdout
- No fitting of preprocessing artifacts on test data
- Repeated experiments across multiple random seeds
- Separate reporting for licit and illicit classes

### 5. Class-Imbalance Handling

The project will compare:

- Class-weighted cross-entropy
- Focal loss
- Balanced sampling
- Graph-aware oversampling or augmentation
- Validation-based threshold optimization
- Cost-sensitive learning

Unknown labels will be excluded from supervised loss unless a semi-supervised objective is explicitly enabled.

### 6. Investigation Report Generation

A target report may use the following structure:

```text
Classification: Illicit
Confidence: 96%

Primary risk factors:
- Rapid transaction burst within a short time window
- High fan-out to newly observed addresses
- Two-hop proximity to high-risk wallets
- Important path includes suspected mixer interaction

Retrieved context:
- Relevant AML guidance for virtual-asset service providers
- Similar multi-hop layering pattern in a historical case
- Applicable sanctions-screening material

Recommended action:
Escalate for manual investigation and verify connected entities against
current sanctions, service-attribution, and case-management systems.
```

This is an illustrative target format, not a validated prediction or operational recommendation.

## Models

| Model | Purpose |
|---|---|
| Logistic Regression | Transparent non-graph baseline |
| Random Forest | Strong feature-based baseline |
| LightGBM | Gradient-boosted feature baseline |
| XGBoost | Alternative boosted-tree baseline |
| GCN | Foundational graph-convolution benchmark |
| GraphSAGE | Scalable neighborhood aggregation |
| GAT | Attention-based neighbor weighting |
| Hybrid feature-graph model | Combines refined transaction features with graph embeddings |
| Temporal GNN | Planned extension for time-dependent behavior |
| Heterogeneous GNN | Planned extension for multiple node and edge types |
| Self-supervised graph model | Planned extension for representation learning with limited labels |

The benchmark is intended to compare relational learning against strong feature-based methods rather than assume that a graph architecture will always perform best.

## Explainability

The proposed explainability layer will use:

- **GNNExplainer** for local subgraphs and feature masks
- **PGExplainer** for learned and potentially more scalable explanations
- **SHAP** for feature-based and hybrid models
- **Counterfactual analysis** as an optional extension
- Fidelity, stability, sparsity, comprehensibility, actionability, and runtime evaluation

An explanation artifact may follow this structure:

```yaml
prediction: illicit
confidence: 0.94
important_nodes:
  - tx_45
  - tx_72
  - tx_88
important_edges:
  - source: tx_72
    target: tx_88
    importance: 0.91
important_features:
  - name: transaction_velocity
    importance: 0.28
  - name: fan_out_degree
    importance: 0.22
  - name: mixer_proximity
    importance: 0.19
explanation_subgraph_size: 14
```

> [!CAUTION]
> A visually plausible explanation is not automatically faithful. Explanations must be validated through fidelity, stability, sparsity, and perturbation-based testing.

## Retrieval-Augmented Generation

The proposed Retrieval-Augmented Generation (RAG) layer will enrich model outputs using approved material such as:

- FATF guidance and recommendations
- OFAC sanctions material
- Europol and UNODC reports
- Academic research
- Public blockchain advisories
- Cryptocurrency threat-intelligence reports
- Curated historical laundering cases

The target RAG workflow is:

1. Acquire approved AML and threat-intelligence documents.
2. Extract text and metadata.
3. Divide the documents using source-aware chunk boundaries.
4. Generate embeddings.
5. Store embeddings in FAISS, ChromaDB, or another vector store.
6. Form a retrieval query from the model prediction and graph explanation.
7. Retrieve relevant context and source metadata.
8. Generate a structured investigation report with source references.
9. Reject or clearly qualify unsupported claims when retrieval evidence is insufficient.

The RAG layer is intended to provide contextual evidence. It does not establish that a person, wallet, or transaction has violated a law or regulation.

## Evaluation Metrics

### Detection Metrics

- Precision
- Recall
- F1-score
- F2-score
- ROC-AUC
- PR-AUC
- Balanced accuracy
- Matthews Correlation Coefficient
- Confusion matrix
- False positives per 1,000 transactions
- Brier score
- Calibration error

### Explainability Metrics

| Metric | Question answered |
|---|---|
| Fidelity | Does the explanation reflect the model's actual reasoning? |
| Stability | Do similar inputs receive similar explanations? |
| Sparsity | Is the explanation concise enough to inspect? |
| Comprehensibility | Can an investigator understand it? |
| Actionability | Does it support a defensible next investigative step? |
| Runtime | Can explanations be generated at a practical scale? |

### Robustness Tests

- Temporal concept drift
- Missing or noisy features
- Edge deletion and graph rewiring
- Transaction-burst simulations
- Mixer-like dispersion patterns
- Cross-dataset transfer
- Adversarial neighborhood perturbation

### Operational Metrics

- Inference latency
- Explanation latency
- Transactions processed per second
- Peak memory usage
- Graph-loading time
- RAG retrieval latency
- Dashboard response time

## Technology Stack

The following technologies are candidates for the proposed implementation.

| Layer | Technologies |
|---|---|
| Programming | Python |
| Graph learning | PyTorch, PyTorch Geometric |
| Graph analytics | NetworkX |
| Classical machine learning | scikit-learn, LightGBM, XGBoost |
| Explainability | GNNExplainer, PGExplainer, SHAP |
| RAG orchestration | LangChain or LlamaIndex |
| Vector storage | FAISS or ChromaDB |
| Embeddings | Sentence Transformers |
| Dashboard | Streamlit or React with FastAPI |
| Visualization | Plotly, PyVis, Matplotlib |
| Data processing | Pandas, NumPy |
| Experiment tracking | MLflow or Weights & Biases |

## Repository Structure

The following structure is recommended for the planned implementation. Files and modules listed here may not yet exist.

```text
xgnn-rag-crypto-aml/
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .gitignore
│
├── configs/
│   ├── data.yaml
│   ├── model.yaml
│   ├── explainability.yaml
│   └── rag.yaml
│
├── data/
│   ├── raw/                 # Never commit restricted datasets
│   ├── interim/
│   ├── processed/
│   └── README.md
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_graph_construction.ipynb
│   ├── 03_model_benchmarks.ipynb
│   └── 04_explainability_analysis.ipynb
│
├── src/
│   ├── data/
│   │   ├── ingest.py
│   │   ├── validate.py
│   │   ├── preprocess.py
│   │   └── splits.py
│   ├── graph/
│   │   ├── build_graph.py
│   │   ├── features.py
│   │   └── temporal.py
│   ├── models/
│   │   ├── baselines.py
│   │   ├── gcn.py
│   │   ├── graphsage.py
│   │   └── gat.py
│   ├── explain/
│   │   ├── gnn_explainer.py
│   │   ├── pg_explainer.py
│   │   └── metrics.py
│   ├── rag/
│   │   ├── ingest_documents.py
│   │   ├── index.py
│   │   ├── retrieve.py
│   │   └── report.py
│   ├── evaluation/
│   │   ├── detection.py
│   │   ├── robustness.py
│   │   └── calibration.py
│   └── utils/
│
├── dashboard/
│   ├── app.py
│   ├── components/
│   └── pages/
│
├── tests/
│   ├── test_data_pipeline.py
│   ├── test_graph_builder.py
│   ├── test_models.py
│   └── test_retrieval.py
│
├── artifacts/
│   ├── models/
│   ├── explanations/
│   ├── reports/
│   └── figures/
│
└── docs/
    ├── methodology.md
    ├── dataset_cards.md
    ├── model_cards.md
    └── responsible_use.md
```

## Installation

Python 3.10 or later is the stated target environment.

> [!NOTE]
> The following commands define the proposed developer interface. They will become executable only after the referenced files and modules are implemented.

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install the planned dependencies:

```bash
pip install -r requirements.txt
```

Place authorized datasets under `data/raw/`. Do not commit restricted datasets to the repository.

## Configuration

A configuration-first design is proposed to improve reproducibility.

```yaml
project:
  seed: 42
  output_dir: artifacts

data:
  dataset: elliptic
  graph_type: transaction
  split_strategy: temporal
  include_unknown_in_supervised_loss: false
  normalize_features: true

model:
  architecture: graphsage
  hidden_channels: 128
  num_layers: 2
  dropout: 0.4
  learning_rate: 0.001
  weight_decay: 0.0005
  loss: focal

explainability:
  method: gnnexplainer
  top_k_nodes: 10
  top_k_edges: 15
  top_k_features: 10

rag:
  vector_store: faiss
  embedding_model: sentence-transformers
  top_k_documents: 5
  require_citations: true
```

Configuration keys and command names must be synchronized with the actual implementation as modules are added.

## Usage

The following commands describe the target workflow and are not guaranteed to be executable in the current research blueprint.

Build the transaction graph:

```bash
python -m src.graph.build_graph --config configs/data.yaml
```

Train a model:

```bash
python -m src.models.train --config configs/model.yaml
```

Evaluate detection performance and calibration:

```bash
python -m src.evaluation.run --checkpoint artifacts/models/best.pt
```

Generate graph explanations:

```bash
python -m src.explain.run --checkpoint artifacts/models/best.pt
```

Build the RAG index:

```bash
python -m src.rag.index --config configs/rag.yaml
```

Launch the proposed investigator dashboard:

```bash
streamlit run dashboard/app.py
```

## Expected Outputs

The target deliverables are:

- Graph-construction pipeline
- AML detection models
- Explainability layer
- RAG intelligence layer
- Investigation report generator
- Interactive investigator dashboard
- Benchmark study
- Dataset and model cards
- Reproducibility package
- Responsible-use documentation

### Investigator Dashboard

The planned dashboard is organized into the following areas.

#### Transaction Graph

- Interactive node-link visualization
- Risk-based filtering
- One-hop and multi-hop expansion
- Edge direction and amount inspection
- Suspicious-subgraph highlighting

#### Wallet or Transaction Explorer

- Identifier and timestamp
- Incoming and outgoing relationships
- Transaction statistics
- Model score and class probability
- Historical activity timeline

#### Explanation Panel

- Influential nodes and edges
- Ranked feature importance
- Explanation subgraph
- Fidelity and stability indicators
- Plain-language interpretation

#### Intelligence Panel

- Retrieved regulations
- Threat reports
- Similar historical cases
- Sanctions and service-attribution context
- Source references and retrieval scores

#### Case Report

- Analyst notes
- Evidence snapshot
- Risk summary
- Recommended action
- Exportable investigation report

## Research Novelty

Most AML classification projects focus primarily on predictive performance. This project treats AML detection as a complete investigation workflow.

Its proposed contribution is the integration of:

- Topology-aware GNN detection
- Auditable graph explanations
- Updatable RAG-based intelligence without retraining the detector
- Human-centered investigation interfaces
- Explanation fidelity and stability evaluation
- Investigator-usefulness evaluation
- Evidence-backed reporting with human review

The intended result is not merely a classifier, but a decision-support platform connecting model predictions to graph evidence, external intelligence, and analyst judgment.

## Roadmap

### Phase 1: Data and Baselines

- [ ] Finalize dataset access and dataset cards.
- [ ] Implement Elliptic ingestion.
- [ ] Build the temporal graph-construction pipeline.
- [ ] Establish classical machine-learning baselines.

### Phase 2: Graph Models

- [ ] Benchmark GCN.
- [ ] Benchmark GraphSAGE.
- [ ] Benchmark GAT.
- [ ] Add class-weighted and focal-loss experiments.

### Phase 3: Explainability

- [ ] Integrate GNNExplainer.
- [ ] Integrate PGExplainer.
- [ ] Implement fidelity and stability metrics.
- [ ] Build explanation visualizations.

### Phase 4: RAG and Reporting

- [ ] Build the AML document-ingestion pipeline.
- [ ] Create the vector index.
- [ ] Retrieve regulatory and threat context.
- [ ] Generate citation-backed reports.

### Phase 5: Dashboard and Validation

- [ ] Build the Streamlit investigator dashboard.
- [ ] Add Elliptic2 validation.
- [ ] Generate AMLSim scenarios.
- [ ] Add adversarial and concept-drift tests.
- [ ] Conduct an investigator-usability evaluation.

### Phase 6: Reproducibility

- [ ] Publish model cards and dataset cards.
- [ ] Release experiment configurations and seeds.
- [ ] Package benchmark results.
- [ ] Prepare the final research report.

## Limitations and Responsible Use

### Known Research Challenges

- Extreme class imbalance can create deceptively high accuracy.
- Unknown and incomplete labels reduce evaluation reliability.
- Models trained on Bitcoin data may not generalize to Ethereum or other chains.
- Explanations can be unstable or persuasive without being faithful.
- Public intelligence may be outdated, incomplete, or jurisdiction-specific.
- Cross-chain entity resolution remains an open challenge.
- False positives may unfairly associate legitimate users with suspicious activity.
- Synthetic AMLSim behavior may not fully represent real blockchain activity.
- Model and retrieval performance may degrade under temporal concept drift.

### Responsible-Use Principles

- Keep a human investigator in the decision loop.
- Never treat a model score as proof of criminal activity.
- Treat predictions as decision-support signals, not legal conclusions.
- Preserve evidence provenance, retrieval references, and explanation logs.
- Report uncertainty and calibration rather than only class labels.
- Apply access controls to sensitive data and investigation reports.
- Review sanctions, privacy, and AML obligations for the deployment jurisdiction.
- Conduct bias, drift, robustness, and failure-mode testing before operational use.
- Verify retrieved sanctions, attribution, and regulatory information against authoritative current systems.
- Do not use the platform for autonomous enforcement.

## References

1. O. Lawal, A. Okolie, and C. Obunadike, “An Explainable Graph Neural Network Framework for Anti-Money Laundering in Cryptocurrency Transactions Using the Elliptic Dataset,” *International Journal of Network Security & Its Applications*, vol. 17, no. 5/6, 2025. DOI: `10.5121/ijnsa.2025.17602`.

2. S. Srivastava and R. B. Singh, “Enhancing Cryptocurrency Fraud Detection with Hybrid Feature-Graph Learning,” *2025 International Conference on Computing Technologies*, 2025. DOI: `10.1109/ICOCT64433.2025.11118689`.

3. W.-W. Kim et al., “AI-Based Framework for Classifying Cryptocurrency Exchanges through Transaction Feature Analysis,” *2025 IEEE International Conference on Blockchain and Cryptocurrency*, 2025. DOI: `10.1109/ICBC64466.2025.11114507`.

4. N. Fouzy et al., “Cryptocurrency Money Laundering Techniques and AI-Driven Detection Approaches,” *2026 International Conference on Integrated Intelligence and Cognitive Engineering*, 2026. DOI: `10.1109/ICIICE69672.2026.11565462`.

5. M. Weber et al., “Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics,” 2019. arXiv: `1908.02591`.

6. C. Bellei et al., “The Shape of Money Laundering: Subgraph Representation Learning on the Blockchain with the Elliptic2 Dataset,” 2024. arXiv: `2404.19109`.

7. Z. Ying et al., “GNNExplainer: Generating Explanations for Graph Neural Networks,” *Advances in Neural Information Processing Systems*, 2019. arXiv: `1903.03894`.

## Citation

```bibtex
@misc{xgnn_rag_crypto_aml,
  title        = {Explainable Graph Neural Networks with Retrieval-Augmented
                  Intelligence for Anti-Money Laundering Detection in
                  Cryptocurrency Transaction Networks},
  author       = {Project Contributors},
  year         = {2026},
  howpublished = {GitHub repository},
  note         = {Research prototype}
}
```

## License

A license has not yet been selected. Until a license is added to the repository, no usage, modification, or redistribution rights should be assumed.
