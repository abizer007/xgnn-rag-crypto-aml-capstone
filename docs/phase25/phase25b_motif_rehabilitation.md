# Phase 25B CETRA-MoTIF Architectural Rehabilitation

## Outcome

The native AMLSim four-channel CETRA-MoTIF implementation now isolates inactive channels before
fusion. The implementation repair is `SUPPORTED_BY_VALIDATION_EVIDENCE` through deterministic
output-invariance, gradient-isolation, gate-normalization, single/multiple-active-channel,
full-model regression, and causal-context tests. Architectural contribution claims remain
`INCONCLUSIVE` until corrected matched multi-seed runs are executed.

## Root cause

The legacy `encode_channels` implementation encoded temporal, subgraph, motif, and relation inputs,
concatenated all four embeddings into `fusion_gate`, and only then masked inactive output logits.
Consequently an inactive embedding could change active gate logits and receive prediction-objective
gradients. For motif removal, the motif embedding could also enter motif-role-gated subgraph pooling.
Masking only the final channel weight was not strict component removal.

## Correction

`src/cetra_aml/models/cetra_motif.py` now:

1. Evaluates an encoder only when its channel is active.
2. Uses a detached zero embedding for every inactive gate-input slice.
3. Masks inactive fusion logits, yielding exact zero inactive mass and active weights summing to one.
4. Passes the isolated motif embedding to pooling, so a disabled motif cannot affect pooled outputs.
5. Leaves the all-enabled computation and parameterization unchanged.

Shared historical tensors remain legitimate inputs to whichever active channel consumes them. The
tests distinguish shared histories from channel-exclusive inputs rather than asserting that disabling
one channel erases information lawfully used by another.

## Automated evidence

`tests/test_phase25b.py` verifies:

- perturbing each inactive channel's exclusive input does not change transaction logits, subgraph
  logits, typology logits, or gates;
- inactive temporal, subgraph, motif, and relation encoder parameters receive no nonzero gradient
  from transaction plus auxiliary prediction heads;
- one-active and multiple-active configurations normalize only across active channels;
- the all-enabled repaired path is tensor-identical to the legacy full-model computation;
- appending a future transaction cannot change earlier motif, subgraph-summary, or relation context;
- topology and Phase 25B protocol invariants remain independent of labels and held-out test data.

The existing Phase 7 causal tests remain applicable. Auxiliary-loss removal is frozen separately by
setting all four auxiliary coefficients to zero in
`configs/models/phase25b/motif_convergence_protocol.yaml`.

The CUDA-only engineering smoke in `evaluation_registry/phase25b/motif_cuda_smoke.json` also ran
full, without-motif, without-relation, temporal-only, and temporal-plus-subgraph native variants on
the RTX 4050. Every forward/objective was finite, inactive gate maxima were exactly zero, inactive
nonzero gradient-tensor counts were zero, and active gate-sum error was at most
`1.1920928955078125e-07`. Peak Torch allocation was 24.397 MiB. This is explicitly not a dataset or
performance result.

## Native versus portable architecture

The repaired file implements native AMLSim CETRA-MoTIF with temporal, subgraph, motif, and relation
channels. The Elliptic portable adapter implements temporal, structural, and motif channels and does
not fabricate a relation channel. These architectures are not interchangeable. The portable adapter
already places zero placeholders before its availability-aware fusion gate.

## Legacy evidence boundary

Phase 7 and Phase 21 artifacts were not overwritten. Their limitation is registered in
`evaluation_registry/phase25b/legacy_motif_evidence_limitations.yaml`: historical channel-removal
scores are observations of the legacy implementation, not strict causal channel contributions.

## Readiness and remaining blocker

The corrected model computation is CUDA-compatible and the five-seed ablation protocol is ready. A
native AMLSim data/training adapter to the Phase 25 evidence writer is still required before the
200-epoch full/without-motif/without-relation/without-auxiliary/temporal-baseline matrix can run. No
corrected MoTIF performance claim is made in Phase 25B.

