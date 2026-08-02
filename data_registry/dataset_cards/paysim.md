# PaySim — Dataset Card

- Local status: **PARTIAL**; the complete local transaction CSV is discovered and checksummed, but dataset terms and scalable preparation remain pending.
- Names: PaySim; PaySim1; PaySim synthetic financial dataset.
- Source/citation: **VERIFIED FACT** — `EdgarLopezPhD/PaySim`; Lopez-Rojas, Elmir and Axelsson (2016).
- Release/access/licence: PaySim1 sample via Kaggle; simulator is GPL-3.0, dataset-specific terms **PENDING VERIFICATION**.
- Raw files/checksums: PaySim1 CSV filename registered; absent/no checksum.
- Graph unit/task: synthetic mobile-money transaction row; fraud classification.
- Labels: preserve `isFraud` and `isFlaggedFraud` separately; unknown never becomes benign.
- Temporal/nodes/edges: `step` is simulation time; origin/destination IDs are retained but no final account graph is built.
- Features: type, amount, origin/destination, and before/after balances; no scaling or imputation.
- Scale/class distribution: **NOT AVAILABLE LOCALLY**.
- Intended/permitted: synthetic pipeline and tabular explanation validation.
- Prohibited: cryptocurrency AML performance evidence or real-transaction characterization.
- Limitations/ethics: synthetic mobile-money domain and simulator assumptions.
- Commands: `python -m cetra_aml.data prepare paysim`; `python -m cetra_aml.data validate paysim`.
- Artifacts/validation: deterministic fixture marker only; **REAL DATA NOT VALIDATED**.
