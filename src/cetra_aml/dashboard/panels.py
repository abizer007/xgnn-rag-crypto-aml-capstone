"""Capability-aware investigation panels over saved display projections only."""

from __future__ import annotations

import importlib
from collections import Counter
from typing import Any

from cetra_aml.dashboard.contracts import HISTORY_NOTICE, RISK_NOTICE, DashboardCaseView
from cetra_aml.dashboard.export import csv_records
from cetra_aml.dashboard.theme import badges, card, empty, friendly
from cetra_aml.dashboard.visuals import graph_figure, timeline_figure


def fields(st: Any, record: dict[str, Any]) -> None:
    """Readable saved-field table; null remains explicitly unavailable."""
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
    """Separate immutable score, calibration, uncertainty and frozen governance."""
    st.caption(RISK_NOTICE)
    risk = view.capability("risk")
    if risk.value is None:
        st.warning("NO CANONICAL SAVED PREDICTION FOR THIS INVESTIGATION LANE.")
        empty(
            st,
            "Model assessment unavailable",
            "Confidence unavailable. Review saved structural context, motifs and evidence instead.",
        )
        return
    value = risk.value
    if value.get("abstain"):
        st.warning("MODEL ABSTAINED — HUMAN REVIEW REQUIRED")
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Model assessment")
        probability = value.get("calibrated_probability")
        if probability is not None:
            st.progress(float(probability), text=f"Model-estimated task risk · {probability:.1%}")
        fields(
            st,
            {
                k: value.get(k)
                for k in (
                    "base_score",
                    "calibrated_probability",
                    "calibration_method",
                    "confidence",
                    "normalized_entropy",
                )
            },
        )
    with right:
        st.subheader("Governance · saved policy")
        fields(
            st,
            {
                k: value.get(k)
                for k in (
                    "alert_tier",
                    "frozen_threshold",
                    "frozen_budget",
                    "alert_budget_status",
                    "abstain",
                    "escalation_required",
                    "review_status",
                )
            },
        )
    with st.expander("What does this mean?"):
        st.text(
            "Probability is the saved estimate for this specific task, not a probability of guilt. Confidence and normalized entropy describe model uncertainty. Abstention requires human review. Threshold and review budget are frozen policy settings. Deprioritized does not mean cleared."
        )
    if value.get("reasons"):
        st.text("Saved governance reasons: " + str(value["reasons"]))


