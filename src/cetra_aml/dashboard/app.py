"""Local investigator workspace over immutable, checksum-bound scientific evidence."""

from __future__ import annotations

import importlib
import os
from collections import Counter
from pathlib import Path
from typing import Any

from cetra_aml.dashboard.cache import load_views
from cetra_aml.dashboard.contracts import BANNER, PANELS, RISK_NOTICE, DashboardCaseView
from cetra_aml.dashboard.export import evidence_csv, export_json, export_markdown, notes_json
from cetra_aml.dashboard.feedback import (
    FEEDBACK_TYPES,
    REVIEW_STATES,
    append_event,
    history,
    review_state,
)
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
from cetra_aml.dashboard.phase25d import phase25d_status
from cetra_aml.dashboard.settings import publication_status, ui_settings
from cetra_aml.dashboard.theme import (
    apply_theme,
    badges,
    card,
    empty,
    error_state,
    escape,
    friendly,
)
from cetra_aml.dashboard.view_models import case_aliases, filter_cases
from cetra_aml.knowledge.provenance import ROOT

PANEL_LABELS = {
    "Transactions / Structure": "Activity / Structure",
    "Risk & Confidence": "Risk",
    "Historical Cases": "Historical Context",
    "Provenance / Audit": "Audit",
    "Feedback": "Review & Notes",
}


def activity(
    st: Any, root: Path, view: DashboardCaseView, event: str, panel: str = "Overview"
) -> None:
    """Optional telemetry is best-effort and attempted once per case/event/session."""
    if not st.session_state.get("operational_event_logging", True):
        return
    key = f"activity:{view.package_hash}:{event}:{panel}"
    if st.session_state.get(key):
        return
    st.session_state[key] = True
    try:
        append_event(root, view, event, panel=panel)
    except Exception as exc:
        error_state(
            st,
            "Unable to save local activity event.",
            "Case evidence remains available. Check local storage in Diagnostics.",
            exc,
            debug=bool(
                st.session_state.get("debug", False)
                and not st.session_state.get("presentation", False)
            ),
        )


def save(st: Any, root: Path, view: DashboardCaseView, event: str, **kwargs: Any) -> bool:
    """Explicit saves report success only after a validated atomic write completes."""
    try:
        append_event(root, view, event, **kwargs)
    except Exception as exc:
        error_state(
            st,
            "Feedback could not be saved locally.",
            "Case remains open. Your input is retained; check local storage and retry.",
            exc,
            debug=bool(
                st.session_state.get("debug", False)
                and not st.session_state.get("presentation", False)
            ),
        )
        return False
    return True


