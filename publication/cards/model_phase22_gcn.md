# AMLSim / gcn

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** gcn

**mean:** 0.0014

**std:** 0.0006

**median:** 0.0011

**minimum:** 0.0008

**maximum:** 0.0022

**completed seeds:** [   101,   29,   42,   71,   13 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** gcn

**dataset:** amlsim

**seed:** 101

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-6913ed78e028171e04d5/checkpoint.pt",   "sha256": "331ff59a29a3444a4222ac09469a136ddce763f2614fe59ae81411266945f744" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.2075987495866251,   "confusion_matrix": {     "fn": 270,     "fp": 2654,     "tn": 197190,     "tp": 4   },   "ece_10_equal_width": 0.4538820598080758,   "illicit_f1": 0.002728512960436562,   "illicit_pr_auc": 0.0018572840756530993,   "mcc": 0.00042577385016927944,   "precision": 0.0015048908954100827,   "predicted_positive_count": 2658,   "prevalence": 0.0013691921766157966,   "recall": 0.014598540145985401,   "roc_auc": 0.6133491331267586,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1558.40625 }

**device:** cuda

## Evidence record 3

**model:** gcn

**dataset:** amlsim

**seed:** 29

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-7ce2726557490796de87/checkpoint.pt",   "sha256": "92f951967ec2847b3754bab023819dda5e66e92808a8bd9950577f571dd996ed" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.15257217713145527,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.38876127842292685,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.002187346658850527,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.6805315171381123,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1541.80078125 }

**device:** cuda

## Evidence record 4

**model:** gcn

**dataset:** amlsim

**seed:** 42

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase5/phase5-full-gcn-amlsim_temporal_v1-s42-5e80688d37/best.pt",   "sha256": "4fc9636efe8d99b664cc920ee7c27ab89ee9f8f5ed332163de0cb2f29abbdfaf" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.2335548167254601,   "confusion_matrix": {     "fn": 270,     "fp": 9901,     "tn": 189943,     "tp": 4   },   "ece_10_equal_width": 0.4817404343518256,   "illicit_f1": 0.0007859318204145791,   "illicit_pr_auc": 0.001107799643531843,   "mcc": -0.00595744219081733,   "precision": 0.0004038364462392731,   "predicted_positive_count": 9905,   "prevalence": 0.0013691921766157966,   "recall": 0.014598540145985401,   "roc_auc": 0.4283981742985806,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1558.40625 }

**device:** cpu

## Evidence record 5

**model:** gcn

**dataset:** amlsim

**seed:** 71

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-c89eeac11caf7b5c0890/checkpoint.pt",   "sha256": "c4c1662f98fe8f6231c30d7ce68dc1846c8aaecf3acfb73ad553c501da8693ec" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.145553451573021,   "confusion_matrix": {     "fn": 274,     "fp": 4,     "tn": 199840,     "tp": 0   },   "ece_10_equal_width": 0.3792542548451752,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.0008385262060832596,   "mcc": -0.00016554687371182005,   "precision": 0.0,   "predicted_positive_count": 4,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.2670565340235457,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1558.40625 }

**device:** cuda

## Evidence record 6

**model:** gcn

**dataset:** amlsim

**seed:** 13

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-c93c561734176014be85/checkpoint.pt",   "sha256": "97d9f21f4e2bd5b5f4ff946600bad64af8debcb37a4b5e5920cd6c9cbed4b1d4" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.15334495526900271,   "confusion_matrix": {     "fn": 274,     "fp": 0,     "tn": 199844,     "tp": 0   },   "ece_10_equal_width": 0.3892884537017527,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.0008915273525575015,   "mcc": null,   "precision": null,   "predicted_positive_count": 0,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.3127774883387144,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1521.27734375 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
