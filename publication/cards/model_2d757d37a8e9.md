# elliptic2 / summary_hgb / elliptic2_subgraph_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. Anonymous native fields; native-context/topology-free models are not explainable GNNs.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** summary_hgb

**dataset:** elliptic2

**task id:** elliptic2_subgraph_v1

**target unit:** connected_component_subgraph

**split:** elliptic2_subgraph_random_v1

**seed:** 42

**configuration:** {   "l2_regularization": 1.0,   "learning_rate": 0.08,   "max_iter": 200,   "max_leaf_nodes": 31 }

**metrics:** {   "actual_positive_count": 415,   "brier": 0.24342774062878048,   "confusion_matrix": {     "fn": 258,     "fp": 5488,     "tn": 12370,     "tp": 157   },   "ece_10_equal_width": 0.46628867021000425,   "illicit_f1": 0.051815181518151815,   "illicit_pr_auc": 0.025739560520075144,   "mcc": 0.022892834646813364,   "precision": 0.027812223206377325,   "predicted_positive_count": 5645,   "prevalence": 0.022711103814370928,   "recall": 0.3783132530120482,   "roc_auc": 0.5477306245926701,   "sample_count": 18273,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** c05a77c6e36a01a79327b5bf2e21109b63bf20c139d94690e2d1c1129ad98d3d

**dataset fingerprint:** 2c01adb0a96699f544e2d873243b2b348c5feb69272df3656bfd2caf15297d2c

**split fingerprint:** f558075bbacfe9c3f8360cc3bdf26d020569cf5ab72ebfcf9c3cb4492a94da6c

**feature fingerprint:** 93f7c8e8dcfda3a08626b85e2e38380cafab9e62693f4b827fff55517610b070

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_BITCOIN

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