def feedback_panel(st: Any, root: Path, view: DashboardCaseView) -> None:
    """Case-scoped feedback, versioned notes, and independent local review workflow."""
    st.caption(
        "ANALYST NOTE — NOT MODEL EVIDENCE. Workflow feedback is not ground truth, a training label, or a Phase16 relevance judgment. Do not enter private identifiers."
    )
    key = view.package_hash
    try:
        current = review_state(root, view)
        records = history(root, view)
    except Exception as exc:
        error_state(
            st,
            "Local workflow history unavailable.",
            "Existing records were not changed. Restore valid local records before resuming review.",
            exc,
            debug=bool(
                st.session_state.get("debug", False)
                and not st.session_state.get("presentation", False)
            ),
        )
        return
    state = st.selectbox(
        "Local review state",
        REVIEW_STATES,
        index=REVIEW_STATES.index(current),
        format_func=friendly,
        key="review_" + key,
    )
    if st.button("Save review state", key="save_review_" + key):
        if save(st, root, view, "REVIEW_STATE_CHANGED", panel="Feedback", workflow_action=state):
            st.success("Local workflow state saved.")
    with st.form("feedback_" + key):
        kind = st.selectbox(
            "Feedback type", FEEDBACK_TYPES, format_func=friendly, key="kind_" + key
        )
        panel = st.selectbox(
            "Panel",
            PANELS,
            format_func=lambda p: PANEL_LABELS.get(p, p),
            key="feedback_panel_" + key,
        )
        rating = st.selectbox(
            "Clarity rating (optional)", [None, 1, 2, 3, 4, 5], key="rating_" + key
        )
        pseudonym = st.text_input(
            "Analyst pseudonym (optional)", max_chars=80, key="analyst_" + key
        )
        comment = st.text_area(
            "Analyst note — not model evidence", max_chars=4000, key="feedback_text_" + key
        )
        submitted = st.form_submit_button("Submit workflow feedback")
    if submitted and save(
        st,
        root,
        view,
        "FEEDBACK_SUBMITTED",
        panel=panel,
        feedback_type=kind,
        rating=rating,
        comment=comment,
        analyst_pseudonym=pseudonym,
        workflow_action=state,
    ):
        st.success("Workflow feedback saved locally. Scientific evidence unchanged.")
    with st.expander("Add analyst note"):
        with st.form("note_" + key):
            category = st.selectbox(
                "Note category",
                [
                    "Observation",
                    "Follow-up",
                    "Evidence question",
                    "Data quality",
                    "Escalation note",
                    "Other",
                ],
                key="category_" + key,
            )
            author = st.text_input(
                "Note author (optional pseudonym)", max_chars=80, key="note_author_" + key
            )
            note = st.text_area("Observation or follow-up", max_chars=4000, key="note_text_" + key)
            submit_note = st.form_submit_button("Save analyst note")
        if (
            submit_note
            and note.strip()
            and save(
                st,
                root,
                view,
                "ANALYST_NOTE_SUBMITTED",
                panel="Feedback",
                comment=note,
                analyst_pseudonym=author,
                note_category=category,
                workflow_action=state,
            )
        ):
            st.success("Analyst note saved locally — not model evidence.")
    records = history(root, view)
    records = [
        r
        for r in records
        if r["event_type"]
        in ("FEEDBACK_SUBMITTED", "REVIEW_STATE_CHANGED", "ANALYST_NOTE_SUBMITTED")
    ]
    if records:
        st.dataframe(
            [
                {
                    k: r.get(k)
                    for k in (
                        "timestamp",
                        "event_type",
                        "note_category",
                        "comment",
                        "workflow_action",
                    )
                }
                for r in records
            ],
            hide_index=True,
        )
    else:
        empty(
            st,
            "No analyst notes yet",
            "Record observations and review state separately from model evidence.",
        )


def summary(st: Any, view: DashboardCaseView) -> None:
    """Display saved assessment and capability counts without inferred risk categories."""
    risk = view.capability("risk").value or {}
    cols = st.columns(6)
    probability = risk.get("calibrated_probability")
    values = [
        (
            "Model task risk",
            f"{probability:.1%}" if probability is not None else None,
            "Saved calibrated probability",
        ),
        ("Confidence", risk.get("confidence"), "Saved confidence; not legal certainty"),
        ("Governance", risk.get("alert_tier"), "Frozen policy · human review required"),
        ("Abstention", risk.get("abstain"), "Saved review requirement"),
        (
            "Evidence passages",
            len(view.display["evidence"]),
            "Candidate context, not validated support",
        ),
        (
            "Generated report",
            "Fixture only"
            if view.fixture_only and view.capability("report").value
            else "Available"
            if view.capability("report").value
            else "Unavailable",
            "Saved content only",
        ),
    ]
    for col, (title, value, detail) in zip(cols, values, strict=True):
        card(col, title, value, detail)


