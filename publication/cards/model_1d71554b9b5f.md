# elliptic / cetra_rare_frozen / elliptic_stratified_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** cetra_rare_frozen

**dataset:** elliptic

**task id:** elliptic_transaction_node_v1

**target unit:** transaction_node

**split:** elliptic_stratified_random_v1

**seed:** 42

**configuration:** {   "alpha_negative": 0.1,   "alpha_positive": 0.9,   "available_channels": [     "temporal",     "structural",     "motif"   ],   "beta": 0.999999,   "dropout": 0.2,   "gamma_negative": 4.0,   "gamma_positive": 1.0,   "hard_fraction": 0.75,   "hidden_dim": 32,   "lambda_ranking": 1.0,   "maximum_pairs": 256,   "ranking_temperature": 1.0 }

**metrics:** {   "actual_positive_count": 683,   "brier": 0.29452168998409156,   "confusion_matrix": {     "fn": 0,     "fp": 5023,     "tn": 1281,     "tp": 683   },   "ece_10_equal_width": 0.4590957778853477,   "illicit_f1": 0.21380497730474252,   "illicit_pr_auc": 0.6586100676921955,   "mcc": 0.155959175589185,   "precision": 0.11969856291622853,   "predicted_positive_count": 5706,   "prevalence": 0.0977529698010591,   "recall": 1.0,   "roc_auc": 0.915303490869633,   "sample_count": 6987,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 00920466c5bc4eb6a1927f17c442dfd0988da685f956d778d0a20680eebfce0d

**dataset fingerprint:** bb192dcb841cc4c52bbe330fc720e2b189f755586f6b1367c40fc064c3d9b02e

**split fingerprint:** ba6e9b66812229e33ca993ccd2e4f36b919b890f13ee303aec49c7cca4984563

**feature fingerprint:** 74f322d9ace015f50b8f91840b1668474b98c70c27b296dab974d75f6d5c4764

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 156.48046875 }

**status:** VALID

**evidence class:** REAL_BITCOIN

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
