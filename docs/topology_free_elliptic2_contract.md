# Topology-free Elliptic2 representation contract

Prediction unit: one source-defined connected-component subgraph, supervised by `ccLabel`.
Labels are binary supervision only; unknown labels must fail rather than become negative.
The immutable split is `elliptic2_subgraph_random_v1`. This is a random component split,
not a temporal or fully entity-disjoint protocol.

F0 uses native node and edge mean/std/min/max summaries of the bounded context: 552 original
summary columns, with the training-constant column excluded by the frozen HGB processor.
F1 uses the audited existing self-message representation and canonical seed 42. Its exact
input semantics and residual source-incidence dependence are specified in
`mda_f_topology_free_semantics.md`. Node features have width 43 and edge features width 95.
All imputation, constant filtering, and scaling use the MDA-E training-fitted state.

Neural execution requires `cuda:0`, FP32 and `BOUNDED_CONTEXT_GLOBAL_MEMMAP`.
Configuration, checkpoint, context, preprocessing, and split checksums are fixed before
canonical inference. Development uses seeds 42, 123, 3407. Canonical evaluation uses seed 42,
PR-AUC as primary endpoint and threshold 0.5 without tuning.

MDA-D already evaluated the same immutable test component partition under a core-only
protocol. MDA-F is a `MODEL_PROTOCOL_HELD_OUT` confirmation, not a never-exposed dataset
test. MDA-D outcomes motivated subsequent native-feature activation; native-protocol model
selection uses development evidence. Historical MDA-E graph utility remains
`GRAPH_VALUE_NOT_SUPPORTED`.

The new firewall reserves at most F0 and F1 once each. An interrupted reservation without
persisted evidence must fail closed. Validation scores may support later calibration;
canonical test scores cannot be calibration fitting data. Existing validation was used for
development selection, so Phase 11 must disclose that reuse and evaluate on test only after
its own protocol is frozen. OOF scores are unavailable unless a later authorized protocol
constructs them. No calibration, significance tests, explanation expansion, or RAG executes
in MDA-F. Dataset terms and native semantics remain unresolved publication limitations.
