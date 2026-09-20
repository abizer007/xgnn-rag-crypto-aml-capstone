"""Local investigator console; scientific inputs are read-only and checksum-bound."""

from __future__ import annotations

import importlib
import json
import os
from pathlib import Path
from typing import Any

from cetra_aml.dashboard import VERSION
from cetra_aml.dashboard.contracts import BANNER, PANELS, DashboardCaseView
from cetra_aml.dashboard.export import export_json, export_markdown
from cetra_aml.dashboard.feedback import (
    FEEDBACK_TYPES,
    REVIEW_STATES,
    append_event,
    history,
    review_state,
)
from cetra_aml.dashboard.fixtures import fixture_package
from cetra_aml.dashboard.loader import ValidationError, load_cases, source_metadata
from cetra_aml.dashboard.panels import (
    evidence_panel,
    explanation_panel,
    fields,
    graph_panel,
    report_panel,
    risk_panel,
    structure_panel,
    timeline_panel,
)
from cetra_aml.dashboard.view_models import build_view, filter_cases
from cetra_aml.knowledge.provenance import ROOT


def feedback_panel(st: Any, root: Path, view: DashboardCaseView) -> None:
    """Capture pseudonymous workflow feedback and resume separately persisted review state."""
    st.caption(
        "ANALYST NOTE — NOT MODEL EVIDENCE. Workflow feedback is not ground truth, a training label, or a Phase16 relevance judgment. Do not enter private identifiers."
    )
    current = review_state(root, view)
    state = st.selectbox(
        "Local review state",
        REVIEW_STATES,
        index=REVIEW_STATES.index(current),
        key="review_" + view.package_id,
    )
    if st.button("Save review state"):
        append_event(root, view, "REVIEW_STATE_CHANGED", panel="Feedback", workflow_action=state)
        st.success("Local workflow state saved.")
    with st.form("feedback_" + view.package_id, clear_on_submit=True):
        kind = st.selectbox("Feedback type", FEEDBACK_TYPES)
        panel = st.selectbox("Panel", PANELS)
        rating = st.selectbox("Clarity rating (optional)", [None, 1, 2, 3, 4, 5])
        pseudonym = st.text_input("Analyst pseudonym (optional)", max_chars=80)
        comment = st.text_area("Analyst note — not model evidence", max_chars=4000)
        submitted = st.form_submit_button("Submit workflow feedback")
    if submitted:
        append_event(
            root,
            view,
            "FEEDBACK_SUBMITTED",
            panel=panel,
            feedback_type=kind,
            rating=rating,
            comment=comment,
            analyst_pseudonym=pseudonym,
            workflow_action=state,
        )
        st.success("Workflow feedback saved locally. Scientific evidence unchanged.")
    records = [
        e
        for e in history(root, view)
        if e["event_type"] in ("FEEDBACK_SUBMITTED", "REVIEW_STATE_CHANGED")
    ]
    if records:
        st.dataframe(
            [
                {
                    k: e[k]
                    for k in (
                        "timestamp",
                        "event_type",
                        "feedback_type",
                        "comment",
                        "workflow_action",
                    )
                }
                for e in records
            ],
            hide_index=True,
        )
    else:
        st.info("No human review feedback has been recorded.")


