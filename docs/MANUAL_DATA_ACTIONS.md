# Manual Data Actions

Only actions that require human credentials, legal/terms judgment, or unavailable source
authority appear here. None blocks the ready local datasets.

## IEEE-CIS

- **Why human action is required:** Kaggle competition rules must be accepted and an
  authenticated account is required; automation cannot accept those terms for the user.
- **What is missing:** `train_transaction.csv` and `train_identity.csv` (and any competition
  files required by the user's accepted rules). The local `sample_submission.csv` is not
  training data.
- **Placement:** `data/IEEE-CIS/`, preserving official filenames.
- **Authoritative source:** the existing link in `data/IEEE-CIS/Source.txt`.
- **Afterward:** run `.\.venv\Scripts\python.exe -m cetra_aml.data discover`, then
  `.\.venv\Scripts\python.exe -m cetra_aml.data status` and rerun the MDA-A local validator.

## AMLworld

- **Why human action is required:** the repository has no authoritative downloadable release
  or verified dataset terms. Choosing a look-alike synthetic dataset would change identity.
- **What is missing:** an authoritatively sourced release, schema, licence/terms evidence,
  provenance URL, and checksums.
- **Placement:** do not create `data/AMLworld/` until the authoritative identity is verified.
- **Authoritative source:** none is currently established; use the cited paper/source audit
  to contact or verify with the authors rather than substituting IBM AML-Data.
- **Afterward:** add a provenance note and run discovery/status before any adapter work.

## Terms review for local research datasets

- **Why human action is required:** public hosting or a repository code licence does not
  establish the dataset-file rights needed for publication or redistribution.
- **What is missing:** recorded dataset-file permitted-use evidence for Elliptic,
  Elliptic++, Elliptic2, Ethereum, PaySim, YelpChi, and Amazon; AMLSim generated-data terms
  also remain pending.
- **Placement:** record source-backed findings in the dataset registry and source audit; do
  not place credentials or licence acceptances in Git.
- **Authoritative source:** each dataset's existing `Source.txt` and registry source URL.
- **Afterward:** run `.\.venv\Scripts\python.exe scripts/validate_dataset_registry.py` and
  `.\.venv\Scripts\python.exe scripts/validate_multi_dataset_activation_a.py --real-local`.
