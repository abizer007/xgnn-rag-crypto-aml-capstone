# AMLSim / pretrained

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** pretrained

**mean:** 0.0243

**std:** 0.0093

**median:** 0.0251

**minimum:** 0.0122

**maximum:** 0.0374

**completed seeds:** [   71,   42,   101,   13,   29 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 71

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": true,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-0959484f443491644192/checkpoint.pt",   "sha256": "9f92822ef8e34c17bf7d4f7369c2c5b882396940c7a360d0df2923cf1529e32e" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013647705259491956,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0006001099355503465,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.025148419500631205,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9346597919369809,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

## Evidence record 3

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 42

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": true,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "bytes": 18795,   "path": "artifacts\\phase6\\phase6-full-contrastive_temporal-amlsim_temporal_v1-s42-bc09a33bd1\\best.pt",   "sha256": "b3c794e3c14126b56ebf06718381cac42a98c91a7da63d04f7dd69049d942218" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013657716726566702,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.00010846069477567027,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.012243568069713297,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9301798559810959,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cpu

## Evidence record 4

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 101

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": true,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-a6c8cd6e2fae7160b774/checkpoint.pt",   "sha256": "079cd529825c964f4146a92ff0fc5154238abd100ce3424fc3c0f148eeb0b4b9" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013664741579431467,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.0005660332613901502,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.027015721670927285,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9532358414745984,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

## Evidence record 5

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 13

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": true,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-a7e0c08d558de2588fda/checkpoint.pt",   "sha256": "3d165fc2770825e3db50e669423df2bfcdcea93ac1e9b0134fb19d648a9ba19e" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013660114430115874,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 5.188918706273992e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.019881018238264905,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9137857455822841,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

## Evidence record 6

**model:** contrastive_temporal

**dataset:** amlsim

**seed:** 29

**configuration:** {   "contrastive_objective": "symmetric_nt_xent",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 1,   "encoder": "gated_recurrent_bounded_history",   "event_batch_size": 16384,   "event_dropout_probability": 0.1,   "event_order": "timestamp_then_transaction_id",   "feature_mask_probability": 0.1,   "frozen_encoder": false,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "history_signal_dim": 4,   "history_size": 4,   "history_strategy": "bounded_last_k_account_events",   "history_truncation_probability": 0.1,   "layers": 1,   "learning_rate": 0.001,   "maximum_epochs": 2,   "optimizer": "adamw",   "pretraining_batch_size": 4096,   "pretraining_enabled": true,   "pretraining_epochs": 1,   "pretraining_event_limit": null,   "projection_dim": 16,   "state_policy": "predict_before_update_ephemeral_per_run",   "temperature": 0.2,   "threshold": 0.5,   "time_encoding_dim": 4,   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-e889fb1edf19d5defb83/checkpoint.pt",   "sha256": "bfd5670b349c0d29469ea665dfad2b5267632db41cec6ad6d3c85b5236fbdee6" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 348b0076e6003f44e019e1743c6561d130eba0703012547e19a1865a3e916b42

**metrics:** {   "actual_positive_count": 274,   "brier": 0.0013661032597821672,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 8.631812713411047e-05,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.037364898986695844,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.9344293201982218,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1941.70703125 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
