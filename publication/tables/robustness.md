# Robustness

AP = average precision (PR-AUC). N/A means unavailable, never zero-filled. Historical test exposure preexists. Evidence classes and target units cannot be pooled. Single-seed missing-measurement stress; no criminal strategy interpretation.

| dataset | model | severity | clean_AP | AP | delta | status | evidence_class |
|---|---|---|---|---|---|---|---|
| ethereum_fraud | random_forest | 0.0500 | 0.9962 | 0.9944 | -0.0018 | VALID | REAL_ETHEREUM |
| ethereum_fraud | random_forest | 0.1500 | 0.9962 | 0.9911 | -0.0051 | VALID | REAL_ETHEREUM |
| ethereum_fraud | random_forest | 0.3000 | 0.9962 | 0.9635 | -0.0328 | VALID | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 0.0500 | 0.9976 | 0.9945 | -0.0031 | VALID | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 0.1500 | 0.9976 | 0.9783 | -0.0193 | VALID | REAL_ETHEREUM |
| ethereum_fraud | histogram_gradient_boosting | 0.3000 | 0.9976 | 0.9178 | -0.0798 | VALID | REAL_ETHEREUM |
