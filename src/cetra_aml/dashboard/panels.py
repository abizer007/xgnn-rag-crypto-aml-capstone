"""Streamlit presentation components for approved, immutable case views."""

from __future__ import annotations

import importlib
from typing import Any

from cetra_aml.dashboard.contracts import HISTORY_NOTICE, RISK_NOTICE, DashboardCaseView
from cetra_aml.dashboard.visuals import graph_figure, timeline_figure


def fields(st: Any, record: dict[str, Any]) -> None:
    """Readable label/value table; null is explicitly unavailable."""
    st.table(
        [
            {
                "Field": k.replace("_", " ").upper(),
                "Saved value": "UNAVAILABLE" if v is None else str(v),
            }
            for k, v in record.items()
        ]
    )


def risk_panel(st: Any, view: DashboardCaseView) -> None:
    """Separate frozen score, calibration, confidence, governance and review requirement."""
    st.caption(RISK_NOTICE)
    risk = view.capability("risk")
    if risk.value is None:
        st.warning("NO CANONICAL SAVED PREDICTION FOR THIS INVESTIGATION LANE.")
        st.info("Confidence unavailable. " + str(risk.reason))
        return
    if risk.value.get("abstain"):
        st.warning("MODEL ABSTAINED — HUMAN REVIEW REQUIRED")
    fields(st, risk.value)
    st.caption(
        "Base score: saved detector output. Calibrated probability: saved calibration output; method may be unavailable. Confidence and normalized entropy describe model uncertainty. Abstention requires human review. Frozen thresholds and budgets are read-only."
    )


def structure_panel(st: Any, view: DashboardCaseView) -> None:
    """Display approved structural summaries without loading transactions from raw data."""
    c = view.capability("structure")
    if c.value:
        value = c.value.get("content", {})
        fields(st, {k: v for k, v in value.items() if k != "dashboard_display"})
    else:
        st.info(str(c.reason))
    transactions = view.capability("transactions")
    if transactions.value:
        st.dataframe(transactions.value, hide_index=True)
    else:
        st.info(str(transactions.reason))


def graph_panel(st: Any, view: DashboardCaseView) -> None:
    """Pan, zoom, hover, accessible selection and bounded saved neighborhood inspection."""
    cap = view.capability("graph")
    if not cap.value:
        st.info("GRAPH VIEW UNAVAILABLE FOR THIS CASE")
        st.text(str(cap.reason))
        return
    graph = cap.value
    st.caption(
        "VISUALIZATION_ONLY: deterministic circular layout; position is not scientific evidence. MOTIF FOOTPRINT is a saved structural indicator, not criminal proof. Arrows are described by source → target in edge hover and the table."
    )
    st.write(f"{len(graph['nodes'])} saved nodes · {len(graph['edges'])} saved edges")
    node = st.selectbox(
        "Select node",
        [None] + [n["id"] for n in graph["nodes"]],
        key="graph_node_" + view.package_id,
    )
    edge = st.selectbox(
        "Select edge",
        [None] + [e["id"] for e in graph["edges"]],
        key="graph_edge_" + view.package_id,
    )
    neighborhood = st.checkbox("One-hop neighborhood only", key="neighborhood_" + view.package_id)
    st.plotly_chart(
        graph_figure(graph, node, edge, neighborhood),
        width="stretch",
        config={"displaylogo": False, "scrollZoom": True},
    )
    st.caption("Use the chart autoscale/reset controls to fit or reset the view.")
    st.dataframe(graph["edges"], hide_index=True)


def timeline_panel(st: Any, view: DashboardCaseView) -> None:
    """Render saved individual events only, or a truthful source-unit summary."""
    cap = view.capability("timeline")
    if cap.value:
        st.plotly_chart(timeline_figure(cap.value), width="stretch", config={"displaylogo": False})
        st.dataframe(cap.value, hide_index=True)
    else:
        st.info(str(cap.reason))
        summary = (view.capability("structure").value or {}).get("content", {})
        if "time_span_source_units" in summary:
            st.text(
                f"Observed structural footprint spans {summary['time_span_source_units']} source time units. Individual event times are unavailable."
            )


