# CETRA-AML Master Execution Plan

> Generated from `planning/master_work_breakdown.yaml`; do not edit manually.

This ledger covers all 200 canonical tasks across 24 phases. Status and artifact evidence are machine-validated.

## Phase 1

### P001 — Research Scope and Success-Criteria Finalization

- Canonical number: 1
- Category: Foundation and Research Design
- Status: complete
- Owner role: principal_research_software_architect
- Dependencies: none
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P001: Research Scope and Success-Criteria Finalization.
- Acceptance: The deliverable for 'Research Scope and Success-Criteria Finalization' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/research_contract.md, docs/non_goals.md

### P002 — Repository Architecture and Codex Development Standards

- Canonical number: 2
- Category: Foundation and Research Design
- Status: complete
- Owner role: principal_research_software_architect
- Dependencies: P001
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P002: Repository Architecture and Codex Development Standards.
- Acceptance: The deliverable for 'Repository Architecture and Codex Development Standards' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: AGENTS.md, README.md, pyproject.toml

### P003 — Reproducible Environment, Configuration and CI Setup

- Canonical number: 3
- Category: Foundation and Research Design
- Status: complete
- Owner role: principal_research_software_architect
- Dependencies: P002
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P003: Reproducible Environment, Configuration and CI Setup.
- Acceptance: The deliverable for 'Reproducible Environment, Configuration and CI Setup' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: Makefile, .pre-commit-config.yaml, environment/python-version.txt

### P004 — Research-Paper Evidence Matrix and Bibliography Audit

- Canonical number: 4
- Category: Foundation and Research Design
- Status: complete
- Owner role: principal_research_software_architect
- Dependencies: P003
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P004: Research-Paper Evidence Matrix and Bibliography Audit.
- Acceptance: The deliverable for 'Research-Paper Evidence Matrix and Bibliography Audit' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: research_registry/evidence_matrix.yaml, research_registry/source_audit.yaml

### P005 — Experiment Tracking and Artifact Registry

- Canonical number: 5
- Category: Foundation and Research Design
- Status: complete
- Owner role: principal_research_software_architect
- Dependencies: P004
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P005: Experiment Tracking and Artifact Registry.
- Acceptance: The deliverable for 'Experiment Tracking and Artifact Registry' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/schemas/experiment_result.schema.json, experiments/registry/.gitkeep

## Phase 2

### P006 — Unified Dataset Registry and Adapter Interface

- Canonical number: 6
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P005
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P006: Unified Dataset Registry and Adapter Interface.
- Acceptance: The deliverable for 'Unified Dataset Registry and Adapter Interface' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/registry.py, src/cetra_aml/data/base.py, src/cetra_aml/data/models.py, src/cetra_aml/data/__main__.py, docs/dataset_adapter_design.md, tests/test_data_phase2.py

### P007 — Elliptic Dataset Integration

- Canonical number: 7
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P006
- Datasets: elliptic
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P007: Elliptic Dataset Integration.
- Acceptance: The deliverable for 'Elliptic Dataset Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/elliptic.md, tests/fixtures/datasets/elliptic.json, src/cetra_aml/data/adapters.py, tests/test_data_phase2.py, data/prepared/elliptic/manifest.json, data_registry/split_indices/elliptic/elliptic_stratified_random_v1.json, data_registry/split_indices/elliptic/elliptic_temporal_v1.json, evaluation_registry/prediction_tasks/elliptic_transaction_node_v1.yaml

### P008 — Elliptic++ Dataset Integration

- Canonical number: 8
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P007
- Datasets: elliptic_plus_plus
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P008: Elliptic++ Dataset Integration.
- Acceptance: The deliverable for 'Elliptic++ Dataset Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/elliptic_plus_plus.md, tests/fixtures/datasets/elliptic_plus_plus.json, src/cetra_aml/data/adapters.py, data_registry/compatibility/elliptic_vs_elliptic_plus_plus.json, research_registry/source_audit.yaml, data/prepared/elliptic_plus_plus/manifest.json, data_registry/split_indices/elliptic_plus_plus/elliptic_plus_plus_stratified_random_v1.json, data_registry/split_indices/elliptic_plus_plus/elliptic_plus_plus_temporal_v1.json, evaluation_registry/prediction_tasks/elliptic_plus_plus_transaction_node_v1.yaml

### P009 — AMLSim Scenario Generation and Integration

- Canonical number: 9
- Category: Dataset and Graph Pipeline
- Status: PARTIAL
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P008
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P009: AMLSim Scenario Generation and Integration.
- Acceptance: The deliverable for 'AMLSim Scenario Generation and Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/amlsim.md, tests/fixtures/datasets/amlsim.json, configs/data/amlsim/tiny.yaml, configs/data/amlsim/development.yaml, configs/data/amlsim/research.yaml, configs/data/amlsim/stress.yaml, configs/data/amlsim/typologies.yaml

### P010 — IBM AML Synthetic Dataset Integration

- Canonical number: 10
- Category: Dataset and Graph Pipeline
- Status: PARTIAL
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P009
- Datasets: ibm_aml_synthetic
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P010: IBM AML Synthetic Dataset Integration.
- Acceptance: The deliverable for 'IBM AML Synthetic Dataset Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/ibm_aml_synthetic.md, tests/fixtures/datasets/ibm_aml_synthetic.json, src/cetra_aml/data/adapters.py, research_registry/source_audit.yaml, evaluation_registry/multi_dataset_model_readiness.yaml

### P011 — Elliptic2 Subgraph Dataset Integration

- Canonical number: 11
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P010
- Datasets: elliptic2
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P011: Elliptic2 Subgraph Dataset Integration.
- Acceptance: The deliverable for 'Elliptic2 Subgraph Dataset Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/elliptic2.md, tests/fixtures/datasets/elliptic2.json, src/cetra_aml/data/adapters.py, docs/dataset_status.md, data/prepared/elliptic2/manifest.json, data_registry/split_indices/elliptic2/elliptic2_subgraph_random_v1.json, evaluation_registry/prediction_tasks/elliptic2_subgraph_v1.yaml

### P012 — Ethereum Fraud Dataset Integration

- Canonical number: 12
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P011
- Datasets: ethereum_fraud
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P012: Ethereum Fraud Dataset Integration.
- Acceptance: The deliverable for 'Ethereum Fraud Dataset Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/ethereum_fraud.md, tests/fixtures/datasets/ethereum_fraud.json, src/cetra_aml/data/adapters.py, research_registry/source_audit.yaml, data/prepared/ethereum_fraud/manifest.json, data_registry/split_indices/ethereum_fraud/ethereum_fraud_stratified_address_v1.json, evaluation_registry/prediction_tasks/ethereum_account_address_v1.yaml

### P013 — Additional Dataset Integration: AMLworld, IEEE-CIS, PaySim, YelpChi and Amazon

- Canonical number: 13
- Category: Dataset and Graph Pipeline
- Status: PARTIAL
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P012
- Datasets: amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P013: Additional Dataset Integration: AMLworld, IEEE-CIS, PaySim, YelpChi and Amazon.
- Acceptance: The deliverable for 'Additional Dataset Integration: AMLworld, IEEE-CIS, PaySim, YelpChi and Amazon' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: data_registry/dataset_cards/amlworld.md, data_registry/dataset_cards/ieee_cis.md, data_registry/dataset_cards/paysim.md, data_registry/dataset_cards/yelpchi.md, data_registry/dataset_cards/amazon_fraud_graph.md, tests/test_data_phase2.py, data/prepared/yelpchi/manifest.json, data/prepared/amazon_fraud_graph/manifest.json, docs/MANUAL_DATA_ACTIONS.md

### P014 — Dataset Validation, Schema Checks and Dataset Cards

- Canonical number: 14
- Category: Dataset and Graph Pipeline
- Status: PARTIAL
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P013
- Datasets: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P014: Dataset Validation, Schema Checks and Dataset Cards.
- Acceptance: The deliverable for 'Dataset Validation, Schema Checks and Dataset Cards' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/validation.py, src/cetra_aml/schemas/dataset_validation_report.schema.json, scripts/validate_data_contracts.py, scripts/validate_data_fixtures.py, scripts/validate_dataset_cards.py, docs/phase_2_report.md, tests/test_data_phase2.py, scripts/validate_multi_dataset_activation_a.py, docs/multi_dataset_activation_a_report.md

## Phase 3

### P015 — Leakage-Safe Random, Temporal and Inductive Split Registry

