# AMLSim / no_temporal_channel

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** no_temporal_channel

**mean:** 0.0238

**std:** 0.0333

**median:** 0.0090

**minimum:** 0.0041

**maximum:** 0.0824

**completed seeds:** [   101,   13,   29,   71,   42 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** cetra_motif

**dataset:** amlsim

**seed:** 101

**configuration:** {   "active_channels": [     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-1e28d85968ffbe145fb5/checkpoint.pt",   "sha256": "e37185388e89c161f70e052bcfc76bf2f77307725970a95a440e0cd887d051e7" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013674654535109456,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0011240184164780808,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.08238479418806183,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9509205227522723,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 3

**model:** cetra_motif

**dataset:** amlsim

**seed:** 13

**configuration:** {   "active_channels": [     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-3b0d0d1dd790bbb28e01/checkpoint.pt",   "sha256": "39787daf69e12dcbf25c4ccf4cb84002f6266349cc657a9c7a9946ca8d8bad8d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013716544893538404,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0021826359900376274,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.008964059963158598,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.8224119192532219,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 4

**model:** cetra_motif

**dataset:** amlsim

**seed:** 29

**configuration:** {   "active_channels": [     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-42d5ecc2723b2795dfe3/checkpoint.pt",   "sha256": "425a5ec7f18a42f67a071b6c54d89fb11d9d734164882bd0fd1fa587a2fdf1e6" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013809684673285671,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.003758333453882855,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.004902445408018256,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.8217436151292898,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 5

**model:** cetra_motif

**dataset:** amlsim

**seed:** 71

**configuration:** {   "active_channels": [     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-5790cd1c5e8b808cc66d/checkpoint.pt",   "sha256": "32d65eeb290b733bead4ad885ccf915ef328a5e5a4b1b9aaccfdc6e7510f4cb1" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013750697570870123,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.002828480611165014,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.00408274756531584,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.6660092773823436,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 6

**model:** cetra_motif

**dataset:** amlsim

**seed:** 42

**configuration:** {   "active_channels": [     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-5a94d068d95afc0854f2/checkpoint.pt",   "sha256": "df7897b49812dd54c2b15cef8c54d97c7164c1e51b62efd51ec290f79d0895d4" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001370592042578405,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.002106460690906068,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.018566830919076537,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.8593813302112874,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
