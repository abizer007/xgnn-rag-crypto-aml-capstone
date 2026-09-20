"""Allowlisted saved-source plumbing and unchanged Phase17 context construction."""

from __future__ import annotations

import importlib
from dataclasses import asdict
from pathlib import Path
from typing import Any

from cetra_aml.integration.adapters import LANES, SavedDetectionAdapter, align, explanations
from cetra_aml.integration.contracts import CONFIG, Evidence, Status
from cetra_aml.integration.storage import safe_parent, verify_bindings
from cetra_aml.knowledge.grounded_context import RetrievalBundle, SavedEvidenceStore, build_context
from cetra_aml.knowledge.grounded_generation import messages, output_schema
from cetra_aml.knowledge.provenance import file_sha256, fingerprint, read, require
from cetra_aml.schema_validation import validate_record


class RealSources:
    """Read frozen registries; tokenization is CPU-only and loads no model weights."""

    fixture = False

    def __init__(self, root: Path) -> None:
        self.root = root
        self.config = read(root / CONFIG)
        self.bindings = self.config["parent_bindings"]
        verify_bindings(root, self.bindings)
        payload = read(root / "knowledge_registry/phase15_cases.json")["payload"]
        self.cases = payload["records"]
        self.source_bindings = payload["source_bindings"]
        self.case_hash = self.bindings["knowledge_registry/phase15_cases.json"]
        self.adapter = SavedDetectionAdapter(root, self.case_hash, self.source_bindings)
        self.queries = read(root / "knowledge_registry/phase15_queries.json")["payload"]
        self.store: SavedEvidenceStore | None = None
        self.tokenizer: Any = None

    def verify_case(self, case: dict[str, Any]) -> dict[str, Any]:
        """Check original case membership and all registered local source fingerprints."""
        require(any(c == case for c in self.cases), "CASE_IDENTITY_MISMATCH")
        # Source bindings are recorded once by Phase15; no labels are deserialized.
        verify_bindings(self.root, self.case_bindings(case))
        return {
            "case_id": case["case_id"],
            "dataset": case["dataset"],
            "artifact_fingerprint": self.case_hash,
        }

    def case_bindings(self, case: dict[str, Any]) -> dict[str, str]:
        """Resolve only this lane's local parents, including the original saved score file."""
        dataset = case["dataset"]
        require(dataset in LANES, "UNKNOWN_CAPABILITY")
        tokens = {
            "ethereum": ("ethereum", "phase9a"),
            "elliptic2": ("elliptic2",),
            "amlsim": ("amlsim", "phase3"),
        }[dataset]
        shared = ("phase11_artifact_audit", "phase11_governance_policies", "phase11_escalation")
        selected = {
            p: h
            for p, h in self.source_bindings.items()
            if any(t in p for t in tokens) or (dataset != "amlsim" and any(t in p for t in shared))
        }
        if dataset != "amlsim":
            lane = LANES[dataset][0]
            audit = read(self.root / "evaluation_registry/phase11_artifact_audit.yaml")
            parent = next(m for m in audit["models"] if m["key"] == lane)
            require(
                parent["model_id"] == case["governance"]["model_id"], "PREDICTION_MODEL_MISMATCH"
            )
            selected[parent["test"]["path"]] = parent["test"]["sha256"]
        return selected

    def detection(self, case: dict[str, Any]) -> Evidence:
        """Bind frozen saved detector evidence."""
        return self.adapter.bind(case)

    def governance(self, case: dict[str, Any]) -> Evidence:
        """Bind separate Phase11 calibration and review layers."""
        return self.adapter.governance(case)

    def explanation(self, case: dict[str, Any]) -> dict[str, Any]:
        """Project allowed saved explanation fields only."""
        return explanations(case, self.case_hash)

    def alignment(self, case: dict[str, Any]) -> list[dict[str, Any]]:
        """Reference all permitted frozen query families."""
        return align(case, self.queries, self.bindings["knowledge_registry/phase15_queries.json"])

    def retrieval(self, case: dict[str, Any]) -> dict[str, Any]:
        """Resolve saved passages through the existing source/anchor/hash verifier."""
        if self.store is None:
            self.store = SavedEvidenceStore(self.root)
        return asdict(self.store.bundle(case, self.config["retrieval_method"]))

    def context(self, case: dict[str, Any], bundle: dict[str, Any]) -> dict[str, Any]:
        """Use exact pinned tokenizer, frozen prompt and unchanged 8192-token packing."""
        if self.tokenizer is None:
            transformers = importlib.import_module("transformers")
            self.tokenizer = transformers.AutoTokenizer.from_pretrained(
                str(self.root / self.config["tokenizer_path"]),
                local_files_only=True,
                trust_remote_code=False,
            )
        schema = output_schema(self.root)

        def count(context: dict[str, Any]) -> int:
            return len(
                self.tokenizer.apply_chat_template(
                    messages(context, schema),
                    tokenize=True,
                    add_generation_prompt=True,
                    enable_thinking=False,
                )
            )

        context, packing = build_context(
            case, self.case_hash, RetrievalBundle(**bundle), count, 8192
        )
        validate_record(context, "phase17_context")
        snapshot = read(self.root / "knowledge_registry/phase17_context_snapshot.json")["payload"]
        for previous in snapshot["records"]:
            if previous["case_id_hash"] == case["case_id"]:
                path = safe_parent(self.root, previous["context_path"])
                require(
                    file_sha256(path) == previous["context_file_sha256"], "CONTEXT_PARENT_CHANGED"
                )
                require(context == read(path), "PHASE17_CONTEXT_REPLAY_MISMATCH")
        return {"context": context, "packing": packing}

    def report(self, context: dict[str, Any]) -> Evidence:
        """Preserve the provider gate without invoking, quantizing or substituting a model."""
        return Evidence(Status.PROVIDER_BLOCKED, reason="phase17_qwen_cuda_oom")


def input_fingerprint(source: Any, case: dict[str, Any]) -> str:
    """Bind all upstream versions and case content independently of clocks/run identity."""
    return fingerprint({"case": case, "config": source.config, "fixture": source.fixture})