def main() -> None:
    """Run the local-only app with explicit fixture mode and fail-closed package startup."""
    st = importlib.import_module("streamlit")
    st.set_page_config(
        page_title="CETRA-AML Investigation Console",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.warning(BANNER)
    root = Path(os.environ.get("CETRA_DASHBOARD_ROOT", str(ROOT))).resolve()
    fixture = os.environ.get("CETRA_DASHBOARD_FIXTURE") == "1"
    st.title("CETRA-AML Investigation Console")
    st.caption(VERSION + " · Phase19 package schema 1.0.0 · PROVISIONAL_PENDING_PHASE16")
    if fixture:
        st.warning("DEMO FIXTURE — NOT REAL CASE DATA. SYNTHETIC UI FIXTURE.")
    try:
        if fixture:
            views = [build_view(fixture_package(d)) for d in ("ethereum", "elliptic2", "amlsim")]
            errors: tuple[tuple[str, str], ...] = ()
        else:
            data_root = (
                Path(os.environ["CETRA_DASHBOARD_DATA_ROOT"])
                if "CETRA_DASHBOARD_DATA_ROOT" in os.environ
                else None
            )
            loaded = load_cases(root, data_root, strict=False)
            sources = source_metadata(root)
            views = [build_view(json.loads(p), sources) for p in loaded.packages]
            errors = loaded.errors
    except (ValueError, OSError, KeyError, ValidationError) as exc:
        st.error("STARTUP VALIDATION FAILED — local packages/configuration unavailable or invalid.")
        st.text(type(exc).__name__)
        return
    for case, error in errors:
        st.error(case + ": " + error)
    with st.sidebar:
        st.header("Case queue")
        dataset = st.selectbox("Dataset", ["All", "ethereum", "elliptic2", "amlsim"])
        search = st.text_input("Search pseudonymous case ID")
        governance = st.selectbox(
            "Governance",
            [
                "All",
                *sorted(
                    {
                        (v.capability("risk").value or {}).get("alert_tier", "UNAVAILABLE")
                        or "UNAVAILABLE"
                        for v in views
                    }
                ),
            ],
        )
        pipeline = st.selectbox(
            "Pipeline status", ["All", *sorted({v.pipeline_status for v in views})]
        )
        capability = st.selectbox(
            "Supported capability",
            ["All", "risk", "structure", "motifs", "graph", "timeline", "report"],
        )
        review_filter = st.selectbox("Workflow review filter", ["All", *REVIEW_STATES])
        selected = filter_cases(views, dataset, search, governance, pipeline, capability)
        if review_filter != "All":
            selected = [v for v in selected if review_state(root, v) == review_filter]
        st.write(f"{len(selected)} of {len(views)} valid cases")
        st.caption("Sorted by dataset, then case ID. NOT_CROSS_DATASET_COMPARABLE.")
        st.caption(
            "Phase16: HUMAN_JUDGMENTS_REQUIRED. Phase17: PROVIDER_RESOURCE_BLOCKED. Phase18: REAL_REPORTS_PENDING. Scientific system ready: false."
        )
    if not selected:
        st.info("No valid cases match these filters.")
        return
    ids = [v.case_id for v in selected]
    if st.session_state.get("case_selector") not in ids:
        st.session_state["case_selector"] = ids[0]

    def move(delta: int) -> None:
        index = ids.index(st.session_state["case_selector"])
        st.session_state["case_selector"] = ids[(index + delta) % len(ids)]

    col1, col2, col3 = st.columns([1, 6, 1])
    col1.button("Previous case", on_click=move, args=(-1,))
    col3.button("Next case", on_click=move, args=(1,))
    case_id = col2.selectbox("Case", ids, key="case_selector")
    view = next(v for v in selected if v.case_id == case_id)
    if st.session_state.get("opened_hash") != view.package_hash:
        append_event(root, view, "CASE_OPENED")
        st.session_state["opened_hash"] = view.package_hash
    st.subheader(f"{view.dataset.upper()} · {view.target_unit}")
    st.text(view.case_id + " | " + view.pipeline_status + " | PACKAGE INTEGRITY VERIFIED")
    if view.dataset == "amlsim":
        st.warning("SYNTHETIC CASE — MOTIFS ARE STRUCTURAL INDICATORS, NOT CRIMINAL PROOF.")
    with st.expander("Queue table"):
        st.dataframe(
            [
                {
                    "Case": v.case_id,
                    "Dataset": v.dataset,
                    "Target": v.target_unit,
                    "Governance": (v.capability("risk").value or {}).get(
                        "alert_tier", "UNAVAILABLE"
                    ),
                    "Confidence": str(
                        (v.capability("risk").value or {}).get("confidence", "UNAVAILABLE")
                    ),
                    "Abstention": str(
                        (v.capability("risk").value or {}).get("abstain", "UNAVAILABLE")
                    ),
                    "Pipeline": v.pipeline_status,
                    "Report": v.capability("report").status,
                    "Graph": v.capability("graph").status,
                }
                for v in selected
            ],
            hide_index=True,
        )
    # Radio navigation preserves the active panel in session state and is keyboard usable.
    panel = st.radio("Investigation panel", PANELS, horizontal=True, key="panel_selector")
    if panel == "Overview":
        risk = view.capability("risk").value or {}
        columns = st.columns(3)
        columns[0].metric("Saved governance", str(risk.get("alert_tier", "UNAVAILABLE")))
        columns[1].metric(
            "Report",
            "AVAILABLE (FIXTURE)"
            if view.fixture_only and view.capability("report").value
            else "UNAVAILABLE"
            if not view.capability("report").value
            else "AVAILABLE",
        )
        columns[2].metric("Local workflow", review_state(root, view))
        st.caption(
            "Review saved risk and governance, inspect explanation and evidence, record workflow feedback, then export. Deprioritized does not mean cleared."
        )
        fields(
            st,
            {
                k: view.capability(k).status
                + " · "
                + str(view.capability(k).reason or "Saved evidence")
                for k in (
                    "risk",
                    "graph",
                    "transactions",
                    "timeline",
                    "explanation",
                    "motifs",
                    "report",
                    "report_safety",
                )
            },
        )
        st.text("Limitations: " + "; ".join(view.display["limitations"]))
    elif panel == "Graph":
        graph_panel(st, view)
    elif panel == "Transactions / Structure":
        structure_panel(st, view)
    elif panel == "Timeline":
        timeline_panel(st, view)
    elif panel == "Risk & Confidence":
        risk_panel(st, view)
    elif panel == "Explanation":
        explanation_panel(st, view)
    elif panel in ("Evidence", "Historical Cases"):
        evidence_panel(st, view, historical=panel == "Historical Cases")
        if st.session_state.get("evidence_opened") != (view.package_hash, panel):
            append_event(root, view, "EVIDENCE_EXPANDED", panel=panel)
            st.session_state["evidence_opened"] = (view.package_hash, panel)
    elif panel == "Report":
        report_panel(st, view)
    elif panel == "Provenance / Audit":
        fields(
            st,
            {
                "package_id": view.package_id,
                "package_sha256": view.package_hash,
                **view.display["provenance"],
            },
        )
        st.text(
            "Investigation Context: saved. Report Generation: "
            + view.capability("report").status
            + ". Safety Evaluation: "
            + view.capability("report_safety").status
            + ". Package: "
            + view.pipeline_status
        )
        st.caption(
            "UI activity is local operational metadata, separate from the Phase19 scientific audit. Source artifacts are not opened from this panel."
        )
    elif panel == "Feedback":
        feedback_panel(st, root, view)
    st.divider()
    if st.button("Prepare local export"):
        st.session_state["export"] = (view.package_hash, export_json(view), export_markdown(view))
        append_event(root, view, "EXPORT_CREATED", panel=panel)
    prepared = st.session_state.get("export")
    if prepared and prepared[0] == view.package_hash:
        st.caption(
            "Approved package projection; local paths redacted. Original package fingerprint retained as provenance."
        )
        st.download_button(
            "Download package projection JSON",
            prepared[1],
            file_name=view.case_id + "-projection.json",
            mime="application/json",
        )
        st.download_button(
            "Download case summary Markdown",
            prepared[2],
            file_name=view.case_id + "-summary.md",
            mime="text/markdown",
        )


if __name__ == "__main__":
    main()
