# AMLSim / weighted_bce

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** weighted_bce

**mean:** 0.4576

**std:** 0.0003

**median:** 0.4577

**minimum:** 0.4572

**maximum:** 0.4578

**completed seeds:** [   29,   101,   71,   13,   42 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** cetra_motif

**dataset:** amlsim

**seed:** 29

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "weighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-072f086960bd45a573b2/checkpoint.pt",   "sha256": "d2b455c4b2c6e950d3ddf319fae7cb98a788c3e71ebaa00e98c4279710dd4998" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0015860862472456565,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.015742540565814634,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.4577663649358722,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9803949270211787,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 3

**model:** cetra_motif

**dataset:** amlsim

**seed:** 101

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "weighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-960e4134ffd73371802d/checkpoint.pt",   "sha256": "c12a1e2de292a69a7af47d341881af955d720dc17c8112869ac45340c994687d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001596890184307492,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.016067217528176372,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.45718849626694835,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9802979992277188,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 4

**model:** cetra_motif

**dataset:** amlsim

**seed:** 71

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "weighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-b1644b0238432ab104e8/checkpoint.pt",   "sha256": "2b0916edf8ee72116c25f446c57bd52d5c94bca8ef4e6a93d9399b0479d93ed3" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0015936807302470708,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.015955105855033635,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.45768246839513194,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9803603288667351,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 5

**model:** cetra_motif

**dataset:** amlsim

**seed:** 13

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "weighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-c8688d71744ba440a1d5/checkpoint.pt",   "sha256": "c429a897dab421941384eccaf44beb6e36852c859c89ad2f860529893939b25d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001596352020907197,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.016028009360634234,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.45778619706619555,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9802812434574881,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 6

**model:** cetra_motif

**dataset:** amlsim

**seed:** 42

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "hard_negative_fraction": 0.75,   "head_batch_size": 65536,   "head_epochs": 5,   "head_hidden_dim": 16,   "head_learning_rate": 0.001,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.0005,   "loss_strategy": "weighted_bce",   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "method_name": "weighted_bce",   "optimizer": "adamw",   "phase7_backbone_fingerprint": "a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9",   "pooling": "motif_role_gated",   "positive_multiplier": 16.0,   "profile": "canonical",   "ranking_maximum_pairs_per_batch": 256,   "ranking_temperature": 1.0,   "same_maximum_budget_for_fine_tuned_methods": true,   "sampling_strategy": "none",   "seed": 42,   "smote_neighbors": 5,   "state_policy": "predict_before_update_ephemeral_per_run",   "synthetic_confidence_weight": 0.5,   "synthetic_ratio_maximum": 2.0,   "test_metrics_available_during_selection": false,   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "validation_selection_rule": "highest_f1_within_90_percent_of_family_best_pr_auc_then_pr_auc",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase8/phase8-canonical-canonical-weighted_bce-amlsim_temporal_v1-s42-76a10c7ce9/checkpoint.pt",   "sha256": "a1b465d081ffb55ceaffa7a934e6840b1277a5c2ca642de84642f9f59c175db9" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0015870279718522865,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.015752637571055876,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.4577453945237914,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9801482930408346,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cpu

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
