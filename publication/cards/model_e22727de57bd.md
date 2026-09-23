# elliptic / cetra_rare_frozen / elliptic_temporal_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** cetra_rare_frozen

**dataset:** elliptic

**task id:** elliptic_transaction_node_v1

**target unit:** transaction_node

**split:** elliptic_temporal_v1

**seed:** 42

**configuration:** {   "alpha_negative": 0.1,   "alpha_positive": 0.9,   "available_channels": [     "temporal",     "structural",     "motif"   ],   "beta": 0.999999,   "dropout": 0.2,   "gamma_negative": 4.0,   "gamma_positive": 1.0,   "hard_fraction": 0.75,   "hidden_dim": 32,   "lambda_ranking": 1.0,   "maximum_pairs": 256,   "ranking_temperature": 1.0 }

**metrics:** {   "actual_positive_count": 408,   "brier": 0.3170319521705411,   "confusion_matrix": {     "fn": 0,     "fp": 7654,     "tn": 779,     "tp": 408   },   "ece_10_equal_width": 0.5232828259029859,   "illicit_f1": 0.09634002361275089,   "illicit_pr_auc": 0.2080026453479858,   "mcc": 0.06837327196347527,   "precision": 0.05060778963036467,   "predicted_positive_count": 8062,   "prevalence": 0.04614862572107228,   "recall": 1.0,   "roc_auc": 0.8139279220522551,   "sample_count": 8841,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 33aff4a10fe8b0ec69291836d2466550aa18c37a94b2356f55b6c9cedd61931b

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
