"""Fictional source adapter exercising the same pipeline without real scientific inputs."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from cetra_aml.integration.adapters import FAMILIES, LANES, align, explanations
from cetra_aml.integration.contracts import DetectionEvidence, Evidence, Status
from cetra_aml.knowledge.grounded_context import RetrievalBundle, build_context
from cetra_aml.knowledge.grounded_fixtures import FakeProvider, fixture_bundle, fixture_case
from cetra_aml.knowledge.grounded_generation import generate
from cetra_aml.knowledge.provenance import fingerprint, require


class FixtureSources:
    """Explicit synthetic cases and fake provider; never accepted by real batch construction."""

    fixture = True

    def __init__(self, *, provider_ready: bool = False) -> None:
        self.config = {"version": "fixture-v2", "report_ready": provider_ready}
        self.cases = [fixture_case(d) for d in LANES]
        self.cases[0]["explanation"]["model_id"] = "fictional-model"
        self.case_hash = fingerprint(self.cases)
        self.source_bindings: dict[str, str] = {}
        self.calls: list[str] = []
        self.failures: dict[str, str] = {}

    def check(self, case: dict[str, Any], stage: str) -> None:
        """Inject a deterministic case-local failure and record executed operations."""
        self.calls.append(stage)
        if self.failures.get(case["case_id"]) == stage:
            raise ValueError("INJECTED_" + stage.upper())

    def verify_case(self, case: dict[str, Any]) -> dict[str, Any]:
        """Validate synthetic membership."""
        self.check(case, "artifact_loading")
        require(case in self.cases, "CASE_IDENTITY_MISMATCH")
        return {"fixture_only": True, "case_id": case["case_id"]}

    def detection(self, case: dict[str, Any]) -> Evidence:
        """Bind an explicitly fictional score or the absent AMLSim lane."""
        self.check(case, "prediction")
        if case["dataset"] == "amlsim":
            return Evidence(Status.NOT_PERSISTED, reason="AMLSIM_PHASE15_NO_SAVED_PREDICTION")
        _, target, task, family = LANES[case["dataset"]]
        return Evidence(
            Status.SUPPORTED,
            asdict(
                DetectionEvidence(
                    target,
                    task,
                    "fictional-model",
                    str(family),
                    0.4,
                    case["dataset"],
                    self.case_hash,
                    "FIXTURE_ONLY",
                    "b" * 64,
                )
            ),
        )

    def governance(self, case: dict[str, Any]) -> Evidence:
        """Return synthetic governance without fitting."""
        self.check(case, "governance")
        return (
            Evidence(Status.SUPPORTED, case["governance"])
            if "governance" in case
            else Evidence(Status.NOT_PERSISTED, reason="UNAVAILABLE_FOR_THIS_LANE")
        )

    def explanation(self, case: dict[str, Any]) -> dict[str, Any]:
        """Exercise real projection logic on fictional inputs."""
        self.check(case, "explanation")
        return explanations(case, self.case_hash)

    def alignment(self, case: dict[str, Any]) -> list[dict[str, Any]]:
        """Provide synthetic frozen query records, never used for real cases."""
        self.check(case, "query_alignment")
        rows = [
            {
                "case_id": case["case_id"],
                "dataset": case["dataset"],
                "family": family,
                "query_id": case["case_id"] + "-" + family,
                "text": "fixture",
                "text_hash": fingerprint("fixture"),
                "template_version": "1.0.0",
            }
            for family in FAMILIES[case["dataset"]]
        ]
        return align(case, rows, fingerprint(rows))

    def retrieval(self, case: dict[str, Any]) -> dict[str, Any]:
        """Return fictional passage lineage."""
        self.check(case, "retrieval")
        return asdict(fixture_bundle())

    def context(self, case: dict[str, Any], bundle: dict[str, Any]) -> dict[str, Any]:
        """Use production packing with fixture-only token counter."""
        self.check(case, "investigation_context")
        context, packing = build_context(
            case, self.case_hash, RetrievalBundle(**bundle), lambda c: 100
        )
        return {"context": context, "packing": packing}

    def report(self, context: dict[str, Any]) -> Evidence:
        """Exercise recovered-provider and safety interfaces with deterministic fake output."""
        if not self.config["report_ready"]:
            return Evidence(Status.PROVIDER_BLOCKED, reason="phase17_qwen_cuda_oom")
        report, audit = generate(FakeProvider(), context, {"fixture": True})
        require(report is not None, "FIXTURE_REPORT_FAILED:" + str(audit["failure"]))
        assert report is not None
        report["provenance"]["timestamp"] = "2026-09-09T00:00:00+00:00"
        report["report_hash"] = fingerprint({k: v for k, v in report.items() if k != "report_hash"})
        return Evidence(Status.SUPPORTED, report)
