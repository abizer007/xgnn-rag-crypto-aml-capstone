# Configuration registry

Versioned experiment configurations belong here. Configurations must be immutable
after result freeze and their SHA-256 checksum must be recorded in every run.
No Phase 2+ experiment configuration is represented as executed in Phase 1.

Phase 8 rare-event configurations live under `models/phase8/`. Development, canonical, scarcity,
synthesis, realism, and unified-benchmark policies are separate. `frozen_methods.yaml` and
`frozen_scarcity.yaml` are immutable after their one-shot canonical test evaluations.

`data/multi_dataset_activation_a.yaml` is the non-experimental MDA-A preparation contract.
It freezes dataset-local seeds, split fractions, Elliptic temporal boundaries, and feature
policy identifiers. It does not authorize a scientific test run or any shared normalization.

`models/mda_c/canonical.yaml` freezes the forward-only CETRA-GUARD development contract through
Elliptic timestep 41. `compute/cuda_rtx4050.yaml` requires FP32 CUDA for canonical MDA-C neural
work while preserving CPU support for CI, preprocessing, and classical feature experts.
