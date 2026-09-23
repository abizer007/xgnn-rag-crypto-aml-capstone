# Local Dataset Discovery

Discovery is recursive, offline and alias-aware. It accounts for every top-level source
folder, treats `manifests`, `interim`, `prepared`, `processed` and `raw` as
infrastructure, preserves paths containing spaces and `+`, and supports multiple
canonical datasets in one folder.

The current snapshot contains 54 dataset-folder files totaling 45,515,850,028 bytes.
No archive or HTML-disguised data file was found. Elliptic2's only local file,
`background_edges-selected-columns.csv`, is zero bytes and does not match the five-table
contract. IEEE-CIS contains `sample_submission.csv` only. CARE-GNN contains both
`YelpChi.mat` and `Amazon.mat`; their observed matrices are recorded in the role
registry and phase report.

Every non-empty `Source.txt` line is retained exactly. Eleven source files contain twelve
valid URLs, including the Elliptic2 Kaggle provenance added after the initial audit. No URL was downloaded or used as proof of the
local release schema.

## Phase21 validation compatibility

`data/investigations/` contains generated Phase19 investigation packages and is infrastructure, not another registered dataset. Discovery excludes it without reading package contents; unknown dataset folders still fail accounting. The role registry records the same classification. Dataset source URLs may live in the generated dataset catalog when the top-level README explicitly links that catalog. Validation still requires every local source URL to appear in those linked documents.

The repository hygiene test excludes the existing `.venv-dashboard` environment as well as `.venv`; installed third-party test data are not project dataset artifacts. Raw-data restrictions outside these explicit runtime directories remain unchanged.
