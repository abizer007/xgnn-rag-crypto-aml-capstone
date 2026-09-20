# Knowledge corpus contract — Phase 12 v1

The corpus provides source evidence. It cannot change model risk, calibration, confidence,
alert decisions, abstention, rank or tier. Documents never create predictive labels, establish
legal guilt, convert allegations into facts, or establish current sanctions status from an
old list snapshot. No individual model outcome informs source selection.

Authority means the primary official publisher: FATF, OFAC, FinCEN or DOJ. Jurisdiction
means GLOBAL_STANDARD or US_FEDERAL; FATF recommendations are international standards,
not directly binding domestic law. Source kinds and legal/procedural statuses remain separate.
Case status means AS_REPORTED_ON_PUBLICATION_DATE, not a current docket determination.

Snapshot means an immutable set of source manifests, raw checksums, taxonomy and compatibility
metadata with a canonical JSON fingerprint. Replaying identical metadata is permitted;
changing an existing snapshot is rejected. Update versions and use new registry paths for
subsequent snapshots. Never overwrite this acquisition snapshot to make it appear complete.

Acquired raw source and canonical grounding evidence are different admission states.
ACQUIRED means the official response passed transport, MIME, nonempty-byte, parseability and
bounded identity checks. QUARANTINED_SOURCE includes HTTP 200 bot-check pages. ACQUISITION_BLOCKED
includes HTTP failures. Neither may be used as publication evidence. Every narrative source
currently has canonical_grounding_allowed=false, including successfully acquired documents.

The master plan assigns P069-P078 to Phase 12. P079 parses documents, P080 cleans/deduplicates,
P081 chunks, P082 extracts page/section/jurisdiction/date metadata and P083 validates corpus
quality. The pasted request also requested full parsing and real anchors in Phase 12; its
explicit master-plan precedence resolves that conflict by deferring those implementations.
No normalized document corpus, real citation anchors, OCR or chunking is implemented here.
The only text probe is bounded acquisition identity validation; it produces no text artifact.

A citation anchor contract identifies source_id, raw_sha256, snapshot_id, page (or null when
unavailable), section_heading, block_index, block_sha256 and extraction_version. Anchor IDs
are source_id:raw-hash-prefix:pPAGE:bINDEX; unique source IDs and full raw hashes disambiguate
lineage. Synthetic fixtures test exact text and raw lineage. Future P079/P082 must establish
real block resolution and reject duplicate IDs before any retrieval admission.

Currentness means the recorded state at the snapshot audit, never perpetual applicability.
The 2021 FATF guidance is HISTORICAL_WITH_CONTEXT and has a Recommendations companion,
because FATF's own page warns that later standard revisions are absent. This companion is
our curation requirement; it is not an invented legal supersession ruling. Unknown effective
dates and exact publication days remain UNKNOWN. Report cover dates can differ from public
release dates. No undocumented supersedes/superseded_by links are inferred.

Dynamic source means a time-varying structured authority resource, here OFAC SDN and
consolidated non-SDN XML. Its manifest retains list name, publication date where available,
retrieval timestamp, source format and checksum. It is never flattened into narrative text.
The official SLS endpoint delegates transport to one verified dedicated AWS GovCloud bucket;
only that exact host is permitted as OFAC transport, and signed URL query strings are removed
from retained metadata. No screening, fuzzy matching or ownership inference executes.

Raw bytes remain local/ignored under data/knowledge. Unknown/restricted redistribution sets
both raw_file_commit_allowed and normalized_text_commit_allowed to false. FATF's current
terms identify CC BY 4.0 written content with exceptions; per-item third-party material and
historical notices remain subject to review. This repository does not distribute full text.
Tracked assets contain project-authored schemas, metadata, hashes and audit evidence only.

Future Phase 11 context may use target_unit, alert_tier, reasons and explanation_status.
HIGH_RISK, LOW_CONFIDENCE, ABSTENTION and manual review are supported concepts. No query
construction or prompt exists. Probabilities, confidence and case IDs are not search terms.
Six Phase 11 governance/schema files are fingerprinted to detect accidental mutation.

Default validation is offline and validates the honesty of this partial acquisition state.
--real-local additionally checks acquired and quarantined raw-byte hashes and lengths.
--require-ready deliberately fails while acquisition/anchor gates remain unmet. A passing
partial-state validator is not a grounding-readiness certificate. The decision is
KB-PATH-4 — ACQUISITION_BLOCKED. No Phase 13+ task was executed.

Acquisition events also validate against the experiment-result schema as explicitly
nonpredictive activity records. Unmeasured peak RAM is null only for source acquisition,
with NOT_MEASURED_SOURCE_ACQUISITION scope; it is never invented as zero. GPU memory is
zero because no GPU work runs. Seed 0 is a schema placeholder marked seed_used=false.
There are no LLM, embedding, neural training, predictive inference or large graph operations.

The predictive dataset discovery/inventory contract excludes the knowledge directory as
infrastructure, recorded in data_registry/dataset_roles.yaml. Source documents are never
registered as predictive datasets. An append-only environment correction records that the
existing virtual environment is Python 3.12.14; Python 3.11 was requested but not verified.
The historical acquisition-event bytes and snapshot fingerprint are preserved.
