# IEEE-CIS Acquisition

Current folder: `data/IEEE-CIS/`.

Present: `sample_submission.csv` and `Source.txt`. Missing required training data:
`train_transaction.csv` and `train_identity.csv`. The template has no training labels and
must never be treated as a prepared dataset.

Use only the official Kaggle competition link already recorded in `Source.txt`, accept its
rules personally, authenticate without committing credentials, and place official files in
the current folder with their original names. Then run:

```powershell
.\.venv\Scripts\python.exe -m cetra_aml.data discover
.\.venv\Scripts\python.exe -m cetra_aml.data status
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_a.py --real-local
```
