"""Generate deterministic Phase 1 registries, cards, schemas and master ledger.

This script is intentionally contract-only. It never downloads data, runs models,
builds an index, generates a report or creates dashboard output.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")


def write_yaml(path: Path, value: Any) -> None:
    write_text(path, yaml.safe_dump(value, sort_keys=False, allow_unicode=True, width=100))


def phase_for(number: int) -> int:
    ranges = [
        (1, 5),
        (6, 14),
        (15, 19),
        (20, 21),
        (22, 25),
        (26, 28),
        (29, 33),
        (34, 42),
        (43, 51),
        (52, 59),
        (60, 68),
        (69, 78),
        (79, 83),
        (84, 93),
        (94, 102),
        (103, 108),
        (109, 115),
        (116, 126),
        (127, 137),
        (138, 150),
        (151, 168),
        (169, 185),
        (186, 193),
        (194, 200),
    ]
    return next(i for i, (start, end) in enumerate(ranges, 1) if start <= number <= end)


def canonical_tasks() -> list[tuple[int, str, str]]:
    text = (ROOT / "docs/canonical_200_point_plan.md").read_text(encoding="utf-8")
    category = "UNKNOWN"
    tasks: list[tuple[int, str, str]] = []
    for line in text.splitlines():
        if line.startswith("## "):
            category = line[3:].strip()
        match = re.fullmatch(r"(\d+)\. \*\*(.+)\*\*", line)
        if match:
            tasks.append((int(match.group(1)), match.group(2), category))
    if [number for number, _, _ in tasks] != list(range(1, 201)):
        raise RuntimeError("canonical plan must contain exactly the ordered tasks 1..200")
    return tasks


DATASETS = [
    (
        "elliptic",
        "Elliptic",
        ["Elliptic Bitcoin Dataset"],
        "transaction-node",
        "Primary transaction-node benchmark for chronological evaluation, label-scarcity and explanations.",
        "Bitcoin transaction graph; unknown-label denominator and related-transaction leakage risks.",
    ),
    (
        "elliptic_plus_plus",
        "Elliptic++",
        ["Elliptic Plus Plus"],
        "transaction/entity",
        "External behavioural and temporal validation; feature compatibility with Elliptic is not assumed.",
        "Access, exact schema, labels and licence require verification.",
    ),
    (
        "amlsim",
        "AMLSim",
        ["AML Sim"],
        "transaction/entity",
        "Synthetic typology labels, controlled scenarios, held-out-pattern and OOD evaluation.",
        "Synthetic realism and simulator assumptions limit external validity.",
    ),
    (
        "ibm_aml_synthetic",
        "IBM AML synthetic dataset",
        ["IBM AML", "IBM Transactions for AML"],
        "transaction/entity/subgraph",
        "Canonical laundering-pattern evaluation, motif validation and LLM graph-reasoning baseline.",
        "Pattern balance and source/version/licence require verification.",
    ),
    (
        "elliptic2",
        "Elliptic2",
        ["Elliptic 2"],
        "suspicious-subgraph",
        "Disjoint-subgraph evaluation and scalable subgraph learning in declared subset and full-scale modes.",
        "Extreme memory/compute, background-graph leakage and severe imbalance.",
    ),
    (
        "ethereum_fraud",
        "Ethereum fraud dataset",
        ["Ethereum fraud", "Ethereum Kaggle fraud"],
        "account/entity",
        "Account-oriented and cross-chain/domain stress evaluation.",
        "Label provenance, undersampling, licence and graph construction require verification.",
    ),
    (
        "amlworld",
        "AMLworld",
        ["AMLWorld"],
        "PENDING_VERIFICATION",
        "External contrastive-pretraining validation, conditional on verified access, licence and task definition.",
        "Availability, licence, schema and task definition are unverified.",
    ),
    (
        "ieee_cis",
        "IEEE-CIS Fraud Detection",
        ["IEEE-CIS"],
        "tabular/constructed graph",
        "Structured fraud and FinFraud-style LLM baseline plus artificial-graph stress experiment; not native blockchain data.",
        "Artificial relations are not blockchain fund flows; competition terms require verification.",
    ),
    (
        "paysim",
        "PaySim",
        ["PaySim synthetic financial dataset"],
        "transaction/entity",
        "Synthetic pipeline validation and DNN/SHAP baseline; never primary cryptocurrency evidence.",
        "Synthetic mobile-money domain is not cryptocurrency AML.",
    ),
    (
        "yelpchi",
        "YelpChi",
        ["Yelp Chi"],
        "review/user/product fraud graph",
        "Camouflage, graph imbalance, relation aggregation and cross-domain robustness; not an AML network.",
        "Fraud-review domain, non-AML labels and licence/access require verification.",
    ),
    (
        "amazon_fraud_graph",
        "Amazon fraud graph",
        ["Amazon review fraud graph", "Amazon"],
        "review/user/product fraud graph",
        "Camouflage, graph imbalance, relation aggregation and cross-domain robustness; not an AML network.",
        "Fraud-review domain, non-AML labels and licence/access require verification.",
    ),
]


def dataset_registry() -> None:
    records: list[dict[str, Any]] = []
    cards = ROOT / "data_registry/dataset_cards"
    for key, name, aliases, unit, role, limitation in DATASETS:
        record = {
            "id": key,
            "canonical_name": name,
            "aliases": aliases,
            "source_status": "REFERENCED_NOT_ACQUIRED",
            "access_status": "PENDING_VERIFICATION",
            "licence_status": "PENDING_VERIFICATION",
            "raw_format": "PENDING_VERIFICATION",
            "graph_unit": unit,
            "node_types": ["PENDING_VERIFICATION"],
            "edge_types": ["PENDING_VERIFICATION"],
            "task_type": "PENDING_VERIFICATION",
            "label_semantics": "PENDING_VERIFICATION",
            "unknown_label_policy": "Preserve UNKNOWN; never map unknown labels to benign.",
            "timestamp_semantics": "PENDING_VERIFICATION",
            "feature_groups": ["PENDING_VERIFICATION"],
            "intended_project_role": role,
            "applicable_models": ["PENDING_VERIFICATION"],
            "applicable_split_protocols": ["PENDING_VERIFICATION"],
            "expected_scale": "PENDING_VERIFICATION",
            "compute_risk": "HIGH" if key == "elliptic2" else "PENDING_VERIFICATION",
            "known_limitations": [limitation],
            "download_method_placeholder": "PENDING_VERIFICATION; no download performed in Phase 1",
            "checksum_placeholder": "PENDING_VERIFICATION",
            "raw_data_path": f"data_registry/raw/{key}/",
            "processed_data_path": f"data_registry/processed/{key}/",
            "dataset_card_path": f"data_registry/dataset_cards/{key}.md",
            "adapter_class_placeholder": f"cetra_aml.data.{key}.PENDING_IMPLEMENTATION",
            "availability_blocker": "Access, licence, checksum and source version must be verified before integration.",
            "ethical_notes": "Risk research only; preserve provenance, label uncertainty and licence restrictions.",
        }
        records.append(record)
        write_text(
            cards / f"{key}.md",
            f"""# {name} Dataset Card\n\nStatus: **REFERENCED_NOT_ACQUIRED**\n\n## Intended CETRA-AML role\n\n{role}\n\n## Required verification before use\n\n- authoritative source and download method\n- access and licence/permitted-use status\n- raw format, checksum and version\n- graph unit, label and timestamp semantics\n- unknown-label handling and leakage-safe split compatibility\n- expected scale and compute requirements\n\n## Known limitations\n\n{limitation}\n\nThis Phase 1 card is a contract template. It does not represent the dataset as downloaded, integrated or validated.\n""",
        )
    write_yaml(
        ROOT / "data_registry/datasets.yaml", {"schema_version": "1.0.0", "datasets": records}
    )


