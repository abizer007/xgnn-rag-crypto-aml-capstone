# AMLSim — Dataset Card

- Local status: **PARTIAL / REAL-LOCAL PREPARED**; the downloaded example has 1,323,234 transactions and passes Phase 3, but it is not a newly executed commit-pinned simulator run and its data terms remain pending.
- Name/aliases: AMLSim; AML Sim; IBM AMLSim.
- Source/citation: **VERIFIED FACT** — `IBM/AMLSim`; Suzumura and Kanezashi (2021).
- Release/version: master is recommended upstream; exact commit **PENDING VERIFICATION** until cloned and pinned.
- Access/licence: public generator; Apache-2.0 software. Generated-data terms **PENDING VERIFICATION**.
- Raw files: expected accounts, transactions, and alert transaction CSVs; exact executed-output manifest unavailable.
- Checksums/scale/class distribution: **LOCAL OBSERVATION** — no official simulator output and no real statistics.
- Graph unit/task: synthetic account/transaction graph; suspicious transactions and source-defined typologies.
- Labels/unknown: preserve simulator alert/suspicious fields; no heuristic typology assignment; unknown never becomes benign.
- Temporal/nodes/edges/features: simulator steps/timestamps, accounts, directed transactions, amounts/types/scenario provenance.
- Supported configuration names: fan-in, fan-out, cycle, bipartite, and stack are source-code model families; templates do not claim execution.
- Intended/permitted: controlled synthetic typology and OOD studies after generation and validation.
- Prohibited: calling CETRA contract scenarios AMLSim output, treating synthetic results as real cryptocurrency evidence, or conflating with IBM AML-Data.
- Limitations/ethics: simulator assumptions and synthetic validity.
- Commands: `python -m cetra_aml.data acquire amlsim`; `python -m cetra_aml.data validate amlsim`.
- Artifacts: `configs/data/amlsim/*.yaml`; tracked fixture marker. **REAL DATA NOT VALIDATED**; official generation not run.
