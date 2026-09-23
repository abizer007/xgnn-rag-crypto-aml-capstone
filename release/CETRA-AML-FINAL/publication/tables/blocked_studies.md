# Blocked and unevaluable studies

Missing scientific prerequisites are not zero-performance results. No retrieval/report score bars.

| task | status | blocker | AP_delta | evidence_class | required_missing_evidence | upstream | component |
|---|---|---|---|---|---|---|---|
| P155 | NOT_EVALUABLE | NOT_EVALUABLE_VALID_SPLIT_UNAVAILABLE | N/A | NOT_EVALUABLE | Verified split/feature-target mapping | dataset/split contracts | N/A |
| P157 | NOT_EVALUABLE | TRANSFER_NOT_EVALUABLE_FEATURE_SEMANTICS | N/A | NOT_EVALUABLE | Verified split/feature-target mapping | dataset/split contracts | N/A |
| P158 | NOT_EVALUABLE | TRANSFER_NOT_EVALUABLE_FEATURE_SEMANTICS | N/A | NOT_EVALUABLE | Verified split/feature-target mapping | dataset/split contracts | N/A |
| P160 | BLOCKED_UPSTREAM | DEPENDENCY_BLOCKED_PHASE16 | N/A | BLOCKED_UPSTREAM | [   "frozen_completed_human_qrels",   "selected_retriever",   "final_phase16_metrics",   "query_family_results",   "sensitivity_results" ] | Phase16 | N/A |
| P161 | BLOCKED_UPSTREAM | DEPENDENCY_BLOCKED_PHASE17_PHASE18 | N/A | BLOCKED_UPSTREAM | Real reports and blinded human semantic-support evaluation | Phase17/18 | N/A |
| P172 | NOT_EVALUABLE_COMPONENT_ABSENT | NO_REGISTERED_SEMANTIC_KNN_CHANNEL | N/A | BLOCKED_UPSTREAM | registered train-only semantic-view model | component contract | KNN Semantic-View Ablation |
| P176 | DEPENDENCY_BLOCKED | INTRINSIC_EXPLANATION_UNAVAILABLE | N/A | BLOCKED_UPSTREAM | same-model intrinsic masks and matched post-hoc explanations | component contract | Post-Hoc-versus-Intrinsic Explanation Ablation |
| P177 | NOT_EVALUABLE_COMPONENT_ABSENT | NO_REGISTERED_EXPLANATION_STABILITY_LOSS | N/A | BLOCKED_UPSTREAM | registered explanation stability objective | component contract | Explanation-Stability-Loss Ablation |
| P178 | READY_FRAMEWORK_ONLY | MOTIF_CONSISTENCY_CONTRACT_UNRESOLVED | N/A | BLOCKED_UPSTREAM | explicit scientific mapping of P178 to an existing objective; cross-scale is probability consistency, not motif consistency | component contract | Motif-Consistency-Loss Ablation |
| P180 | DEPENDENCY_BLOCKED | PHASE16_HUMAN_JUDGMENTS_REQUIRED | N/A | BLOCKED_UPSTREAM | completed frozen human qrels and final retriever selection | Phase16 | Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation |
| P181 | DEPENDENCY_BLOCKED | PHASE16_HUMAN_JUDGMENTS_REQUIRED | N/A | BLOCKED_UPSTREAM | completed frozen human qrels and final retriever selection | Phase16 | Dense-versus-Lexical-versus-Hybrid Retrieval Ablation |
| P182 | DEPENDENCY_BLOCKED | PHASE16_HUMAN_JUDGMENTS_REQUIRED | N/A | BLOCKED_UPSTREAM | completed frozen human qrels and final retriever selection | Phase16 | Reranker Ablation |
| P183 | DEPENDENCY_BLOCKED | PHASE17_PHASE18_REAL_REPORTS_UNAVAILABLE | N/A | BLOCKED_UPSTREAM | real paired reports and blinded human assessment | Phase17/18 | RAG-versus-No-RAG Report Ablation |
| P184 | DEPENDENCY_BLOCKED | PHASE16_HUMAN_JUDGMENTS_REQUIRED | N/A | BLOCKED_UPSTREAM | completed frozen human qrels and final retriever selection | Phase16 | Knowledge-Corpus Source Ablation |
