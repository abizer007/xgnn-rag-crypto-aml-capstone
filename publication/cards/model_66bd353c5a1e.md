# elliptic / feature_baseline / elliptic_temporal_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** feature_baseline

**dataset:** elliptic

**task id:** elliptic_transaction_node_v1

**target unit:** transaction_node

**split:** elliptic_temporal_v1

**seed:** 42

**configuration:** {   "estimator": "histogram_gradient_boosting",   "learning_rate": 0.08,   "max_iter": 100,   "max_leaf_nodes": 31 }

**metrics:** {   "actual_positive_count": 408,   "brier": 0.03285020540651531,   "confusion_matrix": {     "fn": 216,     "fp": 104,     "tn": 8329,     "tp": 192   },   "ece_10_equal_width": 0.030534714073615826,   "illicit_f1": 0.5454545454545454,   "illicit_pr_auc": 0.5369395943644613,   "mcc": 0.5344746956358118,   "precision": 0.6486486486486487,   "predicted_positive_count": 296,   "prevalence": 0.04614862572107228,   "recall": 0.47058823529411764,   "roc_auc": 0.848178142358568,   "sample_count": 8841,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 81ac086a4dca7aad69397f4d0d9791dde66dd247766919c088488c46880ea8f2

**dataset fingerprint:** bb192dcb841cc4c52bbe330fc720e2b189f755586f6b1367c40fc064c3d9b02e

**split fingerprint:** e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04

**feature fingerprint:** 55ff981e010f3270e6ada2a498b080b1cf462cb8178850bf9a406b2860d68dc0

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_BITCOIN

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
