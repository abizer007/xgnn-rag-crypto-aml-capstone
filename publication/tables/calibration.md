# Frozen calibration before and after

Aggregate Brier/ECE only; no reconstructed reliability curves. Probability quality and ranking are distinct; isotonic ties may change AP.

| model | dataset | method | limitations | evidence_class | Brier_before | Brier_after | ECE_before | ECE_after | AP_change |
|---|---|---|---|---|---|---|---|---|---|
| elliptic2_feature_hgb | elliptic2 | isotonic | [   "historical Phase11 test assessment, no refit or retuning",   "isotonic ties may change AP; probability quality is distinct from ranking",   "abstained/deprioritized never means benign" ] | REAL_BITCOIN | 0.0693 | 0.0155 | 0.1433 | 0.0018 | -0.0335 |
| elliptic2_topology_free_native_context | elliptic2 | platt | [   "historical Phase11 test assessment, no refit or retuning",   "isotonic ties may change AP; probability quality is distinct from ranking",   "abstained/deprioritized never means benign" ] | REAL_BITCOIN | 0.0321 | 0.0094 | 0.0645 | 0.0018 | 0.0000 |
| ethereum_hgb | ethereum_fraud | identity | [   "historical Phase11 test assessment, no refit or retuning",   "isotonic ties may change AP; probability quality is distinct from ranking",   "abstained/deprioritized never means benign" ] | REAL_ETHEREUM | 0.0149 | 0.0149 | 0.0130 | 0.0130 | 0.0000 |
