# Operational

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. Historical batch measurements. Process-lifetime memory is not stage-increment memory. Full pipeline and cold-start latency unavailable.

| dataset | model | seed | device | training_seconds | inference_seconds | resources | VRAM_allocated_mib | VRAM_reserved_mib | evidence_class |
|---|---|---|---|---|---|---|---|---|---|
| elliptic | feature_baseline | 13 | cpu | 3.021 | 0.031 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1221.49609375 } | 0.0000 | 0.0000 | REAL_BITCOIN |
| elliptic | feature_baseline | 29 | cpu | 2.022 | 0.038 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1221.49609375 } | 0.0000 | 0.0000 | REAL_BITCOIN |
| elliptic | feature_baseline | 71 | cpu | 1.634 | 0.034 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1221.49609375 } | 0.0000 | 0.0000 | REAL_BITCOIN |
| elliptic | feature_baseline | 101 | cpu | 1.618 | 0.041 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1221.49609375 } | 0.0000 | 0.0000 | REAL_BITCOIN |
| elliptic | gcn | 13 | cuda | 34.740 | 0.084 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1668.33984375 } | 494.8438 | 552.0000 | REAL_BITCOIN |
| elliptic | gcn | 29 | cuda | 0.558 | 0.016 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1669.24609375 } | 494.7710 | 554.0000 | REAL_BITCOIN |
| elliptic | gcn | 71 | cuda | 0.195 | 0.016 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1669.41796875 } | 494.7710 | 554.0000 | REAL_BITCOIN |
| elliptic | gcn | 101 | cuda | 0.200 | 0.015 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1669.46875 } | 494.7710 | 554.0000 | REAL_BITCOIN |
| elliptic | temporal_gnn | 13 | cuda | 2.183 | 0.017 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1703.61328125 } | 739.7373 | 954.0000 | REAL_BITCOIN |
| elliptic | temporal_gnn | 29 | cuda | 0.658 | 0.017 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1703.93359375 } | 742.8857 | 954.0000 | REAL_BITCOIN |
| elliptic | temporal_gnn | 71 | cuda | 0.658 | 0.017 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1703.95703125 } | 742.8857 | 954.0000 | REAL_BITCOIN |
| elliptic | temporal_gnn | 101 | cuda | 0.668 | 0.017 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1703.96484375 } | 742.8857 | 954.0000 | REAL_BITCOIN |
| elliptic | cetra_motif_elliptic | 13 | cuda | 0.356 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1704.0234375 } | 906.1621 | 1058.0000 | REAL_BITCOIN |
| elliptic | cetra_motif_elliptic | 29 | cuda | 0.298 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1704.046875 } | 906.1875 | 1158.0000 | REAL_BITCOIN |
| elliptic | cetra_motif_elliptic | 71 | cuda | 0.853 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1704.0859375 } | 906.1875 | 1158.0000 | REAL_BITCOIN |
| elliptic | cetra_motif_elliptic | 101 | cuda | 0.847 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1704.11328125 } | 906.1875 | 1158.0000 | REAL_BITCOIN |
| elliptic | cetra_rare_adapted | 13 | cuda | 4.395 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1848.71875 } | 906.1885 | 1160.0000 | REAL_BITCOIN |
| elliptic | cetra_rare_adapted | 29 | cuda | 0.545 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1849.3984375 } | 906.1885 | 1160.0000 | REAL_BITCOIN |
| elliptic | cetra_rare_adapted | 71 | cuda | 0.533 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1849.51171875 } | 906.1885 | 1160.0000 | REAL_BITCOIN |
| elliptic | cetra_rare_adapted | 101 | cuda | 0.604 | 0.022 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1849.75 } | 906.1885 | 1160.0000 | REAL_BITCOIN |
| ethereum_fraud | random_forest | 13 | cpu | 1.175 | 0.069 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1863.32421875 } | 180.9897 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | random_forest | 29 | cpu | 1.023 | 0.080 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1863.546875 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | random_forest | 71 | cpu | 1.033 | 0.070 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1863.55859375 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | random_forest | 101 | cpu | 1.010 | 0.069 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1864.578125 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 13 | cpu | 4.255 | 0.012 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1864.578125 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 29 | cpu | 4.103 | 0.013 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1864.578125 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 71 | cpu | 4.332 | 0.018 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1864.578125 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 101 | cpu | 4.429 | 0.015 | {   "method": "PROCESS_LIFETIME_PEAK_WORKING_SET",   "peak_ram_mib": 1864.578125 } | 180.8862 | 1160.0000 | REAL_ETHEREUM |
