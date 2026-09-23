# elliptic_plus_plus / feature_baseline / elliptic_plus_plus_temporal_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** feature_baseline

**dataset:** elliptic_plus_plus

**task id:** elliptic_plus_plus_transaction_node_v1

**target unit:** transaction_node

**split:** elliptic_plus_plus_temporal_v1

**seed:** 42

**configuration:** {   "estimator": "histogram_gradient_boosting",   "learning_rate": 0.08,   "max_iter": 100,   "max_leaf_nodes": 31 }

**metrics:** {   "actual_positive_count": 408,   "brier": 0.03285767530993062,   "confusion_matrix": {     "fn": 218,     "fp": 113,     "tn": 8320,     "tp": 190   },   "ece_10_equal_width": 0.032025750117139574,   "illicit_f1": 0.5344585091420534,   "illicit_pr_auc": 0.5319558933925981,   "mcc": 0.5215973799062131,   "precision": 0.6270627062706271,   "predicted_positive_count": 303,   "prevalence": 0.04614862572107228,   "recall": 0.46568627450980393,   "roc_auc": 0.8378350806704752,   "sample_count": 8841,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 3ef6e4b9d10512156c47583e3777d26d48ebbb647189c3ad3930e4a667f1a55e

**dataset fingerprint:** 5c4c0b58fde0eb470dff28ba123ed132f8818b250f8efb2f8f3e91659855d696

**split fingerprint:** 177aa4b97b0db3dae69ae9647a0e563f3ebf86c19b8325402f33f7d5c430b21b

**feature fingerprint:** 78533cddf750f41f2b48fa2ed26b894fe01ca0998c816ea7f6bba275095a9266

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_BITCOIN

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
