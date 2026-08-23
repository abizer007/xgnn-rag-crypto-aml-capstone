# Raw Data Integrity

`scripts/build_local_data_registry.py` performs bounded-memory SHA-256 reads and writes
`data_registry/checksums/raw/local_raw_files.jsonl` plus `summary.yaml`. Records include
canonical identifiers, folder, original filename, portable relative path, size, digest,
modification time, media type, acquisition method, adapter version and raw schema
version. Shared CARE-GNN provenance is mapped to both contained benchmarks while each
MAT payload maps to its own canonical identifier.

The registry contains no raw rows, credentials or absolute paths. The 2026-08-16 snapshot
contains 60 records and 133,805,755,486 bytes with no zero-byte or HTML-disguised file.
The former zero-byte Elliptic2 state is historical; all five current required tables were
streamed for SHA-256 and exact row counts. `verify-raw` re-hashes all registered files and
fails on a missing, added, resized or changed file. MDA-A's incremental refresher reuses a
digest only when both byte size and modification time match the prior registry.