def overview(st: Any, view: DashboardCaseView, state: str) -> None:
    """Deterministic investigation snapshot and dataset-specific available routes."""
    st.subheader("Investigation Snapshot")
    descriptions = {
        "ethereum": "Account-level model assessment, saved TreeSHAP contributions, and retrieved evidence. Feature semantics are unverified; no validated graph topology is attached.",
        "elliptic2": "Component-level model assessment and saved structural context. Native fields remain anonymous; component counts do not establish graph topology.",
        "amlsim": "Synthetic structural investigation with saved motif context. No canonical saved prediction is available for this lane. Motifs are structural indicators, not criminal proof.",
    }
    card(st, "Case type", friendly(view.target_unit), descriptions[view.dataset])
    st.caption(
        "Included in the frozen investigation package set. Selection does not establish wrongdoing. Deprioritized does not mean cleared."
    )
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Available investigation evidence")
        fields(
            st,
            {
                friendly(k): "Available" if view.capability(k).value is not None else "Unavailable"
                for k in (
                    "risk",
                    "structure",
                    "explanation",
                    "motifs",
                    "graph",
                    "timeline",
                    "report",
                    "report_safety",
                )
            },
        )
    with right:
        card(st, "Local review state", state, "Analyst workflow, separate from model governance")
        st.info(
            "Review assessment → inspect explanation → examine evidence → record notes → export."
        )
        st.caption(RISK_NOTICE)
    with st.expander("Important limitations", expanded=True):
        for limitation in view.display["limitations"]:
            st.text(friendly(limitation))


def audit_panel(st: Any, view: DashboardCaseView, technical: bool) -> None:
    """Show exact saved stage availability; never infer completed stages from sequence."""
    st.subheader("Pipeline & provenance")
    stages = {
        "prediction": "Detection",
        "governance": "Governance",
        "explanation": "Explanation",
        "query_alignment": "Query",
        "retrieval": "Retrieval",
        "investigation_context": "Context",
        "report": "Report",
        "report_safety": "Safety",
    }
    parts = ['<div class="console-step">Artifact<small>✓ Verified</small></div>']
    for key, label in stages.items():
        status = view.display["pipeline"][key]["status"]
        symbol = "✓" if status == "SUPPORTED" else "!" if "BLOCKED" in status else "○"
        parts.append(
            f'<div class="console-step">{escape(label)}<small>{symbol} {escape(friendly(status))}</small></div>'
        )
    parts.append(
        f'<div class="console-step">Package<small>{escape(friendly(view.pipeline_status))}</small></div>'
    )
    st.markdown('<div class="console-flow">' + "".join(parts) + "</div>", unsafe_allow_html=True)
    st.caption(
        "Saved stage availability. A valid partial package does not imply a generated report or completed semantic evaluation."
    )
    if technical:
        fields(
            st,
            {
                "package_id": view.package_id,
                "package_sha256": view.package_hash,
                "case_id": view.case_id,
                **view.display["provenance"],
            },
        )
        with st.expander("View package JSON (approved projection)"):
            st.json(view.display)
    else:
        empty(
            st,
            "Package integrity verified",
            "Enable Technical / Provenance Mode for fingerprints, exact states and the read-only approved package projection.",
        )


def export_panel(st: Any, root: Path, view: DashboardCaseView, alias: str) -> None:
    """Prepare only approved exports; failure cannot close the investigation."""
    with st.expander("Export Case"):
        if st.button("Prepare local export"):
            try:
                records = history(root, view)
                st.session_state["export"] = (
                    view.package_hash,
                    export_json(view),
                    export_markdown(view),
                )
                st.session_state["export_extras"] = (evidence_csv(view), notes_json(view, records))
                activity(st, root, view, "EXPORT_CREATED")
            except Exception as exc:
                st.session_state.pop("export", None)
                error_state(
                    st,
                    "Export unavailable.",
                    "Case evidence remains open. Resolve local record errors and retry.",
                    exc,
                    debug=bool(
                        st.session_state.get("debug", False)
                        and not st.session_state.get("presentation", False)
                    ),
                )
        prepared = st.session_state.get("export")
        if prepared and prepared[0] == view.package_hash:
            st.caption(
                "Approved package projection; local paths redacted. Original package fingerprint retained as provenance. Analyst notes are separate from scientific evidence."
            )
            prefix = "CETRA_AML_" + alias.replace("-", "_")
            for label, data, suffix, mime in [
                (
                    "Download package projection JSON",
                    prepared[1],
                    "package.json",
                    "application/json",
                ),
                ("Download case summary Markdown", prepared[2], "case_summary.md", "text/markdown"),
                (
                    "Download evidence summary CSV",
                    st.session_state["export_extras"][0],
                    "evidence.csv",
                    "text/csv",
                ),
                (
                    "Download analyst notes JSON",
                    st.session_state["export_extras"][1],
                    "analyst_notes.json",
                    "application/json",
                ),
            ]:
                st.download_button(label, data, file_name=prefix + "_" + suffix, mime=mime)