def explanation_panel(st: Any, view: DashboardCaseView) -> None:
    """Present saved attribution, structural and motif evidence in separate typed views."""
    st.caption(
        "SEMANTICS_UNVERIFIED — FEATURE SEMANTICS UNVERIFIED. SHAP explains model behavior, not criminal causality. Native 43/95 Elliptic2 fields remain anonymous."
    )
    for name, cap in (view.capability("explanation").value or {}).items():
        st.subheader(name.replace("_", " ").upper())
        if cap["value"] is None:
            st.info(
                (
                    "INTRINSIC EXPLANATION MASK UNAVAILABLE. "
                    if name == "intrinsic_mask"
                    else "UNAVAILABLE_EVIDENCE_GATED. "
                )
                + str(cap["reason"])
            )
            continue
        value = cap["value"]
        st.text("Method: " + str(value.get("explanation_method", "UNAVAILABLE")))
        content = value.get("content", {})
        if name == "feature" and isinstance(content, dict) and content.get("features"):
            rows = [
                {
                    **r,
                    "direction": "Positive"
                    if r["shap_value"] > 0
                    else "Negative"
                    if r["shap_value"] < 0
                    else "Zero",
                }
                for r in content["features"]
            ]
            go = importlib.import_module("plotly.graph_objects")
            fig = go.Figure(
                go.Bar(
                    x=[r["shap_value"] for r in rows],
                    y=[r["anonymous_feature_id"] for r in rows],
                    orientation="h",
                    text=[r["direction"] for r in rows],
                    marker_color=["#245b85" if r["shap_value"] >= 0 else "#b65a00" for r in rows],
                )
            )
            fig.update_layout(xaxis_title="Saved SHAP contribution", height=330)
            st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
            st.dataframe(rows, hide_index=True)
        elif isinstance(content, dict):
            fields(st, {k: v for k, v in content.items() if k != "dashboard_display"})
        else:
            st.dataframe(content, hide_index=True)
        st.caption("Provenance: " + str(value.get("artifact_fingerprint", "SYNTHETIC UI FIXTURE")))


def evidence_panel(st: Any, view: DashboardCaseView, *, historical: bool = False) -> None:
    """Literal local text prevents remote markdown images and preserves source distinctions."""
    st.caption(
        HISTORY_NOTICE
        if historical
        else "Saved provisional retrieval ranking. Mechanical citation lineage is not semantic support. Real Phase18 semantic evaluation is unavailable."
    )
    rows = [r for r in view.display["evidence"] if (r["route"] == "HISTORICAL_CASE") == historical]
    if not rows:
        st.info("No saved evidence for this route.")
    for i, row in enumerate(rows):
        with st.expander(f"{row['route']} · {row['authority']} · {row['source_title']} · {i + 1}"):
            fields(st, {k: v for k, v in row.items() if k not in ("text", "rank")})
            st.text(row["text"])
            with st.expander("Technical provenance"):
                st.text("Saved rank: " + str(row["rank"]) + ". Retrieval rank is not truth.")
    st.info(
        "STRUCTURED_SANCTIONS_LOOKUP_REQUIRED: Current entity/address sanctions matching is outside this dashboard."
    )


def report_panel(st: Any, view: DashboardCaseView) -> None:
    """Review stored report fields only; no generation or new safety decision."""
    report = view.capability("report")
    if report.value is None:
        st.warning("REPORT UNAVAILABLE — LOCAL GENERATION PROVIDER RESOURCE BLOCKED")
        st.text("Phase17 Qwen3-1.7B real-context CUDA OOM. " + str(report.reason))
        st.info("Safety evaluation: N/A — NO REPORT. NO GENERATED REPORT AVAILABLE FOR THIS CASE.")
        return
    if view.fixture_only:
        st.warning("SYNTHETIC UI FIXTURE REPORT — NOT A REAL GENERATED REPORT")
    for name, value in report.value["content"].items():
        st.subheader(name.replace("_", " "))
        st.text(str(value))
    st.text("Citations: " + str(report.value["citations"]))
    st.text("Saved safety status: " + str(view.capability("report_safety").value))
    fields(st, report.value["provenance"])