METRICS: list[tuple[str, str, str, str]] = [
    ("illicit_pr_auc", "illicit-class PR-AUC", "predictive", "maximize"),
    ("precision", "precision", "predictive", "maximize"),
    ("recall", "recall", "predictive", "maximize"),
    ("illicit_f1", "illicit F1", "predictive", "maximize"),
    ("f2", "F2", "predictive", "maximize"),
    ("precision_fixed_recall", "precision at fixed recall", "predictive", "maximize"),
    ("recall_fixed_alert_budget", "recall at fixed alert budget", "predictive", "maximize"),
    ("roc_auc", "ROC-AUC", "predictive", "maximize"),
    ("mcc", "MCC", "predictive", "maximize"),
    ("balanced_accuracy", "balanced accuracy", "predictive", "maximize"),
    ("confusion_matrix", "confusion matrix", "predictive", "diagnostic"),
    ("accuracy", "accuracy", "predictive", "diagnostic_only"),
    ("mean_rolling_fold_performance", "mean rolling-fold performance", "temporal", "maximize"),
    ("worst_fold_performance", "worst-fold performance", "temporal", "maximize"),
    ("future_test_decay", "validation-to-future-test decay", "temporal", "minimize"),
    ("score_drift", "score drift", "temporal", "diagnostic"),
    ("feature_drift", "feature drift", "temporal", "diagnostic"),
    ("embedding_drift", "embedding drift", "temporal", "diagnostic"),
    ("brier_score", "Brier score", "calibration", "minimize"),
    ("expected_calibration_error", "expected calibration error", "calibration", "minimize"),
    ("maximum_calibration_error", "maximum calibration error", "calibration", "minimize"),
    ("calibration_slope", "calibration slope", "calibration", "target_1"),
    ("reliability_diagram", "reliability diagram", "calibration", "diagnostic"),
    ("fidelity", "fidelity", "explanation", "maximize"),
    ("sufficiency", "sufficiency", "explanation", "maximize"),
    ("comprehensiveness", "comprehensiveness", "explanation", "maximize"),
    ("sparsity", "sparsity", "explanation", "maximize"),
    ("connectedness", "connectedness", "explanation", "maximize"),
    ("selected_node_fraction", "selected-node fraction", "explanation", "minimize"),
    ("selected_edge_fraction", "selected-edge fraction", "explanation", "minimize"),
    ("selected_feature_fraction", "selected-feature fraction", "explanation", "minimize"),
    ("jaccard_stability", "Jaccard stability", "explanation", "maximize"),
    ("rank_correlation", "rank correlation", "explanation", "maximize"),
    ("seed_stability", "seed stability", "explanation", "maximize"),
    ("temporal_stability", "temporal stability", "explanation", "maximize"),
    ("motif_agreement", "motif agreement", "explanation", "maximize"),
    ("explanation_latency", "explanation latency", "explanation", "minimize"),
    ("recall_at_k", "Recall@K", "retrieval", "maximize"),
    ("precision_at_k", "Precision@K", "retrieval", "maximize"),
    ("mrr", "MRR", "retrieval", "maximize"),
    ("ndcg", "nDCG", "retrieval", "maximize"),
    ("query_sensitivity", "query sensitivity", "retrieval", "minimize"),
    ("corpus_version_sensitivity", "corpus-version sensitivity", "retrieval", "diagnostic"),
    ("citation_precision", "citation precision", "report", "maximize"),
    ("citation_coverage", "citation coverage", "report", "maximize"),
    ("unsupported_claim_rate", "unsupported-claim rate", "report", "minimize"),
    ("contradiction_rate", "contradiction rate", "report", "minimize"),
    ("evidence_sufficiency", "evidence sufficiency", "report", "maximize"),
    ("blinded_assessment", "blinded assessment", "report", "maximize"),
    ("report_completeness", "report completeness", "report", "maximize"),
    ("training_time", "training time", "operational", "minimize"),
    ("peak_ram", "peak RAM", "operational", "minimize"),
    ("peak_vram", "peak VRAM", "operational", "minimize"),
    ("inference_latency", "inference latency", "operational", "minimize"),
    ("retrieval_latency", "retrieval latency", "operational", "minimize"),
    ("report_latency", "report latency", "operational", "minimize"),
    ("throughput", "throughput", "operational", "maximize"),
    ("model_size", "model size", "operational", "minimize"),
    ("alert_rate", "alert rate", "governance", "diagnostic"),
    ("review_load", "review load", "governance", "minimize"),
    ("abstention_rate", "abstention rate", "governance", "diagnostic"),
    ("selective_risk_coverage", "selective-risk coverage", "governance", "diagnostic"),
    ("group_recall_gaps", "group recall gaps where meaningful", "governance", "minimize"),
    (
        "equal_opportunity_diagnostics",
        "equal-opportunity diagnostics where meaningful",
        "governance",
        "diagnostic",
    ),
    ("five_seed_protocol", "five-seed protocol", "statistics", "procedure"),
    (
        "three_seed_elliptic2_minimum",
        "three-seed minimum for Elliptic2-scale runs",
        "statistics",
        "procedure",
    ),
    ("paired_bootstrap_ci", "paired bootstrap confidence intervals", "statistics", "procedure"),
    ("effect_sizes", "effect sizes", "statistics", "procedure"),
    ("paired_significance_tests", "paired significance tests", "statistics", "procedure"),
    ("multiple_comparison_correction", "multiple-comparison correction", "statistics", "procedure"),
]


