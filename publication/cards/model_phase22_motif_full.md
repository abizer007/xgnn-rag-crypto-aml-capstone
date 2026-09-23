# AMLSim / motif_full

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** motif_full

**mean:** 0.0933

**std:** 0.1377

**median:** 0.0613

**minimum:** 0.0027

**maximum:** 0.3339

**completed seeds:** [   13,   29,   101,   71,   42 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** cetra_motif

**dataset:** amlsim

**seed:** 13

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-139e225e1d059841a7e6/checkpoint.pt",   "sha256": "2a7d40ab289c01b9cb2df1e9dbfb100175bb9420b2bc1d7b100b24d7356b4cee" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013706578566437314,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.002090330687465638,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.06130577770327881,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9244044752717339,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 3

**model:** cetra_motif

**dataset:** amlsim

**seed:** 29

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-42ba927ac2d0174cf8fd/checkpoint.pt",   "sha256": "adefa85d09744512e4fa3cfe0e52560332c1f95d659b57a3e30a7f4794eb4722" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013773662892147803,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.003199414989687327,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.002740528058968274,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.7142572027349217,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 4

**model:** cetra_motif

**dataset:** amlsim

**seed:** 101

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-6a8891bdb36783c83311/checkpoint.pt",   "sha256": "d22f2847348bb652785b6a340b8bc4bfe1ab6910e89d7cf3abb0c988f7135d5d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013713977772426204,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0022556987522894703,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.06406233136650165,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9695495880947722,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 5

**model:** cetra_motif

**dataset:** amlsim

**seed:** 71

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-e3711a8bd25802b48256/checkpoint.pt",   "sha256": "58a4d03dcbd02faee1b73d5483a9d7cce3d3fc06e41ba199566e2d9f8b2faf97" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.001374252207057599,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.002690264574188134,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.004288049085831176,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.7452667460180985,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cuda

## Evidence record 6

**model:** cetra_motif

**dataset:** amlsim

**seed:** 42

**configuration:** {   "active_channels": [     "temporal",     "subgraph",     "motif",     "relation"   ],   "attention_heads": 1,   "camouflage_probability": 0.15,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "embedding_export_limit": 10000,   "event_batch_size": 16384,   "event_order": "timestamp_then_transaction_id",   "fusion_dim": 16,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "lambda_camouflage": 0.2,   "lambda_cross_scale": 0.1,   "lambda_subgraph": 0.5,   "lambda_typology": 0.2,   "layers": 1,   "learning_rate": 0.001,   "maximum_accounts": 10,   "maximum_epochs": 5,   "maximum_events": 8,   "maximum_hops": 2,   "optimizer": "adamw",   "pooling": "motif_role_gated",   "state_policy": "predict_before_update_ephemeral_per_run",   "threshold": 0.5,   "time_encoding_dim": 4,   "typology_classes": 2,   "typology_enabled": true,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase7/phase7-canonical-full-cetra_motif-amlsim_temporal_v1-s42-902d221d33/checkpoint.pt",   "sha256": "8abdc3a8cd69d323a48f72075931d6468c18b881ee8ca5cc900d88db3e90a475" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 69398523501584dde97aa4c97f06ef34ddd8f60c34ede4bf51d4d1ec7faf28ce

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013747496163394185,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0038782086865136803,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.333865428138755,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9742146867257191,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 2411.21484375 }

**device:** cpu

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
