# elliptic / gcn / elliptic_stratified_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** gcn

**dataset:** elliptic

**task id:** elliptic_transaction_node_v1

**target unit:** transaction_node

**split:** elliptic_stratified_random_v1

**seed:** 42

**configuration:** {   "dropout": 0.2,   "hidden_dim": 32,   "layers": 2 }

**metrics:** {   "actual_positive_count": 683,   "brier": 0.23862972166101096,   "confusion_matrix": {     "fn": 447,     "fp": 2490,     "tn": 3814,     "tp": 236   },   "ece_10_equal_width": 0.3775927610188846,   "illicit_f1": 0.13845702552068054,   "illicit_pr_auc": 0.09360556993027014,   "mcc": -0.03010866840095554,   "precision": 0.08657373440939105,   "predicted_positive_count": 2726,   "prevalence": 0.0977529698010591,   "recall": 0.34553440702781846,   "roc_auc": 0.5197761908124057,   "sample_count": 6987,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 74c3d9c9a846278bd30fc615464aeb3b8fb45368433a7edcc063ba8ae3ecc44d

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