def metric_registry() -> None:
    records = [
        {
            "id": key,
            "name": name,
            "family": family,
            "direction": direction,
            "primary_eligible": key not in {"accuracy", "confusion_matrix", "reliability_diagram"},
            "definition_status": "CONTRACT_DEFINED",
            "implementation_status": "NOT_IMPLEMENTED_PHASE_1",
        }
        for key, name, family, direction in METRICS
    ]
    write_yaml(
        ROOT / "evaluation_registry/metrics.yaml",
        {
            "schema_version": "1.0.0",
            "default_primary_metric": "illicit_pr_auc",
            "prohibited_primary_metrics": ["accuracy"],
            "metrics": records,
        },
    )


def task_datasets(number: int) -> list[str]:
    mapping = {
        7: ["elliptic"],
        8: ["elliptic_plus_plus"],
        9: ["amlsim"],
        10: ["ibm_aml_synthetic"],
        11: ["elliptic2"],
        12: ["ethereum_fraud"],
        13: ["amlworld", "ieee_cis", "paysim", "yelpchi", "amazon_fraud_graph"],
        14: [item[0] for item in DATASETS],
        158: ["elliptic", "ethereum_fraud"],
    }
    return mapping.get(number, [])


def task_metrics(number: int) -> list[str]:
    if 20 <= number <= 42 or 151 <= number <= 158 or 169 <= number <= 175:
        return ["illicit_pr_auc", "illicit_f1", "recall_fixed_alert_budget"]
    if 43 <= number <= 59 or number == 159 or 176 <= number <= 178:
        return ["fidelity", "sufficiency", "sparsity", "jaccard_stability", "motif_agreement"]
    if 60 <= number <= 68 or number == 179:
        return ["brier_score", "expected_calibration_error", "abstention_rate", "review_load"]
    if 84 <= number <= 108 or number == 160 or 180 <= number <= 182:
        return ["recall_at_k", "precision_at_k", "mrr", "ndcg"]
    if 109 <= number <= 126 or number == 161 or number == 183:
        return [
            "citation_precision",
            "citation_coverage",
            "unsupported_claim_rate",
            "contradiction_rate",
        ]
    if 127 <= number <= 150 or 162 <= number <= 165:
        return ["inference_latency", "peak_ram", "throughput", "review_load"]
    if 166 <= number <= 168:
        return [
            "five_seed_protocol",
            "paired_bootstrap_ci",
            "effect_sizes",
            "paired_significance_tests",
        ]
    return []


def master_ledger() -> None:
    artifacts = {
        1: ["docs/research_contract.md", "docs/non_goals.md"],
        2: ["AGENTS.md", "README.md", "pyproject.toml"],
        3: ["Makefile", ".pre-commit-config.yaml", "environment/python-version.txt"],
        4: ["research_registry/evidence_matrix.yaml", "research_registry/source_audit.yaml"],
        5: ["src/cetra_aml/schemas/experiment_result.schema.json", "experiments/registry/.gitkeep"],
    }
    entries: list[dict[str, Any]] = []
    for number, title, category in canonical_tasks():
        task_id = f"P{number:03d}"
        entry = {
            "id": task_id,
            "canonical_number": number,
            "canonical_title": title,
            "phase": phase_for(number),
            "category": category,
            "description": f"Execute the canonical task '{title}' under the versioned CETRA-AML contracts.",
            "scientific_purpose": f"Provide traceable evidence for the {category.lower()} workstream without broadening approved claims.",
            "dependencies": [] if number == 1 else [f"P{number - 1:03d}"],
            "required_inputs": ["docs/canonical_200_point_plan.md"]
            + ([] if number == 1 else [f"artifact outputs from P{number - 1:03d}"]),
            "expected_outputs": [f"Versioned, reviewable artifact(s) for {task_id}: {title}."],
            "datasets": task_datasets(number),
            "models_or_tools": ["PENDING_PHASE_IMPLEMENTATION"],
            "evaluation_metrics": task_metrics(number),
            "acceptance_criteria": [
                f"The deliverable for '{title}' is versioned, reproducible, reviewed and linked to artifact evidence.",
                "No dataset, model, result, corpus, index, report or dashboard is falsely represented.",
            ],
            "evidence_sources": [
                "docs/canonical_200_point_plan.md",
                "research_registry/evidence_matrix.yaml",
            ],
            "owner_role": "principal_research_software_architect"
            if number <= 5
            else "PENDING_ASSIGNMENT",
            "estimated_effort": "COMPLETED_PHASE_1" if number <= 5 else "PENDING_ESTIMATION",
            "compute_tier": "CPU" if number <= 5 else "PENDING_ESTIMATION",
            "status": "complete" if number <= 5 else "planned",
            "artifacts": artifacts.get(number, []),
            "blocking_conditions": []
            if number <= 5
            else [
                "All dependencies complete with artifact evidence",
                "Required access/licence/compute verified where applicable",
            ],
            "risks": ["scope drift", "leakage", "unsupported claims", "irreproducible artifacts"],
            "reproducibility_requirements": [
                "record Git commit and configuration checksum",
                "record dataset/split checksums where applicable",
                "preserve per-run artifacts and failures",
            ],
        }
        entries.append(entry)
    write_yaml(
        ROOT / "planning/master_work_breakdown.yaml",
        {
            "schema_version": "1.0.0",
            "canonical_plan": "docs/canonical_200_point_plan.md",
            "tasks": entries,
        },
    )


