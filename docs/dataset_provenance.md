# Dataset Provenance and Fingerprints

Raw manifests identify dataset/version/source, acquisition time, archive and file
checksums, extraction tool, validation state and blockers. Prepared manifests add adapter
version, configuration checksum, Git commit, output checksums, row counts, schema version
and warnings.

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

All fixture manifests say `NOT_AVAILABLE_CONTRACT_FIXTURE` or
`NOT_APPLICABLE_CONTRACT_FIXTURE` where real acquisition evidence would otherwise appear.
No fixture timestamp, checksum, count, or statistic is promoted into a real-data claim.
