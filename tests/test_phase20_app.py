"""Actual Streamlit workflow smoke, optional only when dashboard extras are absent."""

from __future__ import annotations

import json
import socket
from pathlib import Path
from typing import Any

import pytest

from cetra_aml.dashboard.contracts import PANELS
from cetra_aml.dashboard.loader import load_cases
from cetra_aml.knowledge.provenance import ROOT
from cetra_aml.schema_validation import validate_record


def widget(elements: Any, label: str) -> Any:
    return next(e for e in elements if e.label == label)


def visible_text(at: Any) -> str:
    return "\n".join(
        e.value.to_json() if hasattr(e.value, "to_json") else str(e.value)
        for kind in (
            "text",
            "caption",
            "warning",
            "info",
            "subheader",
            "table",
            "markdown",
            "error",
        )
        for e in at.get(kind)
    )


@pytest.mark.parametrize("fixture", [True, False])
def test_streamlit_workflow(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fixture: bool) -> None:
    original_connect = socket.socket.connect
    original_resolve = socket.getaddrinfo
    remote_attempts: list[str] = []

    def check(host: str) -> None:
        if host not in ("127.0.0.1", "::1", "localhost"):
            remote_attempts.append(host)
            raise AssertionError("UNEXPECTED_DASHBOARD_NETWORK_CALL")

    def connect(sock: Any, address: Any) -> Any:
        check(address[0])
        return original_connect(sock, address)

    def resolve(host: Any, *args: Any, **kwargs: Any) -> Any:
        check(host)
        return original_resolve(host, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket, "getaddrinfo", resolve)
    pytest.importorskip("plotly")
    testing = pytest.importorskip("streamlit.testing.v1")
    if not fixture and not (ROOT / "data/investigations/phase19-provisional-v1-locked").exists():
        pytest.skip("Local packages absent")
    # Route only operational writes to temporary storage, preserving real loader boundary.
    import cetra_aml.dashboard.app as app
    from cetra_aml.dashboard.feedback import append_event, history, review_state

    monkeypatch.setattr(app, "append_event", lambda root, *a, **k: append_event(tmp_path, *a, **k))
    monkeypatch.setattr(app, "history", lambda root, *a, **k: history(tmp_path, *a, **k))
    monkeypatch.setattr(app, "review_state", lambda root, *a, **k: review_state(tmp_path, *a, **k))
    monkeypatch.setenv("CETRA_DASHBOARD_FIXTURE", "1" if fixture else "0")
    before_packages = load_cases(ROOT).packages if not fixture else None
    at = testing.AppTest.from_file(
        str(ROOT / "dashboard/streamlit_app.py"), default_timeout=60
    ).run()
    assert not at.exception
    widget(at.radio, "Workspace").set_value("Case workspace").run()
    for dataset in ("ethereum", "elliptic2", "amlsim"):
        widget(at.selectbox, "Dataset").select(dataset).run()
        assert not at.exception
        for panel in PANELS:
            widget(at.radio, "Investigation panel").set_value(panel).run()
            assert not at.exception, (dataset, panel, list(at.exception))
            text = visible_text(at)
            if dataset == "amlsim":
                assert "SYNTHETIC CASE" in text
            if panel == "Risk & Confidence":
                if dataset == "amlsim":
                    assert "NO CANONICAL SAVED PREDICTION" in text
                    assert "Confidence unavailable" in text
                else:
                    assert "BASE SCORE" in text and "CONFIDENCE" in text
                    assert "ALERT TIER" in text
            if panel == "Explanation" and dataset == "ethereum":
                assert "FEATURE SEMANTICS UNVERIFIED" in text
            if panel == "Evidence":
                assert len(at.expander) > 1
                assert "SEMANTIC SUPPORT NOT ASSESSED" in text
            if panel == "Historical Cases":
                assert "HISTORICAL CASE CANDIDATES" in text
            if panel == "Report":
                if fixture:
                    assert "SYNTHETIC UI FIXTURE REPORT" in text
                    for term in ("claim", "Citations", "uncertainty", "non conclusion", "safety"):
                        assert term in text
                else:
                    assert "REPORT UNAVAILABLE" in text
                    assert "LOCAL GENERATION PROVIDER RESOURCE BLOCKED" in text
                    assert "N/A — NO REPORT" in text
            if panel == "Graph":
                if fixture:
                    assert len(at.get("plotly_chart")) == 1
                    widget(at.selectbox, "Select node").select_index(1).run()
                    widget(at.selectbox, "Select edge").select_index(1).run()
                    widget(at.checkbox, "One-hop neighborhood only").check().run()
                    assert not at.exception
                else:
                    assert "GRAPH VIEW UNAVAILABLE" in text
            if panel == "Timeline" and fixture:
                assert len(at.get("plotly_chart")) == 1
        widget(at.button, "Prepare local export").click().run()
        assert not at.exception
        exported = at.session_state["export"]
        validate_record(json.loads(exported[1]), "phase20_export")
        for content in exported[1:]:
            assert exported[0] in content
            assert "Not a legal determination" in content
            assert "Human review required" in content
            for forbidden in ("ground_truth", "qrels", "api_key", "environment_variables"):
                assert forbidden not in content.lower()
            if not fixture:
                assert "NO GENERATED REPORT AVAILABLE FOR THIS CASE" in content
        assert len(at.get("download_button")) == 4
    widget(at.selectbox, "Dataset").select("All").run()
    before = at.session_state["case_selector"]
    widget(at.button, "Next case").click().run()
    assert at.session_state["case_selector"] != before
    widget(at.button, "Previous case").click().run()
    assert at.session_state["case_selector"] == before
    widget(at.radio, "Investigation panel").set_value("Feedback").run()
    widget(at.text_area, "Analyst note — not model evidence").input(
        "Synthetic automated workflow test"
    )
    widget(at.button, "Submit workflow feedback").click().run()
    assert not at.exception
    assert any("saved locally" in s.value for s in at.success)
    events = list(tmp_path.glob("data/dashboard/phase20_feedback/**/*.json"))
    records = [json.loads(p.read_text(encoding="utf-8")) for p in events]
    assert any(r["event_type"] == "FEEDBACK_SUBMITTED" for r in records)
    for record in records:
        validate_record(record, "phase20_feedback")
    prior = {p: p.read_bytes() for p in events}
    widget(at.button, "Submit workflow feedback").click().run()
    assert not at.exception
    assert all(p.read_bytes() == content for p, content in prior.items())
    if not fixture:
        widget(at.radio, "Investigation panel").set_value("Report").run()
        cases = list(widget(at.selectbox, "Case").options)
        assert len(cases) == 18
        for index, _case in enumerate(cases):
            widget(at.selectbox, "Case").select_index(index).run()
            assert not at.exception
            assert "REPORT UNAVAILABLE" in visible_text(at)
            assert "N/A — NO REPORT" in visible_text(at)
        assert load_cases(ROOT).packages == before_packages
    assert remote_attempts == []


def test_plotly_fixture_runtime() -> None:
    pytest.importorskip("plotly")
    from cetra_aml.dashboard.fixtures import fixture_package
    from cetra_aml.dashboard.view_models import build_view
    from cetra_aml.dashboard.visuals import graph_figure, timeline_figure

    view = build_view(fixture_package())
    graph = view.capability("graph").value
    assert len(graph["nodes"]) == 3 and len(graph["edges"]) == 2
    figure = graph_figure(graph)
    assert figure.to_json() == graph_figure(graph).to_json()
    assert len(figure.data) == 3
    assert all(trace.text for trace in figure.data)
    assert any("MOTIF FOOTPRINT" in trace.name for trace in figure.data)
    assert figure.layout.legend.orientation == "h"
    selected = graph_figure(graph, graph["nodes"][0]["id"], graph["edges"][0]["id"])
    assert selected.data[0].line.width == 5
    assert 20 in selected.data[-1].marker.size
    timeline = timeline_figure(view.capability("timeline").value)
    assert timeline.layout.xaxis.title.text == "SIMULATION STEP"
    assert timeline.data[0].mode == "markers"
