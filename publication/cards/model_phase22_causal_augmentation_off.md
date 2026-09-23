# AMLSim / causal_augmentation_off

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** causal_augmentation_off

**mean:** 0.3461

**std:** 0.0008

**median:** 0.3459

**minimum:** 0.3455

**maximum:** 0.3475

**completed seeds:** [   71,   42,   101,   13,   29 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** cetra_motif

**dataset:** amlsim

**seed:** 71

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-153e671b45a9f6399a0e/checkpoint.pt",   "sha256": "2dc3148563b1b1316a07656f3dde490b6e2e2b5c5ee444a2ad9d4936e723078f" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001351862493164449,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.638133203582748e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.34566886328557705,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.986974548176775,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 3

**model:** cetra_motif

**dataset:** amlsim

**seed:** 42

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-53fab967f7decb547398/checkpoint.pt",   "sha256": "496e3a8d633b6e9e0cf9cf773ce4e347bbb3f61cef86446078a86f15c46708cd" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013521771402137416,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.522179927046556e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.3474596209139916,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.986874387934998,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 4

**model:** cetra_motif

**dataset:** amlsim

**seed:** 101

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-90a893e64880b86570f1/checkpoint.pt",   "sha256": "abe4a5458a2fe362c65e60e3d5a96f1db4330bcc0d1bdb4c93d02bb1d34517a8" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013519115013039217,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.856004056625151e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.3458638543355987,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9868969328923276,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 5

**model:** cetra_motif

**dataset:** amlsim

**seed:** 13

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-f31057d5c392b8950565/checkpoint.pt",   "sha256": "5a043142ab1a58bbbcfcdd86994bfedca35c658b50564d352e7847b46be73b49" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.00135193512386623,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 4.199312453461953e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.345509936361688,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.986904603108673,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 6

**model:** cetra_motif

**dataset:** amlsim

**seed:** 29

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-fb39aac0f6f333b9e12c/checkpoint.pt",   "sha256": "ac04ab1b5d265bca4fe1375f5045c653fad0999da5b794914861cd5e9416b3aa" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013520820743416289,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.8854703712340845e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.345989462544552,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869012062985771,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
