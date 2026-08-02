"""Tiny CPU-only synthetic graph fixture used solely for smoke testing."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TinyTemporalGraph:
    """A dependency-free directed temporal graph contract fixture."""

    node_ids: tuple[str, ...]
    edges: tuple[tuple[str, str], ...]
    timestamps: tuple[int, ...]

    def validate(self) -> None:
        """Validate endpoint and edge/timestamp cardinality invariants."""
        known = set(self.node_ids)
        if len(self.edges) != len(self.timestamps):
            raise ValueError("each edge must have one timestamp")
        if any(source not in known or target not in known for source, target in self.edges):
            raise ValueError("edge endpoint is unknown")


def build_tiny_fixture() -> TinyTemporalGraph:
    """Return a three-node graph; this is not an experimental result."""
    graph = TinyTemporalGraph(
        node_ids=("tx-a", "tx-b", "tx-c"),
        edges=(("tx-a", "tx-b"), ("tx-b", "tx-c")),
        timestamps=(1, 2),
    )
    graph.validate()
    return graph