- Canonical number: 15
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P014
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P015: Leakage-Safe Random, Temporal and Inductive Split Registry.
- Acceptance: The deliverable for 'Leakage-Safe Random, Temporal and Inductive Split Registry' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/splits.py, src/cetra_aml/data/split_registry.py, src/cetra_aml/data/leakage.py, src/cetra_aml/schemas/split_manifest.schema.json, src/cetra_aml/schemas/leakage_audit.schema.json, data_registry/split_indices/amlsim/metadata.json, data_registry/split_indices/amlsim/amlsim_stratified_random_v1.json, data_registry/split_indices/amlsim/amlsim_temporal_v1.json, evaluation_registry/phase3_artifacts.yaml, docs/split_methodology.md, docs/leakage_controls.md, tests/test_phase3.py

### P016 — Disjoint-Subgraph and Typology-Held-Out Split Creation

- Canonical number: 16
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P015
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P016: Disjoint-Subgraph and Typology-Held-Out Split Creation.
- Acceptance: The deliverable for 'Disjoint-Subgraph and Typology-Held-Out Split Creation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/splits.py, data_registry/split_indices/amlsim/subgraph_disjoint.json, data_registry/split_indices/amlsim/amlsim_subgraph_disjoint_v1.json, data_registry/split_indices/amlsim/typology_holdout.json, data_registry/split_indices/amlsim/amlsim_typology_held_out_v1.json, docs/amlsim_phase3_split_report.md, docs/split_methodology.md, tests/test_phase3.py

### P017 — Graph Construction and Structural Feature Engineering

- Canonical number: 17
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P016
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P017: Graph Construction and Structural Feature Engineering.
- Acceptance: The deliverable for 'Graph Construction and Structural Feature Engineering' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/graphs.py, src/cetra_aml/schemas/canonical_graph.schema.json, src/cetra_aml/schemas/structural_feature_manifest.schema.json, src/cetra_aml/schemas/feature_registry.schema.json, data_registry/features.yaml, data/prepared/amlsim/graph/manifest.json, data/prepared/amlsim/structural_features/manifest.json, docs/graph_construction.md, docs/structural_features.md, tests/test_phase3.py

### P018 — Temporal Feature and Transaction-Window Engineering

- Canonical number: 18
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P017
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P018: Temporal Feature and Transaction-Window Engineering.
- Acceptance: The deliverable for 'Temporal Feature and Transaction-Window Engineering' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/temporal.py, src/cetra_aml/schemas/temporal_feature_manifest.schema.json, data/prepared/amlsim/temporal_features/manifest.json, docs/temporal_features.md, docs/leakage_controls.md, tests/test_phase3.py

### P019 — Laundering Motif and Typology Library Development

- Canonical number: 19
- Category: Dataset and Graph Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P018
- Datasets: amlsim
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P019: Laundering Motif and Typology Library Development.
- Acceptance: The deliverable for 'Laundering Motif and Typology Library Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/data/motifs.py, src/cetra_aml/schemas/motif_match.schema.json, configs/motifs/library.yaml, data/prepared/amlsim/motifs/manifest.json, docs/motif_library.md, tests/test_phase3.py

## Phase 4

### P020 — Classical Machine-Learning Baselines

- Canonical number: 20
- Category: Detection and Benchmarking
- Status: complete
- Owner role: baseline_model_engineer
- Dependencies: P019
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, precision, recall, f2, roc_auc, mcc, balanced_accuracy, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P020: Classical Machine-Learning Baselines.
- Acceptance: The deliverable for 'Classical Machine-Learning Baselines' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/evaluation/classical.py, src/cetra_aml/evaluation/preprocessing.py, evaluation_registry/phase4_model_readiness.yaml, evaluation_registry/phase4_smoke_evidence.json, docs/phase_4_report.md, tests/test_phase4.py

### P021 — MLP and Hybrid Feature-Graph Baselines

- Canonical number: 21
- Category: Detection and Benchmarking
- Status: complete
- Owner role: baseline_model_engineer
- Dependencies: P020
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, precision, recall, f2, roc_auc, mcc, balanced_accuracy, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P021: MLP and Hybrid Feature-Graph Baselines.
- Acceptance: The deliverable for 'MLP and Hybrid Feature-Graph Baselines' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/mlp.py, src/cetra_aml/evaluation/neural.py, src/cetra_aml/evaluation/phase4.py, evaluation_registry/feature_views/amlsim.yaml, evaluation_registry/phase4_smoke_evidence.json, docs/phase_4_report.md, tests/test_phase4.py

## Phase 5

### P022 — GCN Baseline Development

- Canonical number: 22
- Category: Detection and Benchmarking
- Status: complete
- Owner role: baseline_gnn_engineer
- Dependencies: P021
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P022: GCN Baseline Development.
- Acceptance: The deliverable for 'GCN Baseline Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/gnn.py, src/cetra_aml/evaluation/phase5.py, evaluation_registry/phase5_evidence.json, docs/phase_5_report.md, tests/test_phase5.py

### P023 — GraphSAGE Baseline Development

- Canonical number: 23
- Category: Detection and Benchmarking
- Status: complete
- Owner role: baseline_gnn_engineer
- Dependencies: P022
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P023: GraphSAGE Baseline Development.
- Acceptance: The deliverable for 'GraphSAGE Baseline Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/gnn.py, configs/models/phase5/models.yaml, evaluation_registry/phase5_evidence.json, docs/phase_5_report.md, tests/test_phase5.py

### P024 — GAT Baseline Development

- Canonical number: 24
- Category: Detection and Benchmarking
- Status: complete
- Owner role: baseline_gnn_engineer
- Dependencies: P023
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P024: GAT Baseline Development.
- Acceptance: The deliverable for 'GAT Baseline Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/gnn.py, configs/models/phase5/models.yaml, evaluation_registry/phase5_evidence.json, docs/phase_5_report.md, tests/test_phase5.py

### P025 — GIN and Skip-GCN Baseline Development

- Canonical number: 25
- Category: Detection and Benchmarking
- Status: complete
- Owner role: baseline_gnn_engineer
- Dependencies: P024
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P025: GIN and Skip-GCN Baseline Development.
- Acceptance: The deliverable for 'GIN and Skip-GCN Baseline Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/gnn.py, src/cetra_aml/evaluation/phase5.py, evaluation_registry/phase5_evidence.json, docs/phase_5_report.md, tests/test_phase5.py

## Phase 6

### P026 — Temporal GNN and Graph Transformer Development

- Canonical number: 26
- Category: Detection and Benchmarking
- Status: complete
- Owner role: temporal_graph_model_engineer
- Dependencies: P025
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P026: Temporal GNN and Graph Transformer Development.
- Acceptance: The deliverable for 'Temporal GNN and Graph Transformer Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/temporal.py, src/cetra_aml/evaluation/temporal_data.py, src/cetra_aml/evaluation/phase6.py, configs/models/phase6/models.yaml, evaluation_registry/phase6_evidence.json, docs/phase_6_report.md, tests/test_phase6.py

### P027 — Wavelet-Temporal Graph Model Development

- Canonical number: 27
- Category: Detection and Benchmarking
- Status: complete
- Owner role: wavelet_temporal_model_engineer
- Dependencies: P026
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P027: Wavelet-Temporal Graph Model Development.
- Acceptance: The deliverable for 'Wavelet-Temporal Graph Model Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/temporal.py, configs/models/phase6/models.yaml, evaluation_registry/phase6_evidence.json, evaluation_registry/phase6_feature_policy.yaml, docs/phase_6_report.md, tests/test_phase6.py

### P028 — Contrastive Graph Pretraining

- Canonical number: 28
- Category: Detection and Benchmarking
- Status: complete
- Owner role: contrastive_graph_pretraining_engineer
- Dependencies: P027
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget, precision, recall, roc_auc, confusion_matrix
- Expected output: Versioned, reviewable artifact(s) for P028: Contrastive Graph Pretraining.
- Acceptance: The deliverable for 'Contrastive Graph Pretraining' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/models/temporal.py, src/cetra_aml/evaluation/phase6.py, configs/models/phase6/models.yaml, evaluation_registry/phase6_evidence.json, docs/phase_6_report.md, tests/test_phase6.py

## Phase 7

### P029 — Subgraph Classification Model Development

- Canonical number: 29
- Category: Detection and Benchmarking
- Status: complete
- Owner role: graph_ml_researcher
- Dependencies: P028
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, roc_auc, balanced_accuracy
- Expected output: Versioned, reviewable artifact(s) for P029: Subgraph Classification Model Development.
- Acceptance: The deliverable for 'Subgraph Classification Model Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase7_subgraph_registry.yaml, src/cetra_aml/evaluation/phase7_data.py, evaluation_registry/phase7_evidence.json

### P030 — Heterogeneous and Multi-Relational GNN Development

