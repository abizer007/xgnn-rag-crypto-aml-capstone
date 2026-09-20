# MDA-F feature provenance audit

## 1. Native source-field inventory

43 node fields and 95 edge fields, each named feat#N, remain anonymized.
The complete native inventory is in mda_e_elliptic2_feature_registry.yaml.
The 552 mean/std/min/max context summary fields become 551 model inputs after train-only
constant exclusion. The complete model-input audit is in mda_f_predictive_concentration.json,
including raw and processed indices, variance, missingness, and class-conditioned medians.

## 2. Identifier exclusion

clId, clId1, clId2, txId, ccId, source-row and partition indices are not numeric feature columns.
IDs still select and order context upstream. Source-edge association remains a model input
to the self-message implementation; calling it fully graph-free would be inaccurate.

## 3. Label exclusion

ccLabel is read for supervision/evaluation only. Neither encoder forward signature receives
labels. The feature builders select the explicit feat#N columns; packed arrays contain no labels.

## 4. Split-metadata exclusion

Partition membership selects rows for fitting and scoring; it is not a model feature.
Train-only fitted imputation/scaling is retained unchanged for validation and test.

## 5. Context-derived features

One-hop selection, at most 16 added nodes and 64 edges, precedes summary aggregation.
Source topology and deterministic ID ordering can therefore influence selected membership.

## 6. Anonymous fields

NO_DIRECT_KNOWN_PROXY_FOUND is the bounded audit conclusion. It does not establish
complete semantic safety. SEMANTIC_PROVENANCE_UNRESOLVED remains visible.

## 7. Univariate predictive concentration

Direction was derived from training ROC-AUC; ranking and diagnostics use validation only.
The strongest monotonic univariate AP is below the preregistered 0.20 flag threshold.

| Feature | Family | Semantics | Univariate AP | ROC-AUC | Missingness | Direct proxy risk | Identifier | Model input |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| native_node_field_feat#29_std | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.128287 | 0.628088 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#29_max | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.117089 | 0.633690 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#29_mean | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.098186 | 0.625490 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#28_mean | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.080984 | 0.645572 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#28_std | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.079928 | 0.664614 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#28_max | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.079184 | 0.676054 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#25_max | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.060905 | 0.557936 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#20_max | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.058829 | 0.712678 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#24_max | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.052870 | 0.540684 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |
| native_node_field_feat#25_std | NATIVE_NODE_FIELD | SEMANTICS_UNVERIFIED | 0.051904 | 0.539859 | 0.000000 | NO_DIRECT_KNOWN_PROXY_FOUND | False | True |

## 8. Top-k concentration

| View | Fields | Validation AP | Validation ROC-AUC | Training s |
| --- | --- | --- | --- | --- |
| top_1 | 1 | 0.152233 | 0.651509 | 1.309239 |
| top_5 | 5 | 0.189565 | 0.734699 | 0.999635 |
| top_10 | 10 | 0.356016 | 0.890679 | 1.404537 |
| top_25 | 25 | 0.445438 | 0.929364 | 3.180441 |
| all | 551 | 0.478628 | 0.936481 | 92.602709 |
| all_minus_top_1 | 550 | 0.475454 | 0.934984 | 61.807224 |
| all_minus_top_5 | 546 | 0.485754 | 0.940411 | 63.308695 |
| all_minus_top_10 | 541 | 0.395913 | 0.921446 | 63.217330 |

## 9. Potential shortcut findings

Finding: DISTRIBUTED_PREDICTIVE_SIGNAL. Top-1 and top-5 fail to recover 90% of all-feature AP.
Top-25 retains substantial performance, and removing top-5 also retains substantial signal.
This characterizes the HGB summary representation, not a complete neural attribution audit.
No feature was removed from a canonical model in response to these diagnostics.

## 10. Publication limitations

Unknown feature semantics, deterministic context selection, potential dataset construction
bias, same-family component splitting, and pending dataset terms remain unresolved.
No claim that no shortcut exists, no causal interpretation, and no significance test is made.