PAPERS = [
    (
        "P1",
        "An Explainable Graph Neural Network Framework for Anti-Money Laundering in Cryptocurrency Transactions Using the Elliptic Dataset",
        "Oluwatosin Lawal; Awele Okolie; Callistus Obunadike",
        "10.5121/ijnsa.2025.17602",
        "17625ijnsa02.pdf",
        "Elliptic",
        "transaction node",
        "illicit classification",
        "GCN",
        "class weighting; focal loss",
        "random",
        "GNNExplainer",
    ),
    (
        "P2",
        "Enhancing Cryptocurrency Fraud Detection with Hybrid Feature-Graph Learning",
        "Suryam Srivastava; Rajendra Bahadur Singh",
        "10.1109/ICOCT64433.2025.11118689",
        "Enhancing_Cryptocurrency_Fraud_Detection_with_Hybrid_Feature-Graph_Learning.pdf",
        "Elliptic",
        "transaction node",
        "fraud classification",
        "hybrid MLP/GCN/GAT",
        "focal loss",
        "temporal windows",
        "SHAP",
    ),
    (
        "P3",
        "AI-Based Framework for Classifying Cryptocurrency Exchanges through Transaction Feature Analysis",
        "Won-Woong Kim; Soo-oh Yang; Jaejun Lee; Byung Wan Suh; Joonhong Kim; Sang-Yong Kang; Kibeom Hong",
        "10.1109/ICBC64466.2025.11114507",
        "AI-Based_Framework_for_Classifying_Cryptocurrency_Exchanges_through_Transaction_Feature_Analysis.pdf",
        "Bitcoin exchange data",
        "heterogeneous entity",
        "exchange classification",
        "HGT; HAN; R-GCN; trees",
        "UNKNOWN",
        "random 80/20",
        "feature importance",
    ),
    (
        "P4",
        "Cryptocurrency Money Laundering Techniques and AI-Driven Detection Approaches",
        "Naaja Fouzy; Mourad Elhadef; Hajer Zarouk; Anas Jawish; Kennedy Modugu",
        "10.1109/ICIICE69672.2026.11565462",
        "Cryptocurrency_Money_Laundering_Techniques_and_AI-Driven_Detection_Approaches.pdf",
        "multiple reviewed",
        "review",
        "systematic review",
        "multiple",
        "multiple",
        "not applicable",
        "not applicable",
    ),
    (
        "P5",
        "Explaining the Prediction of Cryptocurrency Money Laundering Transactions Using XAI",
        "Ekta Unagar; Bhavesh Borisaniya",
        "10.1007/s12046-025-02899-4",
        "XAI.pdf",
        "cryptocurrency transactions",
        "transaction graph",
        "illicit classification",
        "graph models",
        "UNKNOWN",
        "PENDING_VERIFICATION",
        "GraphLIME; GNNExplainer",
    ),
    (
        "P6",
        "Detecting Illicit Transactions in Bitcoin: A Wavelet-Temporal Graph Transformer Approach for Anti-Money Laundering",
        "Ziqian Lin; Qining Luo; Dongze Wu; Jie Shen; Lingying Li; Xunyi Nong; Zhenkai Qin",
        "10.1038/s41598-025-23901-3",
        "Detecting illicit transactions in bitcoin_ a wavelet-temporal graph  transformer approach for anti- money laundering.pdf",
        "Elliptic",
        "transaction node",
        "illicit classification",
        "ChronoWave-GNN",
        "PENDING_VERIFICATION",
        "rolling chronological",
        "attention",
    ),
    (
        "P7",
        "Graph Contrastive Pre-training for Anti-money Laundering",
        "Hanbin Lu; Haosen Wang",
        "10.1007/s44196-024-00720-4",
        "Graph Contrastive Pre training for Anti Money Laundering.pdf",
        "Elliptic; AMLworld",
        "transaction node",
        "label-scarce classification",
        "GCPAL/GIN",
        "contrastive views",
        "label scarcity",
        "not applicable",
    ),
    (
        "P8",
        "Behavioural Analysis for Money Laundering Activity in the Bitcoin Network",
        "Kanistan Raseswaran; Jeyakumar Samantha Tharani; Vallipuram Muthukkumarasamy",
        "10.1109/ICBC64466.2025.11185094",
        "Behavioural_Analysis_for_Money_Laundering_Activity_in_the_Bitcoin_Network.pdf",
        "Elliptic++",
        "transaction/entity",
        "illicit classification",
        "LR; RF; XGBoost",
        "SMOTE",
        "temporal",
        "SHAP",
    ),
    (
        "P9",
        "FinFraud-LLM: Exploring Large Language Models for Financial Fraud Detection",
        "Johnson Chen; Joshua Quintano; Yao Qiang",
        "10.1109/ICDMW69685.2025.00407",
        "FinFraud-LLM_Exploring_Large_Language_Models_for_Financial_Fraud_Detection.pdf",
        "IEEE-CIS",
        "tabular row",
        "fraud classification",
        "LLM; XGBoost",
        "class imbalance discussed",
        "PENDING_VERIFICATION",
        "natural-language rationale",
    ),
    (
        "P10",
        "LLM-Guided Subgraph Synthesis for Bitcoin Money Laundering Detection",
        "Jeongheon Kim; James Won-Ki Hong",
        "10.1109/ICBC67748.2026.11575444",
        "LLM-Guided_Subgraph_Synthesis_for_Bitcoin_Money_Laundering_Detection.pdf",
        "Elliptic; IBM AML synthetic",
        "subgraph",
        "illicit classification",
        "RF; GCN; Skip-GCN",
        "LLM synthesis",
        "PENDING_VERIFICATION",
        "synthetic motif",
    ),
    (
        "P11",
        "Deep Neural Networks for Anti Money Laundering Using Explainable Artificial Intelligence",
        "Giannis Konstantinidis; Alexander Gegov",
        "10.1109/IS61756.2024.10705194",
        "Deep_Neural_Networks_for_Anti_Money_Laundering_Using_Explainable_Artificial_Intelligence.pdf",
        "PaySim",
        "transaction row",
        "AML classification",
        "DNN",
        "SMOTE",
        "random subset",
        "SHAP",
    ),
    (
        "P12",
        "An Explainable Ensemble Framework for Ethereum Fraud Detection Using SHAP-Based Interpretations",
        "Assal Aminian; Zining Wang",
        "10.1109/ICBC67748.2026.11575445",
        "An_Explainable_Ensemble_Framework_for_Ethereum_Fraud_Detection_Using_SHAP-Based_Interpretations.pdf",
        "Ethereum fraud",
        "account row",
        "fraud classification",
        "XGBoost ensemble",
        "undersampling",
        "PENDING_VERIFICATION",
        "TreeSHAP",
    ),
    (
        "P13",
        "Detection of Abnormal Bitcoin Transactions Based on Graph Convolutional Neural Networks",
        "Xiaoyan Zhu; Mingyu Liu; Hanlei Fu; Yangqing Liu; Lingling Chen; others PENDING_VERIFICATION",
        "10.1109/ICIPCA65645.2025.11138468",
        "Detection_of_Abnormal_Bitcoin_Transactions_Based_on_Graph_Convolutional_Neural_Networks.pdf",
        "Elliptic++",
        "transaction node",
        "abnormal classification",
        "GCN with local hash attention",
        "SMOTE; focal loss",
        "PENDING_VERIFICATION",
        "attention",
    ),
    (
        "P14",
        "The Shape of Money Laundering: Subgraph Representation Learning on the Blockchain with the Elliptic2 Dataset",
        "Claudio Bellei; Muhua Xu; Ross Phillips; Tom Robinson; Mark Weber; Tim Kaler; Charles E. Leiserson; Arvind; Jie Chen",
        "UNKNOWN",
        "Shape of money laundering Subgraph representation learning on blockchain with Elliptic2 Dataset.pdf",
        "Elliptic2",
        "subgraph",
        "suspicious-subgraph classification",
        "GNN-Seg; Sub2Vec; GLASS",
        "class imbalance",
        "disjoint subgraph PENDING_VERIFICATION",
        "subgraph membership",
    ),
    (
        "P15",
        "Machine Learning in Money Laundering Detection Over Blockchain Technology",
        "Algimantas Venčkauskas; Šarūnas Grigaliūnas; Linas Pocius; Rasa Brūzgienė; Andrejs Romanovs",
        "10.1109/ACCESS.2024.3452003",
        "Machine_Learning_in_Money_Laundering_Detection.pdf",
        "PENDING_VERIFICATION",
        "transaction row",
        "AML classification",
        "XGBoost; RF; neural networks",
        "PENDING_VERIFICATION",
        "random",
        "feature importance",
    ),
    (
        "P16",
        "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        "Patrick Lewis; Ethan Perez; Aleksandra Piktus; Fabio Petroni; Vladimir Karpukhin; Naman Goyal; Heinrich Küttler; Mike Lewis; Wen-tau Yih; Tim Rocktäschel; Sebastian Riedel; Douwe Kiela",
        "UNKNOWN",
        "RAG intensive NLP tasks.pdf",
        "knowledge-intensive NLP benchmarks",
        "passage",
        "generation",
        "RAG-Sequence; RAG-Token",
        "not applicable",
        "benchmark splits",
        "dense retrieval",
    ),
    (
        "P17",
        "Money Laundering Detection Using A Transaction-Based Graph Learning Approach",
        "Huu Huong; Xuan Nguyen; Tran Khanh Dang; Phat T. Tran-Truong",
        "10.1109/IMCOM60618.2024.10418307",
        "Money_Laundering_Detection_Using_A_Transaction-Based_Graph_Learning_Approach.pdf",
        "bank transactions",
        "transaction graph",
        "suspicious classification",
        "graph embedding; RF",
        "PENDING_VERIFICATION",
        "PENDING_VERIFICATION",
        "not applicable",
    ),
    (
        "P18",
        "RMGANets: Reinforcement Learning-Enhanced Multi-Relational Attention Graph-Aware Network for Anti-Money Laundering Detection",
        "Qianyu Wang; Wei-Tek Tsai; Bowen Du",
        "10.1007/s40747-024-01615-9",
        "RMGANets reinforcement learning enhanced multi relational attention graph aware network for anti money laundering detection.pdf",
        "PENDING_VERIFICATION",
        "multi-relational graph",
        "AML classification",
        "RMGANets",
        "masked information recovery",
        "PENDING_VERIFICATION",
        "attention",
    ),
    (
        "P19",
        "Exploring the In-Context Learning Capabilities of LLMs for Money Laundering Detection in Financial Graphs",
        "Erfan Pirmorad",
        "UNKNOWN",
        "Exploring_the_In-Context_Learning_Capabilities_of_.pdf",
        "IBM AML synthetic",
        "k-hop subgraph",
        "suspicious reasoning",
        "LLM",
        "not applicable",
        "few-shot",
        "serialized subgraph rationale",
    ),
    (
        "P20",
        "Structural Entropy Minimization Combining Graph Representation for Money Laundering Identification",
        "Shaojiang Wang; Pengcheng Wang; Bin Wu; Yifan Zhu; Wei Luo; Yicheng Pan",
        "10.1007/s13042-024-02129-z",
        "Structural Entropy Minimization Combining Graph Representation for Money Laundering Identification.pdf",
        "PENDING_VERIFICATION",
        "community graph",
        "unsupervised laundering identification",
        "SEGE",
        "label scarcity",
        "PENDING_VERIFICATION",
        "community structure",
    ),
    (
        "P21",
        "FFDM-GNN: A Financial Fraud Detection Model Using Graph Neural Network",
        "Abhishek Kesharwani; Prashant Shukla",
        "10.1109/ICCSC62048.2024.10830438",
        "FFDM__GNNA_Financial_Fraud_Detection_Model_using_Graph_Neural_Network.pdf",
        "IEEE-CIS",
        "constructed transaction graph",
        "fraud classification",
        "GCN",
        "node sampling",
        "PENDING_VERIFICATION",
        "feature importance",
    ),
    (
        "P22",
        "Explainable and Fair Anti-Money Laundering Models Using a Reproducible SHAP Framework for Financial Institutions",
        "Pristly Turjo Mazumder",
        "10.1007/s44163-026-00944-7",
        "s44163-026-00944-7.pdf",
        "synthetic AML",
        "transaction row",
        "AML classification",
        "LR; RF; MLP",
        "class weights; SMOTE-Tomek; focal loss",
        "frozen split",
        "TreeSHAP; KernelSHAP",
    ),
    (
        "P23",
        "Graph Neural Network for Fraud Detection via Context Encoding and Adaptive Aggregation",
        "Chaoli Lou; Yueyang Wang; Jianing Li; Yueru Qian; Xiuhua Li",
        "10.1016/j.eswa.2024.125473",
        "Graph neural network for fraud detection via context encoding and adaptive aggregation.pdf",
        "fraud graphs",
        "entity graph",
        "fraud classification",
        "CAFD",
        "adaptive aggregation",
        "PENDING_VERIFICATION",
        "context weights",
    ),
    (
        "P24",
        "Fraud Detection Based on GNNs with Local Augmentation and Adaptive Relation Aggregation",
        "Zhou Mengzhe; Chen Jindong; Zhang Wen; Yan Zhihua",
        "10.1016/j.eswa.2025.130110",
        "Fraud Detection Based on GNNs with Local Augmentation and Adaptive Relation Aggregation.pdf",
        "fraud graphs",
        "multi-relational graph",
        "fraud classification",
        "GNN-LAARA",
        "local augmentation",
        "PENDING_VERIFICATION",
        "relation weights",
    ),
    (
        "P25",
        "Metapath-Guided Graph Neural Networks for Financial Fraud Detection",
        "Junjie Qian; Guoxiang Tong",
        "10.1016/j.compeleceng.2025.110428",
        "Metapath guided graph neural networks for financial fraud detection.pdf",
        "YelpChi; Amazon",
        "heterogeneous fraud graph",
        "fraud classification",
        "Metapath-GNN",
        "class imbalance",
        "PENDING_VERIFICATION",
        "metapath attention",
    ),
    (
        "P26",
        "An Imbalanced Learning Method Based on Graph Tran-SMOTE for Fraud Detection",
        "Jintao Wen; Xianghong Tang; Jianguang Lu",
        "10.1038/s41598-024-67550-4",
        "An Imbalanced Learning Method Based on Graph Tran-SMOTE for Fraud Detection.pdf",
        "YelpChi; Amazon",
        "fraud graph",
        "fraud classification",
        "Graph Tran-SMOTE",
        "graph oversampling",
        "PENDING_VERIFICATION",
        "synthetic minority structure",
    ),
    (
        "S1",
        "RAG-Enhanced LLM Framework for Real-Time Fraud Detection in Financial Systems",
        "Satishkumar Rajendran",
        "UNKNOWN",
        "IJASIS+Vol.+11+No.+6s+(2025)+-+56.pdf",
        "reviewed financial fraud sources",
        "review",
        "supplementary review",
        "RAG/LLM review",
        "not applicable",
        "not applicable",
        "retrieval review",
    ),
]


