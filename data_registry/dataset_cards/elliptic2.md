# Elliptic2 — Dataset Card

- **Internal ID / version:** `elliptic2`; complete five-table local snapshot inspected 2026-08-16.
- **Purpose in CETRA-AML:** scalable suspicious-subgraph benchmark with background-graph context.
- **Source / original reference:** local `Source.txt` records the Elliptic2 Kaggle page; Bellei et al. (2024), arXiv:2404.19109; code reference `MITIBMxGraph/Elliptic2`.
- **Licence:** repository code Apache-2.0; dataset terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** full real acquisition validated. All five required tables are non-empty, SHA-256 verified, and exact-row-count registered; the historical zero-byte partial state no longer describes the folder.
- **Local storage policy:** raw files stay ignored under `data/Elliptic2/`; reproducible MDA-E SQLite indices and bounded-context caches stay ignored under `data/prepared/elliptic2/mda_e/`.
- **Raw schema / unit of analysis:** expected background nodes/edges, labeled nodes/edges, and connected-component membership; subgraph is the classification unit.
- **Graph semantics:** labeled subgraphs sit in a directed background graph; labels are never inferred onto member nodes.
- **Feature / label / timestamp semantics:** source connected-component labels are preserved at subgraph level. MDA-E audits all 43 `background_nodes.csv` feature columns and all 95 `background_edges.csv` feature columns as numeric native source features; their substantive meanings remain `SEMANTICS_UNVERIFIED`, and temporal support is unverified.
- **Class imbalance:** 119,047 licit and 2,763 suspicious connected-component subgraphs were locally validated.
- **Known limitations / leakage risks:** 88.25 GB raw scale, shared background context, storage pressure, unverified temporal support, and dataset terms pending.
- **Adapter / validation:** bounded preparation streamed 121,810 labeled components, 444,521 member nodes, and 367,137 member edges without loading the 49,299,864-node/196,215,606-edge background graph. MDA-E additionally indexes 737,870 task-scoped nodes and 1,922,546 incident background edges, verifies sampled packed features against raw rows, and materializes deterministic one-hop contexts capped at 16 added nodes and 64 edges. Membership, endpoint, cross-component, split, leakage, checksum, and validation-only smoke checks pass.
- **Checksum status:** `SHA256_VERIFIED` with exact row counts for every required table.
- **Expected later use:** `MDA_E_NATIVE_CONTEXT_ACTIVE`; graph-explainer readiness remains subject to the frozen MDA-E graph-utility decision.
- **Ethical / responsible use:** subgraph labels are risk annotations, not proof of wrongdoing.

Commands: `python -m cetra_aml.data readiness --dataset elliptic2`; `python -m cetra_aml.data validate --dataset elliptic2`.