def main() -> None:
    """Render local investigator navigation with default-safe failure boundaries."""
    st = importlib.import_module("streamlit")
    root = Path(os.environ.get("CETRA_DASHBOARD_ROOT", str(ROOT))).resolve()
    try:
        settings = ui_settings(root)
    except Exception as exc:
        st.set_page_config(page_title="CETRA-AML", layout="wide")
        error_state(
            st,
            "Console configuration unavailable.",
            "Restore the versioned presentation settings.",
            exc,
        )
        return
    st.session_state["operational_event_logging"] = settings["operational_event_logging"]
    st.set_page_config(
        page_title=settings["page_title"],
        layout="wide",
        initial_sidebar_state="expanded",
    )
    root = Path(os.environ.get("CETRA_DASHBOARD_ROOT", str(ROOT))).resolve()
    fixture = os.environ.get("CETRA_DASHBOARD_FIXTURE") == "1"
    with st.sidebar:
        st.subheader("WORKSPACE")
        workspace = st.radio(
            "Workspace", ["Home", "Case workspace"], horizontal=True, key="workspace"
        )
        presentation = st.toggle(
            "Presentation Mode", key="presentation", value=settings["presentation_mode_default"]
        )
        technical = st.toggle(
            "Technical / Provenance Mode",
            key="technical",
            disabled=presentation,
            value=settings["technical_mode_default"],
        )
        technical = bool(technical and not presentation)
        with st.expander("SYSTEM"):
            st.toggle(
                "Debug / Diagnostics",
                key="debug",
                disabled=presentation,
                value=settings["debug_mode_default"],
            )
            st.caption("Local-only · no external API · frozen scientific evidence")
    if presentation:
        technical = False
    apply_theme(st, presentation)
    st.markdown(
        '<div class="console-header"><div class="console-brand">CETRA-AML</div><div class="console-subtitle">Cryptocurrency AML<br><strong>Investigation Console</strong></div></div>',
        unsafe_allow_html=True,
    )
    badges(
        st,
        [
            "Research prototype",
            "Human review required",
            "Provisional retrieval",
            "Real reports unavailable",
        ],
    )
    if fixture:
        st.warning("DEMO FIXTURE — SYNTHETIC UI DATA. NOT REAL CASE DATA.")
    else:
        st.caption("LOCAL INVESTIGATION PACKAGES")
    st.caption(BANNER)
    try:
        with st.spinner("Loading investigation packages…"):
            data_root = (
                Path(os.environ["CETRA_DASHBOARD_DATA_ROOT"])
                if "CETRA_DASHBOARD_DATA_ROOT" in os.environ
                else None
            )
            loaded, errors = load_views(root, data_root, fixture=fixture)
            views = list(loaded)
    except Exception as exc:
        error_state(
            st,
            "Scientific artifact validation failed.",
            "Local configuration or evidence is invalid. Restore checksum-matched artifacts; no evidence fallback is used.",
            exc,
            debug=bool(st.session_state.get("debug") and not presentation),
        )
        return
    for case, _ in errors:
        st.error(
            "Case artifact validation failed: "
            + case
            + ". Quarantined; other verified cases remain available."
        )
    aliases = case_aliases(views)
    st.markdown(
        f'<div class="console-strip">{len(views)} verified packages &nbsp; · &nbsp; {len({v.dataset for v in views})} datasets &nbsp; · &nbsp; Local-only &nbsp; · &nbsp; No external API &nbsp; · &nbsp; Report generator unavailable</div>',
        unsafe_allow_html=True,
    )
    states = {}
    try:
        states = {v.case_id: review_state(root, v) for v in views}
    except Exception as exc:
        error_state(
            st,
            "Local workflow history unavailable.",
            "Review states are unknown; scientific evidence remains available.",
            exc,
            debug=bool(st.session_state.get("debug") and not presentation),
        )
    with st.sidebar:
        st.subheader("CASE QUEUE")
        search = st.text_input(
            "Search pseudonymous case ID",
            key="filter_search",
            help="Search case alias, canonical pseudonymous ID, or dataset.",
        )
        dataset = st.selectbox(
            "Dataset", ["All", "ethereum", "elliptic2", "amlsim"], key="filter_dataset"
        )
        with st.expander("FILTERS", expanded=not presentation):
            governance = st.selectbox(
                "Governance",
                [
                    "All",
                    *sorted(
                        {
                            (v.capability("risk").value or {}).get("alert_tier") or "UNAVAILABLE"
                            for v in views
                        }
                    ),
                ],
                key="filter_governance",
                format_func=friendly,
            )
            pipeline = st.selectbox(
                "Pipeline status",
                ["All", *sorted({v.pipeline_status for v in views})],
                key="filter_pipeline",
                format_func=friendly,
            )
            capability = st.selectbox(
                "Supported capability",
                ["All", "risk", "structure", "motifs", "graph", "timeline", "report"],
                key="filter_capability",
                format_func=friendly,
            )
            review_filter = st.selectbox(
                "Workflow review filter",
                ["All", *REVIEW_STATES],
                key="filter_review",
                format_func=friendly,
            )

            def clear() -> None:
                for name in ("dataset", "governance", "pipeline", "capability", "review"):
                    st.session_state["filter_" + name] = "All"
                st.session_state["filter_search"] = ""

            st.button("Clear all filters", on_click=clear)
        selected = filter_cases(views, dataset, search, governance, pipeline, capability)
        if review_filter != "All":
            selected = [v for v in selected if states.get(v.case_id) == review_filter]
        st.caption(f"{len(selected)} of {len(views)} valid cases")
        with st.expander("Investigator Guide"):
            st.text(
                "Risk: model estimate for one task, not guilt. Calibration: saved probability adjustment. Confidence and entropy: model uncertainty. Abstention: human review required. SHAP: contribution, not causality. Motif: structure, not criminal proof. Historical candidates: context, not matches. Citation lineage: source identity, not semantic applicability. Review state: local analyst workflow. PR-AUC: precision-recall performance; no new metric is calculated here."
            )
    active = [
        f"{name}: {friendly(value)}"
        for name, value in [
            ("Dataset", dataset),
            ("Governance", governance),
            ("Pipeline", pipeline),
            ("Capability", capability),
            ("Review", review_filter),
        ]
        if value != "All"
    ]
    if active:
        badges(st, active)
    st.caption(
        "Probabilities are NOT_CROSS_DATASET_COMPARABLE. Queue sorted by dataset and case ID; no global probability ranking."
    )
    if not selected:
        empty(st, "No cases match", "Clear or adjust filters to restore the investigation queue.")
        return
    ids = [v.case_id for v in selected]
    if st.session_state.get("case_selector") not in ids:
        st.session_state["case_selector"] = ids[0]
    if workspace == "Home":
        counts = Counter(v.dataset for v in views)
        for col, (name, count) in zip(st.columns(3), sorted(counts.items()), strict=True):
            card(
                col,
                name,
                count,
                "Verified local packages" if not fixture else "Synthetic UI fixture",
            )
        st.subheader("Review queue")
        st.caption("Select a row to open the case workspace. No global risk ranking.")
        badges(st, [f"{friendly(k)}: {n}" for k, n in Counter(states.values()).items()])
        with st.expander("Publication & final audit status"):
            try:
                for stage, record in publication_status(root, settings).items():
                    st.caption(stage + " · saved status")
                    fields(st, record)
            except Exception as exc:
                error_state(
                    st,
                    "Publication status validation failed.",
                    "Case packages remain independently verified.",
                    exc,
                    debug=technical,
                )
        with st.expander("Phase 25D scientific status"):
            phase25d = phase25d_status(root)
            st.caption("Exploratory development/validation evidence; not locked-test evidence.")
            fields(st, phase25d)
    rows = [
        {
            "Case": aliases[v.case_id],
            "Dataset": v.dataset,
            "Governance": friendly((v.capability("risk").value or {}).get("alert_tier")),
            "Confidence": friendly((v.capability("risk").value or {}).get("confidence")),
            "Abstention": friendly((v.capability("risk").value or {}).get("abstain")),
            "Pipeline": friendly(v.pipeline_status),
            "Report": "Fixture"
            if v.fixture_only and v.capability("report").value
            else "Unavailable"
            if not v.capability("report").value
            else "Available",
            "Review state": friendly(states.get(v.case_id)),
        }
        for v in selected
    ]

    def select_row() -> None:
        event = st.session_state.get("queue_table", {})
        indices = event.get("selection", {}).get("rows", [])
        if indices and indices[0] < len(ids):
            st.session_state["case_selector"] = ids[indices[0]]
            # Workspace radio is intentionally keyed for callback navigation.
            st.session_state["workspace"] = "Case workspace"

    st.dataframe(
        rows,
        hide_index=True,
        height=235 if workspace == "Case workspace" else 350,
        width="stretch",
        selection_mode="single-row",
        on_select=select_row,
        key="queue_table",
    )
    if workspace == "Home":
        st.info(
            "Select a queue row or choose Case workspace to begin. Retrieval relevance evaluation is pending. Real report generation is blocked."
        )
        return

    def move(delta: int) -> None:
        st.session_state["case_selector"] = ids[
            (ids.index(st.session_state["case_selector"]) + delta) % len(ids)
        ]

    prev, picker, nxt = st.columns([1, 5, 1])
    prev.button("Previous case", on_click=move, args=(-1,))
    nxt.button("Next case", on_click=move, args=(1,))
    case_id = picker.selectbox(
        "Case", ids, key="case_selector", format_func=lambda c: "Case " + aliases[c]
    )
    view = next(v for v in selected if v.case_id == case_id)
    activity(st, root, view, "CASE_OPENED")
    st.subheader(f"Case {aliases[case_id]} · {view.dataset.title()}")
    st.caption(
        f"{friendly(view.target_unit)} · {ids.index(case_id) + 1} / {len(ids)} filtered cases"
    )
    badges(st, ["Package verified", friendly(states.get(case_id)), friendly(view.pipeline_status)])
    if technical:
        st.text(view.case_id)
    if view.dataset == "amlsim":
        st.warning("SYNTHETIC CASE — MOTIFS ARE STRUCTURAL INDICATORS, NOT CRIMINAL PROOF.")
    summary(st, view)
    panel = st.radio(
        "Investigation panel",
        PANELS,
        horizontal=True,
        key="panel_selector",
        format_func=lambda p: PANEL_LABELS.get(p, p),
    )
    try:
        if panel == "Overview":
            overview(st, view, states.get(case_id, "UNKNOWN"))
        elif panel == "Graph":
            graph_panel(st, view)
        elif panel == "Transactions / Structure":
            structure_panel(st, view)
        elif panel == "Timeline":
            timeline_panel(st, view)
        elif panel == "Risk & Confidence":
            risk_panel(st, view)
        elif panel == "Explanation":
            explanation_panel(st, view, technical=technical)
        elif panel in ("Evidence", "Historical Cases"):
            evidence_panel(st, view, historical=panel == "Historical Cases", technical=technical)
            activity(st, root, view, "EVIDENCE_EXPANDED", panel)
        elif panel == "Report":
            report_panel(st, view, technical=technical)
        elif panel == "Provenance / Audit":
            audit_panel(st, view, technical)
        elif panel == "Feedback":
            feedback_panel(st, root, view)
    except Exception as exc:
        error_state(
            st,
            "Investigation panel unavailable.",
            "The saved evidence has not changed. Select another panel or inspect Diagnostics.",
            exc,
            debug=bool(st.session_state.get("debug") and not presentation),
        )
    export_panel(st, root, view, aliases[case_id])


if __name__ == "__main__":
    main()
