# Phase 25G freeze-integrity audit

## Decision

Status: `PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY`.

Final assessment status: `NOT_EXECUTED`. The project-owner authorization receipt is absent. The locked steps 42-49 label and feature arrays were not decoded, no test predictions were generated, and `evaluation_registry/phase25g/final_assessment.json` does not exist.

The Phase 25F evidence remains immutable. This report records an independent pre-assessment audit; it does not repair or reinterpret the frozen package in place.

## Verified frozen boundary

- Frozen protocol: `phase25f_elliptic_frozen_retrospective_v1`.
- Protocol SHA-256: `65ed5734bba747d118b640344b00f3ad4c08d2213744bd6e50f34b42d8e44d70`.
- Assessment classification: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.
- Matrix: one deterministic HGB checkpoint and 30 neural checkpoints over seeds 13, 29, 42, 71, and 101.
- Frozen checkpoint hashes and byte sizes: 31/31 passed.
- CPU restoration: 31/31 passed; every neural checkpoint also produced a finite synthetic three-row output at the registered 93-feature dimension.
- Preserved neural validation predictions: 30/30 artifacts matched their hashes and exactly reproduced registered AP, ROC-AUC, selected threshold, positive-score orientation, row count, binary label support, and transaction identity alignment.
- HGB validation reproduction: `UNAVAILABLE`. Its checkpoint restores, but the validation probability vector was not preserved. The audit did not reopen dataset rows to manufacture one.
- Raw-source, prepared-artifact, preprocessing-artifact, split-artifact, and split-fingerprint hashes: passed.

The exhaustive machine record is `evaluation_registry/phase25g/preparation_status.json`, validated by `src/cetra_aml/schemas/phase25g_preparation.schema.json`.

## Frozen checkpoint identities

