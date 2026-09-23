# ethereum_fraud / random_forest / ethereum_fraud_stratified_address_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. All native feature semantics remain unverified; do not manufacture behavioral feature names.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** random_forest

**dataset:** ethereum_fraud

**task id:** ethereum_account_address_v1

**target unit:** account_address

**split:** ethereum_fraud_stratified_address_v1

**seed:** 42

**configuration:** {   "class_weight": "balanced_subsample",   "max_depth": 12,   "min_samples_leaf": 2,   "n_estimators": 300 }

**metrics:** {   "actual_positive_count": 328,   "brier": 0.02320129109934918,   "confusion_matrix": {     "fn": 9,     "fp": 13,     "tn": 362,     "tp": 319   },   "ece_10_equal_width": 0.033075138160663625,   "illicit_f1": 0.9666666666666667,   "illicit_pr_auc": 0.996220139646435,   "mcc": 0.9372392323940256,   "precision": 0.9608433734939759,   "predicted_positive_count": 332,   "prevalence": 0.4665718349928876,   "recall": 0.9725609756097561,   "roc_auc": 0.9968861788617885,   "sample_count": 703,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 00141cd06bb1892d1927d7a366acfd7d578f113992db9d6ab16d138193fbc88d

**dataset fingerprint:** 55fffecc3ba9273882dba5df3c4c410909ffcbce78961ca50a2cbb0d97c7ac78

**split fingerprint:** dead8de6bb63e8e4598eb86cb5689868f9ff37157608765f93e92381f5e1ea91

**feature fingerprint:** d2373ba3d350bbba65aacf245bb6fbf1a39faa3bac467b81ff2416eb4b70d410

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_ETHEREUM

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
