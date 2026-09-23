# AMLSim / skip_gcn

CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed. Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**model:** skip_gcn

**mean:** 0.0017

**std:** 0.0008

**median:** 0.0014

**minimum:** 0.0010

**maximum:** 0.0031

**completed seeds:** [   42,   29,   101,   13,   71 ]

**missing or failed seeds:** []

**evidence class:** CONTROLLED_SYNTHETIC

## Evidence record 2

**model:** skip_gcn

**dataset:** amlsim

**seed:** 42

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "residual": "learned_projection_after_each_layer",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase5/phase5-full-skip_gcn-amlsim_temporal_v1-s42-014c055447/best.pt",   "sha256": "de722dc8ae6e1884fe5c0d8604cbb4af2007869033c90a0559ecb4de7f1b4e51" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.28201811833876583,   "confusion_matrix": {     "fn": 0,     "fp": 199518,     "tn": 326,     "tp": 274   },   "ece_10_equal_width": 0.5296570465485001,   "illicit_f1": 0.002739096098287565,   "illicit_pr_auc": 0.0012761254281514777,   "mcc": 0.0014957171638736609,   "precision": 0.001371426283334668,   "predicted_positive_count": 199792,   "prevalence": 0.0013691921766157966,   "recall": 1.0,   "roc_auc": 0.49352357064787905,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cpu

## Evidence record 3

**model:** skip_gcn

**dataset:** amlsim

**seed:** 29

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "residual": "learned_projection_after_each_layer",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-4959ea1bb4a39a80b938/checkpoint.pt",   "sha256": "73aeb176df80605be110ea8e393f0fa56b409d450f1e728ab507c3ea0ffecd1e" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.25357800155743776,   "confusion_matrix": {     "fn": 114,     "fp": 90855,     "tn": 108989,     "tp": 160   },   "ece_10_equal_width": 0.5016733875008049,   "illicit_f1": 0.0035053511375959866,   "illicit_pr_auc": 0.0016074881747060131,   "mcc": 0.00960251106848975,   "precision": 0.0017579519859363842,   "predicted_positive_count": 91015,   "prevalence": 0.0013691921766157966,   "recall": 0.583941605839416,   "roc_auc": 0.5973531252186924,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cuda

## Evidence record 4

**model:** skip_gcn

**dataset:** amlsim

**seed:** 101

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "residual": "learned_projection_after_each_layer",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-9ce1c28999e116b2db81/checkpoint.pt",   "sha256": "5a07abd2f901454c687f248be27aab180f9d1024d4f56e05ab8d214e568ea2dd" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.20710378787016867,   "confusion_matrix": {     "fn": 261,     "fp": 3249,     "tn": 196595,     "tp": 13   },   "ece_10_equal_width": 0.4530615858028277,   "illicit_f1": 0.007352941176470588,   "illicit_pr_auc": 0.0031123500680193157,   "mcc": 0.009107226378881852,   "precision": 0.00398528510116493,   "predicted_positive_count": 3262,   "prevalence": 0.0013691921766157966,   "recall": 0.04744525547445255,   "roc_auc": 0.5968429645196246,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cuda

## Evidence record 5

**model:** skip_gcn

**dataset:** amlsim

**seed:** 13

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "residual": "learned_projection_after_each_layer",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-caeda6c288f78bd1c5cb/checkpoint.pt",   "sha256": "a36ab5f88a8dd0ae8e7e29d25f6e1ba96e0926c0b588504bb67f7bc481cf656c" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.2234144359315925,   "confusion_matrix": {     "fn": 258,     "fp": 12987,     "tn": 186857,     "tp": 16   },   "ece_10_equal_width": 0.47085916698765296,   "illicit_f1": 0.0024101830232733296,   "illicit_pr_auc": 0.0014353908740639054,   "mcc": -0.0009888510362818597,   "precision": 0.0012304852726293931,   "predicted_positive_count": 13003,   "prevalence": 0.0013691921766157966,   "recall": 0.058394160583941604,   "roc_auc": 0.5241346553231229,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cuda

## Evidence record 6

**model:** skip_gcn

**dataset:** amlsim

**seed:** 71

**configuration:** {   "activation": "relu",   "device": "cpu",   "dropout": 0.2,   "early_stopping_patience": 2,   "edge_batch_size": 65536,   "gradient_clip": 1.0,   "head_hidden_dim": 16,   "hidden_dim": 16,   "layers": 2,   "learning_rate": 0.001,   "maximum_epochs": 3,   "normalization": "layer_norm",   "optimizer": "adamw",   "residual": "learned_projection_after_each_layer",   "weight_decay": 0.0001,   "weighted_loss": false }

**checkpoint:** {   "path": "artifacts/phase22/phase22-f1bab3dfbf9541eb72e4/checkpoint.pt",   "sha256": "e63dd1bf6eaa2b263c150df28efcd216bbe498ede8380728d49b4e70c419590d" }

**split fingerprint:** 9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3

**feature fingerprint:** 86aa623f0949753e5b17da77967bc274d4f1830f9140b4d1dbedda6304bad9a6

**metrics:** {   "actual_positive_count": 274,   "brier": 0.20717058479195463,   "confusion_matrix": {     "fn": 274,     "fp": 678,     "tn": 199166,     "tp": 0   },   "ece_10_equal_width": 0.4533217246629074,   "illicit_f1": 0.0,   "illicit_pr_auc": 0.0010102776258115406,   "mcc": -0.0021589293909064227,   "precision": 0.0,   "predicted_positive_count": 678,   "prevalence": 0.0013691921766157966,   "recall": 0.0,   "roc_auc": 0.39257178080654737,   "sample_count": 200118,   "threshold": 0.5,   "undefined_policy": "NULL_NO_DENOMINATOR_NOT_ZERO" }

**resources:** {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1585.21875 }

**device:** cuda

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../docs/phase_23_report.md) · [Failure catalogue](../../docs/failure_case_catalogue.md)
