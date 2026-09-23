# Reproduction boundary

This submission bundle is sufficient for reading the audited deliverables and
checking their packaged hashes. It is not a complete executable repository.

For repository checks, first obtain the future reviewed final commit; e56f40a
alone omits the Phase21–24 overlay. Provision the recorded dependencies from a
lawful offline wheelhouse and lawfully restore required private inputs. Then run
from the repository root:

```powershell
.venv\Scripts\python.exe scripts/validate_master_plan.py
.venv\Scripts\python.exe scripts/render_master_plan.py --check
.venv\Scripts\python.exe scripts/validate_dataset_registry.py
.venv\Scripts\python.exe scripts/validate_evidence_matrix.py
.venv\Scripts\python.exe scripts/validate_phase24.py --real-local
.venv\Scripts\python.exe scripts/validate_phase24.py --require-final-delivery-ready
```

These are conditional instructions, not a successful clean-clone receipt. P197's
fresh Python 3.12 environment disabled system-site packages but failed offline
dependency installation. Python 3.11 remains the declared contract, unverified in
that clean audit. Private scientific inputs are not distributed here. No package
installation, data download, training or provider request is part of closeout.

Do not rerun earlier phase generators over the frozen evidence. Historical
Phase23 guards reject the legitimate later P194–P200 progression. LaTeX compilation
was unavailable; paper/report Markdown remains authoritative.