| Model key | Seed | Experiment identity | Checkpoint SHA-256 | Restore | Stored validation reproduction |
|---|---:|---|---|---|---|
| feature_mlp_none | 13 | `phase25c-elliptic-feature_mlp-none-weighted_bce-s13-0a0e950425-20261024T154515383507Z` | `c5b327efda5caa41d7202af9136d2d5b407b8f9282921543795e5f7a267f4f57` | PASS | PASS |
| feature_mlp_none | 29 | `phase25c-elliptic-feature_mlp-none-weighted_bce-s29-cc5a7be120-20261024T154600903968Z` | `c35eb764578d96e9d3c59f0e46b907f5f98e5067e25fd9c7a1db2bd51c665e4d` | PASS | PASS |
| feature_mlp_none | 42 | `phase25c-elliptic-feature_mlp-none-weighted_bce-s42-981c09949f-20261024T154624353201Z` | `f8923df97a16dc4fddd9435ea357d66be817bbbabb203d0dd18b0917b4141e3e` | PASS | PASS |
| feature_mlp_none | 71 | `phase25c-elliptic-feature_mlp-none-weighted_bce-s71-034b088de5-20261024T154648747990Z` | `70be64afe0a2e0ce7763ef3da8b8ffcfbdc9a67ab947a19205930e36c4877d10` | PASS | PASS |
| feature_mlp_none | 101 | `phase25c-elliptic-feature_mlp-none-weighted_bce-s101-ce425090a6-20261024T154714458449Z` | `88ece39dbeff768caf791802ebbad81c1df8f73d7c52cd07628680e4094e18eb` | PASS | PASS |
| gcn_no_edge | 13 | `phase25b-elliptic-gcn-no_edge-weighted_bce-s13-1fbab0ff7b-20261024T094145679385Z` | `5614f6e39f3536a059dc08200c6809a1a5191ef9426b7dd5b68ab43a09f0dc7c` | PASS | PASS |
| gcn_no_edge | 29 | `phase25b-elliptic-gcn-no_edge-weighted_bce-s29-cfa964cbca-20261024T094156069601Z` | `1d68f10a06becd6c751b55618d4f461f963e412f5e228cec969898753a4aaf3e` | PASS | PASS |
| gcn_no_edge | 42 | `phase25b-elliptic-gcn-no_edge-weighted_bce-s42-edac805b0b-20261024T094207476047Z` | `6bab3386c203c997a49c8557d90b2f9badd04aaa0745cfb8cd216b828da7b53f` | PASS | PASS |
| gcn_no_edge | 71 | `phase25b-elliptic-gcn-no_edge-weighted_bce-s71-6b7adc0494-20261024T094221853120Z` | `910f7989cb1cf2e9b3bdff0495374dc5b08d3652e050c540314dedacb186a581` | PASS | PASS |
| gcn_no_edge | 101 | `phase25b-elliptic-gcn-no_edge-weighted_bce-s101-ee326b0cf7-20261024T094234533163Z` | `812faaab8df423e792357cebaedc134f045fbefd118a1b5e563efc8450afe345` | PASS | PASS |
| gcn_real | 13 | `phase25a-elliptic-gcn-real-weighted_bce-s13-f603b8cd98-20261024T090738421565Z` | `611360a812e456fcbe97b6f4d3293bc2e4adbea20e4d17f22c14571ce9ce9d62` | PASS | PASS |
| gcn_real | 29 | `phase25b-elliptic-gcn-real-weighted_bce-s29-6129a14ddd-20261024T093934532126Z` | `588f2136626dca1b884a0e89090ac7ea534ace80af0be81076e7252765e3bf3e` | PASS | PASS |
| gcn_real | 42 | `phase25b-elliptic-gcn-real-weighted_bce-s42-23de8c444c-20261024T094048350446Z` | `0f4dd857a756f1e998bd9ecad98f4c0d0fa66d370a222f01179eb22225c1ad77` | PASS | PASS |
| gcn_real | 71 | `phase25b-elliptic-gcn-real-weighted_bce-s71-a3c6a51ba6-20261024T094105568945Z` | `3d5fa36a441bfe76d152e839a8ab13786b9b71bd289c00aabc668842386f8680` | PASS | PASS |
| gcn_real | 101 | `phase25b-elliptic-gcn-real-weighted_bce-s101-279cffb41f-20261024T094124902109Z` | `b16167f97417c6b9177ff8fd807477b60733d89672273eafdbb51a8eadd7d356` | PASS | PASS |
| gcn_shuffled | 13 | `phase25b-elliptic-gcn-shuffled-weighted_bce-s13-d30a26479e-20261024T094246405993Z` | `0aa6a609d75b27eb984c288d08e5195501e4fceba91fbd78d3787d39d9150bde` | PASS | PASS |
| gcn_shuffled | 29 | `phase25b-elliptic-gcn-shuffled-weighted_bce-s29-e2e91951df-20261024T094305593158Z` | `47e9d053206e97c62f4428f7b34f1f76b1b2842e3c2b3e9dcc8e0fe09bc2e5a7` | PASS | PASS |
| gcn_shuffled | 42 | `phase25b-elliptic-gcn-shuffled-weighted_bce-s42-1ea573dfa1-20261024T094323617785Z` | `2175be1674d8d2397e4a7b6f4f7fc79812af6789c7aeda09fe9947e7b3e1c55f` | PASS | PASS |
| gcn_shuffled | 71 | `phase25b-elliptic-gcn-shuffled-weighted_bce-s71-f596806293-20261024T094341103478Z` | `b244636f513bb351ea63763b15e2316d6217a09a697a4347161d081af90a242b` | PASS | PASS |
| gcn_shuffled | 101 | `phase25b-elliptic-gcn-shuffled-weighted_bce-s101-efade65f66-20261024T094356050168Z` | `138571078656e7a5e219ab72465c4cb0abe14f1161c91bc6001ba7be065d3ceb` | PASS | PASS |
| graphsage_no_edge | 13 | `phase25c-elliptic-graphsage-no_edge-weighted_bce-s13-e92bfc3221-20261024T154551940584Z` | `b5814a61799d3579f68d86a9f1e7c29758c444e647b3bb540eb3fa95552fdf43` | PASS | PASS |
| graphsage_no_edge | 29 | `phase25c-elliptic-graphsage-no_edge-weighted_bce-s29-a12ddfc170-20261024T154615668990Z` | `8f72d534543bfd47c8916322b3b59f497fab9c3234407e06663dc2ac8f066b4c` | PASS | PASS |
| graphsage_no_edge | 42 | `phase25c-elliptic-graphsage-no_edge-weighted_bce-s42-a36b112ac0-20261024T154641448259Z` | `357272e98d787b30e62b1e7e06f7ea576556c8d6bf9bf28d6488c929d78620ee` | PASS | PASS |
| graphsage_no_edge | 71 | `phase25c-elliptic-graphsage-no_edge-weighted_bce-s71-3e134530f6-20261024T154705171966Z` | `32a67d34182851ffa5a77e5648878bfe98c12ac5915c84e0981dfc8c3f699cc0` | PASS | PASS |
| graphsage_no_edge | 101 | `phase25c-elliptic-graphsage-no_edge-weighted_bce-s101-f342bfa014-20261024T154731238590Z` | `2860682bbeca53278f42c48497b5895d540189dd315516694a77a0b447d3a99a` | PASS | PASS |
| graphsage_real | 13 | `phase25c-elliptic-graphsage-real-weighted_bce-s13-97031013bb-20261024T154540651072Z` | `abeb64c673baed33fc46f74a902952fcc47a39cc16cce7f8ab7990ed48bcb98e` | PASS | PASS |
| graphsage_real | 29 | `phase25c-elliptic-graphsage-real-weighted_bce-s29-13762fbe7e-20261024T154606178580Z` | `af8b55f9462ec885aa3c3ad3748d087acb50a857a1a7b7e567d08b12cccb9230` | PASS | PASS |
| graphsage_real | 42 | `phase25c-elliptic-graphsage-real-weighted_bce-s42-0752d12e8d-20261024T154630767456Z` | `3982c94a4bdfa92c4f4388c781a7a36390d3e3013fc67138366b22b82ab25c38` | PASS | PASS |
| graphsage_real | 71 | `phase25c-elliptic-graphsage-real-weighted_bce-s71-c0a4ec46cd-20261024T154653969504Z` | `f65148b6ef7927c5dba3536ae7e54a4fb26c1608d64cf28164d65a69a88eb14c` | PASS | PASS |
| graphsage_real | 101 | `phase25c-elliptic-graphsage-real-weighted_bce-s101-e562beb619-20261024T154721523508Z` | `94fe28a48aa79251a01e8cc143c0d658508dcd604cfc83a8089484b096d58861` | PASS | PASS |
| histogram_gradient_boosting_none | deterministic | `mda-b-elliptic-feature_baseline-elliptic_temporal_v1-4a49d2ca9969` | `81ac086a4dca7aad69397f4d0d9791dde66dd247766919c088488c46880ea8f2` | PASS | UNAVAILABLE |

