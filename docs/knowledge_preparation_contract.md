# Phase 13 knowledge preparation contract

P079-P083 transform the exact 18-source Phase 12R snapshot into local evidence units.
Parent: `phase12-corpus-v2-2026-09-06`, fingerprint
`6ef2e7f66749a308e67398997daab579039021df8539c106923c6b181eb6cec1`.
No acquisition, model inference, embeddings, retrieval, ranking, query generation or
investigator narrative generation belongs to this phase. P084-P093 are Phase 14.

## Evidence layers

- **Raw source:** immutable bytes at the parent registry path, checked before parsing.
- **Parsed raw block:** native extracted text with physical page or HTML node locator.
- **Normalized block:** NFC and whitespace normalization of exactly one raw block.
  Visible hyphens survive line-wrap repair; only soft hyphens are removed. No paraphrase,
  grammatical correction, semantic rewriting or legal interpretation is permitted.
- **Citation anchor:** snapshot/source/checksum/page/block/text-hash identity. Resolves
  locally to exact normalized text, raw block, source checksum and location.
- **Chunk:** ordered, adjacent, section-local evidence blocks with anchor IDs; never a
  summary. Every substantive block participates exactly once under the zero-overlap policy.
- **Structured authority record:** one OFAC XML entry, preserving UID, original field tree,
  source checksum and list publication timestamp. Names, aliases, identifiers, programs,
  addresses, digital-currency identifiers and remarks remain source-supported fields.
  No merging, fuzzy matching, wallet matching, screening or current-status determination.
- **Source metadata:** the immutable parent authority, jurisdiction, date, currentness,
  legal/procedural status, version, topic and companion/supersession records.
- **Chunk metadata:** exact source metadata inheritance plus section, all physical pages,
  printed labels where observed, FAQ/Recommendation references and block lineage.
- **Parent snapshot:** the separately frozen raw-source inventory. Never rewritten.
- **Derived snapshot:** versioned manifests and hashes binding the parser, dependency,
  policies and local text. Existing snapshots reject changed artifacts/configurations.

Normalization must never change legal or factual meaning. Chunk metadata does not
establish guilt. CHARGED, CIVIL_FORFEITURE_ALLEGED and SENTENCED remain distinct.
Unknown publication dates remain UNKNOWN, separate from retrieval and snapshot dates.
FATF remains GLOBAL_STANDARD; US agency material remains US_FEDERAL.

## Parser and chunk policy

Native pypdf extraction preserves page-level raw text. Physical indices are one-based;
printed labels are separately observed, never equated with physical indices. Unavailable
native text is explicit, not silently omitted. No OCR runs automatically. Complex PDF
table geometry, figure meaning and incomplete heading hierarchy are flagged as limited.
Conservative repeated edge copyright elements and detected numeric page labels are
removed only from normalized text and retained in a local removal audit. Repeated policy
language across publications is retained. No broad fuzzy deduplication is performed.

HTML uses deterministic article/body selectors; ambiguous or absent bodies fail closed.
DOM node order preserves paragraphs, headings, lists and HTML tables. Official OFAC FAQ
containers remain independent question-answer blocks. DOJ API envelopes admit only the
Phase 12R exact title/date/URL/UUID match; unrelated transport records are excluded.

The machine-readable policy is `knowledge_registry/phase13_chunking_policy.yaml`.
Soft target is 450 words, preferred range 250-650, nominal minimum 80, hard maximum 900.
Short coherent sections remain short. Indivisible source blocks over 900 words are
explicitly tagged OVERSIZE_ATOMIC_BLOCK and never truncated. Chunking prioritizes section
and atomic boundaries. Zero overlap is intentional and deterministic. Recommendation
numbers are extracted only from explicit heading syntax, never inferred as relevance.
RED_FLAG is assigned only when the section heading explicitly identifies red flags.

## Integrity, rights and reproducibility

Default validation checks schemas, manifest hashes, metadata inheritance, source membership,
IDs, section/page lineage, counts, coverage, policy fingerprints and task boundaries.
Real-local validation additionally checks all raw bytes, local artifacts, normalized-text
hashes, raw-block transforms and reconstruction of every chunk from its anchors.
Missing/mismatched raw files stop the build without fetching replacements.
Source caches bind raw checksum, source metadata and parser/policy fingerprints; corrupted
or stale caches fail closed. Identical replay reuses sources and leaves snapshots unchanged.

Tracked artifacts contain metadata, IDs, hashes and aggregate statistics only. Raw source,
full raw/normalized blocks, chunks, structured entries, removal text and review samples stay
under ignored `data/knowledge/`. Redistribution remains unresolved. The review sample
contains first/middle/last chunks per source for human review; generating it is not a claim
that human or semantic review has passed. No LLM assesses evidence quality.

All 16 narratives and both structured lists must be represented. Zero orphan anchors/chunks,
duplicate IDs, source-lineage failures, procedural inheritance failures and unjustified
hard-limit violations are required. Block coverage must be 100%. Native-text gaps block
readiness pending explicit page assessment. Limited table/section structure alone can yield
CORPUS-PATH-2; retrieval quality, RAG faithfulness and investigator utility remain unevaluated.

## Reproduction

With the existing environment:

```powershell
.venv/Scripts/python.exe -m pytest tests/test_phase13.py -q
.venv/Scripts/python.exe scripts/validate_phase13.py
.venv/Scripts/python.exe scripts/build_phase13_corpus.py --real-local
.venv/Scripts/python.exe scripts/validate_phase13.py --real-local --require-ready
```

The build requires lawfully restored exact local bytes. A clean clone can run fixtures and
tracked validation without those bytes. Install existing `[dev,knowledge]` dependencies in
a provisioned environment; Phase 13 itself never installs or downloads anything. Broader
repository tests require the prior phases' extras. Activity records measure elapsed time
and Python allocation peaks, explicitly not process RSS, and validate against the existing
experiment-result schema. Runtime Python version is observed, not assumed to be 3.11.

## Native-gap readiness addendum

The original text snapshot remains byte-immutable, including its initial conservative
SOURCE_PARSE_BLOCKED flag. `knowledge_registry/phase13_page_assessment.json` separately
classifies OFAC guidance physical pages 1, 2 and 4 as cover metadata already registered,
publisher branding and a non-text decorative figure. Render/source hashes bind those
observations. No source text was generated or transcribed. The current validator combines
this assessment with the frozen evidence checks to derive READY_WITH_LIMITED_STRUCTURE.
This is a readiness assessment update, not a changed parser, text snapshot or anchor meaning.
The three native-text-unavailable pages are not claimed to be blank pages. Only these pages
were visually inspected; full semantic/human corpus review remains pending. Restoring local
page-audit PNGs at their manifest hashes is also required for real-local validation.