- Canonical number: 30
- Category: Detection and Benchmarking
- Status: complete
- Owner role: graph_ml_researcher
- Dependencies: P029
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, roc_auc, relation_specific_parameter_count
- Expected output: Versioned, reviewable artifact(s) for P030: Heterogeneous and Multi-Relational GNN Development.
- Acceptance: The deliverable for 'Heterogeneous and Multi-Relational GNN Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase7_relation_schema.yaml, src/cetra_aml/models/cetra_motif.py, evaluation_registry/phase7_evidence.json

### P031 — Camouflage-Robust Graph Learning

- Canonical number: 31
- Category: Detection and Benchmarking
- Status: complete
- Owner role: graph_ml_researcher
- Dependencies: P030
- Datasets: amlsim
- Metrics: illicit_pr_auc, relative_pr_auc_drop, prediction_rank_correlation
- Expected output: Versioned, reviewable artifact(s) for P031: Camouflage-Robust Graph Learning.
- Acceptance: The deliverable for 'Camouflage-Robust Graph Learning' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: configs/models/phase7/camouflage.yaml, evaluation_registry/phase7_evidence.json, evaluation_registry/research_hypotheses_phase7.yaml

### P032 — Dual Node-Risk and Subgraph-Risk Prediction

- Canonical number: 32
- Category: Detection and Benchmarking
- Status: complete
- Owner role: graph_ml_researcher
- Dependencies: P031
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, subgraph_pr_auc
- Expected output: Versioned, reviewable artifact(s) for P032: Dual Node-Risk and Subgraph-Risk Prediction.
- Acceptance: The deliverable for 'Dual Node-Risk and Subgraph-Risk Prediction' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: configs/models/phase7/frozen_canonical.yaml, src/cetra_aml/models/cetra_motif.py, evaluation_registry/phase7_evidence.json

### P033 — Laundering-Typology Prediction Head

- Canonical number: 33
- Category: Detection and Benchmarking
- Status: complete
- Owner role: graph_ml_researcher
- Dependencies: P032
- Datasets: amlsim
- Metrics: typology_macro_f1, per_class_precision_recall_f1, unseen_typology_risk_stress
- Expected output: Versioned, reviewable artifact(s) for P033: Laundering-Typology Prediction Head.
- Acceptance: The deliverable for 'Laundering-Typology Prediction Head' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase7_feature_policy.yaml, evaluation_registry/phase7_evidence.json, evaluation_registry/research_claims_phase7.yaml

## Phase 8

### P034 — Class Weighting and Cost-Sensitive Learning

- Canonical number: 34
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P033
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P034: Class Weighting and Cost-Sensitive Learning.
- Acceptance: The deliverable for 'Class Weighting and Cost-Sensitive Learning' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_evidence.json, evaluation_registry/phase8_artifact_registry.yaml, docs/phase_8_report.md

### P035 — Focal-Loss Experiments

- Canonical number: 35
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P034
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P035: Focal-Loss Experiments.
- Acceptance: The deliverable for 'Focal-Loss Experiments' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_evidence.json, src/cetra_aml/losses/rare_event.py, docs/phase_8_report.md

### P036 — SMOTE and SMOTE-Tomek Baselines

- Canonical number: 36
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P035
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P036: SMOTE and SMOTE-Tomek Baselines.
- Acceptance: The deliverable for 'SMOTE and SMOTE-Tomek Baselines' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_evidence.json, src/cetra_aml/augmentation/rare_event.py, docs/phase_8_report.md

### P037 — Graph Tran-SMOTE Integration

- Canonical number: 37
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P036
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P037: Graph Tran-SMOTE Integration.
- Acceptance: The deliverable for 'Graph Tran-SMOTE Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_evidence.json, src/cetra_aml/augmentation/rare_event.py, docs/phase_8_report.md

### P038 — Graph Augmentation and Edge-Drop Experiments

- Canonical number: 38
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P037
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P038: Graph Augmentation and Edge-Drop Experiments.
- Acceptance: The deliverable for 'Graph Augmentation and Edge-Drop Experiments' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_evidence.json, src/cetra_aml/augmentation/rare_event.py, docs/phase_8_report.md

### P039 — LLM-Guided Illicit Subgraph Synthesis

- Canonical number: 39
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P038
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P039: LLM-Guided Illicit Subgraph Synthesis.
- Acceptance: The deliverable for 'LLM-Guided Illicit Subgraph Synthesis' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_synthesis_evidence.json, src/cetra_aml/augmentation/synthesis.py, src/cetra_aml/schemas/synthetic_scenario.schema.json

### P040 — Synthetic-Graph Realism and Contamination Validation

- Canonical number: 40
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P039
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P040: Synthetic-Graph Realism and Contamination Validation.
- Acceptance: The deliverable for 'Synthetic-Graph Realism and Contamination Validation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_realism_evidence.json, src/cetra_aml/augmentation/realism.py, docs/phase_8_report.md

### P041 — Label-Scarcity Experiments

- Canonical number: 41
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P040
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P041: Label-Scarcity Experiments.
- Acceptance: The deliverable for 'Label-Scarcity Experiments' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_scarcity_evidence.json, configs/models/phase8/frozen_scarcity.yaml, docs/phase_8_report.md

### P042 — Unified Imbalance-Handling Benchmark

- Canonical number: 42
- Category: Class Imbalance and Data Scarcity
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P041
- Datasets: amlsim
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P042: Unified Imbalance-Handling Benchmark.
- Acceptance: The deliverable for 'Unified Imbalance-Handling Benchmark' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase8_evidence.json, evaluation_registry/phase8_figure_data.json, configs/models/phase8/frozen_methods.yaml, docs/phase_8_report.md, docs/cetra_rare_architecture.md

## Phase 9

### P043 — GNNExplainer Integration

- Canonical number: 43
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P042
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P043: GNNExplainer Integration.
- Acceptance: The deliverable for 'GNNExplainer Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P044 — PGExplainer Integration

- Canonical number: 44
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P043
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P044: PGExplainer Integration.
- Acceptance: The deliverable for 'PGExplainer Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P045 — GraphLIME Integration

- Canonical number: 45
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P044
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P045: GraphLIME Integration.
- Acceptance: The deliverable for 'GraphLIME Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P046 — SHAP and TreeSHAP Baselines

- Canonical number: 46
- Category: Explainable Graph Intelligence
- Status: complete
- Owner role: explainability_researcher
- Dependencies: P045
- Datasets: ethereum_fraud
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P046: SHAP and TreeSHAP Baselines.
- Acceptance: The deliverable for 'SHAP and TreeSHAP Baselines' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/explain/phase9a.py, configs/models/phase9a/canonical.yaml, evaluation_registry/phase9a_explanation_firewall.yaml, evaluation_registry/phase9a_global_shap.json, evaluation_registry/phase9a_diagnostics.json, evaluation_registry/phase9a_evidence.json, docs/phase_9a_report.md, tests/test_phase9a.py

### P047 — Attention-Based Explanation Baseline

- Canonical number: 47
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P046
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P047: Attention-Based Explanation Baseline.
- Acceptance: The deliverable for 'Attention-Based Explanation Baseline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P048 — Node-Level Explanation Generation

- Canonical number: 48
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P047
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P048: Node-Level Explanation Generation.
- Acceptance: The deliverable for 'Node-Level Explanation Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P049 — Edge-Level Explanation Generation

- Canonical number: 49
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P048
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P049: Edge-Level Explanation Generation.
- Acceptance: The deliverable for 'Edge-Level Explanation Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P050 — Feature-Level Explanation Generation

- Canonical number: 50
- Category: Explainable Graph Intelligence
- Status: complete
- Owner role: explainability_researcher
- Dependencies: P049
- Datasets: ethereum_fraud
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P050: Feature-Level Explanation Generation.
- Acceptance: The deliverable for 'Feature-Level Explanation Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: src/cetra_aml/schemas/phase9a_local_explanation.schema.json, evaluation_registry/ethereum_feature_provenance.yaml, evaluation_registry/phase9a_local_explanations.json, evaluation_registry/phase9a_artifact_registry.yaml, docs/feature_explanation_contract.md, scripts/validate_phase9a.py, tests/test_phase9a.py

### P051 — Subgraph-Level Explanation Generation

- Canonical number: 51
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P050
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P051: Subgraph-Level Explanation Generation.
- Acceptance: The deliverable for 'Subgraph-Level Explanation Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

## Phase 10

### P052 — Jointly Learned Explanatory Graph Mask

- Canonical number: 52
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P051
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P052: Jointly Learned Explanatory Graph Mask.
- Acceptance: The deliverable for 'Jointly Learned Explanatory Graph Mask' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P053 — Laundering-Motif Alignment for Explanations