def table_explorer(st: Any, rows: list[dict[str, Any]], key: str) -> None:
    """Filter, select columns, paginate, and export a visible saved-data subset."""
    if not rows:
        empty(st, "No activity rows", "No event-level activity is saved in this package.")
        return
    columns = list(rows[0])
    search = st.text_input("Search saved activity", key=key + "search")
    selected = st.multiselect("Visible columns", columns, default=columns, key=key + "columns")
    order = st.selectbox("Sort activity by", columns, key=key + "sort")
    descending = st.checkbox("Descending", key=key + "descending")
    filtered = [r for r in rows if search.casefold() in str(r).casefold()]
    filtered.sort(key=lambda r: (r.get(order) is None, r.get(order, "")), reverse=descending)
    pages = max(1, (len(filtered) + 19) // 20)
    page = st.selectbox("Page", list(range(1, pages + 1)), key=key + "page")
    visible = [{k: r.get(k) for k in selected} for r in filtered[(page - 1) * 20 : page * 20]]
    st.caption(f"{len(filtered)} saved rows · page {page} of {pages}")
    if selected:
        st.dataframe(visible, hide_index=True, width="stretch")
        st.download_button(
            "Download visible activity CSV",
            csv_records(visible, selected),
            file_name="CETRA_AML_visible_activity.csv",
            mime="text/csv",
            key=key + "download",
        )


def structure_panel(st: Any, view: DashboardCaseView) -> None:
    """Inspect saved structure; never fall back to raw transactions."""
    c = view.capability("structure")
    st.subheader("Component Overview" if view.dataset == "elliptic2" else "Structural context")
    if c.value:
        fields(
            st, {k: v for k, v in c.value.get("content", {}).items() if k != "dashboard_display"}
        )
    else:
        empty(
            st,
            "Structural context unavailable",
            "No structural summary is attached to this package.",
        )
    transactions = view.capability("transactions")
    if transactions.value:
        table_explorer(st, transactions.value, "activity_" + view.package_hash)
    else:
        empty(
            st,
            "Transaction detail unavailable",
            "TRANSACTION DETAIL NOT AVAILABLE IN THIS PACKAGE. Saved summary fields remain available above.",
        )


def graph_panel(st: Any, view: DashboardCaseView) -> None:
    """Bounded deterministic graph, accessible selectors and saved-entity inspector."""
    cap = view.capability("graph")
    if not cap.value:
        st.info("GRAPH VIEW UNAVAILABLE FOR THIS CASE")
        empty(
            st,
            "No validated topology attached",
            {
                "ethereum": "Review saved TreeSHAP, account attributes and retrieved evidence. The account model does not require a displayed graph.",
                "elliptic2": "Component counts are available in Activity / Structure; nodes and edges are not materialized in this package.",
                "amlsim": "Review the synthetic structural summary and motif context. No saved topology is attached.",
            }[view.dataset],
        )
        return
    graph = cap.value
    st.caption(
        "VISUALIZATION_ONLY: deterministic circular layout; position is not scientific evidence. MOTIF FOOTPRINT is a saved structural indicator, not criminal proof. Source → target gives edge direction."
    )
    st.write(f"{len(graph['nodes'])} saved nodes · {len(graph['edges'])} saved edges")
    canvas, inspector = st.columns([3, 1])
    with inspector:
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
        neighborhood = st.checkbox(
            "One-hop neighborhood only", key="neighborhood_" + view.package_id
        )
        highlight = st.checkbox(
            "Highlight saved motif footprint", value=True, key="motif_" + view.package_id
        )
        st.subheader("Selection details")
        if node:
            fields(st, next(n for n in graph["nodes"] if n["id"] == node))
        if edge:
            selected = next(e for e in graph["edges"] if e["id"] == edge)
            fields(st, {**selected, "motif_footprint": edge in graph["highlight_edges"]})
            event = next(
                (e for e in view.capability("transactions").value or [] if e.get("id") == edge),
                None,
            )
            if event:
                fields(st, event)
        if not node and not edge:
            st.caption(
                "Select an entity or transfer to inspect saved fields. Missing role, timestamp or amount is unavailable."
            )
        st.caption(
            "Provenance: saved fixture display payload"
            if view.fixture_only
            else "Provenance: saved package display payload"
        )
    with canvas:
        display_graph = {**graph, "highlight_edges": graph["highlight_edges"] if highlight else []}
        with st.spinner("Building graph view…"):
            st.plotly_chart(
                graph_figure(display_graph, node, edge, neighborhood),
                width="stretch",
                config={"displaylogo": False, "scrollZoom": True},
            )
        st.caption(
            "Use autoscale to fit the view; double-click or Reset axes to reset. Node size indicates selection; amber edges indicate saved motif membership."
        )
    with st.expander("Accessible graph table"):
        st.dataframe(graph["edges"], hide_index=True)


def timeline_panel(st: Any, view: DashboardCaseView) -> None:
    """Saved individual events only; simulation units never become calendar dates."""
    cap = view.capability("timeline")
    if cap.value:
        st.plotly_chart(timeline_figure(cap.value), width="stretch", config={"displaylogo": False})
        st.dataframe(cap.value, hide_index=True)
    else:
        empty(
            st,
            "No event-level timeline",
            "EVENT-LEVEL TIMESTAMPS NOT AVAILABLE IN THIS PACKAGE. No timeline is inferred from summary statistics.",
        )
        summary = (view.capability("structure").value or {}).get("content", {})
        if "time_span_source_units" in summary:
            card(
                st,
                "Saved time range",
                summary["time_span_source_units"],
                "Source time units; individual event times unavailable",
            )


def explanation_panel(st: Any, view: DashboardCaseView, *, technical: bool = False) -> None:
    """Saved contribution bars, structural summaries and motif cards stay separate."""
    if view.dataset == "ethereum":
        st.warning(
            "FEATURE SEMANTICS UNVERIFIED. SHAP explains model contribution, not causality or criminal proof."
        )
        if technical:
            st.caption("SEMANTICS_UNVERIFIED")
    elif view.dataset == "elliptic2":
        st.caption("Native feature fields remain anonymous; no behavioral semantics are inferred.")
    else:
        st.warning("Synthetic structural indicator — not criminal proof.")
    unavailable = {}
    for name, cap in (view.capability("explanation").value or {}).items():
        if cap["value"] is None:
            unavailable[name] = cap["reason"]
            continue
        value = cap["value"]
        content = value.get("content", {})
        st.subheader(
            {
                "feature": "Feature attribution · model contributors",
                "structure": "Component structure",
                "motifs": "Motif context",
            }.get(name, friendly(name))
        )
        st.caption("Saved method: " + str(value.get("explanation_method", "Unavailable")))
        if name == "feature" and isinstance(content, dict) and content.get("features"):
            rows = sorted(content["features"], key=lambda r: abs(r["shap_value"]), reverse=True)
            display = st.radio(
                "Contributions",
                ["Top contributors", "All contributions"],
                horizontal=True,
                key="shap_" + view.package_hash,
            )
            shown = rows[:10] if display == "Top contributors" else rows
            go = importlib.import_module("plotly.graph_objects")
            fig = go.Figure(
                go.Bar(
                    x=[r["shap_value"] for r in shown],
                    y=[r["anonymous_feature_id"] for r in shown],
                    orientation="h",
                    text=[
                        "Positive"
                        if r["shap_value"] > 0
                        else "Negative"
                        if r["shap_value"] < 0
                        else "Zero"
                        for r in shown
                    ],
                    marker_color=["#397ca8" if r["shap_value"] >= 0 else "#bf772c" for r in shown],
                    hovertemplate="%{y}: %{x}<extra></extra>",
                )
            )
            fig.update_layout(
                xaxis_title="Saved SHAP contribution · sign is model direction",
                yaxis={"autorange": "reversed"},
                height=max(330, min(900, len(shown) * 23)),
                margin={"t": 15, "b": 40},
            )
            st.plotly_chart(fig, width="stretch", config={"displaylogo": False})
            with st.expander("All saved attribution values"):
                st.dataframe(rows, hide_index=True)
        elif name == "motifs" and isinstance(content, list):
            for motif in content:
                with st.container(border=True):
                    st.text(friendly(motif.get("motif_id", "Structural motif")))
                    fields(st, motif)
            st.caption(
                "Saved structural footprints only. No confirmed laundering path is inferred."
            )
        elif isinstance(content, dict):
            fields(st, {k: v for k, v in content.items() if k != "dashboard_display"})
        else:
            st.dataframe(content, hide_index=True)
        if technical:
            st.caption(
                "Provenance: " + str(value.get("artifact_fingerprint", "Unavailable in package"))
            )
    if unavailable:
        with st.expander("Unavailable capabilities"):
            for name, reason in unavailable.items():
                st.text(
                    friendly(name)
                    + ": "
                    + (str(reason) if technical else "No validated saved explanation attached")
                )


def evidence_panel(
    st: Any, view: DashboardCaseView, *, historical: bool = False, technical: bool = False
) -> None:
    """Faceted local candidates and literal passages; no new retrieval or remote links."""
    st.subheader("Historical Context Candidates" if historical else "Evidence workspace")
    st.caption(
        HISTORY_NOTICE
        if historical
        else "Retrieved evidence is candidate investigative context. Mechanical citation resolution does not establish semantic applicability. SEMANTIC SUPPORT NOT ASSESSED."
    )
    if historical:
        st.caption(
            "Not a confirmed match to the current case. Procedural status retains the source distinction between allegation, charge and conviction."
        )
    all_rows = view.display["evidence"]
    badges(
        st,
        [f"{friendly(k)}: {v} passages" for k, v in Counter(r["route"] for r in all_rows).items()],
    )
    rows = [r for r in all_rows if (r["route"] == "HISTORICAL_CASE") == historical]
    key = f"evidence_{view.package_hash}_{historical}_"
    with st.expander("Filter saved candidates"):
        for column, label in [
            ("authority", "Authority"),
            ("jurisdiction", "Jurisdiction"),
            ("route", "Evidence route"),
            ("procedural_status", "Procedural status"),
            ("publication_date", "Publication year"),
        ]:
            values = sorted(
                {
                    str(r[column])[:4] if column == "publication_date" else str(r[column])
                    for r in rows
                }
            )
            choice = st.selectbox(label, ["All", *values], key=key + column)
            if choice != "All":
                rows = [
                    r
                    for r in rows
                    if (str(r[column])[:4] if column == "publication_date" else str(r[column]))
                    == choice
                ]
    if not rows:
        empty(
            st,
            "No saved candidates match",
            "Adjust the evidence filters. No retrieval is performed by this console.",
        )
    for i, row in enumerate(rows):
        with st.container(border=True):
            st.text(str(row["source_title"]))
            badges(
                st,
                [str(row["authority"]), friendly(row["route"]), friendly(row["procedural_status"])],
            )
            st.caption(
                f"{row['jurisdiction']} · {row['publication_date']} · Pages {row['pdf_pages']} · Section {row['section']}"
            )
            st.text(str(row["text"])[:380] + ("…" if len(str(row["text"])) > 380 else ""))
            with st.expander(f"Full excerpt & citation · {i + 1}"):
                st.text(row["text"])
                st.text("Citation: " + str(row["reference_id"]))
                st.text("Source lineage: " + str(row["citation_lineage"]))
                st.text("Procedural status: " + str(row["procedural_status"]))
                if technical:
                    fields(st, {k: v for k, v in row.items() if k not in ("text", "rank")})
                    st.text("Saved rank: " + str(row["rank"]) + ". Retrieval rank is not truth.")
    st.info(
        "Current entity/address sanctions matching requires a separate structured lookup; it is unavailable in this console."
    )


def report_panel(st: Any, view: DashboardCaseView, *, technical: bool = False) -> None:
    """Intentional blocked state or explicitly fictional saved-report demonstration."""
    report = view.capability("report")
    st.subheader("Investigation Report")
    if report.value is None:
        st.warning("REPORT UNAVAILABLE — LOCAL GENERATION PROVIDER RESOURCE BLOCKED")
        empty(
            st,
            "Generation unavailable",
            "Local report generation is unavailable in the current runtime configuration. No generated report is available for this case.",
        )
        st.caption("Safety evaluation: N/A — NO REPORT. No report quality claim can be made.")
        st.info(
            "Available now: model assessment where supported, explanation evidence, authoritative source candidates, provenance and the exportable investigation package projection."
        )
        if technical:
            st.code(str(report.reason), language="text")
        return
    if view.fixture_only:
        st.warning("SYNTHETIC UI FIXTURE REPORT — NOT A REAL GENERATED REPORT")
    for name, value in report.value["content"].items():
        st.subheader(name.replace("_", " "))
        st.text(str(value))
    st.text("Citations: " + str(report.value["citations"]))
    st.text("Saved safety status: " + str(view.capability("report_safety").value))
    if technical:
        fields(st, report.value["provenance"])
