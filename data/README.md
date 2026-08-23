# CETRA-AML local data workspace

This directory is the local, non-versioned data boundary. Manually downloaded folders
remain valid in place and are resolved through `data_registry/dataset_roles.yaml`.
Raw files are immutable; generated artifacts are isolated and reproducible.

## Layout

- `<downloaded folder>/`: original user-provided source files. Preserve unchanged.
- `raw/<dataset-id>/`: legacy canonical placement, still supported.
- `interim/<dataset-id>/`: restartable safe extraction output.
- `prepared/<dataset-id>/`: canonical or indexed adapter output; remove and regenerate freely.
- `generated/amlsim/`: AMLSim output and CETRA contract scenarios.
- `cache/`: disposable local caches.
- `manifests/`: small checksum/provenance manifests. Only reviewed `*.example.json`
  files are intended for source control; manifests containing local acquisition
  timestamps remain local.

The adapters print their exact required filenames:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.data describe elliptic
.\.venv\Scripts\python.exe -m cetra_aml.data status
```

The current local folders do not need to be renamed. `CARE-GNN` maps to YelpChi and
Amazon separately; `Elliptic Illegal address` and `Labelled Ethereum Addresses` are
auxiliary sources. `manifests` is infrastructure. IEEE-CIS contains only a submission
template, Elliptic2 now contains its full five-table acquisition, and AMLworld remains unavailable.

Never place `kaggle.json`, API tokens, usernames, passwords, raw data, extracted data,
or generated simulator rows in Git. The repository ignores these paths and includes a
hygiene test as a second guard.

Integrity is verified against
`data_registry/checksums/raw/local_raw_files.jsonl`, where every file entry contains a
portable relative path, byte count, modification time, media type, aliases and SHA-256.
The verifier refuses additions, removals, size changes or digest mismatches. Extraction
rejects absolute paths, parent traversal and archive links.

MDA-A has additionally validated real local prepared views for Elliptic, the Elliptic++
transaction view, Elliptic2 labeled subgraphs, Ethereum unique addresses with duplicate
quarantine, YelpChi, and Amazon. The old zero-byte Elliptic2 note is historical: all five
required source tables are now present. IEEE-CIS still contains only a submission template,
and AMLworld remains unavailable.

To prepare or validate a supported real MDA-A view:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.data --force prepare --dataset elliptic
.\.venv\Scripts\python.exe -m cetra_aml.data validate --dataset elliptic
.\.venv\Scripts\python.exe -m cetra_aml.data readiness --all
```

Delete only the relevant `data/processed/<dataset-id>/` and
`data/interim/<dataset-id>/` directories to regenerate derived output. Preserve raw
archives and checksum manifests unless intentionally reacquiring the source.
