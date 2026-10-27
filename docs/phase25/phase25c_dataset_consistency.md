# Phase 25C Dataset and Experiment-Identity Consistency

## Outcome

The bounded audit reconciles the frozen Elliptic2 MDA-E/MDA-F and Ethereum evidence without fitting
or selecting a model. Archived MDA-F prediction arrays were checksum-verified and their AP/ROC-AUC
values recomputed. MDA-E prediction arrays were not retained, so its metrics remain registry-backed
rather than independently recomputed; its checkpoints alone are insufficient to recreate an exact
prediction array without reopening the large execution pipeline.

## Elliptic2 identities and semantics

MDA-E uses `elliptic2_subgraph_random_v1`, a random connected-component subgraph split, not a
chronological split. Neural trials used three epochs. The feature-only arm is HGB over per-component
mean/std/min/max summaries of native node and edge fields. `node_only` is a native-node GraphSAGE
subgraph encoder. `node_edge` is an edge-aware subgraph encoder. The historical `none` control is
topology-free but not graph-free: it replaces selected `(u,v)` edges with source-self `(u,u)`
messages while retaining bounded context membership, source incidence, multiplicity, and aligned
edge fields. Only real/shuffled controls retain cross-node propagation.

MDA-F explicitly reused the three MDA-E `node_edge:none` trials in its edge-isolation table; these
are aliases, not three new independent experiments. F0 also reuses the MDA-E feature-HGB checkpoint.
No pair among the six archived MDA-F train/validation/test prediction arrays has identical score
bytes, so F0 and F1 are not prediction aliases.

| Frozen MDA-F artifact | Rows | Positives | AP recomputed | ROC-AUC recomputed |
|---|---:|---:|---:|---:|
| F0 test | 18273 | 415 | 0.490655 | 0.936506 |
| F1 test | 18273 | 415 | 0.768496 | 0.988844 |

The recomputed AP values exactly match the frozen canonical records. MDA-E's development conclusion
remains `E-PATH-2_FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED`; MDA-F's representation is
`TOPOLOGY_FREE_NOT_GRAPH_FREE`. Native field meanings remain unverified, the split is random, and
the canonical MDA-F comparison is single-seed test evidence.

## Ethereum fraud correction

The immutable split contains 3,269 train rows (1,524 positive), 699 validation rows (326 positive),
and 703 test rows (328 positive). Test positive prevalence is **46.6572%**.
It must not be described as a rare-event benchmark. The frozen HGB evidence reports AP
0.997612, ROC-AUC
0.997894, and F1 0.983206
with exact prediction parity. That evidence is feature-only TreeSHAP evidence; it is not a graph
explanation result.

The source unit is one Ethereum address with account-history aggregate fields and a community FLAG.
The selected release has no native transaction-edge table. The selected population, aggregate
history fields, unresolved reuse terms, and quarantined duplicate/conflicting addresses remain
material limitations. A source flag is not a legal finding.

## Firewall and scope

No new test inference or test-driven model selection was performed. This audit read historical,
already-frozen MDA-F test predictions solely to verify their registered metrics and identities.
Machine-readable evidence is in `evaluation_registry/phase25c/dataset_consistency.json`.