def evidence_matrix() -> None:
    records = []
    for row in PAPERS:
        (
            pid,
            title,
            authors,
            doi,
            source,
            dataset,
            unit,
            task,
            model,
            imbalance,
            split,
            explanation,
        ) = row
        records.append(
            {
                "id": pid,
                "title": title,
                "authors": authors,
                "venue": "PENDING_VERIFICATION",
                "publication_date": "PENDING_VERIFICATION",
                "DOI": doi,
                "source_file": f"research_sources/papers/{source}",
                "dataset": dataset,
                "graph_unit": unit,
                "task": task,
                "model": model,
                "imbalance_method": imbalance,
                "split_protocol": split,
                "explanation_method": explanation,
                "retrieval_method": "dense retrieval"
                if pid == "P16"
                else ("RAG review" if pid == "S1" else "not applicable"),
                "metrics": ["PENDING_VERIFICATION"],
                "reported_limitations": [
                    "See primary PDF and secondary synthesis; result extraction not completed in Phase 1."
                ],
                "intended_CETRA_AML_role": "Defined in research_sources/research_context.docx evidence table.",
                "reproduction_priority": "PENDING_PRIORITIZATION",
                "metadata_verification_status": "TITLE_AUTHORS_SOURCE_FILE_VERIFIED; remaining fields PENDING_VERIFICATION",
            }
        )
    hashes = {
        "P01.pdf": "356C19BF97C6BFFC99EAF98C8ABB35838D88B686087E09F1AEF4A6369A367488",
        "P02.pdf": "7F895ECD7FE58E9170863524E2B74575E4C3F51195355B7B4840F3021652DCF4",
        "P03.pdf": "8D4A7017F8F354BDAD233A9630C3BE858C1B2E671EDAEA0A07CF8EE7D0222439",
        "P04.pdf": "EE66BB26F88D59ADB94A77FD9D4C77C9335EB23AEC8DD12F9EBCD3716BD6AD5D",
    }
    duplicates = [
        {
            "sha256": hashes["P01.pdf"],
            "files": [
                "research_sources/papers/P01.pdf",
                "research_sources/papers/17625ijnsa02.pdf",
            ],
            "status": "EXACT_DUPLICATE",
        },
        {
            "sha256": hashes["P02.pdf"],
            "files": [
                "research_sources/papers/P02.pdf",
                "research_sources/papers/Enhancing_Cryptocurrency_Fraud_Detection_with_Hybrid_Feature-Graph_Learning.pdf",
            ],
            "status": "EXACT_DUPLICATE",
        },
        {
            "sha256": hashes["P03.pdf"],
            "files": [
                "research_sources/papers/P03.pdf",
                "research_sources/papers/AI-Based_Framework_for_Classifying_Cryptocurrency_Exchanges_through_Transaction_Feature_Analysis.pdf",
            ],
            "status": "EXACT_DUPLICATE",
        },
        {
            "sha256": hashes["P04.pdf"],
            "files": [
                "research_sources/papers/P04.pdf",
                "research_sources/papers/Cryptocurrency_Money_Laundering_Techniques_and_AI-Driven_Detection_Approaches.pdf",
            ],
            "status": "EXACT_DUPLICATE",
        },
    ]
    write_yaml(
        ROOT / "research_registry/evidence_matrix.yaml",
        {
            "schema_version": "1.0.0",
            "records": records,
            "duplicate_file_tracking": duplicates,
            "bibliography_cleaning_status": {
                "overall": "IN_PROGRESS",
                "known_issue": "P16 reference-sheet authors conflict with the local PDF title page.",
                "policy": "Original PDF title page/DOI metadata has priority; missing data remains explicit.",
                "unresolved": [
                    "Venue and publication-date verification",
                    "DOI verification for P14, P16, P19 and S1",
                    "Result-level extraction and limitation verification",
                ],
            },
        },
    )


