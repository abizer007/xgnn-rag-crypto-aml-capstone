"""Build, inspect, extract and rebuild the minimal official Springer source archive."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"
SOURCE = OUT / "source"
TOOLS = ROOT / "artifacts/publication_runtime/toolchain/TinyTeX/bin/windows"
LOGS = OUT / "audits/build"


def sha(path: Path) -> str:
    """Return a SHA-256 checksum."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(directory: Path, name: str, tools: Path) -> dict[str, Any]:
    """Run pdfLaTeX, BibTeX and two stabilizing passes without shell escape."""
    commands = [
        [
            str(tools / "pdflatex.exe"),
            "-no-shell-escape",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            "sn-article.tex",
        ],
        [str(tools / "bibtex.exe"), "sn-article"],
        [
            str(tools / "pdflatex.exe"),
            "-no-shell-escape",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            "sn-article.tex",
        ],
        [
            str(tools / "pdflatex.exe"),
            "-no-shell-escape",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            "sn-article.tex",
        ],
    ]
    results = []
    for index, command in enumerate(commands, 1):
        result = subprocess.run(
            command, cwd=directory, capture_output=True, text=True, errors="replace", check=False
        )
        log = LOGS / f"{name}_pass{index}.log"
        log.write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
        results.append(
            {
                "command": command,
                "cwd": str(directory),
                "exit_code": result.returncode,
                "log": log.relative_to(ROOT).as_posix(),
            }
        )
        if result.returncode:
            raise RuntimeError(f"Compilation failed: {log}")
    log_text = (directory / "sn-article.log").read_text(encoding="utf-8", errors="replace")
    forbidden = [
        "undefined citations",
        "undefined references",
        "Citation `",
        "Reference `",
        "Overfull",
        "Fatal error",
        "Missing $ inserted",
        "duplicate ignored",
        "Rerun to get cross-references right",
    ]
    problems = [token for token in forbidden if token in log_text]
    if problems:
        raise RuntimeError(f"Final compilation diagnostics not clean: {problems}")
    warnings = [line for line in log_text.splitlines() if "Warning:" in line]
    return {
        "status": "PASS",
        "commands": results,
        "final_pdf_sha256": sha(directory / "sn-article.pdf"),
        "warnings": warnings,
        "final_log": str(directory / "sn-article.log"),
        "forbidden_diagnostics": problems,
    }


def safe_names(names: list[str]) -> None:
    """Reject absolute paths, traversal, drive names and nonportable ZIP entries."""
    if len(names) != len(set(names)):
        raise ValueError("Duplicate archive members")
    for name in names:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name:
            raise ValueError(f"Unsafe archive entry: {name}")


def main() -> None:
    """Produce a portable source ZIP and preview from its exact extracted contents."""
    LOGS.mkdir(exist_ok=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tex-bin", type=Path, default=TOOLS)
    parser.add_argument(
        "--template-archive",
        type=Path,
        required=True,
        help="Path to a lawfully obtained Springer Nature template archive",
    )
    args = parser.parse_args()
    tools = args.tex_bin.resolve()
    template = args.template_archive.resolve()
    with zipfile.ZipFile(template) as archive:
        for name in ("sn-jnl.cls", "sn-mathphys-num.bst"):
            if archive.read(name) != (SOURCE / name).read_bytes():
                raise ValueError(f"Official template bytes changed: {name}")
    source_result = build(SOURCE, "source", tools)
    audit = json.loads((OUT / "audits/manuscript_structure.json").read_text())
    names = [
        "sn-article.tex",
        "sn-jnl.cls",
        "sn-mathphys-num.bst",
        "references.bib",
        "README_OVERLEAF.md",
        *audit["figure_paths"],
    ]
    safe_names(names)
    package = OUT / "CETRA_AML_Springer_Nature_Overleaf.zip"
    with zipfile.ZipFile(
        package, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for name in sorted(names):
            info = zipfile.ZipInfo(name, date_time=(2026, 10, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (SOURCE / name).read_bytes())
    extraction = Path(
        tempfile.mkdtemp(
            prefix="fresh_extract_" + sha(package)[:16] + "_",
            dir=ROOT / "artifacts/publication_runtime",
        )
    )
    with zipfile.ZipFile(package) as archive:
        if archive.testzip() is not None or sorted(archive.namelist()) != sorted(names):
            raise ValueError("ZIP integrity or member list failure")
        safe_names(archive.namelist())
        archive.extractall(extraction)
    for name in names:
        if (extraction / name).read_bytes() != (SOURCE / name).read_bytes():
            raise ValueError(f"Extracted source mismatch: {name}")
    fresh_result = build(extraction, "fresh_extraction", tools)
    final_pdf = OUT / "CETRA_AML_Research_Paper.pdf"
    shutil.copyfile(extraction / "sn-article.pdf", final_pdf)
    version = subprocess.run(
        [str(tools / "pdflatex.exe"), "--version"], capture_output=True, text=True, check=True
    ).stdout
    result = {
        "schema_version": "1.0.0",
        "status": "PASS",
        "readiness": "TECHNICALLY_COMPILED_AUTHOR_REVIEW_REQUIRED",
        "template_archive_sha256": sha(template),
        "template_class_sha256": sha(SOURCE / "sn-jnl.cls"),
        "template_bst_sha256": sha(SOURCE / "sn-mathphys-num.bst"),
        "compiler_version": version.splitlines()[0],
        "engine": "pdfLaTeX",
        "bibliography_backend": "BibTeX",
        "source_build": source_result,
        "fresh_extraction_build": fresh_result,
        "archive": {
            "path": package.relative_to(ROOT).as_posix(),
            "sha256": sha(package),
            "bytes": package.stat().st_size,
            "member_count": len(names),
            "members": names,
        },
        "preview_pdf": {
            "path": final_pdf.relative_to(ROOT).as_posix(),
            "sha256": sha(final_pdf),
            "built_from_exact_zip": True,
        },
        "actual_overleaf_import": "NOT_RUN_NO_AUTHENTICATED_OVERLEAF_SESSION",
        "similarity_status": "SIMILARITY_PERCENTAGE_NOT_INDEPENDENTLY_MEASURED",
    }
    (OUT / "audits/release_verification.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "CETRA_AML_Springer_Nature_Overleaf.zip.sha256").write_text(
        sha(package) + "  " + package.name + "\n", encoding="ascii"
    )
    print(
        json.dumps(
            {
                "status": "PASS",
                "zip_sha256": sha(package),
                "members": len(names),
                "source_build": "PASS",
                "fresh_extraction_build": "PASS",
                "pdf_sha256": sha(final_pdf),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
