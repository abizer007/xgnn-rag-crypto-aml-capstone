# elliptic2 / graphsage_subgraph / elliptic2_subgraph_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. Anonymous native fields; native-context/topology-free models are not explainable GNNs.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** graphsage_subgraph

**dataset:** elliptic2

**task id:** elliptic2_subgraph_v1

**target unit:** connected_component_subgraph

**split:** elliptic2_subgraph_random_v1

**seed:** 42

**configuration:** {   "batch_size": 1024,   "dropout": 0.1,   "epochs": 10,   "hidden_dim": 48,   "layers": 2,   "learning_rate": 0.001 }

**metrics:** {   "actual_positive_count": 415,   "brier": 0.2676275604807836,   "confusion_matrix": {     "fn": 164,     "fp": 9350,     "tn": 8508,     "tp": 251   },   "ece_10_equal_width": 0.49438985918447675,   "illicit_f1": 0.050119808306709264,   "illicit_pr_auc": 0.02761663525007016,   "mcc": 0.024239076561636114,   "precision": 0.026143110092698676,   "predicted_positive_count": 9601,   "prevalence": 0.022711103814370928,   "recall": 0.6048192771084338,   "roc_auc": 0.5539648795652989,   "sample_count": 18273,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** e67ee6f0e046894a8e4e663f87598e9a6afc59abcc10b2956f158158ef0f024e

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
