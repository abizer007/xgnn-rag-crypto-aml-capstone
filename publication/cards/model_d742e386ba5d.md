# amlsim / phase5_gcn / amlsim_temporal_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. CONTROLLED_SYNTHETIC_EVIDENCE: not validated as a deployable real-world AML detector.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** phase5_gcn

**dataset:** amlsim

**task id:** amlsim_transaction_alert_membership_v1

**target unit:** transaction

**split:** amlsim_temporal_v1

**seed:** 42

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**metrics:** {   "actual_positive_count": 274,   "brier": 0.2335548167254601,   "confusion_matrix": {     "fn": 270,     "fp": 9901,     "tn": 189943,     "tp": 4   },   "ece_10_equal_width": 0.4817404343518256,   "illicit_f1": 0.0007859318204145791,   "illicit_pr_auc": 0.001107799643531843,   "mcc": -0.00595744219081733,   "precision": 0.0004038364462392731,   "predicted_positive_count": 9905,   "prevalence": 0.0013691921766157966,   "recall": 0.014598540145985401,   "roc_auc": 0.4283981742985806,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** 4fc9636efe8d99b664cc920ee7c27ab89ee9f8f5ed332163de0cb2f29abbdfaf

**dataset fingerprint:** cc4885da00fd4c6f854aae4e7bc8dd9c35a9b491f5ef871c51c9194ee1e292f7

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 245.38671875 }

**status:** VALID

**evidence class:** CONTROLLED_SYNTHETIC

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
