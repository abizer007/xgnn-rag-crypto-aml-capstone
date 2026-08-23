# Multi-Dataset Activation A — Acquisition Delta

Audit date: 2026-08-16. The current incremental integrity registry contains 60 files and
133,805,755,486 bytes. Unchanged SHA-256 values were reused only when byte size and
modification time matched; every new or changed file was streamed and rehashed. Raw data
remains local and ignored by Git.

| Dataset | Previous state | Current filesystem state | New / removed / changed | Current blocker | Action taken |
|---|---|---|---|---|---|
| AMLSim | Prepared local example | Four registered files; 61,461,465 bytes | None observed | Generator commit and generated-data terms | Reused validated Phase 3–8 evidence |
| Elliptic | Three complete-looking tables, preparation pending | Three required tables plus provenance; 697,459,577 bytes | No raw delta | Dataset terms only; no technical blocker | Real transaction view aligned, prepared, split, audited, and smoke-tested |
| Elliptic++ | Nine tables, preparation pending | Nine tables plus provenance; 2,206,089,583 bytes | No raw delta | Address/bipartite view audits and terms | Transaction view prepared; all nine tables inventoried |
| IBM AML | Six variants present | Nineteen files; 41,608,549,746 bytes | No raw delta | Scalable per-variant preparation | Preserved independent variants and registered scale-ready contract |
| Elliptic2 | Historical zero-byte/incomplete acquisition | Five non-empty required tables plus provenance; 88,245,802,570 bytes | Complete five-table replacement; no zero-byte file remains | Dataset terms and full background feature engineering | Rehashed all tables, counted rows, prepared bounded labeled-subgraph view |
| Ethereum | Four files; duplicate-label conflict blocked preparation | Same four files; 1,017,037 bytes | No raw checksum delta | Source contradiction remains unresolved; terms pending | Quarantined all duplicate identifiers without adjudication; prepared unique-address view |
| AMLworld | No authoritative local release | Still absent | None | Authoritative lawful release, schema, and terms unavailable | Retained `BLOCKED_ACCESS`; no substitute used |
| IEEE-CIS | Submission template only | Template plus provenance; 6,080,375 bytes | No training-table acquisition | Kaggle rule acceptance and authenticated training download | Retained `BLOCKED_ACQUISITION`; template not treated as data |
| PaySim | Complete source CSV, not prepared | CSV plus provenance; 493,534,831 bytes | No raw delta | Streaming preparation and immutable split | Raw/schema and target/feature contracts retained; no scientific claim |
| YelpChi | Registered source note; MAT file absent from working tree | `YelpChi.mat` plus provenance; 207,676,427 bytes | Official archive recovered; no removed file | Dataset-file terms | SHA-256 matched prior registry; sparse native view prepared |
| Amazon | Registered source note; MAT file absent from working tree | `Amazon.mat` plus provenance; 222,634,467 bytes | Official archive recovered; no removed file | Dataset-file terms | SHA-256 matched prior registry; sparse native view prepared |

No suspicious extensions, HTML disguised as data, archive traversal, malformed acquired
tables, or zero-byte files remain in the current inventory. The downloaded CARE-GNN ZIPs
are retained under ignored infrastructure storage and deliberately excluded from the raw
dataset registry; the extracted MAT files are the immutable registered sources.
