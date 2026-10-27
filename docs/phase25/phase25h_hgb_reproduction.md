# Phase 25H HGB validation reproduction

## Result

The missing deterministic histogram-gradient-boosting validation vector was genuinely reconstructed from the frozen checkpoint and development-only raw rows.

| Field | Value |
|---|---|
| Source trial | `mda-b-dev-elliptic-feature_baseline-elliptic_temporal_v1-c1-s42-4a49d2ca99` |
| Checkpoint SHA-256 | `81ac086a4dca7aad69397f4d0d9791dde66dd247766919c088488c46880ea8f2` |
| Prediction SHA-256 | `b061a966c88ac9c4eaa314a57af59381916582a8e8e5d3cc73eda766c5c86df6` |
| Feature view | `STRICT_SOURCE_LOCAL_93` |
| Validation rows | 7,829 |
| AP | 0.9244146720564912 |
| ROC-AUC | 0.9789302022178736 |
| Maximum frozen-metric delta | 0.0 |

## Provenance

The raw feature, class, and edge files were verified against the Phase 25H protocol hashes. The cutoff-aware loader decoded numeric features and source classes only through native step 41. It fit imputation and standardization on the registered known training rows at steps 1–34. The reproduced mean, scale, output-dimension, feature, split, and checkpoint fingerprints match the frozen trial.

The saved artifact is explicitly a Phase 25H reproduction, not a fabricated historical file. Assessment features and labels at steps 42–49 were not decoded, the locked test index array was not loaded, and no final metric was computed.

