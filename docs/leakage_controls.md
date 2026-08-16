# Leakage Controls

- Equal timestamps stay in one temporal partition; stable transaction IDs order records
  only within a timestamp.
- Transaction edges inherit their event-time partition. Future edges are not visible to
  past split-specific computations.
- Entity-disjoint splitting uses connected entity groups, not independent row shuffles.
- Structural feature APIs accept an allowed-edge set and identify full-public-graph
  outputs that are not authorized for temporal modeling.
- Rolling temporal features inspect only earlier records under the stable tie order.
- Calendar features require a real wall-clock timestamp and explicit timezone; AMLSim
  native steps never produce day-of-week or time-of-day.
- Adversarial tests add future records and confirm past feature rows remain unchanged.
- Labels are never inputs to graph or temporal feature computation.
- Every finalized split has a schema-validated audit covering sample and ID overlap,
  coverage, duplicate records, label-derived features, and the applicable entity,
  subgraph, typology, component and chronological constraints.
- Audit fields marked non-applicable do not imply isolation. Full AMLSim account-level
  induction remains blocked by connectivity rather than being weakened to row disjointness.
