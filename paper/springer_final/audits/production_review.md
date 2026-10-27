# Review C: independent production and reproducibility audit

Reviewed 26 October 2026. This is a separate AI-assisted production audit, not external human peer review or an actual Overleaf-account test. No model training, inference, source data or checkpoints were changed. The reviewer did not modify publication code or manuscript source.

## Inspected release identity

- Final upload ZIP: `CETRA_AML_Springer_Nature_Overleaf.zip`.
- ZIP SHA-256: `ce6f64acfa8ac64fd134ed43d0f0101f90be6a34b6d8f9dc0c1cdc74acc33f5c`.
- Inspected main-source SHA-256: `8afd997a4ec040f5acb0e27def5df04b6edb301216de8e55038dcc29d0581240`.
- Exact-ZIP preview SHA-256: `9f0d0f9a2212451a4691671eda9a87bc8abd7013a68cd70bae6c7499e7d169f9`.
- Supplied template: `C:/Users/abize/Downloads/Springer_Nature_LaTeX_Template.zip`, SHA-256 `a0ec019a2efb1d0668ac0731c4ccc600b7f10ecb2a9313fca6de07adfe4a4c60`.

## Independent checks actually performed

| Check | Observed result |
|---|---|
| Archive CRC and member paths | PASS: `ZipFile.testzip()` returns null; 13 unique members; no absolute, drive-qualified, backslash or traversal members. |
| Source-to-archive completeness | PASS: every ZIP member is byte-identical to its corresponding file in source/. No raw data, predictions, checkpoints, logs, unrelated documents or compilation products occur in the allowlisted archive. |
| Official template integrity | PASS: class and bibliography style are byte-identical to the files in the actual owner-supplied Downloads archive. |
| Official class checksum | `afdd709e43a76c1452c8696429d428b1c35a9339de050c7ca8a9b6f32c180556`. |
| Official bibliography-style checksum | `fbe2ad5ada72b1080791fc2ecf64455d68d815c3c1e3f9b77bdb50658548d734`. |
| Main manuscript and dependencies | PASS: exact required `pdflatex,sn-mathphys-num` class options; one complete main TeX source; no input/include manuscript fragments; all eight referenced PDF figures present; six completed tables. |
| Citation inventory | PASS: 26 distinct cited keys, 26 bibliography entries; zero missing keys and zero unused bibliography entries. |
| Source build | Four zero-exit passes recorded: pdfLaTeX, BibTeX, pdfLaTeX, pdfLaTeX. Final transcript inspected. |
| Fresh-extraction build | The same four zero-exit passes recorded from the extracted exact ZIP. Final transcript and BibTeX transcript independently inspected. |
| Stabilized diagnostics | No fatal errors, undefined control sequences, unresolved citation/reference warnings, overfull boxes, duplicate-anchor warnings, or rerun requests in either final transcript. |
| URL compatibility repair | A source-level `providecommand` maps the style's `burl` calls to hyperref/url handling. The supplied class and BST remain unchanged. The compiled bibliography renders complete linked reference identities. |
| Preview binding | PASS: preview bytes match the exact-ZIP preview checksum recorded in release_verification.json. |
| Source/preview content equivalence | PASS: both PDFs have 26 pages, identical page media boxes and identical extracted text on every corresponding page. Different binary hashes between the two build locations do not hide a text change. |
| Readiness wording | PASS: source and upload README preserve author-review requirements, historical exposure, missing institutional similarity measurement, and the absence of an actual Overleaf-account test. |

Compiler identity recorded in the verified build: pdfTeX 3.141592653-2.6-1.40.29, TeX Live 2026, with BibTeX 0.99e. Builds run with `-no-shell-escape`.

## Visual inspection actually performed

Inspected the complete 26-page contact sheet and enlarged rendered pages 1, 7, 8, 11, 13, 14, 15, 16, 17, 18, 22, 23 and 24. These cover title/abstract, research-design schematic, dataset timeline, model configurations, all eight figures, paired and temporal tables, budget table, equations, author declarations, appendix headings/figure numbering, and bibliography.

No clipping, missing image, black-square glyph, overlapping table text, unexpected blank page, or unreadable legend was identified in the inspected render. Table rows and captions remain within the official text width. Appendix figure A1 is distinct from main figure 1. The single-column official class creates normal float whitespace and a short final reference page; the class dimensions have not been altered to disguise this.

Font embedding is checked by the primary agent's dedicated PDF-resource inspection; this reviewer does not infer embedding merely from a clean TeX log or raster appearance.

## Retained nonfatal warnings

Each stabilized build contains 52 underfull hbox/vbox diagnostics and four warning lines: the class-loaded epstopdf package reports disabled shell escape, and hyperref reports three bookmark-level jumps. All figures are already PDFs, so no EPS conversion is needed or attempted. The bookmark-level warnings are retained and disclosed; no duplicate destinations or unresolved cross-references remain. Visual inspection found no material clipping corresponding to the underfull diagnostics.

## Exact unresolved issues

**C-m01, minor caption precision:** Fig. 7 currently says markers identify both selected checkpoints and recorded stopping. The plotting script scatters the selected validation checkpoint; stopping is represented by the curve endpoint. Suggested correction: "Circles identify validation-selected checkpoints; each trace ends at its recorded stopping epoch." The source-data values and actual plotted endpoints are correct. This does not invalidate compilation or numerical results, but the caption should describe its glyphs precisely. Reported to the primary agent; no manuscript edit performed by this reviewer.

External completion requirements remain: human authors must finalize identity and declarations, confirm detailed AI-use wording and scientific responsibility, select a destination journal, apply its instructions, and obtain any required institutional similarity report. Actual Overleaf import remains `NOT_RUN_NO_AUTHENTICATED_OVERLEAF_SESSION`. Similarity remains `SIMILARITY_PERCENTAGE_NOT_INDEPENDENTLY_MEASURED`.

## Decision

**TECHNICAL_PACKAGE_AUDIT_PASS_WITH_DISCLOSED_WARNINGS; AUTHOR_REVIEW_REQUIRED.** One nonblocking caption wording issue is explicitly open above. The scientific assessment is supported by the separate numerical reconciliation and scientific review. This report does not claim journal submission readiness, external human approval, a similarity score or a live Overleaf compile.

Any subsequent manuscript or package change requires refreshed release hashes and the appropriate build revalidation. Review identities above describe the exact inspected archive.


## Final root closure after the production review

C-m01 is CLOSED. Figure7 now states: "Circles identify validation-selected checkpoints; each trace ends at its recorded stopping epoch." The exact final PDF convergence page18 was rerendered and visually inspected after rebuilding.

Final source SHA-256: `46eb43ac95eb7649c68837a8c0781d416bd16446f42aecd3f0a7ca0c956fc6a1`.
Final ZIP SHA-256: `ac1fa5cb31453089ee104aa55b8d25af4b702591949767fc190d41ad16ca540d`.
Final preview SHA-256: `4adfa91204f5999525ce58458e61e3d6f83b6ad31b893961900f8b7997ea85ea`.
Both source and exact-ZIP extracted builds passed all four commands again. Final focused checks:15 passed in14.68s; final Ruff formatting/lint and git diff --check exit0. The earlier independent-review snapshot remains above; this closure binds the final wording revision. Human author approval, venue adaptation, institutional screening and actual Overleaf account import remain outstanding.
