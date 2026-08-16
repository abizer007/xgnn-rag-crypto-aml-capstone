# Elliptic2 — Dataset Card

- **Internal ID / version:** `elliptic2`; 2024 release expectation, local snapshot invalid/incomplete.
- **Purpose in CETRA-AML:** scalable suspicious-subgraph benchmark with background-graph context.
- **Source / original reference:** local `Source.txt` records the Elliptic2 Kaggle page; Bellei et al. (2024), arXiv:2404.19109; code reference `MITIBMxGraph/Elliptic2`.
- **Licence:** repository code Apache-2.0; dataset terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** blocked. The only data file is zero-byte, misnamed, and does not provide any of the five required tables.
- **Local storage policy:** raw files stay ignored under `data/Elliptic2/`; full processing requires explicit storage approval.
- **Raw schema / unit of analysis:** expected background nodes/edges, labeled nodes/edges, and connected-component membership; subgraph is the classification unit.
- **Graph semantics:** labeled subgraphs sit in a directed background graph; labels are never inferred onto member nodes.
- **Feature / label / timestamp semantics:** preserve only supplied fields; unavailable locally and therefore `PENDING_VERIFICATION`.
- **Class imbalance:** source-reported severe imbalance is not restated as a local measurement.
- **Known limitations / leakage risks:** extreme scale, overlapping subgraphs, background leakage, storage pressure, and incomplete acquisition.
- **Adapter / validation:** `Elliptic2Adapter`; metadata, fixture, subset, and full modes; bounded iterators for nodes, edges, and subgraphs; storage estimation; fixture tests. Real-data validation is `BLOCKED_SCHEMA`.
- **Checksum status:** provenance will be SHA-256 registered; the zero-byte data file is explicitly flagged and is not evidence of acquisition.
- **Expected later use:** not ready for P015-P019 until all required tables, terms, checksums, and scale approval are verified.
- **Ethical / responsible use:** subgraph labels are risk annotations, not proof of wrongdoing.

Commands: `python -m cetra_aml.data inspect elliptic2 --max-rows 5`; `python -m cetra_aml.data validate elliptic2`.
