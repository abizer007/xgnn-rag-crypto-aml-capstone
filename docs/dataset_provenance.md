# Dataset Provenance and Fingerprints

Raw manifests identify dataset/version/source, acquisition time, archive and file
checksums, extraction tool, validation state and blockers. Prepared manifests add adapter
version, configuration checksum, output checksums, row counts, schema version and warnings.
MDA-A records its worktree as uncommitted in the report instead of fabricating a Git commit.

Fingerprints hash only stable inputs: dataset/version, relative raw-file names and hashes,
adapter version, preparation configuration, and schema version. Absolute temporary paths
and acquisition timestamps are excluded. Therefore raw changes, adapter changes,
configuration changes and schema changes alter the fingerprint, while relocating the same
verified dataset does not.

The real-local inventory is `data_registry/checksums/raw/local_raw_files.jsonl`; its
deterministic summary is `data_registry/checksums/raw/summary.yaml`. Dataset-to-folder
aliases, actual source URLs, roles, semantic constraints, status, and limitations live in
`data_registry/dataset_roles.yaml`. The generated `docs/dataset_catalog.md` prevents those
facts from drifting in human-readable documentation. Local presence is evidence of
availability only, not of licence permission or successful semantic integration.

Current technical readiness, target units, split fingerprints, and view-level blockers live
in `evaluation_registry/multi_dataset_model_readiness.yaml`,
`data_registry/target_contracts.yaml`, and the versioned JSON split manifests. The
historical-versus-current Elliptic2 state and Ethereum contradiction are preserved in
`research_registry/source_audit.yaml`; later evidence does not silently rewrite earlier audits.

All fixture manifests say `NOT_AVAILABLE_CONTRACT_FIXTURE` or
`NOT_APPLICABLE_CONTRACT_FIXTURE` where real acquisition evidence would otherwise appear.
No fixture timestamp, checksum, count, or statistic is promoted into a real-data claim.
