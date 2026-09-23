# AMLSim / gat

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** gat

**mean:** 0.0033

**std:** 0.0027

**median:** 0.0030

**minimum:** 0.0009

**maximum:** 0.0074

**completed seeds:** [   29,   101,   42,   13,   71 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** gat

**dataset:** amlsim

**seed:** 29

**configuration:** {   "activation": "relu",   "attention_concatenate": true,   "attention_dropout": 0.1,   "attention_heads": 2,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-1d4bec6d5a9997f72f36/checkpoint.pt",   "sha256": "bba4fd190fff824670c07f776a4f66c932f6256f80edc56192094aeadd5b9d15" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.21848020447884092,   "confusion_matrix": {     "fn": 259,     "fp": 2570,     "tn": 197274,     "tp": 15   },   "ece_10_equal_width": 0.4656993447727559,   "illicit_f1": 0.01049317943336831,   "illicit_pr_auc": 0.004231183318863626,   "mcc": 0.013715890695279039,   "precision": 0.005802707930367505,   "predicted_positive_count": 2585,   "prevalence": 0.0013691921766157966,   "recall": 0.05474452554744526,   "roc_auc": 0.7610510559550319,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1567.9296875 }

**device:** cuda

## Evidence record 3

**model:** gat

**dataset:** amlsim

**seed:** 101

**configuration:** {   "activation": "relu",   "attention_concatenate": true,   "attention_dropout": 0.1,   "attention_heads": 2,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-29cbbd474616459f2b7b/checkpoint.pt",   "sha256": "4ff38b485bb5ec17da87eff9e6a88ca315e1cac093bf1e3440b3cf62e09278e7" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.21725030275229454,   "confusion_matrix": {     "fn": 274,     "fp": 17,     "tn": 199827,     "tp": 0   },   "ece_10_equal_width": 0.4645613642395538,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.0030369993934945406,   "mcc": -0.0003412947090915203,   "precision": 0.0,   "predicted_positive_count": 17,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.673911161654996,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1583.9609375 }

**device:** cuda

## Evidence record 4

**model:** gat

**dataset:** amlsim

**seed:** 42

**configuration:** {   "activation": "relu",   "attention_concatenate": true,   "attention_dropout": 0.1,   "attention_heads": 2,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase5/phase5-full-gat-amlsim_temporal_v1-s42-ac5ba80e69/best.pt",   "sha256": "dc8933a05ad4f6f9e9b07ace363458937631dc00fcca63cf4f3b5592a0490433" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.20957261834516552,   "confusion_matrix": {     "fn": 274,     "fp": 1,     "tn": 199843,     "tp": 0   },   "ece_10_equal_width": 0.4561952868458211,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.0073903614501212665,   "mcc": -8.277281641576442e-05,   "precision": 0.0,   "predicted_positive_count": 1,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.8326245566432329,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1583.9609375 }

**device:** cpu

## Evidence record 5

**model:** gat

**dataset:** amlsim

**seed:** 13

**configuration:** {   "activation": "relu",   "attention_concatenate": true,   "attention_dropout": 0.1,   "attention_heads": 2,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-8c55ecec1983705f5a9f/checkpoint.pt",   "sha256": "7cbf179c3b7ad596e4be6735400182c0c593522ec659330a432abb9a62a458df" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.29406698318422203,   "confusion_matrix": {     "fn": 0,     "fp": 199844,     "tn": 0,     "tp": 274   },   "ece_10_equal_width": 0.5407325364439685,   "illicit_f1": 0.0027346401053934288,   "illicit_pr_auc": 0.0008967794882706942,   "mcc": null,   "precision": 0.0013691921766157966,   "predicted_positive_count": 200118,   "prevalence": 0.0013691921766157966,   "recall": 1.0,   "roc_auc": 0.3164590643475634,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1565.55859375 }

**device:** cuda

## Evidence record 6

**model:** gat

**dataset:** amlsim

**seed:** 71

**configuration:** {   "activation": "relu",   "attention_concatenate": true,   "attention_dropout": 0.1,   "attention_heads": 2,   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-9a80eddd6bddc8bcdf8f/checkpoint.pt",   "sha256": "a3312c2e1140a52e12d6ffecf26279c36acbd293bd587d12550216f8250bcef6" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.2447049378487905,   "confusion_matrix": {     "fn": 249,     "fp": 69105,     "tn": 130739,     "tp": 25   },   "ece_10_equal_width": 0.49263964824763534,   "illicit_f1": 0.0007204195723589418,   "illicit_pr_auc": 0.0008528891429208636,   "mcc": -0.01979481576002428,   "precision": 0.00036163749457543756,   "predicted_positive_count": 69130,   "prevalence": 0.0013691921766157966,   "recall": 0.09124087591240876,   "roc_auc": 0.2796857278604319,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1583.9609375 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
