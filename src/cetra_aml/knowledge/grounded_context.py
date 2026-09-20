"""Phase 17 deterministic fusion of saved cases and injected ranked passages."""

from __future__ import annotations

import copy
import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read, require

PARENT = "e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7"
PROVISIONAL = "PROVISIONAL_PENDING_PHASE16"
ROUTE_CAPS = {"REGULATION_TYPOLOGY": 5, "HISTORICAL_CASE": 2, "THREAT_INTELLIGENCE": 2}
CASE_SET = "PHASE17_ENGINEERING_GENERATION_SET_V1"


def canonical(value: Any) -> str:
    """Serialize byte-stable JSON without NaN or ASCII substitution."""
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )


def text_hash(text: str) -> str:
    """Hash exact UTF-8 text."""
    return hashlib.sha256(text.encode()).hexdigest()


@dataclass(frozen=True)
class RetrievalBundle:
    """Injected ranked evidence; generation never branches on the method name."""

    bundle_id: str
    method: str
    selection_status: str
    parent_fingerprint: str
    artifact_fingerprint: str
    passages: tuple[dict[str, Any], ...]
    selection_artifact_fingerprint: str | None = None

    def __post_init__(self) -> None:
        require(self.selection_status in (PROVISIONAL, "CANONICAL_SELECTED"), "retriever status")
        require(
            self.selection_status != "CANONICAL_SELECTED"
            or bool(self.selection_artifact_fingerprint),
            "selected retriever requires validated selection artifact",
        )


