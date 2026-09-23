# AMLSim / gin

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** gin

**mean:** 0.0031

**std:** 0.0025

**median:** 0.0025

**minimum:** 0.0008

**maximum:** 0.0065

**completed seeds:** [   71,   101,   29,   13,   42 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** gin

**dataset:** amlsim

**seed:** 71

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-0d88ea6b1a81affd813d/checkpoint.pt",   "sha256": "6ec512f6c29712edbf69c71e9bdba21360d81ded1820d0eaaca4341923b1d31f" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.28378036831176634,   "confusion_matrix": {     "fn": 0,     "fp": 193743,     "tn": 6101,     "tp": 274   },   "ece_10_equal_width": 0.5313482444089398,   "illicit_f1": 0.002820511500790052,   "illicit_pr_auc": 0.004823550323657217,   "mcc": 0.006566143117711095,   "precision": 0.001412247380384193,   "predicted_positive_count": 194017,   "prevalence": 0.0013691921766157966,   "recall": 1.0,   "roc_auc": 0.7825584247683998,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cuda

## Evidence record 3

**model:** gin

**dataset:** amlsim

**seed:** 101

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-31f205858071b7182608/checkpoint.pt",   "sha256": "9727ee7529d1885edaa5e0df51b45309f57f4e9dbabb6b80484a98a5211d040d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.21733790100894917,   "confusion_matrix": {     "fn": 272,     "fp": 7472,     "tn": 192372,     "tp": 2   },   "ece_10_equal_width": 0.46442574394610137,   "illicit_f1": 0.0005162622612287042,   "illicit_pr_auc": 0.0007652720279241639,   "mcc": -0.005867960721981443,   "precision": 0.0002675943270002676,   "predicted_positive_count": 7474,   "prevalence": 0.0013691921766157966,   "recall": 0.0072992700729927005,   "roc_auc": 0.1689793403818482,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cuda

## Evidence record 4

**model:** gin

**dataset:** amlsim

**seed:** 29

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-32b0b53018e55fe5ed72/checkpoint.pt",   "sha256": "54e2f79325fc6a0131d2035b6fb6d10a3703b2738e898062796eb9518f1f55ad" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.2835313156941588,   "confusion_matrix": {     "fn": 0,     "fp": 199836,     "tn": 8,     "tp": 274   },   "ece_10_equal_width": 0.5310640255495179,   "illicit_f1": 0.002734749281379751,   "illicit_pr_auc": 0.0009563552396234156,   "mcc": 0.0002341209738994244,   "precision": 0.0013692469141971917,   "predicted_positive_count": 200110,   "prevalence": 0.0013691921766157966,   "recall": 1.0,   "roc_auc": 0.3567327679823839,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1583.9609375 }

**device:** cuda

## Evidence record 5

**model:** gin

**dataset:** amlsim

**seed:** 13

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-e9a71c171f56cf290254/checkpoint.pt",   "sha256": "0934f01977ad6626140aad58e052a7626502cea1abb8f32deb2dc4688f30bfca" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.1734579565711187,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.4147096658073117,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.002451955612661344,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.6648281827708824,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1583.9609375 }

**device:** cuda

## Evidence record 6

**model:** gin

**dataset:** amlsim

**seed:** 42

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase5/phase5-full-gin-amlsim_temporal_v1-s42-e27c0e63f0/best.pt",   "sha256": "43a4d9be58222f236a8d3557106652de0f2ab59116282acf65e02ac2cbcd3dbc" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.19532294723275595,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.4402918909829401,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.006504205318245488,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.842221403497648,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cpu

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
