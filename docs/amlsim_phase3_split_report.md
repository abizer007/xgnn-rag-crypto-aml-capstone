# AMLSim Phase 3 Split Report

Dataset fingerprint: `fc4e10b21b2e6efab65777e7c4b5db1f9c4573dc08805f78ab58c805124193d6`

All four finalized split manifests are immutable, reference separate typed membership
artifacts, and have schema-validated leakage audits with status `PASS`. The pass result
is limited to each manifest's declared constraints; non-applicable isolation properties
are never promoted to stronger claims.

| Split ID | Strategy | Train | Validation | Test | Leakage | Fingerprint |
|---|---|---:|---:|---:|---|---|
| `amlsim_stratified_random_v1` | random stratified transaction baseline | 926,263 | 198,484 | 198,487 | PASS | `2449508fb73f45fe96b0a1fed908971d54b6e05c3e10d5d1786c2d076f6aca3b` |
| `amlsim_temporal_v1` | native-step chronological transaction holdout | 923,579 | 199,537 | 200,118 | PASS | `9a377741cc1307f09588e3d5c0e5402aff0ee4aa9034177a8c38b92f2f37afd3` |
| `amlsim_subgraph_disjoint_v1` | source alert-ID disjoint | 273 alerts | 58 alerts | 60 alerts | PASS | `5d791676c1b1a3df61b539573c52c60f504ee19997c003238c3d27685ad44808` |
| `amlsim_typology_held_out_v1` | source `ALERT_TYPE` held-out test | 164 alerts | 28 alerts | 199 alerts | PASS | `36739e2db70440899d0cab80a7ecebcd5fe72372b25e165450b47c81e3af088c` |

The temporal ranges are 0–139 for training, 140–169 for validation, and 170–199
for test. The random split is a baseline only. The subgraph manifest guarantees
`SUBGRAPH_ID_DISJOINT`, not constituent-account disjointness. The typology split holds
`fan_in` out of training and validation; `cycle` alerts are deterministically divided
between training and validation. Motif detector outputs are not typology labels.

The fully entity-disjoint transaction split remains
`BLOCKED_ENTITY_CONNECTIVITY`: the AMLSim account graph does not yield three useful
independent entity components. Unknown-label handling is `NOT_APPLICABLE_NO_UNKNOWN_LABELS`
for this local AMLSim example; Elliptic-compatible contracts instead preserve unknown
nodes as graph context while excluding them from supervised targets.