## Temporal topology audit

Only the prepared topology and native time arrays were decoded for this causal audit; labels, model features, and split-index arrays remained unopened. The graph contains 203,769 nodes and 234,355 directed edges. It has zero source-after-destination temporal-order violations.

At training cutoff 34, validation cutoff 41, and every assessment cutoff 42-49, zero visible source nodes have both a message into the evaluated target range and a future outgoing edge. Therefore, on this particular graph, full-graph GCN source out-degree normalization does not inject a future-edge-dependent coefficient into an evaluated message. This qualifies the scope defect: no functional path was found, but a categorical access rule cannot be satisfied by showing that prohibited data happened not to change a coefficient.

## Confirmed findings and required disposition

| ID | Severity | Finding | Required disposition |
|---|---|---|---|
| P25G-F01 | BLOCKING | Fifteen Phase 25A/B GCN checkpoints tensorized all rows, including 36,824 post-validation rows, contrary to the frozen strict-access wording and Phase 25C scope. | Define and freeze a consistent tensor-scope rule. Do not execute affected assessment. |
| P25G-F02 | MAJOR | The HGB validation probability vector was not preserved. | Report independent validation reproduction as 30 neural records plus one unavailable HGB record; never synthesize it. |
| P25G-F03 | BLOCKING | The runner omits prescribed `temporal_metrics.json` and `paired_comparisons.json`, and time-step rows omit frozen-policy precision/recall. | Version and freeze a complete output/postprocessing contract. |
| P25G-F04 | MAJOR | Incremental output writes are neither transactional nor safely resumable. | Add a staged commit or validated resume contract. |
| P25G-F05 | MINOR | The shuffle creates 42-56 artificial self-edges (53 in the registered seed-42 audit) while preserving degrees and time strata. | Keep the limitation in scientific claims. |
| P25G-F06 | BLOCKING | The receipt binds three evaluator files but omits nine transitive code/schema dependencies; the recorded commit does not capture the dirty source state. | Bind the complete dependency closure and a reproducible repository state. |
| P25G-F07 | BLOCKING | Authorization timestamp format is not checked and the assessment schema is structurally underconstrained. | Freeze stricter schemas and enable format validation. |
| P25G-F08 | MINOR | Ten GraphSAGE records describe GCN self-loop behavior although GraphSAGE uses an explicit root transform without added self-loops. | Correct only in a versioned audit addendum. |

## Conclusion

The frozen files that the receipt names are intact, and the checkpoints are operationally restorable. That is necessary but insufficient. The current package is not scientifically or operationally executable because its access rule, dependency closure, schemas, prescribed outputs, and failure behavior are not mutually consistent. Final readiness is `NOT_READY_FOR_SUBMISSION`.
