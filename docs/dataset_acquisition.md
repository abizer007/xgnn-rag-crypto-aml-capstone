# Dataset Acquisition

The repository never downloads a source merely because a URL is public. Acquisition requires
verified identity, applicable terms, required filenames, local storage, and checksums. Use
`python -m cetra_aml.data discover` and `python -m cetra_aml.data status` for the local view.

The 2026-08-16 discovery contains 60 registered dataset/provenance files totaling
133,805,755,486 bytes; every file has a
SHA-256 entry in `data_registry/checksums/raw/local_raw_files.jsonl`. The current role and
source matrix is generated in `docs/dataset_catalog.md`.

| Dataset | Primary source | Current result |
|---|---|---|
| AMLSim | Kaggle example plus `IBM/AMLSim` | Prepared and validated; generator commit/data terms pending |
| Elliptic / Elliptic++ | Declared local `Source.txt` URLs | Elliptic and Elliptic++ transaction views technically model-ready; other Elliptic++ views remain blocked |
| IBM AML | Kaggle dataset | Six transaction variants checksummed; scalable preparation pending |
| Elliptic2 | Local Kaggle provenance URL | Full five-table acquisition SHA-256/row-count validated; bounded labeled-subgraph view ready |
| Ethereum | DOI `10.34894/GKAQYN` | Account view ready after explicit quarantine of all duplicate identifiers; the source contradiction remains unresolved |
| IEEE-CIS | Official Kaggle competition | Blocked: only submission template is local |
| AMLworld | GCPAL paper description | Blocked: no local folder or verified release |
| PaySim / YelpChi / Amazon | Declared local sources | PaySim raw-valid/preparation-pending; recovered YelpChi/Amazon native sparse views technically ready; terms pending |

Exact previous/current deltas, including Elliptic2 and the CARE-GNN recovery, are in
`docs/multi_dataset_acquisition_delta.md`. Human-only acquisition and terms tasks are in
`docs/MANUAL_DATA_ACTIONS.md`.

Authenticated modes use the normal Kaggle credential location or `KAGGLE_CONFIG_DIR`; the
CLI never prints or stores secrets. Automatic public download remains disabled where terms
are unresolved. ZIP/TAR extraction is idempotent and rejects traversal and links. Raw
manifests use relative paths, byte sizes and SHA-256 values. Any inconsistency is a hard
failure.
