# elliptic_plus_plus / feature_baseline / elliptic_plus_plus_stratified_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** feature_baseline

**dataset:** elliptic_plus_plus

**task id:** elliptic_plus_plus_transaction_node_v1

**target unit:** transaction_node

**split:** elliptic_plus_plus_stratified_random_v1

**seed:** 42

**configuration:** {   "estimator": "histogram_gradient_boosting",   "learning_rate": 0.08,   "max_iter": 100,   "max_leaf_nodes": 31 }

**metrics:** {   "actual_positive_count": 683,   "brier": 0.008538971288306992,   "confusion_matrix": {     "fn": 63,     "fp": 7,     "tn": 6297,     "tp": 620   },   "ece_10_equal_width": 0.00549445315201469,   "illicit_f1": 0.9465648854961832,   "illicit_pr_auc": 0.980933995386744,   "mcc": 0.9420968270338468,   "precision": 0.988835725677831,   "predicted_positive_count": 627,   "prevalence": 0.0977529698010591,   "recall": 0.9077598828696926,   "roc_auc": 0.995904898514318,   "sample_count": 6987,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** d07ba246e7ee65cc74c9a07db6d7eeb44d4fd914e807b07dfa17aa09969dbd6f

**dataset fingerprint:** 5c4c0b58fde0eb470dff28ba123ed132f8818b250f8efb2f8f3e91659855d696

**split fingerprint:** b7d2ba9da35079bdbde7e2de19ac1c879c6f10eda7c6fc8a71e000163ee4b337

**feature fingerprint:** df41d83a7778cababf4786527a8265d9f04888c6ad7794dc47aa0ed6a96fbbfc

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_BITCOIN

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