- Canonical number: 53
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P052
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P053: Laundering-Motif Alignment for Explanations.
- Acceptance: The deliverable for 'Laundering-Motif Alignment for Explanations' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P054 — Explanation Fidelity Evaluation

- Canonical number: 54
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P053
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P054: Explanation Fidelity Evaluation.
- Acceptance: The deliverable for 'Explanation Fidelity Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P055 — Explanation Comprehensiveness and Sufficiency Evaluation

- Canonical number: 55
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P054
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P055: Explanation Comprehensiveness and Sufficiency Evaluation.
- Acceptance: The deliverable for 'Explanation Comprehensiveness and Sufficiency Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P056 — Explanation Sparsity and Connectedness Evaluation

- Canonical number: 56
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P055
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P056: Explanation Sparsity and Connectedness Evaluation.
- Acceptance: The deliverable for 'Explanation Sparsity and Connectedness Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P057 — Explanation Stability Evaluation

- Canonical number: 57
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P056
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P057: Explanation Stability Evaluation.
- Acceptance: The deliverable for 'Explanation Stability Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P058 — Explanation Uncertainty Evaluation

- Canonical number: 58
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P057
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P058: Explanation Uncertainty Evaluation.
- Acceptance: The deliverable for 'Explanation Uncertainty Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P059 — Matched-Budget Explainer Benchmark

- Canonical number: 59
- Category: Explainable Graph Intelligence
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P058
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P059: Matched-Budget Explainer Benchmark.
- Acceptance: The deliverable for 'Matched-Budget Explainer Benchmark' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

## Phase 11

### P060 — Prediction Probability Calibration

- Canonical number: 60
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P059
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P060: Prediction Probability Calibration.
- Acceptance: The deliverable for 'Prediction Probability Calibration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P061 — Platt Scaling Integration

- Canonical number: 61
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P060
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P061: Platt Scaling Integration.
- Acceptance: The deliverable for 'Platt Scaling Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P062 — Isotonic Regression Integration

- Canonical number: 62
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P061
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P062: Isotonic Regression Integration.
- Acceptance: The deliverable for 'Isotonic Regression Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P063 — Reliability and Calibration Analysis

- Canonical number: 63
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P062
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P063: Reliability and Calibration Analysis.
- Acceptance: The deliverable for 'Reliability and Calibration Analysis' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P064 — Confidence-Interval Estimation

- Canonical number: 64
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P063
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P064: Confidence-Interval Estimation.
- Acceptance: The deliverable for 'Confidence-Interval Estimation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P065 — Low-Confidence Abstention Mechanism

- Canonical number: 65
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P064
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P065: Low-Confidence Abstention Mechanism.
- Acceptance: The deliverable for 'Low-Confidence Abstention Mechanism' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P066 — Selective GNN-to-LLM Escalation

- Canonical number: 66
- Category: Confidence and Decision Governance
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P065
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P066: Selective GNN-to-LLM Escalation.
- Acceptance: The deliverable for 'Selective GNN-to-LLM Escalation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P067 — Fixed Alert-Budget Thresholding

- Canonical number: 67
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P066
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P067: Fixed Alert-Budget Thresholding.
- Acceptance: The deliverable for 'Fixed Alert-Budget Thresholding' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

### P068 — Investigator Review-Capacity Evaluation

- Canonical number: 68
- Category: Confidence and Decision Governance
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P067
- Datasets: ethereum_fraud, elliptic2
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P068: Investigator Review-Capacity Evaluation.
- Acceptance: The deliverable for 'Investigator Review-Capacity Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_11_report.md, docs/risk_governance_contract.md, evaluation_registry/phase11_evidence.json

## Phase 12

### P069 — AML Knowledge-Corpus Source Definition

- Canonical number: 69
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P068
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P069: AML Knowledge-Corpus Source Definition.
- Acceptance: The deliverable for 'AML Knowledge-Corpus Source Definition' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P070 — FATF Document Collection

- Canonical number: 70
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P069
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P070: FATF Document Collection.
- Acceptance: The deliverable for 'FATF Document Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P071 — OFAC Guidance and Sanctions Document Collection

- Canonical number: 71
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P070
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P071: OFAC Guidance and Sanctions Document Collection.
- Acceptance: The deliverable for 'OFAC Guidance and Sanctions Document Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P072 — Virtual-Asset Regulatory Guidance Collection

- Canonical number: 72
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P071
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P072: Virtual-Asset Regulatory Guidance Collection.
- Acceptance: The deliverable for 'Virtual-Asset Regulatory Guidance Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P073 — Public Enforcement-Case Collection

- Canonical number: 73
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P072
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P073: Public Enforcement-Case Collection.
- Acceptance: The deliverable for 'Public Enforcement-Case Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P074 — Cryptocurrency Laundering-Typology Collection

- Canonical number: 74
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P073
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P074: Cryptocurrency Laundering-Typology Collection.
- Acceptance: The deliverable for 'Cryptocurrency Laundering-Typology Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P075 — Public Threat-Intelligence Report Collection

- Canonical number: 75
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P074
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P075: Public Threat-Intelligence Report Collection.
- Acceptance: The deliverable for 'Public Threat-Intelligence Report Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P076 — Historical Cryptocurrency Crime-Case Collection

- Canonical number: 76
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P075
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P076: Historical Cryptocurrency Crime-Case Collection.
- Acceptance: The deliverable for 'Historical Cryptocurrency Crime-Case Collection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P077 — Knowledge-Corpus Licensing and Provenance Audit

- Canonical number: 77
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P076
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P077: Knowledge-Corpus Licensing and Provenance Audit.
- Acceptance: The deliverable for 'Knowledge-Corpus Licensing and Provenance Audit' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

### P078 — Document Versioning and Checksum Registry

- Canonical number: 78
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P077
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P078: Document Versioning and Checksum Registry.
- Acceptance: The deliverable for 'Document Versioning and Checksum Registry' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_12_recovery_report.md, knowledge_registry/phase12_v2_sources.json, knowledge_registry/phase12_v2_snapshot.json, evaluation_registry/phase12_recovery_evidence.json, docs/knowledge_corpus_contract.md, docs/phase_12_report.md, knowledge_registry/phase12_sources.json, knowledge_registry/phase12_snapshot.json, evaluation_registry/phase12_corpus_evidence.json

## Phase 13

### P079 — PDF, HTML and Structured-Document Parsing

- Canonical number: 79
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P078
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P079: PDF, HTML and Structured-Document Parsing.
- Acceptance: The deliverable for 'PDF, HTML and Structured-Document Parsing' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_13_report.md, docs/knowledge_preparation_contract.md, knowledge_registry/phase13_normalized_snapshot.json, knowledge_registry/phase13_documents.json, knowledge_registry/phase13_chunks.json, knowledge_registry/phase13_anchors.json, knowledge_registry/phase13_structured_authority.json, knowledge_registry/phase13_chunking_policy.yaml, knowledge_registry/phase13_page_assessment.json, src/cetra_aml/schemas/phase13.schema.json, src/cetra_aml/schemas/phase13_acceptance.schema.json, evaluation_registry/phase13_evidence.json, evaluation_registry/research_claims_phase13.yaml, scripts/build_phase13_corpus.py, scripts/validate_phase13.py, tests/test_phase13.py

### P080 — Document Cleaning and Deduplication

- Canonical number: 80
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P079
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P080: Document Cleaning and Deduplication.
- Acceptance: The deliverable for 'Document Cleaning and Deduplication' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_13_report.md, docs/knowledge_preparation_contract.md, knowledge_registry/phase13_normalized_snapshot.json, knowledge_registry/phase13_documents.json, knowledge_registry/phase13_chunks.json, knowledge_registry/phase13_anchors.json, knowledge_registry/phase13_structured_authority.json, knowledge_registry/phase13_chunking_policy.yaml, knowledge_registry/phase13_page_assessment.json, src/cetra_aml/schemas/phase13.schema.json, src/cetra_aml/schemas/phase13_acceptance.schema.json, evaluation_registry/phase13_evidence.json, evaluation_registry/research_claims_phase13.yaml, scripts/build_phase13_corpus.py, scripts/validate_phase13.py, tests/test_phase13.py

### P081 — AML-Specific Chunking Strategy

- Canonical number: 81
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P080
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P081: AML-Specific Chunking Strategy.
- Acceptance: The deliverable for 'AML-Specific Chunking Strategy' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_13_report.md, docs/knowledge_preparation_contract.md, knowledge_registry/phase13_normalized_snapshot.json, knowledge_registry/phase13_documents.json, knowledge_registry/phase13_chunks.json, knowledge_registry/phase13_anchors.json, knowledge_registry/phase13_structured_authority.json, knowledge_registry/phase13_chunking_policy.yaml, knowledge_registry/phase13_page_assessment.json, src/cetra_aml/schemas/phase13.schema.json, src/cetra_aml/schemas/phase13_acceptance.schema.json, evaluation_registry/phase13_evidence.json, evaluation_registry/research_claims_phase13.yaml, scripts/build_phase13_corpus.py, scripts/validate_phase13.py, tests/test_phase13.py

