# AMLSim / causal_augmentation

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** causal_augmentation

**mean:** 0.3467

**std:** 0.0007

**median:** 0.3466

**minimum:** 0.3459

**maximum:** 0.3478

**completed seeds:** [   42,   101,   71,   13,   29 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** cetra_motif

**dataset:** amlsim

**seed:** 42

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "causal_augmentation",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase8/phase8-canonical-canonical-causal_augmentation-amlsim_temporal_v1-s42-b320e9c875/checkpoint.pt",   "sha256": "48e9b27fcd165ff9299a14bb31d63ab7a197b080309f08b2c7309e3cba1e30a5" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013521697974903286,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.471991497368894e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.34782269082118494,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869092508945299,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cpu

## Evidence record 3

**model:** cetra_motif

**dataset:** amlsim

**seed:** 101

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "causal_augmentation",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-67c4e6f51696ffc31ba0/checkpoint.pt",   "sha256": "32ef2c3ccc87160676d80b14cbb2bb2a7bcde138579055a4dffe8512359534ed" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013521291181485314,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.4551461034710044e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.34657203616843396,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869233768762993,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 4

**model:** cetra_motif

**dataset:** amlsim

**seed:** 71

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "causal_augmentation",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-75088370bcb567cea152/checkpoint.pt",   "sha256": "983a2b01b2fa1ecf472d53d7b32309d3a9fecd2d39888fdafc13cd577ba530ac" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001351763080154148,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.929608755891766e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.34662078356451576,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869023294373991,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 5

**model:** cetra_motif

**dataset:** amlsim

**seed:** 13

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "causal_augmentation",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-9df5b9e943abc76dc2a8/checkpoint.pt",   "sha256": "cb0ffd4916e64e21a2ac9ffe1afdd6cd3e4b76f3a330c1e166654973548c6b8f" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001352022955234559,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.9640287376450836e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.3467876948130364,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869217515209309,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 6

**model:** cetra_motif

**dataset:** amlsim

**seed:** 29

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "augmentation": "relation_masking",   "augmentation_probability": 0.15,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "unweighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "causal_augmentation",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "causal_augmentation",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-b7ed0a62c52b64973177/checkpoint.pt",   "sha256": "11b7c26d584b457a31d718badf553a4c575d24b244beac95b2d3f52a1e9a2468" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013518868337002257,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 3.9477441851389246e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.34585874997750105,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9869107392817492,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
