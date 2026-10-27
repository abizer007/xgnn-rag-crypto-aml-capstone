# Clean-clone reproduction

The typesetting artifact and scientific experiment evidence have different inputs.
Commands below are reproduction instructions, not a claim that a fresh clone was
created on this machine. Actual local and fresh-ZIP commands/exit codes are recorded
in audits/release_verification.json and audits/repository_gates.json.

## Typeset without scientific data

Extract CETRA_AML_Springer_Nature_Overleaf.zip to an empty directory. With TeX Live or
compatible MiKTeX providing pdfLaTeX and BibTeX, run there:

```powershell
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error sn-article.tex
bibtex sn-article
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error sn-article.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error sn-article.tex
```

No raw data, checkpoint, Python library, system font, remote figure, SVG conversion or
shell escape is required. The intended Overleaf main document is sn-article.tex and
compiler pdfLaTeX. No real Overleaf account import was performed.

## Recompute scientific publication audits

Restore lawfully held checksum-matching registered inputs, immutable split records,
31 assessment prediction packages, source development predictions and frozen
checkpoint byte streams. Reconciliation verifies checkpoint hashes without loading
models. These large inputs are deliberately absent from the source ZIP and clean
Git clone. Missing evidence is UNAVAILABLE, not permission to invent a substitute.

Use Python 3.11 per the project convention, or a supported existing environment.
The actual local checks used the existing Python 3.12.14 environment; no Python 3.11
verification is claimed.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,ml,graph]"
.\.venv\Scripts\python.exe scripts/verify_phase25h_post_assessment.py --no-write
.\.venv\Scripts\python.exe paper/springer_final/scripts/reconcile_results.py
.\.venv\Scripts\python.exe paper/springer_final/scripts/finalize_publication.py
.\.venv\Scripts\python.exe paper/springer_final/scripts/audit_claims.py
.\.venv\Scripts\python.exe paper/springer_final/scripts/register_publication.py
.\.venv\Scripts\python.exe paper/springer_final/scripts/run_repository_checks.py
```

Do not run training, prediction-generation, threshold selection or older
pre-assessment-only validators to recreate publication metrics.

## Regenerate figures in isolation

Use the exact plotting-only versions in audits/figure_runtime.md. Install them into
artifacts/publication_runtime/plotting_deps with --target and --no-deps, so the
scientific NumPy environment is preserved. Set PYTHONPATH to that directory for the
figure command only. Then run generate_figures.py, finalize_publication.py,
audit_claims.py and register_publication.py. New figure bytes require a new source
ZIP, extracted build, preview, audit and checksums. Figure output is data-derived;
there is no generative-image component.

Frozen raw sources/checkpoints must be supplied separately under their registered
paths and lawful access terms. A clean clone without those assets can typeset the
paper but cannot independently recompute the experiment.

## Rebuild the inspected source ZIP

The release tool accepts explicit paths rather than requiring the original user's
Downloads folder. With an authorized copy of the supplied template and TeX binaries:

```powershell
.\.venv\Scripts\python.exe paper/springer_final/scripts/release_package.py --template-archive C:/path/to/Springer_Nature_LaTeX_Template.zip --tex-bin C:/path/to/TinyTeX/bin/windows
```

These example paths must be replaced by real local paths. The tool checks official
class/BST byte identity, writes the allowlisted ZIP, creates a new empty extraction,
runs both four-pass builds, and copies the extracted PDF to the final preview path.
No existing extraction is deleted. Refresh release-report hashes after any rebuild.