def object_schema(name: str, required: list[str], properties: dict[str, Any]) -> dict[str, Any]:
    common = {"schema_version": {"type": "string", "const": "1.0.0"}}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"https://cetra-aml.local/schemas/{name}/1.0.0",
        "title": name.replace("_", " ").title(),
        "type": "object",
        "additionalProperties": False,
        "required": ["schema_version", *required],
        "properties": {**common, **properties},
    }


def schemas() -> None:
    s = {"type": "string", "minLength": 1}
    num = {"type": "number"}
    arrs = {"type": "array", "items": s}
    obj = {"type": "object"}
    definitions: dict[str, tuple[list[str], dict[str, Any]]] = {
        "prediction_output": (
            [
                "prediction_id",
                "target_id",
                "target_type",
                "predicted_label",
                "risk_score",
                "model_id",
                "dataset_id",
                "split_id",
            ],
            {
                "prediction_id": s,
                "target_id": s,
                "target_type": {"enum": ["node", "entity", "subgraph"]},
                "predicted_label": s,
                "risk_score": {"type": "number", "minimum": 0, "maximum": 1},
                "model_id": s,
                "dataset_id": s,
                "split_id": s,
                "created_at": s,
            },
        ),
        "calibrated_prediction": (
            [
                "prediction_id",
                "raw_risk_score",
                "calibrated_probability",
                "calibrator_id",
                "decision",
            ],
            {
                "prediction_id": s,
                "raw_risk_score": num,
                "calibrated_probability": {"type": "number", "minimum": 0, "maximum": 1},
                "calibrator_id": s,
                "decision": {"enum": ["SELECT", "REVIEW", "ABSTAIN"]},
            },
        ),
        "explanation_mask": (
            [
                "explanation_id",
                "prediction_id",
                "method",
                "node_scores",
                "edge_scores",
                "feature_scores",
            ],
            {
                "explanation_id": s,
                "prediction_id": s,
                "method": s,
                "node_scores": obj,
                "edge_scores": obj,
                "feature_scores": obj,
                "subgraph_node_ids": arrs,
                "configuration_checksum": s,
            },
        ),
        "motif_result": (
            ["motif_result_id", "explanation_id", "motifs"],
            {
                "motif_result_id": s,
                "explanation_id": s,
                "motifs": {"type": "array", "items": obj},
                "detector_version": s,
            },
        ),
        "structured_retrieval_query": (
            ["query_id", "query_track", "prediction_id", "terms", "filters"],
            {
                "query_id": s,
                "query_track": {
                    "enum": [
                        "prediction_only",
                        "raw_transaction_summary",
                        "explanation_conditioned",
                        "motif_aware",
                        "confidence_aware",
                        "similar_case",
                        "regulation_typology",
                        "threat_intelligence",
                    ]
                },
                "prediction_id": s,
                "terms": arrs,
                "filters": obj,
                "corpus_version": s,
            },
        ),
        "retrieved_passage": (
            [
                "passage_id",
                "document_id",
                "title",
                "publisher",
                "source_location",
                "checksum",
                "text",
                "rank",
                "score",
            ],
            {
                "passage_id": s,
                "document_id": s,
                "title": s,
                "publisher": s,
                "jurisdiction": s,
                "publication_date": s,
                "effective_date": s,
                "version": s,
                "source_type": s,
                "source_location": s,
                "licence_status": s,
                "checksum": s,
                "retrieval_date": s,
                "page": s,
                "section": s,
                "paragraph_id": s,
                "text": s,
                "rank": {"type": "integer", "minimum": 1},
                "score": num,
            },
        ),
        "citation": (
            ["citation_id", "claim_id", "passage_id", "locator", "verification_status"],
            {
                "citation_id": s,
                "claim_id": s,
                "passage_id": s,
                "locator": s,
                "verification_status": {"enum": ["VERIFIED", "FAILED", "PENDING"]},
            },
        ),
        "evidence_sufficiency": (
            ["assessment_id", "status", "reasons"],
            {
                "assessment_id": s,
                "status": {"enum": ["SUFFICIENT", "INSUFFICIENT_EVIDENCE", "CONTRADICTORY"]},
                "reasons": arrs,
            },
        ),
        "investigation_report": (
            [
                "report_id",
                "prediction_id",
                "corpus_version",
                "retrieval_configuration_checksum",
                "status",
                "model_output",
                "documentary_evidence",
                "analyst_conclusions",
                "citations",
                "unsupported_claims",
                "citation_failures",
            ],
            {
                "report_id": s,
                "prediction_id": s,
                "corpus_version": s,
                "retrieval_configuration_checksum": s,
                "status": {"enum": ["COMPLETE", "INSUFFICIENT_EVIDENCE", "FAILED"]},
                "model_output": obj,
                "documentary_evidence": {"type": "array", "items": obj},
                "analyst_conclusions": {"type": "array", "items": s},
                "citations": {"type": "array", "items": obj},
                "unsupported_claims": arrs,
                "citation_failures": arrs,
                "contradictions": arrs,
            },
        ),
        "failure_record": (
            ["failure_id", "stage", "status", "message", "occurred_at"],
            {
                "failure_id": s,
                "stage": s,
                "status": {"const": "FAILED"},
                "message": s,
                "occurred_at": s,
                "recoverable": {"type": "boolean"},
                "context": obj,
            },
        ),
        "split_manifest": (
            [
                "split_id",
                "dataset_id",
                "dataset_checksum",
                "protocol",
                "train_indices_checksum",
                "validation_indices_checksum",
                "test_indices_checksum",
                "unknown_label_policy",
                "immutable",
            ],
            {
                "split_id": s,
                "dataset_id": s,
                "dataset_checksum": s,
                "protocol": s,
                "train_indices_checksum": s,
                "validation_indices_checksum": s,
                "test_indices_checksum": s,
                "unknown_label_policy": s,
                "allowed_transductive_information": arrs,
                "immutable": {"const": True},
            },
        ),
        "graph_manifest": (
            [
                "graph_id",
                "dataset_id",
                "split_id",
                "directed",
                "temporal",
                "node_types",
                "edge_types",
                "builder_version",
                "checksum",
            ],
            {
                "graph_id": s,
                "dataset_id": s,
                "split_id": s,
                "directed": {"type": "boolean"},
                "temporal": {"type": "boolean"},
                "heterogeneous": {"type": "boolean"},
                "node_types": arrs,
                "edge_types": arrs,
                "builder_version": s,
                "checksum": s,
            },
        ),
        "feature_manifest": (
            [
                "feature_manifest_id",
                "dataset_id",
                "split_id",
                "feature_groups",
                "fit_partition",
                "transformation_checksum",
            ],
            {
                "feature_manifest_id": s,
                "dataset_id": s,
                "split_id": s,
                "feature_groups": arrs,
                "fit_partition": {"const": "train"},
                "transformation_checksum": s,
                "knn_information_policy": s,
            },
        ),
        "leakage_audit": (
            ["audit_id", "dataset_id", "split_id", "passed", "checks", "overlap_detected"],
            {
                "audit_id": s,
                "dataset_id": s,
                "split_id": s,
                "passed": {"type": "boolean"},
                "checks": {"type": "array", "items": obj},
                "overlap_detected": {"type": "boolean"},
                "failures": arrs,
            },
        ),
    }
    exp_required = [
        "experiment_id",
        "hypothesis",
        "changed_variable",
        "expected_observation",
        "stopping_rule",
        "git_commit",
        "configuration_checksum",
        "dataset_checksum",
        "split_identifier",
        "feature_manifest_identifier",
        "seed",
        "model",
        "loss",
        "imbalance_strategy",
        "calibration_method",
        "hardware",
        "software_environment",
        "start_time",
        "elapsed_time",
        "peak_ram",
        "peak_vram",
        "checkpoint_path",
        "predictions_path",
        "explanations_path",
        "retrieval_outputs_path",
        "metrics",
        "failure_status",
    ]
    exp_props = {key: s for key in exp_required}
    exp_props.update(
        {
            "seed": {"type": "integer", "minimum": 0},
            "elapsed_time": num,
            "peak_ram": num,
            "peak_vram": num,
            "metrics": obj,
            "failure_status": {"enum": ["SUCCEEDED", "FAILED", "ABORTED"]},
        }
    )
    definitions["experiment_result"] = (exp_required, exp_props)
    for name, (required, properties) in definitions.items():
        write_text(
            ROOT / f"src/cetra_aml/schemas/{name}.schema.json",
            json.dumps(object_schema(name, required, properties), indent=2, ensure_ascii=False),
        )


def placeholder_dirs() -> None:
    for rel in [
        "artifacts/.gitkeep",
        "reports/.gitkeep",
        "experiments/registry/.gitkeep",
        "data_registry/checksums/.gitkeep",
        "data_registry/split_indices/.gitkeep",
    ]:
        write_text(ROOT / rel, "")
    for package in [
        "models",
        "losses",
        "augmentation",
        "explainers",
        "calibration",
        "knowledge",
        "retrieval",
        "reporting",
        "dashboard",
        "evaluation",
    ]:
        path = ROOT / f"src/cetra_aml/{package}/__init__.py"
        if not path.exists():
            write_text(
                path,
                f'"""{package.title()} contract namespace; production implementation is out of Phase 1."""',
            )


def main() -> None:
    placeholder_dirs()
    dataset_registry()
    metric_registry()
    master_ledger()
    evidence_matrix()
    schemas()
    print("Generated Phase 1 registries, cards, schemas and master ledger.")


if __name__ == "__main__":
    main()
