# Five Seed

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. SD is descriptive across registered seeds, not a confidence interval. Historical neural seed42 CPU versus later CUDA runs confounds device and seed. CUDA is seed-controlled, not bitwise guaranteed.

| dataset | model | split | mean_AP | SD | median | minimum | maximum | seeds | status | evidence_class |
|---|---|---|---|---|---|---|---|---|---|---|
| elliptic | feature_baseline | elliptic_temporal_v1 | 0.5372 | 0.0015 | 0.5370 | 0.5349 | 0.5385 | [   13,   29,   42,   71,   101 ] | VALID | REAL_BITCOIN |
| elliptic | gcn | elliptic_temporal_v1 | 0.0913 | 0.0515 | 0.0588 | 0.0471 | 0.1519 | [   13,   29,   42,   71,   101 ] | VALID | REAL_BITCOIN |
| elliptic | temporal_gnn | elliptic_temporal_v1 | 0.2221 | 0.1541 | 0.2084 | 0.0679 | 0.3913 | [   13,   29,   42,   71,   101 ] | VALID | REAL_BITCOIN |
| elliptic | cetra_motif_elliptic | elliptic_temporal_v1 | 0.2639 | 0.2056 | 0.3549 | 0.0413 | 0.4447 | [   13,   29,   42,   71,   101 ] | VALID | REAL_BITCOIN |
| elliptic | cetra_rare_adapted | elliptic_temporal_v1 | 0.2343 | 0.0720 | 0.2377 | 0.1331 | 0.3356 | [   13,   29,   42,   71,   101 ] | VALID | REAL_BITCOIN |
| ethereum_fraud | random_forest | ethereum_fraud_stratified_address_v1 | 0.9966 | 0.0002 | 0.9966 | 0.9962 | 0.9968 | [   13,   29,   42,   71,   101 ] | VALID | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | ethereum_fraud_stratified_address_v1 | 0.9976 | 0.0000 | 0.9976 | 0.9976 | 0.9976 | [   13,   29,   42,   71,   101 ] | VALID | REAL_ETHEREUM |
