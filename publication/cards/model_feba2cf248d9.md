# ethereum_fraud / mlp / ethereum_fraud_stratified_address_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. All native feature semantics remain unverified; do not manufacture behavioral feature names.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** mlp

**dataset:** ethereum_fraud

**task id:** ethereum_account_address_v1

**target unit:** account_address

**split:** ethereum_fraud_stratified_address_v1

**seed:** 42

**configuration:** {   "batch_size": 512,   "dropout": 0.1,   "epochs": 80,   "hidden_dim": 64,   "learning_rate": 0.001 }

**metrics:** {   "actual_positive_count": 328,   "brier": 0.08399904859947901,   "confusion_matrix": {     "fn": 29,     "fp": 26,     "tn": 349,     "tp": 299   },   "ece_10_equal_width": 0.11041004253383449,   "illicit_f1": 0.9157733537519143,   "illicit_pr_auc": 0.9564885963473779,   "mcc": 0.8427660710378275,   "precision": 0.92,   "predicted_positive_count": 325,   "prevalence": 0.4665718349928876,   "recall": 0.9115853658536586,   "roc_auc": 0.9542439024390243,   "sample_count": 703,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 28c1976a1024b8b68ce3f4e925084b86faf43053afa586c055ae71e352028e47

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
