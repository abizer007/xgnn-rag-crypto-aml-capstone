# elliptic2 / Topology-Free Node Context Encoder / elliptic2_subgraph_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. Anonymous native fields; native-context/topology-free models are not explainable GNNs.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** Topology-Free Node Context Encoder

**dataset:** elliptic2

**task id:** elliptic2_subgraph_v1

**target unit:** CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION

**split:** elliptic2_subgraph_random_v1

**seed:** 42

**configuration:** {   "feature_view": "node_native_bounded_context",   "model": "graphsage_implementation_no_cross_node_propagation",   "model_parameters": {     "batch_size": 1024,     "dropout": 0.1,     "epochs": 3,     "hidden_dim": 48,     "layers": 2,     "learning_rate": 0.001   },   "role": "node_only",   "scientific_topology_state": "NO_CROSS_NODE_MESSAGE_PASSING",   "seed": 42,   "threshold": 0.5,   "topology_control": "none" }

**metrics:** {   "actual_positive_count": 415,   "brier": 0.03207381835496834,   "confusion_matrix": {     "fn": 19,     "fp": 700,     "tn": 17158,     "tp": 396   },   "ece_10_equal_width": 0.06453809958981244,   "illicit_f1": 0.5241561879549967,   "illicit_pr_auc": 0.7684957597248665,   "mcc": 0.5741052465295329,   "precision": 0.3613138686131387,   "predicted_positive_count": 1096,   "prevalence": 0.022711103814370928,   "recall": 0.9542168674698795,   "roc_auc": 0.9888442559576417,   "sample_count": 18273,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** e7252875ce605cbe1ee4b3e4149692a691605048821632089f5f2e9689f6a2b7

**dataset fingerprint:** SEE_MDA_F_EVIDENCE

**split fingerprint:** f558075bbacfe9c3f8360cc3bdf26d020569cf5ab72ebfcf9c3cb4492a94da6c

**feature fingerprint:** SEE_MDA_F_FROZEN_CONFIG

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 281.2421875 }

**status:** VALID

**evidence class:** REAL_BITCOIN

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** FINGERPRINT_MATCHED_FROZEN_PHASE11

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

## Evidence record 2

**calibration method:** platt

**calibration results:** {   "adaptive_ece": 0.0011491231273539739,   "brier": 0.009415869539619353,   "ece": 0.0018497671123628397,   "intercept": -0.12727217549395542,   "log_loss": 0.032857712812015286,   "mce": 0.0930989426147244,   "pr_auc": 0.7684957597248665,   "roc_auc": 0.9888442559576417,   "slope": 0.9897295346692043 }

**governance caveats:** [   "historical Phase11 test assessment, no refit or retuning",   "isotonic ties may change AP; probability quality is distinct from ranking",   "abstained/deprioritized never means benign" ]

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
