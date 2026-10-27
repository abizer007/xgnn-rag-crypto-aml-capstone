# LaTeX build verification

Outcome: PASS for local source build and fresh extraction of the final exact ZIP.
Compiler: pdfTeX 3.141592653-2.6-1.40.29 (TeX Live 2026); BibTeX 0.99e, TeX Live 2026.
The portable TinyTeX v2026.10 distribution came from the official rstudio/tinytex-releases release and remains under ignored artifacts/publication_runtime/toolchain. No system PATH or permanent system TeX installation was changed.

The owner supplied C:/Users/abize/Downloads/Springer_Nature_LaTeX_Template.zip.
Archive SHA-256: `a0ec019a2efb1d0668ac0731c4ccc600b7f10ecb2a9313fca6de07adfe4a4c60`.
Class SHA-256: `afdd709e43a76c1452c8696429d428b1c35a9339de050c7ca8a9b6f32c180556`.
BST SHA-256: `fbe2ad5ada72b1080791fc2ecf64455d68d815c3c1e3f9b77bdb50658548d734`.
Both class and selected BST are byte-identical to the supplied archive. Its manual and example source were inspected. One main sn-article.tex uses the exact required class options; no manuscript input fragments exist.

For BOTH source/ and a new empty extracted directory, actual commands were:

```text
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error sn-article.tex
bibtex sn-article
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error sn-article.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error sn-article.tex
```

All eight final process exit codes were 0. Exact executable paths, directories and logs are in release_verification.json and audits/build/. Final transcripts contain zero fatal errors, undefined control sequences, unresolved citations/references, overfull boxes, duplicate destinations or rerun requests. All 26 cited keys resolve.

Retained nonfatal diagnostics: 52 underfull hbox/vbox notices and 4 warning lines in the final extracted build. The class loads epstopdf and warns that shell escape is disabled, while all figures are already PDF. Three hyperref bookmark-level-jump warnings reflect class back-matter heading levels. No material clipping was found in page renders; these notices were not hidden by disabling diagnostics.

The first bibliography-enabled attempts failed on an underscore in a primary-source URL emitted through the official style's burl fallback. A source-level providecommand routes burl through url parsing; official class/BST bytes remain unchanged. The initial duplicate appendix figure anchor was corrected with a distinct hyperref anchor prefix, leaving printed numbering unchanged. Earlier failed transcripts remain available. A pdffonts command was unavailable, so final font embedding was inspected recursively with pypdf: all 23 font identities embedded.

ZIP integrity/CRC, 13 safe root members, exact source-member equality, every figure and bibliography dependency, and clean extraction all pass. No raw source data or checkpoint is included. Final PDF has 26 pages and was copied from the exact extracted build.

ZIP SHA-256: `ac1fa5cb31453089ee104aa55b8d25af4b702591949767fc190d41ad16ca540d`.
PDF SHA-256: `4adfa91204f5999525ce58458e61e3d6f83b6ad31b893961900f8b7997ea85ea`.

Actual Overleaf account import: NOT_RUN_NO_AUTHENTICATED_OVERLEAF_SESSION.
Local matching-toolchain compilation is verified; a live Overleaf test is not claimed.
