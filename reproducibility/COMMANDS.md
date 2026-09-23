# Commands

From a clean copy of the reviewed worktree (base commit plus complete unstaged overlay), restore the versioned environment snapshot, then run:

```powershell
.\.venv\Scripts\python.exe scripts/run_phase23.py --all
.\.venv\Scripts\python.exe scripts/run_phase23.py --check
.\.venv\Scripts\python.exe scripts/validate_reproducibility.py
.\.venv\Scripts\python.exe scripts/validate_phase23.py --real-local
.\.venv\Scripts\python.exe -m pytest tests/test_phase23.py -q
```

The validator never downloads, trains or modifies data. --real-local verifies available bound private artifact hashes and reports missing parents.

Historical experiment recipes are the frozen Phase21/22 protocols, per-run configurations and existing scripts/run_phase21.py and scripts/run_phase22.py. Review their help and lawful input requirements before a future rerun. Do not rerun scientific experiments as part of Phase23 publication regeneration. Frozen expected metrics are tolerance/context references, not promises of bitwise CUDA reproduction.
