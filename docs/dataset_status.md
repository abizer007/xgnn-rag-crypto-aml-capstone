# Dataset Status Model

The lifecycle is strict:

`REFERENCED_NOT_ACQUIRED → SOURCE_VERIFIED → LICENCE_VERIFIED → access mode → ACQUIRED → CHECKSUM_VERIFIED → EXTRACTED/RAW_VALIDATED → PREPARED → READY_FOR_SPLITTING`.

Access modes are `DOWNLOAD_AVAILABLE`, `MANUAL_DOWNLOAD_REQUIRED` and
`CREDENTIALS_REQUIRED`. Blocking states are `BLOCKED_SOURCE`, `BLOCKED_LICENCE`,
`BLOCKED_ACCESS`, `BLOCKED_STORAGE`, `BLOCKED_SCHEMA` and `BLOCKED_VALIDATION`.
The transition validator rejects skipped gates.

The publication/licensing lifecycle remains conservative: `READY_FOR_SPLITTING` is a
publication-facing handoff status only after source and licence evidence,
local files/checksums, deterministic preparation, raw and prepared validation,
statistics, card updates and adapter tests all pass. The local AMLSim example now has a
validated prepared artifact and Phase 3 split/feature evidence, with an explicit provenance
warning because its generator commit and data terms are not verified.

MDA-A adds an orthogonal *technical readiness* dimension. Elliptic, the Elliptic++
transaction view, Elliptic2 labeled subgraphs, Ethereum unique addresses after registered
duplicate quarantine, YelpChi, and Amazon have real-local prepared/split/smoke evidence.
This does not mark their terms verified or permit redistribution. IEEE-CIS and AMLworld
remain acquisition-blocked; IBM AML and PaySim remain preparation-pending. Fixture
preparation can reach `PREPARED_FIXTURE` but never changes either real-data dimension.
