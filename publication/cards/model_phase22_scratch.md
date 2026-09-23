# AMLSim / scratch

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** scratch

**mean:** 0.0415

**std:** 0.0162

**median:** 0.0424

**minimum:** 0.0167

**maximum:** 0.0615

**completed seeds:** [   13,   29,   42,   71,   101 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 13

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": false,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-45a48f25a57a0301647d/checkpoint.pt",   "sha256": "d7f9197d17dfc89c97badc324e9a38cb8e3e17a0cdfba695134b54066ef4b5b1" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013665570940264084,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0010413252742621122,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.06146982932528207,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9529893992496629,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

## Evidence record 3

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 29

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": false,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-718511366b8cdaf8e1c9/checkpoint.pt",   "sha256": "e212595da38f6e30f586b249490fc879a7888659eb5b8d7637cd3006c8fdfb13" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013667121095025082,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.000313428725790321,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.047638130481632006,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9410445622037744,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

## Evidence record 4

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 42

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": false,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "bytes": 18475,   "path": "artifacts\\phase6\\phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8\\best.pt",   "sha256": "cd63ce72a402f9c371aca97be191bffd886b6324dcaadc4127e40027a05640ef" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013672693007612026,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0007521035536365126,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.03935036504537743,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.965618337412671,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cpu

## Evidence record 5

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 71

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": false,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-b138467088c1e8060d2d/checkpoint.pt",   "sha256": "7c70ea48334d0763b108ec9c72a5a3a90d454683834957222135a2c167659f65" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013657949602997553,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0006773013432085319,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.042447466636622855,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9633163959128996,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

## Evidence record 6

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 101

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": false,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-ca8ef5363c484226af9e/checkpoint.pt",   "sha256": "2cdbd93f5a57dc0f1f91d72a2aec29528cde5d4e2cb8a56cf90d3610b88ce46d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013666422560486282,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.000406047846647484,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.016744792119629738,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9418454423647525,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