### P082 — Page, Section, Jurisdiction and Date Metadata Extraction

- Canonical number: 82
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P081
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P082: Page, Section, Jurisdiction and Date Metadata Extraction.
- Acceptance: The deliverable for 'Page, Section, Jurisdiction and Date Metadata Extraction' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_13_report.md, docs/knowledge_preparation_contract.md, knowledge_registry/phase13_normalized_snapshot.json, knowledge_registry/phase13_documents.json, knowledge_registry/phase13_chunks.json, knowledge_registry/phase13_anchors.json, knowledge_registry/phase13_structured_authority.json, knowledge_registry/phase13_chunking_policy.yaml, knowledge_registry/phase13_page_assessment.json, src/cetra_aml/schemas/phase13.schema.json, src/cetra_aml/schemas/phase13_acceptance.schema.json, evaluation_registry/phase13_evidence.json, evaluation_registry/research_claims_phase13.yaml, scripts/build_phase13_corpus.py, scripts/validate_phase13.py, tests/test_phase13.py

### P083 — Knowledge-Corpus Quality Validation

- Canonical number: 83
- Category: AML Knowledge Base Development
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P082
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P083: Knowledge-Corpus Quality Validation.
- Acceptance: The deliverable for 'Knowledge-Corpus Quality Validation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_13_report.md, docs/knowledge_preparation_contract.md, knowledge_registry/phase13_normalized_snapshot.json, knowledge_registry/phase13_documents.json, knowledge_registry/phase13_chunks.json, knowledge_registry/phase13_anchors.json, knowledge_registry/phase13_structured_authority.json, knowledge_registry/phase13_chunking_policy.yaml, knowledge_registry/phase13_page_assessment.json, src/cetra_aml/schemas/phase13.schema.json, src/cetra_aml/schemas/phase13_acceptance.schema.json, evaluation_registry/phase13_evidence.json, evaluation_registry/research_claims_phase13.yaml, scripts/build_phase13_corpus.py, scripts/validate_phase13.py, tests/test_phase13.py

## Phase 14

### P084 — Sentence-Transformer Embedding Pipeline

- Canonical number: 84
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P083
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P084: Sentence-Transformer Embedding Pipeline.
- Acceptance: The deliverable for 'Sentence-Transformer Embedding Pipeline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P085 — FAISS Vector Index Development

- Canonical number: 85
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P084
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P085: FAISS Vector Index Development.
- Acceptance: The deliverable for 'FAISS Vector Index Development' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P086 — ChromaDB Vector Index Alternative

- Canonical number: 86
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P085
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P086: ChromaDB Vector Index Alternative.
- Acceptance: The deliverable for 'ChromaDB Vector Index Alternative' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P087 — BM25 Lexical Retrieval Baseline

- Canonical number: 87
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P086
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P087: BM25 Lexical Retrieval Baseline.
- Acceptance: The deliverable for 'BM25 Lexical Retrieval Baseline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P088 — Dense Semantic Retrieval Baseline

- Canonical number: 88
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P087
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P088: Dense Semantic Retrieval Baseline.
- Acceptance: The deliverable for 'Dense Semantic Retrieval Baseline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P089 — Hybrid Lexical-Semantic Retrieval

- Canonical number: 89
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P088
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P089: Hybrid Lexical-Semantic Retrieval.
- Acceptance: The deliverable for 'Hybrid Lexical-Semantic Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P090 — Metadata-Filtered Retrieval

- Canonical number: 90
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P089
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P090: Metadata-Filtered Retrieval.
- Acceptance: The deliverable for 'Metadata-Filtered Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P091 — Jurisdiction-Aware Retrieval

- Canonical number: 91
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P090
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P091: Jurisdiction-Aware Retrieval.
- Acceptance: The deliverable for 'Jurisdiction-Aware Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P092 — Date- and Version-Aware Retrieval

- Canonical number: 92
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P091
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P092: Date- and Version-Aware Retrieval.
- Acceptance: The deliverable for 'Date- and Version-Aware Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

### P093 — Cross-Encoder Reranking

- Canonical number: 93
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P092
- Datasets: none declared
- Metrics: index_integrity, citation_lineage, backend_parity, engineering_latency
- Expected output: Versioned, reviewable artifact(s) for P093: Cross-Encoder Reranking.
- Acceptance: The deliverable for 'Cross-Encoder Reranking' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_14_report.md, docs/retrieval_contract.md, evaluation_registry/phase14_evidence.json, knowledge_registry/phase14_retrieval_snapshot.json, scripts/validate_phase14.py

## Phase 15

### P094 — Prediction-Only Retrieval Query Baseline

- Canonical number: 94
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P093
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P094: Prediction-Only Retrieval Query Baseline.
- Acceptance: The deliverable for 'Prediction-Only Retrieval Query Baseline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P095 — Raw Transaction-Summary Query Baseline

- Canonical number: 95
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P094
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P095: Raw Transaction-Summary Query Baseline.
- Acceptance: The deliverable for 'Raw Transaction-Summary Query Baseline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P096 — Graph-Explanation Serialization

- Canonical number: 96
- Category: Retrieval-Augmented Generation Pipeline
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P095
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P096: Graph-Explanation Serialization.
- Acceptance: The deliverable for 'Graph-Explanation Serialization' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P097 — Explanation-Conditioned Structured Query Generation

- Canonical number: 97
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P096
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P097: Explanation-Conditioned Structured Query Generation.
- Acceptance: The deliverable for 'Explanation-Conditioned Structured Query Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P098 — Motif-Aware Retrieval Query Generation

- Canonical number: 98
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P097
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P098: Motif-Aware Retrieval Query Generation.
- Acceptance: The deliverable for 'Motif-Aware Retrieval Query Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P099 — Confidence-Aware Retrieval Query Generation

- Canonical number: 99
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P098
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P099: Confidence-Aware Retrieval Query Generation.
- Acceptance: The deliverable for 'Confidence-Aware Retrieval Query Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P100 — Similar Historical-Case Retrieval

- Canonical number: 100
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P099
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P100: Similar Historical-Case Retrieval.
- Acceptance: The deliverable for 'Similar Historical-Case Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P101 — Regulation and Typology Retrieval

- Canonical number: 101
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P100
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P101: Regulation and Typology Retrieval.
- Acceptance: The deliverable for 'Regulation and Typology Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

### P102 — Threat-Intelligence Retrieval

- Canonical number: 102
- Category: Retrieval-Augmented Generation Pipeline
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P101
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P102: Threat-Intelligence Retrieval.
- Acceptance: The deliverable for 'Threat-Intelligence Retrieval' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/retrieval_query_contract.md, docs/phase_15_report.md, knowledge_registry/phase15_query_snapshot.json, evaluation_registry/phase15_retrieval_results.json, scripts/validate_phase15.py

## Phase 16

### P103 — Retrieval Relevance-Judgment Dataset

- Canonical number: 103
- Category: Retrieval-Augmented Generation Pipeline
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P102
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P103: Retrieval Relevance-Judgment Dataset.
- Acceptance: The deliverable for 'Retrieval Relevance-Judgment Dataset' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P104 — Multi-Annotator Retrieval Evaluation

- Canonical number: 104
- Category: Retrieval-Augmented Generation Pipeline
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P103
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P104: Multi-Annotator Retrieval Evaluation.
- Acceptance: The deliverable for 'Multi-Annotator Retrieval Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P105 — Recall@K, Precision@K, MRR and nDCG Evaluation

- Canonical number: 105
- Category: Retrieval-Augmented Generation Pipeline
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P104
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P105: Recall@K, Precision@K, MRR and nDCG Evaluation.
- Acceptance: The deliverable for 'Recall@K, Precision@K, MRR and nDCG Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P106 — Retrieval Query Sensitivity Testing

- Canonical number: 106
- Category: Retrieval-Augmented Generation Pipeline
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P105
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P106: Retrieval Query Sensitivity Testing.
- Acceptance: The deliverable for 'Retrieval Query Sensitivity Testing' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P107 — Knowledge-Corpus Version Sensitivity Testing

- Canonical number: 107
- Category: Retrieval-Augmented Generation Pipeline
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P106
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P107: Knowledge-Corpus Version Sensitivity Testing.
- Acceptance: The deliverable for 'Knowledge-Corpus Version Sensitivity Testing' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

### P108 — Explanation-Conditioned Retrieval Benchmark

