"""Bounded deterministic visualization, never graph construction from scientific data."""

from __future__ import annotations

import importlib
import math
from typing import Any

from cetra_aml.knowledge.provenance import require
from cetra_aml.schema_validation import validate_record


def validate_display(payload: dict[str, Any]) -> None:
    """Validate fictional display payload, endpoint integrity and hard display bounds."""
    validate_record(payload, "phase20_display")
    graph = payload["graph"]
    nodes = [n["id"] for n in graph["nodes"]]
    edges = [e["id"] for e in graph["edges"]]
    require(len(nodes) == len(set(nodes)) and len(edges) == len(set(edges)), "DUPLICATE_GRAPH_ID")
    require(
        all(e["source"] in nodes and e["target"] in nodes for e in graph["edges"]),
        "UNKNOWN_ENDPOINT",
    )
    require(all(e in edges for e in graph["highlight_edges"]), "UNKNOWN_HIGHLIGHT")


def graph_figure(
    graph: dict[str, Any],
    selected_node: str | None = None,
    selected_edge: str | None = None,
    neighborhood: bool = False,
) -> Any:
    """Use deterministic circular positions; saved edges only, with selectable footprints."""
    go = importlib.import_module("plotly.graph_objects")
    require(
        len(graph["nodes"]) <= 100 and len(graph["edges"]) <= 200, "VISUALIZATION_LIMIT_EXCEEDED"
    )
    ids = sorted(n["id"] for n in graph["nodes"])
    positions = {
        node: (
            math.cos(2 * math.pi * i / max(len(ids), 1)),
            math.sin(2 * math.pi * i / max(len(ids), 1)),
        )
        for i, node in enumerate(ids)
    }
    edges = graph["edges"]
    if neighborhood and selected_node:
        edges = [e for e in edges if selected_node in (e["source"], e["target"])]
        shown = {selected_node} | {e[k] for e in edges for k in ("source", "target")}
        ids = [n for n in ids if n in shown]
    fig = go.Figure()
    for e in edges:
        a, b = positions[e["source"]], positions[e["target"]]
        highlight = e["id"] in graph["highlight_edges"]
        category = "MOTIF FOOTPRINT" if highlight else "STRUCTURAL CONTEXT"
        fig.add_trace(
            go.Scatter(
                x=[a[0], b[0]],
                y=[a[1], b[1]],
                mode="lines+markers",
                name=f"{e['id']} · {category}",
                text=[f"{e['id']}: {e['source']} → {e['target']} · {category}"] * 2,
                hoverinfo="text",
                line={
                    "color": "#b65a00" if highlight else "#58758e",
                    "width": 5 if selected_edge == e["id"] else 2,
                },
                marker={"size": 4},
            )
        )
    fig.add_trace(
        go.Scatter(
            x=[positions[n][0] for n in ids],
            y=[positions[n][1] for n in ids],
            text=ids,
            mode="markers+text",
            textposition="top center",
            name="Saved nodes",
            marker={"size": [20 if n == selected_node else 12 for n in ids], "color": "#245b85"},
            hovertemplate="%{text}<extra></extra>",
        )
    )
    fig.update_layout(
        height=460,
        dragmode="pan",
        xaxis={"visible": False},
        yaxis={"visible": False, "scaleanchor": "x"},
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        legend={"orientation": "h"},
    )
    return fig


def timeline_figure(events: list[dict[str, Any]]) -> Any:
    """Plot discrete saved events without interpolation or invented calendar semantics."""
    go = importlib.import_module("plotly.graph_objects")
    require(len(events) <= 200, "TIMELINE_LIMIT_EXCEEDED")
    return go.Figure(
        go.Scatter(
            x=[e["step"] for e in events],
            y=[e["amount"] for e in events],
            text=[e["id"] for e in events],
            mode="markers",
            hovertemplate="%{text}: step %{x}, amount %{y}<extra></extra>",
        )
    ).update_layout(xaxis_title="SIMULATION STEP", yaxis_title="Saved fictional amount", height=380)
