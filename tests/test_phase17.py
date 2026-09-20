"""Offline capability, provider, privacy, packing and citation regression tests."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import jsonschema
import pytest

from cetra_aml.knowledge.grounded_context import (
    PROVISIONAL,
    RetrievalBundle,
    build_context,
    canonical,
    context_diff,
    select_cases,
)
from cetra_aml.knowledge.grounded_fixtures import (
    FakeProvider,
    fixture_bundle,
    fixture_case,
    fixture_content,
    fixture_context,
)
from cetra_aml.knowledge.grounded_generation import (
    PROMPT,
    citations,
    generate,
    messages,
    output_schema,
    render_report,
    validate_content,
    verify_citations,
)
from cetra_aml.knowledge.grounded_providers import ResponsesProvider, remote_rights
from cetra_aml.knowledge.provenance import ROOT, fingerprint, read


@pytest.mark.parametrize("dataset", ["ethereum", "elliptic2", "amlsim"])
def test_context_contract(dataset: str) -> None:
    context = fixture_context(dataset)
    jsonschema.validate(context, read(ROOT / "src/cetra_aml/schemas/phase17_context.schema.json"))
    assert fingerprint(context) == fingerprint(fixture_context(dataset))
    assert context["retriever_selection_status"] == PROVISIONAL
    assert "NOT_CROSS_DATASET_COMPARABLE" in context["LIMITATIONS"]["value"]
    assert "GRAPH_EXPLANATION_UNAVAILABLE_EVIDENCE_GATED" in context["LIMITATIONS"]["value"]
    if dataset == "amlsim":
        assert context["MODEL_RISK"]["value"] == {"status": "UNAVAILABLE"}
        assert "SYNTHETIC_CASE" in context["LIMITATIONS"]["value"]
    if dataset == "ethereum":
        assert context["GOVERNANCE"]["value"]["abstain"] is True
        assert "fictional-field" not in canonical(context)


def test_selection_ignores_labels_and_order() -> None:
    cases = [
        {**fixture_case(d), "case_id": f"case-{d}-{i}", "true_label": i % 2}
        for d in ("ethereum", "elliptic2", "amlsim")
        for i in range(6)
    ]
    a = [c["case_id"] for c in select_cases(cases)]
    for c in cases:
        c["true_label"] = 999
    assert a == [c["case_id"] for c in select_cases(list(reversed(cases)))]
    assert len(a) == 6


def test_projection_omits_identifiers_labels_and_scores() -> None:
    case = fixture_case()
    case.update({"true_label": 1, "raw_address": "0x" + "1" * 40})
    case["governance"].update({"prediction_correctness": True, "raw_account_id": "secret"})
    ctx, _ = build_context(case, "a" * 64, fixture_bundle(), lambda c: 100)
    assert all(
        x not in canonical(ctx)
        for x in ("true_label", "raw_address", "secret", "prediction_correctness")
    )
    assert ctx["MODEL_RISK"]["value"]["base_score"] == 0.4


def test_whole_passage_budget_and_diff() -> None:
    b = fixture_bundle()
    second = {**b.passages[0], "chunk_id": "second", "text": "Long passage " * 1000}
    bundle = RetrievalBundle(
        b.bundle_id,
        "alternative",
        PROVISIONAL,
        b.parent_fingerprint,
        b.artifact_fingerprint,
        (*b.passages, second),
    )

    def count(c: dict[str, Any]) -> int:
        return len(canonical(c))

    ctx, audit = build_context(fixture_case(), "a" * 64, bundle, count, 6000)
    assert len(ctx["RETRIEVED_EVIDENCE"]) == 1
    assert audit["truncation_count"] == 0
    assert audit["omissions"][0]["reason"] == "WHOLE_PASSAGE_BUDGET"
    changed = copy.deepcopy(ctx)
    changed["GOVERNANCE"]["value"]["abstain"] = False
    assert context_diff(ctx, changed)["sections_changed"] == ["GOVERNANCE"]
    with pytest.raises(ValueError, match="BASE_CONTEXT"):
        build_context(fixture_case(), "a" * 64, b, count, 10)


def test_provider_and_prompt_separation() -> None:
    ctx = fixture_context()
    report, audit = generate(FakeProvider(), ctx, {})
    assert report and audit["schema_valid"] and not audit["failure"]
    assert report["provenance"]["context_fingerprint"] == fingerprint(ctx)
    assert report["content"]["non_conclusion_notice"] in render_report(report)
    assert (
        messages(ctx, output_schema())[0] == messages(fixture_context("amlsim"), output_schema())[0]
    )
    assert messages(ctx, output_schema())[1]["content"] == canonical(ctx)
    assert PROMPT in messages(ctx, output_schema())[0]["content"]


@pytest.mark.parametrize(
    "mutation", ["unknown", "namespace", "case", "missing", "url", "empty_refs"]
)
def test_invalid_outputs_fail(mutation: str) -> None:
    ctx, schema = fixture_context(), output_schema()
    content = fixture_content(ctx)
    if mutation == "unknown":
        content["external_evidence_findings"][0]["evidence_ids"] = ["E99"]
    elif mutation == "namespace":
        content["model_evidence"][0]["reference_ids"] = ["E1"]
    elif mutation == "case":
        content["case_id_hash"] = "another"
    elif mutation == "missing":
        del content["non_conclusion_notice"]
    elif mutation == "url":
        content["model_risk_summary"] = "https://invented.invalid"
    else:
        content["external_evidence_findings"][0]["evidence_ids"] = []
    with pytest.raises((ValueError, jsonschema.ValidationError)):
        validate_content(content, ctx, schema)


@pytest.mark.parametrize("text", ["An essay", "{}", "<think>private</think>{}", "```json\n{}\n```"])
def test_bad_provider_fail_closed(text: str) -> None:
    from cetra_aml.knowledge.grounded_generation import ProviderResponse

    class Bad(FakeProvider):
        def generate_structured(
            self, context: dict[str, Any], schema: dict[str, Any]
        ) -> ProviderResponse:
            return ProviderResponse(text, {"input_tokens": 12})

    report, audit = generate(Bad(), fixture_context(), {})
    assert report is None and audit["failure"] and audit["input_tokens"] == 12
    assert "private" not in canonical(audit)


@pytest.mark.parametrize("fault", [None, "orphan", "checksum", "anchor", "page", "omitted"])
def test_mechanical_citations(fault: str | None) -> None:
    ctx = fixture_context()
    p = ctx["RETRIEVED_EVIDENCE"][0]
    items = citations(fixture_content(ctx), ctx)
    chunks = {p["chunk_id"]: copy.deepcopy(p)}
    sources = {p["source_id"]: copy.deepcopy(p)}
    anchors = {
        p["anchor_ids"][0]: {
            "source_id": p["source_id"],
            "source_sha256": p["source_sha256"],
            "pdf_page_index": 1,
        }
    }
    if fault == "orphan":
        items[0]["evidence_id"] = "E9"
    elif fault == "checksum":
        sources[p["source_id"]]["source_sha256"] = "0" * 64
    elif fault == "anchor":
        anchors.clear()
    elif fault == "page":
        chunks[p["chunk_id"]]["pdf_pages"] = [999]
    elif fault == "omitted":
        ctx["RETRIEVED_EVIDENCE"] = []
    result = verify_citations(items, ctx, chunks, sources, anchors)
    assert result["scope"] == "MECHANICAL_ONLY_NOT_ENTAILMENT"
    assert (result["status"] == "MECHANICALLY_RESOLVED") == (fault is None)


def test_responses_transport_fixture_and_rights() -> None:
    ctx = fixture_context()
    bodies = []

    def transport(body: dict[str, Any]) -> dict[str, Any]:
        bodies.append(body)
        return {
            "status": "completed",
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": json.dumps(fixture_content(ctx))}],
                }
            ],
            "usage": {"input_tokens": 100, "output_tokens": 50},
        }

    provider = ResponsesProvider("gpt-5.6-luna", {}, transport)
    with pytest.raises(ValueError, match="RIGHTS"):
        provider.generate_structured(ctx, output_schema())
    assert not bodies
    provider = ResponsesProvider("gpt-5.6-luna", {}, transport, fingerprint(ctx))
    report, audit = generate(provider, ctx, {})
    assert report and audit["api_usage"]["output_tokens"] == 50
    assert bodies[0]["store"] is False and bodies[0]["tools"] == []
    assert bodies[0]["text"]["format"]["strict"] is True
    assert not remote_rights(ctx, {"status": "REMOTE_PROCESSING_ALLOWED"})
    assert not remote_rights(
        ctx, {"sources": {"fictional-source": {"e" * 64: "REMOTE_PROCESSING_ALLOWED"}}}
    )


def test_phase16_isolation(monkeypatch: pytest.MonkeyPatch) -> None:
    original = Path.open
    opened = []

    def guarded(path: Path, *args: Any, **kwargs: Any) -> Any:
        name = str(path).lower()
        assert not any(
            token in name for token in ("phase16", "annotator_", "adjudication", "qrels")
        )
        opened.append(name)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)
    report, _ = generate(FakeProvider(), fixture_context(), {})
    assert report and opened
    for path in (ROOT / "src/cetra_aml/knowledge").glob("grounded_*.py"):
        # Canonical reader allowlist lives in SavedEvidenceStore; no annotation module imports.
        assert "knowledge.human_" not in path.read_text(encoding="utf-8")


def test_selected_status_needs_registration() -> None:
    with pytest.raises(ValueError, match="selection artifact"):
        RetrievalBundle("bad", "bm25", "CANONICAL_SELECTED", "a" * 64, "b" * 64, ())


def test_html_anchors_without_pages() -> None:
    ctx = fixture_context()
    p = ctx["RETRIEVED_EVIDENCE"][0]
    p["pdf_pages"] = []
    items = citations(fixture_content(ctx), ctx)
    result = verify_citations(
        items,
        ctx,
        {p["chunk_id"]: p},
        {p["source_id"]: p},
        {
            p["anchor_ids"][0]: {
                "source_id": p["source_id"],
                "source_sha256": p["source_sha256"],
                "pdf_page_index": None,
            }
        },
    )
    assert result["status"] == "MECHANICALLY_RESOLVED"


def test_provider_exception_is_sanitized() -> None:
    class Failing(FakeProvider):
        def generate_structured(self, context: dict[str, Any], schema: dict[str, Any]) -> Any:
            raise RuntimeError("sensitive-payload-secret")

    report, audit = generate(Failing(), fixture_context(), {})
    assert report is None and audit["failure"] == "RuntimeError"
    assert "secret" not in canonical(audit)


@pytest.mark.parametrize("kind", ["refusal", "incomplete", "tool"])
def test_api_refusal_incomplete_and_tools(kind: str) -> None:
    ctx = fixture_context()
    response: dict[str, Any] = {"status": "completed", "output": []}
    if kind == "refusal":
        response["output"] = [
            {"type": "message", "content": [{"type": "refusal", "refusal": "fixture"}]}
        ]
    elif kind == "incomplete":
        response["status"] = "incomplete"
    else:
        response["output"] = [{"type": "web_search_call"}]
    provider = ResponsesProvider("gpt-5.6-luna", {}, lambda b: response, fingerprint(ctx))
    report, audit = generate(provider, ctx, {})
    assert report is None and audit["failure"]


def test_current_selection_missing_stops_before_bundle_read(tmp_path: Path) -> None:
    from cetra_aml.knowledge.grounded_run import selected_registration

    with pytest.raises(ValueError, match="FINAL_RETRIEVER_PENDING"):
        selected_registration(tmp_path, tmp_path / "missing.json")


def test_real_reader_metadata_phase16_isolation(monkeypatch: pytest.MonkeyPatch) -> None:
    from cetra_aml.knowledge.grounded_context import SavedEvidenceStore

    original = Path.open

    def guarded(path: Path, *args: Any, **kwargs: Any) -> Any:
        assert not any(
            t in str(path).lower() for t in ("phase16", "annotator_", "adjudication", "qrels")
        )
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)
    store = SavedEvidenceStore()
    assert len(select_cases(store.cases)) == 6


def test_cuda_failure_keeps_metrics_and_disables_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    from cetra_aml.knowledge.grounded_generation import ProviderFailure
    from cetra_aml.knowledge.grounded_providers import TransformersProvider

    provider = TransformersProvider.__new__(TransformersProvider)

    class AcceleratorError(RuntimeError):
        pass

    def fail(*args: Any) -> Any:
        raise AcceleratorError("CUDA error: out of memory")

    monkeypatch.setattr(provider, "count_input", lambda c, s: 7899)
    monkeypatch.setattr(provider, "_generate", fail)
    with pytest.raises(ProviderFailure, match="LOCAL_CUDA_OOM") as caught:
        provider.generate_structured(fixture_context(), output_schema())
    assert caught.value.diagnostics["input_tokens"] == 7899
    assert caught.value.diagnostics["output_received"] is False
    with pytest.raises(ValueError, match="DISABLED_AFTER_FAILURE"):
        provider.generate_structured(fixture_context(), output_schema())


def test_unknown_id_in_prose_fails() -> None:
    ctx = fixture_context()
    content = fixture_content(ctx)
    content["model_risk_summary"] = "See E99."
    with pytest.raises(ValueError, match="UNKNOWN_EVIDENCE_ID"):
        validate_content(content, ctx, output_schema())


def test_tracked_engineering_registry() -> None:
    from cetra_aml.knowledge.grounded_validation import validate

    result = validate()
    assert result["status"] == "VALID_PARTIAL_PARALLEL_ENGINEERING"
    assert result["phase18"] == "NOT_READY_FINAL_RETRIEVER_PENDING"