- Canonical number: 108
- Category: Retrieval-Augmented Generation Pipeline
- Status: planned
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P107
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P108: Explanation-Conditioned Retrieval Benchmark.
- Acceptance: The deliverable for 'Explanation-Conditioned Retrieval Benchmark' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: not yet applicable

## Phase 17

### P109 — Open-Source and API-Based LLM Evaluation

- Canonical number: 109
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P108
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P109: Open-Source and API-Based LLM Evaluation.
- Acceptance: The deliverable for 'Open-Source and API-Based LLM Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

### P110 — Prompt and Output-Schema Design

- Canonical number: 110
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P109
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P110: Prompt and Output-Schema Design.
- Acceptance: The deliverable for 'Prompt and Output-Schema Design' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

### P111 — Structured Investigation-Context Builder

- Canonical number: 111
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P110
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P111: Structured Investigation-Context Builder.
- Acceptance: The deliverable for 'Structured Investigation-Context Builder' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

### P112 — Prediction–Explanation–Evidence Fusion

- Canonical number: 112
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P111
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P112: Prediction–Explanation–Evidence Fusion.
- Acceptance: The deliverable for 'Prediction–Explanation–Evidence Fusion' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

### P113 — Evidence-Grounded AML Report Generator

- Canonical number: 113
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P112
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P113: Evidence-Grounded AML Report Generator.
- Acceptance: The deliverable for 'Evidence-Grounded AML Report Generator' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

### P114 — Passage-Level Citation Generation

- Canonical number: 114
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P113
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P114: Passage-Level Citation Generation.
- Acceptance: The deliverable for 'Passage-Level Citation Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

### P115 — Citation-to-Source Verification

- Canonical number: 115
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P114
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P115: Citation-to-Source Verification.
- Acceptance: The deliverable for 'Citation-to-Source Verification' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_17_report.md, docs/grounded_report_contract.md, evaluation_registry/phase17_evidence.json, knowledge_registry/phase17_plan.json

## Phase 18

### P116 — Unsupported-Claim Detection

- Canonical number: 116
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P115
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P116: Unsupported-Claim Detection.
- Acceptance: The deliverable for 'Unsupported-Claim Detection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P117 — Contradiction Detection

- Canonical number: 117
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P116
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P117: Contradiction Detection.
- Acceptance: The deliverable for 'Contradiction Detection' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P118 — Evidence Sufficiency Classification

- Canonical number: 118
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P117
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P118: Evidence Sufficiency Classification.
- Acceptance: The deliverable for 'Evidence Sufficiency Classification' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P119 — Hallucination Guardrails

- Canonical number: 119
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P118
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P119: Hallucination Guardrails.
- Acceptance: The deliverable for 'Hallucination Guardrails' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P120 — Legal-Conclusion Prevention Rules

- Canonical number: 120
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P119
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P120: Legal-Conclusion Prevention Rules.
- Acceptance: The deliverable for 'Legal-Conclusion Prevention Rules' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P121 — Risk-versus-Proof Language Controls

- Canonical number: 121
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P120
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P121: Risk-versus-Proof Language Controls.
- Acceptance: The deliverable for 'Risk-versus-Proof Language Controls' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P122 — Report Regeneration After Evidence Changes

- Canonical number: 122
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P121
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P122: Report Regeneration After Evidence Changes.
- Acceptance: The deliverable for 'Report Regeneration After Evidence Changes' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P123 — Citation Precision and Citation Coverage Evaluation

- Canonical number: 123
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P122
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P123: Citation Precision and Citation Coverage Evaluation.
- Acceptance: The deliverable for 'Citation Precision and Citation Coverage Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P124 — Unsupported-Claim Rate Evaluation

- Canonical number: 124
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P123
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P124: Unsupported-Claim Rate Evaluation.
- Acceptance: The deliverable for 'Unsupported-Claim Rate Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P125 — Blinded Investigation-Report Assessment

- Canonical number: 125
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P124
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P125: Blinded Investigation-Report Assessment.
- Acceptance: The deliverable for 'Blinded Investigation-Report Assessment' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

### P126 — GNN-Only, LLM-Only and GNN–RAG Comparison

- Canonical number: 126
- Category: Grounded LLM and Report Generation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P125
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P126: GNN-Only, LLM-Only and GNN–RAG Comparison.
- Acceptance: The deliverable for 'GNN-Only, LLM-Only and GNN–RAG Comparison' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_18_report.md, docs/report_safety_contract.md, docs/report_assessment_contract.md, knowledge_registry/phase18_policy_registry.yaml, evaluation_registry/phase18_fixture_results.json, evaluation_registry/phase18_evidence.json

## Phase 19

### P127 — Contrastive Temporal GNN Integration

- Canonical number: 127
- Category: Full CETRA-AML Integration
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P126
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P127: Contrastive Temporal GNN Integration.
- Acceptance: The deliverable for 'Contrastive Temporal GNN Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P128 — Node and Subgraph Detection Integration

- Canonical number: 128
- Category: Full CETRA-AML Integration
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P127
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P128: Node and Subgraph Detection Integration.
- Acceptance: The deliverable for 'Node and Subgraph Detection Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P129 — Intrinsic Explanation-Mask Integration

- Canonical number: 129
- Category: Full CETRA-AML Integration
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P128
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P129: Intrinsic Explanation-Mask Integration.
- Acceptance: The deliverable for 'Intrinsic Explanation-Mask Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P130 — Calibrated Confidence Integration

- Canonical number: 130
- Category: Full CETRA-AML Integration
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P129
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P130: Calibrated Confidence Integration.
- Acceptance: The deliverable for 'Calibrated Confidence Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P131 — Explanation-to-Retrieval Alignment

- Canonical number: 131
- Category: Full CETRA-AML Integration
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P130
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P131: Explanation-to-Retrieval Alignment.
- Acceptance: The deliverable for 'Explanation-to-Retrieval Alignment' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P132 — Retrieval-to-Report Integration

- Canonical number: 132
- Category: Full CETRA-AML Integration
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P131
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P132: Retrieval-to-Report Integration.
- Acceptance: The deliverable for 'Retrieval-to-Report Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P133 — End-to-End CETRA-AML Inference Pipeline

- Canonical number: 133
- Category: Full CETRA-AML Integration
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P132
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P133: End-to-End CETRA-AML Inference Pipeline.
- Acceptance: The deliverable for 'End-to-End CETRA-AML Inference Pipeline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P134 — Machine-Readable Investigation Package Generation

- Canonical number: 134
- Category: Full CETRA-AML Integration
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P133
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P134: Machine-Readable Investigation Package Generation.
- Acceptance: The deliverable for 'Machine-Readable Investigation Package Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P135 — Batch Case-Processing Pipeline

- Canonical number: 135
- Category: Full CETRA-AML Integration
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P134
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P135: Batch Case-Processing Pipeline.
- Acceptance: The deliverable for 'Batch Case-Processing Pipeline' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P136 — Failure Recovery and Audit Logging

- Canonical number: 136
- Category: Full CETRA-AML Integration
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P135
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P136: Failure Recovery and Audit Logging.
- Acceptance: The deliverable for 'Failure Recovery and Audit Logging' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

### P137 — End-to-End Latency and Resource Profiling

- Canonical number: 137
- Category: Full CETRA-AML Integration
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P136
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P137: End-to-End Latency and Resource Profiling.
- Acceptance: The deliverable for 'End-to-End Latency and Resource Profiling' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/phase_19_report.md, docs/cetra_aml_integration_contract.md, evaluation_registry/phase19_evidence.json, evaluation_registry/phase19_batch_manifest.json, tests/test_phase19.py

## Phase 20

### P138 — Investigator Dashboard Requirements

- Canonical number: 138
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P137
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P138: Investigator Dashboard Requirements.
- Acceptance: The deliverable for 'Investigator Dashboard Requirements' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P139 — Interactive Transaction-Graph Viewer

- Canonical number: 139
- Category: Investigator Platform
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P138
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P139: Interactive Transaction-Graph Viewer.
- Acceptance: The deliverable for 'Interactive Transaction-Graph Viewer' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P140 — Wallet and Transaction Explorer

- Canonical number: 140
- Category: Investigator Platform
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P139
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P140: Wallet and Transaction Explorer.
- Acceptance: The deliverable for 'Wallet and Transaction Explorer' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P141 — Suspicious Path and Subgraph Highlighting

- Canonical number: 141
- Category: Investigator Platform
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P140
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P141: Suspicious Path and Subgraph Highlighting.
- Acceptance: The deliverable for 'Suspicious Path and Subgraph Highlighting' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P142 — Temporal Fund-Flow Visualization

- Canonical number: 142
- Category: Investigator Platform
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P141
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P142: Temporal Fund-Flow Visualization.
- Acceptance: The deliverable for 'Temporal Fund-Flow Visualization' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P143 — Model Risk and Confidence Panel

