# amlsim / phase6_wavelet_temporal / amlsim_stratified_random_v1

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable. CONTROLLED_SYNTHETIC_EVIDENCE: not validated as a deployable real-world AML detector.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** phase6_wavelet_temporal

**dataset:** amlsim

**task id:** amlsim_transaction_alert_membership_v1

**target unit:** transaction

**split:** amlsim_stratified_random_v1

**seed:** 42

**configuration:** {   "attention_heads": 2,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "paper_inspired_causal_haar_bounded_history_transformer",   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "wavelet_bands": [     "coarse_component",     "temporal_scale_detail_components"   ],   "wavelet_level": 2,   "wavelet_normalization": "orthonormal_sqrt2",   "wavelet_padding_rule": "left_zero",   "weight_decay": 0.0001,   "weighted_loss": false }

**metrics:** {   "actual_positive_count": 259,   "brier": 0.0013029740390691873,   "confusion_matrix": {     "fn": 259,     "fp": 0,     "tn": 198228,     "tp": 0   },   "ece_10_equal_width": 0.0009483500358890352,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.004503460072621524,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.001304871351776187,   "recall": 0.0,   "roc_auc": 0.8201610964263062,   "sample_count": 198487,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**threshold source:** FIXED_0_5_NO_TEST_TUNING

**model fingerprint:** c0284ad2ecfeb83a13aebfd08b8764d96c419b5d1ccde3d02ab283e3cacc4ad4

**dataset fingerprint:** cc4885da00fd4c6f854aae4e7bc8dd9c35a9b491f5ef871c51c9194ee1e292f7

**split fingerprint:** 2449508fb73f45fe96b0a1fed908971d54b6e05c3e10d5d1786c2d076f6aca3b

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 281.2421875 }

**status:** VALID

**evidence class:** CONTROLLED_SYNTHETIC

**card version:** phase23-card-v1

**input training temporal policy:** Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign.

**calibration support:** UNAVAILABLE_FOR_THIS_FINGERPRINT

**explanation support:** NOT_ESTABLISHED_FOR_THIS_CONFIGURATION

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
