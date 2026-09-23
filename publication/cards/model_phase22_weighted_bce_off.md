# AMLSim / weighted_bce_off

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** weighted_bce_off

**mean:** 0.3461

**std:** 0.0008

**median:** 0.3459

**minimum:** 0.3455

**maximum:** 0.3475

**completed seeds:** [   13,   42,   71,   29,   101 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** cetra_motif

**dataset:** amlsim

**seed:** 13

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-1c91e45aab22bcf86987/checkpoint.pt",   "sha256": "fa40fbfd9b9021ff81060395d0a66acb4bcf12f485d2bab982599462e796cbb8" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.00135193512386623,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 4.199312453461953e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.345509936361688,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.986904603108673,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 3

**model:** cetra_motif

**dataset:** amlsim

**seed:** 42

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-22e512999e2812d31b59/checkpoint.pt",   "sha256": "8ec9ab651382959a1b1467ab47549d5e46d22ca81750ee490425715e7ce987c9" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013521771402137416,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.522179927046556e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.3474596209139916,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.986874387934998,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 4

**model:** cetra_motif

**dataset:** amlsim

**seed:** 71

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-dd6a866cce859b9abc10/checkpoint.pt",   "sha256": "a96a712ed1d3180dbbd4dc7af1e26d87c8aabce15eb2fe76cd53f3cd36c51194" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001351862493164449,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.638133203582748e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.34566886328557705,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.986974548176775,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 5

**model:** cetra_motif

**dataset:** amlsim

**seed:** 29

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-e624ad9d388a068e1f30/checkpoint.pt",   "sha256": "609733922d6a6774e02c0ef829e044c9c421b9db78d4823919b09c3372c60fde" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013520820743416289,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.8854703712340845e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.345989462544552,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869012062985771,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 6

**model:** cetra_motif

**dataset:** amlsim

**seed:** 101

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-feb4064b69e1ea1b62e6/checkpoint.pt",   "sha256": "e1a81e0f3916d8405964f5353a0839284560fa779c88ae4e866180860d53bccf" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013519115013039217,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.856004056625151e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.3458638543355987,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9868969328923276,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
