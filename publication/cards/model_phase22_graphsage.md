# AMLSim / graphsage

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** graphsage

**mean:** 0.0017

**std:** 0.0014

**median:** 0.0012

**minimum:** 0.0008

**maximum:** 0.0041

**completed seeds:** [   71,   13,   29,   101,   42 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** graphsage

**dataset:** amlsim

**seed:** 71

**configuration:** {   "activation": "relu",   "aggregation": "mean",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-221755088a33432a0f0c/checkpoint.pt",   "sha256": "bcb22eca730a141942fc2a14f379ff222e7498aa7da9c18d7539219d51304058" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.22719592854498782,   "confusion_matrix": {     "fn": 247,     "fp": 4178,     "tn": 195666,     "tp": 27   },   "ece_10_equal_width": 0.47504019437906914,   "illicit_f1": 0.012056262558606833,   "illicit_pr_auc": 0.004081116626435431,   "mcc": 0.02001507739112531,   "precision": 0.0064209274673008325,   "predicted_positive_count": 4205,   "prevalence": 0.0013691921766157966,   "recall": 0.09854014598540146,   "roc_auc": 0.7209599034692316,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1559.25390625 }

**device:** cuda

## Evidence record 3

**model:** graphsage

**dataset:** amlsim

**seed:** 13

**configuration:** {   "activation": "relu",   "aggregation": "mean",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-7d21cdb9598765260e8a/checkpoint.pt",   "sha256": "f5bf50f1c799fd2ecf1c1b3d580d8152544145128dc9f10a5538dae333efbe88" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.25733372345585437,   "confusion_matrix": {     "fn": 191,     "fp": 123653,     "tn": 76191,     "tp": 83   },   "ece_10_equal_width": 0.5052301414365811,   "illicit_f1": 0.001338601725667285,   "illicit_pr_auc": 0.000864510954696391,   "mcc": -0.0240396312999425,   "precision": 0.000670782957263852,   "predicted_positive_count": 123736,   "prevalence": 0.0013691921766157966,   "recall": 0.3029197080291971,   "roc_auc": 0.28934098706480105,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1558.40625 }

**device:** cuda

## Evidence record 4

**model:** graphsage

**dataset:** amlsim

**seed:** 29

**configuration:** {   "activation": "relu",   "aggregation": "mean",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-c390c5ecc640742c9b1e/checkpoint.pt",   "sha256": "0188000fda7ac3fff7f1d9e42edf1109e40f63855e6b487947275d0cfd6a925e" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.28540132113542177,   "confusion_matrix": {     "fn": 0,     "fp": 190051,     "tn": 9793,     "tp": 274   },   "ece_10_equal_width": 0.5325557283389887,   "illicit_f1": 0.0028751462494556635,   "illicit_pr_auc": 0.0017475251793569366,   "mcc": 0.008399234034843727,   "precision": 0.0014396427164061474,   "predicted_positive_count": 190325,   "prevalence": 0.0013691921766157966,   "recall": 1.0,   "roc_auc": 0.5988746404677401,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1558.40625 }

**device:** cuda

## Evidence record 5

**model:** graphsage

**dataset:** amlsim

**seed:** 101

**configuration:** {   "activation": "relu",   "aggregation": "mean",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-ce960c3af5d2f9bc2769/checkpoint.pt",   "sha256": "001a801287cb00e64c9b2844a69c4f62d0964c51ac8ca69c091cba08c5a89bf8" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.20113823068217693,   "confusion_matrix": {     "fn": 274,     "fp": 6269,     "tn": 193575,     "tp": 0   },   "ece_10_equal_width": 0.4461087721064577,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.0007629382051402694,   "mcc": -0.006658816959056339,   "precision": 0.0,   "predicted_positive_count": 6269,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.1762713511429426,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1559.25390625 }

**device:** cuda

## Evidence record 6

**model:** graphsage

**dataset:** amlsim

**seed:** 42

**configuration:** {   "activation": "relu",   "aggregation": "mean",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase5/phase5-full-graphsage-amlsim_temporal_v1-s42-455449a6c4/best.pt",   "sha256": "bb108cc7dd7dc252d8b6c52a454cbe0ead6f339e26757ea18dc40349417a891e" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.1993464821031877,   "confusion_matrix": {     "fn": 269,     "fp": 3759,     "tn": 196085,     "tp": 5   },   "ece_10_equal_width": 0.4443032278283575,   "illicit_f1": 0.0024764735017335313,   "illicit_pr_auc": 0.0011854042833387857,   "mcc": -0.000152835098336818,   "precision": 0.001328374070138151,   "predicted_positive_count": 3764,   "prevalence": 0.0013691921766157966,   "recall": 0.01824817518248175,   "roc_auc": 0.39252201571240164,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1559.25390625 }

**device:** cpu

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