- Canonical number: 143
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P142
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P143: Model Risk and Confidence Panel.
- Acceptance: The deliverable for 'Model Risk and Confidence Panel' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P144 — Explanation Panel

- Canonical number: 144
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P143
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P144: Explanation Panel.
- Acceptance: The deliverable for 'Explanation Panel' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P145 — Retrieved Evidence and Citation Panel

- Canonical number: 145
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P144
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P145: Retrieved Evidence and Citation Panel.
- Acceptance: The deliverable for 'Retrieved Evidence and Citation Panel' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P146 — Similar Historical-Case Panel

- Canonical number: 146
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P145
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P146: Similar Historical-Case Panel.
- Acceptance: The deliverable for 'Similar Historical-Case Panel' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P147 — Investigation Report Review and Export

- Canonical number: 147
- Category: Investigator Platform
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P146
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P147: Investigation Report Review and Export.
- Acceptance: The deliverable for 'Investigation Report Review and Export' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P148 — Analyst Feedback Capture

- Canonical number: 148
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P147
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P148: Analyst Feedback Capture.
- Acceptance: The deliverable for 'Analyst Feedback Capture' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P149 — Streamlit Dashboard Integration

- Canonical number: 149
- Category: Investigator Platform
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P148
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P149: Streamlit Dashboard Integration.
- Acceptance: The deliverable for 'Streamlit Dashboard Integration' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

### P150 — Dashboard Usability and Workflow Testing

- Canonical number: 150
- Category: Investigator Platform
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P149
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P150: Dashboard Usability and Workflow Testing.
- Acceptance: The deliverable for 'Dashboard Usability and Workflow Testing' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase20_evidence.json, evaluation_registry/phase20_requirements.json, docs/phase_20_report.md

## Phase 21

### P151 — Unified Predictive Evaluation Framework

- Canonical number: 151
- Category: Evaluation and Research Validation
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P150
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P151: Unified Predictive Evaluation Framework.
- Acceptance: The deliverable for 'Unified Predictive Evaluation Framework' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P152 — PR-AUC and Minority-Class Performance Evaluation

- Canonical number: 152
- Category: Evaluation and Research Validation
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P151
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P152: PR-AUC and Minority-Class Performance Evaluation.
- Acceptance: The deliverable for 'PR-AUC and Minority-Class Performance Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P153 — Temporal Generalization Evaluation

- Canonical number: 153
- Category: Evaluation and Research Validation
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P152
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P153: Temporal Generalization Evaluation.
- Acceptance: The deliverable for 'Temporal Generalization Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P154 — Rolling-Fold Evaluation

- Canonical number: 154
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P153
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P154: Rolling-Fold Evaluation.
- Acceptance: The deliverable for 'Rolling-Fold Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P155 — Inductive Unseen-Entity Evaluation

- Canonical number: 155
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P154
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P155: Inductive Unseen-Entity Evaluation.
- Acceptance: The deliverable for 'Inductive Unseen-Entity Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P156 — Held-Out Laundering-Typology Evaluation

- Canonical number: 156
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P155
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P156: Held-Out Laundering-Typology Evaluation.
- Acceptance: The deliverable for 'Held-Out Laundering-Typology Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P157 — Cross-Dataset Transfer Evaluation

- Canonical number: 157
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P156
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P157: Cross-Dataset Transfer Evaluation.
- Acceptance: The deliverable for 'Cross-Dataset Transfer Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P158 — Bitcoin-to-Ethereum Stress Evaluation

- Canonical number: 158
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P157
- Datasets: elliptic, ethereum_fraud
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P158: Bitcoin-to-Ethereum Stress Evaluation.
- Acceptance: The deliverable for 'Bitcoin-to-Ethereum Stress Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P159 — Explanation Evaluation Framework

- Canonical number: 159
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P158
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P159: Explanation Evaluation Framework.
- Acceptance: The deliverable for 'Explanation Evaluation Framework' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P160 — RAG Retrieval Evaluation Framework

- Canonical number: 160
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P159
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P160: RAG Retrieval Evaluation Framework.
- Acceptance: The deliverable for 'RAG Retrieval Evaluation Framework' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P161 — Generated-Report Evaluation Framework

- Canonical number: 161
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P160
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P161: Generated-Report Evaluation Framework.
- Acceptance: The deliverable for 'Generated-Report Evaluation Framework' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P162 — Operational Latency and Throughput Evaluation

- Canonical number: 162
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P161
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P162: Operational Latency and Throughput Evaluation.
- Acceptance: The deliverable for 'Operational Latency and Throughput Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P163 — Peak RAM and VRAM Evaluation

- Canonical number: 163
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P162
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P163: Peak RAM and VRAM Evaluation.
- Acceptance: The deliverable for 'Peak RAM and VRAM Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P164 — Robustness and Adversarial-Camouflage Evaluation

- Canonical number: 164
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P163
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P164: Robustness and Adversarial-Camouflage Evaluation.
- Acceptance: The deliverable for 'Robustness and Adversarial-Camouflage Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P165 — Fairness and Governance Diagnostics

- Canonical number: 165
- Category: Evaluation and Research Validation
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P164
- Datasets: none declared
- Metrics: inference_latency, peak_ram, throughput, review_load
- Expected output: Versioned, reviewable artifact(s) for P165: Fairness and Governance Diagnostics.
- Acceptance: The deliverable for 'Fairness and Governance Diagnostics' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P166 — Five-Seed Experimental Protocol

- Canonical number: 166
- Category: Evaluation and Research Validation
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P165
- Datasets: none declared
- Metrics: five_seed_protocol, paired_bootstrap_ci, effect_sizes, paired_significance_tests
- Expected output: Versioned, reviewable artifact(s) for P166: Five-Seed Experimental Protocol.
- Acceptance: The deliverable for 'Five-Seed Experimental Protocol' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P167 — Bootstrap Confidence-Interval Analysis

- Canonical number: 167
- Category: Evaluation and Research Validation
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P166
- Datasets: none declared
- Metrics: five_seed_protocol, paired_bootstrap_ci, effect_sizes, paired_significance_tests
- Expected output: Versioned, reviewable artifact(s) for P167: Bootstrap Confidence-Interval Analysis.
- Acceptance: The deliverable for 'Bootstrap Confidence-Interval Analysis' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

### P168 — Statistical Significance and Effect-Size Analysis

- Canonical number: 168
- Category: Evaluation and Research Validation
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P167
- Datasets: none declared
- Metrics: five_seed_protocol, paired_bootstrap_ci, effect_sizes, paired_significance_tests
- Expected output: Versioned, reviewable artifact(s) for P168: Statistical Significance and Effect-Size Analysis.
- Acceptance: The deliverable for 'Statistical Significance and Effect-Size Analysis' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase21_evidence.json, docs/phase_21_report.md

## Phase 22

### P169 — GNN Architecture Benchmark

- Canonical number: 169
- Category: Ablation and Comparative Studies
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P168
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P169: GNN Architecture Benchmark.
- Acceptance: The deliverable for 'GNN Architecture Benchmark' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p169.json, docs/phase_22_report.md

### P170 — Temporal Component Ablation

- Canonical number: 170
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P169
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P170: Temporal Component Ablation.
- Acceptance: The deliverable for 'Temporal Component Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p170.json, docs/phase_22_report.md

### P171 — Contrastive Pretraining Ablation

- Canonical number: 171
- Category: Ablation and Comparative Studies
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P170
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P171: Contrastive Pretraining Ablation.
- Acceptance: The deliverable for 'Contrastive Pretraining Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p171.json, docs/phase_22_report.md

### P172 — KNN Semantic-View Ablation

- Canonical number: 172
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P171
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P172: KNN Semantic-View Ablation.
- Acceptance: The deliverable for 'KNN Semantic-View Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p172.json, docs/phase_22_report.md

### P173 — Imbalance-Handling Ablation

- Canonical number: 173
- Category: Ablation and Comparative Studies
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P172
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P173: Imbalance-Handling Ablation.
- Acceptance: The deliverable for 'Imbalance-Handling Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p173.json, docs/phase_22_report.md

### P174 — Graph-Augmentation Ablation

- Canonical number: 174
- Category: Ablation and Comparative Studies
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P173
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P174: Graph-Augmentation Ablation.
- Acceptance: The deliverable for 'Graph-Augmentation Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p174.json, docs/phase_22_report.md

### P175 — Node-versus-Subgraph Prediction Ablation