def select_cases(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Select two per dataset by salted case-ID hash alone, before generation."""
    selected = []
    for dataset in ("ethereum", "elliptic2", "amlsim"):
        rows = [c for c in cases if c["dataset"] == dataset]
        require(len({c["case_id"] for c in rows}) == len(rows), "duplicate cases")
        selected.extend(sorted(rows, key=lambda c: text_hash(CASE_SET + c["case_id"]))[:2])
    return selected


def origin(kind: str, identifier: str, artifact_hash: str, value: Any) -> dict[str, Any]:
    """Attach field-level origin and saved artifact identity."""
    return {
        "origin_type": kind,
        "origin_id": identifier,
        "artifact_fingerprint": artifact_hash,
        "value": value,
    }


def fuse_case(case: dict[str, Any], case_artifact_hash: str) -> dict[str, Any]:
    """Project allowed inference-time fields; omit identifiers and unverified names."""
    dataset, cid = case["dataset"], case["case_id"]
    gov = case.get("governance", {})
    model_keys = ("model_id", "model_fingerprint", "base_score", "calibrated_probability")
    gov_keys = ("policy_fingerprint", "alert_tier", "alert", "abstain", "confidence")

    def wrap(k: str, v: Any) -> dict[str, Any]:
        return origin(k, cid, case_artifact_hash, v)

    model = {k: gov[k] for k in model_keys if k in gov}
    governance = {k: gov[k] for k in gov_keys if k in gov}
    explanation = case.get("explanation", {})
    features = []
    for feature in explanation.get("features", [])[:5]:
        features.append(
            {
                "anonymous_feature_id": "feature-" + text_hash(feature["feature_id"])[:12],
                "shap_value": feature["shap_value"],
                "rank": feature["rank"],
                "semantics_status": "SEMANTICS_UNVERIFIED",
            }
        )
    xai = {
        k: explanation[k]
        for k in (
            "explanation_id",
            "explanation_checksum",
            "model_id",
            "model_fingerprint",
            "feature_order_fingerprint",
        )
        if k in explanation
    }
    xai["features"] = features
    xai["status"] = "SUPPORTED_TREESHAP" if features else "UNAVAILABLE_SEMANTICS_LIMITED"
    allowed_structure = (
        "component_node_count",
        "component_edge_count",
        "node_count",
        "transaction_count",
        "time_span_source_units",
    )
    structure = {k: v for k, v in case.get("structure", {}).items() if k in allowed_structure}
    structure["scope"] = case.get("structure_scope", "SAVED_COMPONENT_COUNTS")
    motifs = [
        {
            k: m[k]
            for k in ("motif_id", "instance_hash", "detector_version", "evidence_type", "status")
        }
        for m in case.get("motifs", [])[:3]
    ]
    limitations = [
        "NOT_CROSS_DATASET_COMPARABLE",
        "MODEL_RISK_NOT_GUILT",
        "SHAP_NOT_CAUSALITY",
        "GRAPH_EXPLANATION_UNAVAILABLE_EVIDENCE_GATED",
        "MECHANICAL_ONLY_NOT_ENTAILMENT",
    ]
    if dataset == "ethereum":
        limitations += ["ALL_34_FEATURE_SEMANTICS_UNVERIFIED"]
    if dataset == "elliptic2":
        limitations += ["43_NODE_AND_95_EDGE_FIELDS_ANONYMOUS", "TOPOLOGY_FREE_PREDICTOR"]
    if dataset == "amlsim":
        require(not model and not governance, "AMLSim score substitution prohibited")
        limitations += [
            "SYNTHETIC_CASE",
            "SYNTHETIC_STRUCTURAL_DIAGNOSTIC",
            "MOTIF_NOT_CRIMINAL_PROOF",
            "PREDICTION_UNAVAILABLE_ARTIFACT_NOT_PERSISTED",
        ]
    return {
        "CASE": wrap(
            "CASE",
            {
                "case_id_hash": cid,
                "dataset": dataset,
                "target_unit": gov.get("target_unit", "synthetic_source_subgraph"),
            },
        ),
        "MODEL_RISK": {"reference_id": "M1", **wrap("MODEL", model or {"status": "UNAVAILABLE"})},
        "GOVERNANCE": {
            "reference_id": "M2",
            **wrap("GOVERNANCE", governance or {"status": "UNAVAILABLE"}),
        },
        "MODEL_EXPLANATION": {"reference_id": "X1", **wrap("EXPLANATION", xai)},
        "STRUCTURAL_CONTEXT": {"reference_id": "X2", **wrap("STRUCTURE", structure)},
        "MOTIF_CONTEXT": {"reference_id": "X3", **wrap("MOTIF", motifs)},
        "LIMITATIONS": wrap("CAPABILITY", limitations),
    }


def build_context(
    case: dict[str, Any],
    case_artifact_hash: str,
    bundle: RetrievalBundle,
    count_input: Callable[[dict[str, Any]], int],
    budget: int = 8192,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Pack complete passages under the actual provider-input budget in frozen order."""
    context = fuse_case(case, case_artifact_hash)
    context.update(
        {
            "schema_version": "1.0.0",
            "retriever_selection_status": bundle.selection_status,
            "RETRIEVED_EVIDENCE": [],
            "PROVENANCE": {
                "bundle_id": bundle.bundle_id,
                "bundle_fingerprint": bundle.artifact_fingerprint,
                "parent_fingerprint": bundle.parent_fingerprint,
                "selection_artifact_fingerprint": bundle.selection_artifact_fingerprint,
            },
        }
    )
    require(count_input(context) <= budget, "BASE_CONTEXT_EXCEEDS_BUDGET")
    seen: set[str] = set()
    included: dict[str, int] = dict.fromkeys(ROUTE_CAPS, 0)
    omitted = []
    for passage in bundle.passages:
        route, chunk_id = passage["route"], passage["chunk_id"]
        require(route in ROUTE_CAPS, "STRUCTURED_SANCTIONS_LOOKUP_REQUIRED")
        if chunk_id in seen:
            omitted.append({"chunk_id": chunk_id, "reason": "DUPLICATE_CHUNK"})
            continue
        seen.add(chunk_id)
        if included[route] >= ROUTE_CAPS[route]:
            omitted.append({"chunk_id": chunk_id, "reason": "ROUTE_CAP"})
            continue
        candidate = copy.deepcopy(passage)
        candidate["evidence_id"] = f"E{len(context['RETRIEVED_EVIDENCE']) + 1}"
        context["RETRIEVED_EVIDENCE"].append(candidate)
        if count_input(context) > budget:
            context["RETRIEVED_EVIDENCE"].pop()
            omitted.append({"chunk_id": chunk_id, "reason": "WHOLE_PASSAGE_BUDGET"})
        else:
            included[route] += 1
    require(
        any(p["route"] == "REGULATION_TYPOLOGY" for p in context["RETRIEVED_EVIDENCE"]),
        "NO_PRIMARY_EVIDENCE_FITS",
    )
    return context, {
        "input_tokens": count_input(context),
        "maximum_context": budget,
        "included_evidence_count": len(context["RETRIEVED_EVIDENCE"]),
        "omitted_evidence_count": len(omitted),
        "omissions": omitted,
        "truncation_count": 0,
        "context_fingerprint": fingerprint(context),
    }


def context_diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Compare references and fact sections without running regeneration experiments."""
    a = {p["evidence_id"]: p for p in before["RETRIEVED_EVIDENCE"]}
    b = {p["evidence_id"]: p for p in after["RETRIEVED_EVIDENCE"]}
    return {
        "evidence_ids_changed": sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)),
        "sections_changed": sorted(
            k
            for k in before.keys() | after.keys()
            if k != "RETRIEVED_EVIDENCE" and before.get(k) != after.get(k)
        ),
    }


class SavedEvidenceStore:
    """Read only Phase 13/15 registries and registered normalized/source files."""

    def __init__(self, root: Path = ROOT) -> None:
        self.root = root
        snapshot = read(root / "knowledge_registry/phase15_query_snapshot.json")["payload"]
        require(snapshot["fingerprint"] == PARENT, "Phase15 parent mismatch")
        require(
            fingerprint({k: v for k, v in snapshot.items() if k != "fingerprint"}) == PARENT,
            "Phase15 fingerprint invalid",
        )
        for path, checksum in snapshot["bindings"].items():
            require(file_sha256(root / path) == checksum, "frozen query input changed")
        self.case_hash = file_sha256(root / "knowledge_registry/phase15_cases.json")
        self.cases = read(root / "knowledge_registry/phase15_cases.json")["payload"]["records"]
        self.routes = read(root / "knowledge_registry/phase15_retrieval_routes.json")["payload"]
        self.result_hash = file_sha256(root / "evaluation_registry/phase15_retrieval_results.json")
        self.results = read(root / "evaluation_registry/phase15_retrieval_results.json")["payload"]
        require(self.results["snapshot_fingerprint"] == PARENT, "retrieval parent mismatch")
        parent13 = read(root / "knowledge_registry/phase13_normalized_snapshot.json")
        for path, checksum in parent13["manifests"].items():
            require(file_sha256(root / path) == checksum, "Phase13 manifest changed")
        self.chunks = {
            c["chunk_id"]: c
            for c in read(root / "knowledge_registry/phase13_chunks.json")["records"]
        }
        self.sources = {
            c["source_id"]: c
            for c in read(root / "knowledge_registry/phase13_documents.json")["records"]
        }
        self.anchors = {
            c["anchor_id"]: c
            for c in read(root / "knowledge_registry/phase13_anchors.json")["records"]
        }
        self.rights = read(root / "knowledge_registry/phase12_v2_sources.json")
        self.cache: dict[str, Any] = {}

    def passage(self, hit: dict[str, Any], route: str, query_id: str) -> dict[str, Any]:
        """Verify exact chunk, source, metadata, anchor and local text lineage."""
        chunk = self.chunks[hit["chunk_id"]]
        for key in ("source_id", "source_sha256", "anchor_ids", "metadata"):
            require(hit[key] == chunk[key], f"retrieval {key} mismatch")
        source = self.sources[chunk["source_id"]]
        require(source["source_sha256"] == chunk["source_sha256"], "source checksum mismatch")
        for aid in chunk["anchor_ids"]:
            anchor = self.anchors[aid]
            require(
                anchor["source_sha256"] == chunk["source_sha256"]
                and anchor["source_id"] == chunk["source_id"]
                and (
                    anchor["pdf_page_index"] in chunk["pdf_pages"]
                    or (anchor["pdf_page_index"] is None and not chunk["pdf_pages"])
                ),
                "anchor mismatch",
            )
        if source["source_id"] not in self.cache:
            registered = next(
                s for s in self.rights["sources"] if s["source_id"] == source["source_id"]
            )
            raw_path = (self.root / registered["raw_path"]).resolve()
            require(
                (self.root / "data/knowledge").resolve() in raw_path.parents,
                "unsafe raw source path",
            )
            require(
                file_sha256(raw_path) == source["source_sha256"] == registered["raw_sha256"],
                "raw source checksum mismatch",
            )
            path = (self.root / source["local_path"]).resolve()
            require(
                (self.root / "data/knowledge").resolve() in path.parents, "unsafe local source path"
            )
            require(
                file_sha256(path) == source["local_sha256"], "normalized source checksum mismatch"
            )
            self.cache[source["source_id"]] = read(path)["payload"]
        local = self.cache[source["source_id"]]
        text = next(c["text"] for c in local["chunks"] if c["chunk_id"] == chunk["chunk_id"])
        require(text_hash(text) == chunk["text_sha256"], "chunk text checksum mismatch")
        metadata_keys = (
            "authority",
            "jurisdiction",
            "publication_date",
            "currentness",
            "procedural_status",
        )
        return {
            "chunk_id": chunk["chunk_id"],
            "source_id": chunk["source_id"],
            "source_sha256": chunk["source_sha256"],
            "text_sha256": chunk["text_sha256"],
            "anchor_ids": chunk["anchor_ids"],
            "pdf_pages": chunk["pdf_pages"],
            "metadata": {k: chunk["metadata"][k] for k in metadata_keys},
            "route": route,
            "text": text,
            "origin": origin(
                "RETRIEVED_PASSAGE",
                query_id,
                self.result_hash,
                {"rank": hit["rank"], "chunk_manifest_fingerprint": fingerprint(chunk)},
            ),
        }

    def bundle(
        self,
        case: dict[str, Any],
        method: str = "hybrid_reranked",
        selection: dict[str, Any] | None = None,
    ) -> RetrievalBundle:
        """Use one frozen baseline query per case and route; never re-query missing results."""
        family = self.routes["secondary_baselines"][case["dataset"]]
        query_id = case["case_id"] + "-" + family
        passages = []
        for route in ROUTE_CAPS:
            rows = [
                r
                for r in self.results["records"]
                if r["query_id"] == query_id and r["route"] == route and r["method"] == method
            ]
            require(
                len(rows) == 1, f"SAVED_RESULT_MISSING_OR_DUPLICATE:{query_id}:{route}:{method}"
            )
            result = rows[0]["result"]
            require(result["status"] == "OK" and bool(result["hits"]), "SAVED_RESULT_INVALID")
            for rank, hit in enumerate(result["hits"], 1):
                require(hit["rank"] == rank, "saved rank corruption")
                require(hit["source_id"] in self.routes["source_ids"][route], "route violation")
                passages.append(self.passage(hit, route, query_id))
        return RetrievalBundle(
            query_id,
            method,
            "CANONICAL_SELECTED" if selection else PROVISIONAL,
            PARENT,
            self.result_hash,
            tuple(passages),
            fingerprint(selection) if selection else None,
        )
