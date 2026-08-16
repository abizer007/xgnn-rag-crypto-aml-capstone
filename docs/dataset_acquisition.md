# Dataset Acquisition

The repository never downloads a source merely because a URL is public. Acquisition requires
verified identity, applicable terms, required filenames, local storage, and checksums. Use
`python -m cetra_aml.data discover` and `python -m cetra_aml.data status` for the local view.

The current discovery contains 54 dataset-folder files totaling 45,515,850,028 bytes; every file has a
SHA-256 entry in `data_registry/checksums/raw/local_raw_files.jsonl`. The current role and
source matrix is generated in `docs/dataset_catalog.md`.

| Dataset | Primary source | Current result |
|---|---|---|
| AMLSim | Kaggle example plus `IBM/AMLSim` | Prepared and validated; generator commit/data terms pending |
| Elliptic / Elliptic++ | Declared local `Source.txt` URLs | Complete-looking raw tables checksummed; preparation pending |
| IBM AML | Kaggle dataset | Six transaction variants checksummed; scalable preparation pending |
| Elliptic2 | Local Kaggle provenance URL | Blocked: sole data CSV is zero bytes and all five required tables are absent |
| Ethereum | DOI `10.34894/GKAQYN` | Blocked: conflicting labels for one duplicate address |
| IEEE-CIS | Official Kaggle competition | Blocked: only submission template is local |
| AMLworld | GCPAL paper description | Blocked: no local folder or verified release |
| PaySim / YelpChi / Amazon | Declared local sources | Raw discovered and checksummed; preparation/licence work remains |

Authenticated modes use the normal Kaggle credential location or `KAGGLE_CONFIG_DIR`; the
CLI never prints or stores secrets. Automatic public download remains disabled where terms
are unresolved. ZIP/TAR extraction is idempotent and rejects traversal and links. Raw
manifests use relative paths, byte sizes and SHA-256 values. Any inconsistency is a hard
failure.