- Canonical number: 175
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P174
- Datasets: none declared
- Metrics: illicit_pr_auc, illicit_f1, recall_fixed_alert_budget
- Expected output: Versioned, reviewable artifact(s) for P175: Node-versus-Subgraph Prediction Ablation.
- Acceptance: The deliverable for 'Node-versus-Subgraph Prediction Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p175.json, docs/phase_22_report.md

### P176 — Post-Hoc-versus-Intrinsic Explanation Ablation

- Canonical number: 176
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P175
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P176: Post-Hoc-versus-Intrinsic Explanation Ablation.
- Acceptance: The deliverable for 'Post-Hoc-versus-Intrinsic Explanation Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p176.json, docs/phase_22_report.md

### P177 — Explanation-Stability-Loss Ablation

- Canonical number: 177
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P176
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P177: Explanation-Stability-Loss Ablation.
- Acceptance: The deliverable for 'Explanation-Stability-Loss Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p177.json, docs/phase_22_report.md

### P178 — Motif-Consistency-Loss Ablation

- Canonical number: 178
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P177
- Datasets: none declared
- Metrics: fidelity, sufficiency, sparsity, jaccard_stability, motif_agreement
- Expected output: Versioned, reviewable artifact(s) for P178: Motif-Consistency-Loss Ablation.
- Acceptance: The deliverable for 'Motif-Consistency-Loss Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p178.json, docs/phase_22_report.md

### P179 — Calibration and Abstention Ablation

- Canonical number: 179
- Category: Ablation and Comparative Studies
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P178
- Datasets: none declared
- Metrics: brier_score, expected_calibration_error, abstention_rate, review_load
- Expected output: Versioned, reviewable artifact(s) for P179: Calibration and Abstention Ablation.
- Acceptance: The deliverable for 'Calibration and Abstention Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p179.json, docs/phase_22_report.md

### P180 — Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation

- Canonical number: 180
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P179
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P180: Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation.
- Acceptance: The deliverable for 'Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p180.json, docs/phase_22_report.md

### P181 — Dense-versus-Lexical-versus-Hybrid Retrieval Ablation

- Canonical number: 181
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P180
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P181: Dense-versus-Lexical-versus-Hybrid Retrieval Ablation.
- Acceptance: The deliverable for 'Dense-versus-Lexical-versus-Hybrid Retrieval Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p181.json, docs/phase_22_report.md

### P182 — Reranker Ablation

- Canonical number: 182
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P181
- Datasets: none declared
- Metrics: recall_at_k, precision_at_k, mrr, ndcg
- Expected output: Versioned, reviewable artifact(s) for P182: Reranker Ablation.
- Acceptance: The deliverable for 'Reranker Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p182.json, docs/phase_22_report.md

### P183 — RAG-versus-No-RAG Report Ablation

- Canonical number: 183
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P182
- Datasets: none declared
- Metrics: citation_precision, citation_coverage, unsupported_claim_rate, contradiction_rate
- Expected output: Versioned, reviewable artifact(s) for P183: RAG-versus-No-RAG Report Ablation.
- Acceptance: The deliverable for 'RAG-versus-No-RAG Report Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p183.json, docs/phase_22_report.md

### P184 — Knowledge-Corpus Source Ablation

- Canonical number: 184
- Category: Ablation and Comparative Studies
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P183
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P184: Knowledge-Corpus Source Ablation.
- Acceptance: The deliverable for 'Knowledge-Corpus Source Ablation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p184.json, docs/phase_22_report.md

### P185 — Dashboard-Free Core-System Evaluation

- Canonical number: 185
- Category: Ablation and Comparative Studies
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P184
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P185: Dashboard-Free Core-System Evaluation.
- Acceptance: The deliverable for 'Dashboard-Free Core-System Evaluation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase22_p185.json, docs/phase_22_report.md

## Phase 23

### P186 — Automatic Research Table Generation

- Canonical number: 186
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P185
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P186: Automatic Research Table Generation.
- Acceptance: The deliverable for 'Automatic Research Table Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: publication_registry/tables.yaml, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P187 — Automatic Figure and Graph Generation

- Canonical number: 187
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P186
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P187: Automatic Figure and Graph Generation.
- Acceptance: The deliverable for 'Automatic Figure and Graph Generation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: publication_registry/figures.yaml, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P188 — Failure-Case Catalogue

- Canonical number: 188
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P187
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P188: Failure-Case Catalogue.
- Acceptance: The deliverable for 'Failure-Case Catalogue' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase23_failure_catalogue.json, docs/failure_case_catalogue.md, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P189 — Model Card Creation

- Canonical number: 189
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P188
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P189: Model Card Creation.
- Acceptance: The deliverable for 'Model Card Creation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: publication_registry/phase23_publication_manifest.yaml, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P190 — Dataset Card Finalization

- Canonical number: 190
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P189
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P190: Dataset Card Finalization.
- Acceptance: The deliverable for 'Dataset Card Finalization' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: publication/cards/dataset_elliptic.md, publication/cards/dataset_elliptic_plus_plus.md, publication/cards/dataset_amlsim.md, publication/cards/dataset_ibm_aml_synthetic.md, publication/cards/dataset_elliptic2.md, publication/cards/dataset_ethereum_fraud.md, publication/cards/dataset_amlworld.md, publication/cards/dataset_ieee_cis.md, publication/cards/dataset_paysim.md, publication/cards/dataset_yelpchi.md, publication/cards/dataset_amazon_fraud_graph.md, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P191 — Knowledge-Corpus Card Creation

- Canonical number: 191
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P190
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P191: Knowledge-Corpus Card Creation.
- Acceptance: The deliverable for 'Knowledge-Corpus Card Creation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/cards/knowledge_corpus_card.md, publication/data/knowledge_corpus_card.json, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P192 — Responsible-Use Documentation

- Canonical number: 192
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P191
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P192: Responsible-Use Documentation.
- Acceptance: The deliverable for 'Responsible-Use Documentation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: docs/RESPONSIBLE_USE.md, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

### P193 — Reproducibility Package

- Canonical number: 193
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P192
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P193: Reproducibility Package.
- Acceptance: The deliverable for 'Reproducibility Package' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: reproducibility/MANIFEST.json, scripts/validate_reproducibility.py, evaluation_registry/phase23_evidence.json, docs/phase_23_report.md

## Phase 24

### P194 — Data-Leakage Audit

- Canonical number: 194
- Category: Publication and Delivery
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P193
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P194: Data-Leakage Audit.
- Acceptance: The deliverable for 'Data-Leakage Audit' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase24_p194_leakage_audit.json, docs/phase_24_leakage_audit.md

### P195 — RAG Grounding and Citation Audit

- Canonical number: 195
- Category: Publication and Delivery
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P194
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P195: RAG Grounding and Citation Audit.
- Acceptance: The deliverable for 'RAG Grounding and Citation Audit' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase24_p195_grounding_audit.json, docs/phase_24_grounding_audit.md

### P196 — Research-Claim Audit

- Canonical number: 196
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P195
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P196: Research-Claim Audit.
- Acceptance: The deliverable for 'Research-Claim Audit' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase24_p196_claim_audit.json, publication_registry/phase24_audited_claims.yaml, docs/phase_24_claim_audit.md

### P197 — Clean-Environment Reproduction Audit

- Canonical number: 197
- Category: Publication and Delivery
- Status: partial
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P196
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P197: Clean-Environment Reproduction Audit.
- Acceptance: The deliverable for 'Clean-Environment Reproduction Audit' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: evaluation_registry/phase24_p197_reproduction_audit.json, docs/phase_24_reproduction_audit.md

### P198 — Conference-Paper Writing

- Canonical number: 198
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P197
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P198: Conference-Paper Writing.
- Acceptance: The deliverable for 'Conference-Paper Writing' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: paper/manuscript.md, paper/manuscript.tex, paper/references.bib, paper/audited_claim_ledger.json

### P199 — Capstone Report Writing

- Canonical number: 199
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P198
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P199: Capstone Report Writing.
- Acceptance: The deliverable for 'Capstone Report Writing' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: capstone_report/report.md, capstone_report/report.tex, capstone_report/claim_ledger.json, capstone_report/asset_map.yaml

### P200 — Final Presentation and Demonstration Preparation

- Canonical number: 200
- Category: Publication and Delivery
- Status: complete
- Owner role: PENDING_ASSIGNMENT
- Dependencies: P199
- Datasets: none declared
- Metrics: none declared
- Expected output: Versioned, reviewable artifact(s) for P200: Final Presentation and Demonstration Preparation.
- Acceptance: The deliverable for 'Final Presentation and Demonstration Preparation' is versioned, reproducible, reviewed and linked to artifact evidence.; No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- Artifact evidence: presentation/final_presentation.pptx, presentation/final_presentation.md, presentation/speaker_notes.md, presentation/demo_runbook.md, presentation/demo_checklist.md
