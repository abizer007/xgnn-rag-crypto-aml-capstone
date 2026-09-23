# ethereum_fraud / histogram_gradient_boosting / ethereum_fraud_stratified_address_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. All native feature semantics remain unverified; do not manufacture behavioral feature names.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** histogram_gradient_boosting

**dataset:** ethereum_fraud

**task id:** ethereum_account_address_v1

**target unit:** account_address

**split:** ethereum_fraud_stratified_address_v1

**seed:** 42

**configuration:** {   "l2_regularization": 1.0,   "learning_rate": 0.08,   "max_iter": 250,   "max_leaf_nodes": 31 }

**metrics:** {   "actual_positive_count": 328,   "brier": 0.014909940386211417,   "confusion_matrix": {     "fn": 6,     "fp": 5,     "tn": 370,     "tp": 322   },   "ece_10_equal_width": 0.012996417362973925,   "illicit_f1": 0.983206106870229,   "illicit_pr_auc": 0.9976123240665082,   "mcc": 0.9685629900817836,   "precision": 0.9847094801223242,   "predicted_positive_count": 327,   "prevalence": 0.4665718349928876,   "recall": 0.9817073170731707,   "roc_auc": 0.9978943089430895,   "sample_count": 703,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 7bf8d8779af17f5200c724a222d5f80961724a8fbdc8a1b9d1f632a9e6476f14

**dataset fingerprint:** 55fffecc3ba9273882dba5df3c4c410909ffcbce78961ca50a2cbb0d97c7ac78

**split fingerprint:** dead8de6bb63e8e4598eb86cb5689868f9ff37157608765f93e92381f5e1ea91

**feature fingerprint:** d2373ba3d350bbba65aacf245bb6fbf1a39faa3bac467b81ff2416eb4b70d410

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_ETHEREUM

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** FINGERPRINT_MATCHED_FROZEN_PHASE11

**explanation support:** TreeSHAP historical Phase9A Ethereum HGB only; no intrinsic/causal or investigator-usefulness claim

## Evidence record 2

**calibration method:** identity

**calibration results:** {   "adaptive_ece": 0.003933392224995831,   "brier": 0.014909940386211417,   "ece": 0.012996417362973923,   "intercept": -0.18901597421972643,   "log_loss": 0.062476530139740964,   "mce": 0.4881344128435619,   "pr_auc": 0.9976123240665082,   "roc_auc": 0.9978943089430895,   "slope": 0.6931114363496559 }

**governance caveats:** [   "historical Phase11 test assessment, no refit or retuning",   "isotonic ties may change AP; probability quality is distinct from ranking",   "abstained/deprioritized never means benign" ]

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
