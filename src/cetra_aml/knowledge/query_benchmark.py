"""Capability-aware, label-free Phase 15 query contracts; no predictive inference."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read, require

SNAPSHOT = "phase15-query-benchmark-v1-2026-09-08"
PARENT = "b40d2fa2c56e9de273997aecc76c03a6e71117b862dac2ac02f26b6b24c3c713"
FAMILIES = {
    "ethereum": ["P094", "P097", "P099"],
    "elliptic2": ["P094", "P095", "P099"],
    "amlsim": ["P095", "P098"],
}
CAPABILITIES = {
    "ethereum": [
        "SUPPORTED_SAVED",
        "NOT_SUPPORTED_SEMANTICS_UNVERIFIED",
        "SUPPORTED_TREESHAP",
        "UNAVAILABLE_EVIDENCE_GATED",
        "NOT_ESTABLISHED",
        "SUPPORTED_PHASE11",
    ],
    "elliptic2": [
        "SUPPORTED_SAVED",
        "SUPPORTED_STRUCTURAL_ONLY",
        "UNAVAILABLE_SEMANTICS_LIMITED",
        "UNAVAILABLE_EVIDENCE_GATED",
        "NOT_ESTABLISHED",
        "SUPPORTED_PHASE11",
    ],
    "amlsim": [
        "UNAVAILABLE_ARTIFACT_NOT_PERSISTED",
        "SUPPORTED_SOURCE_STRUCTURE",
        "NOT_CANONICAL_FOR_THIS_LANE",
        "UNAVAILABLE_EVIDENCE_GATED",
        "SUPPORTED_SYNTHETIC",
        "UNAVAILABLE_FOR_THIS_LANE",
    ],
}
ROUTES = {
    "REGULATION_TYPOLOGY": [
        "FATF_REC_2026",
        "FATF_VASP_2021",
        "FATF_UPDATE_2026",
        "FATF_DEFI_2026",
        "FINCEN_CVC_GUIDANCE_2019",
        "FINCEN_CVC_ADVISORY_2019",
        "FINCEN_KIOSK_2025",
        "FINCEN_SCAM_ALERT_2026",
        "FINCEN_SCAM_TRENDS_2026",
        "OFAC_VC_FAQS",
        "OFAC_VC_GUIDANCE_2021",
    ],
    "HISTORICAL_CASE": [
        "DOJ_AUDIA6_2026",
        "DOJ_FORCE_2015",
        "DOJ_HUIONE_2026",
        "DOJ_SCAM_FORFEITURE_2026",
    ],
    "THREAT_INTELLIGENCE": [
        "FINCEN_CVC_ADVISORY_2019",
        "FINCEN_KIOSK_2025",
        "FINCEN_SCAM_ALERT_2026",
        "FINCEN_SCAM_TRENDS_2026",
        "FATF_DEFI_2026",
        "FATF_UPDATE_2026",
    ],
}
FACTS = {
    "component_node_count",
    "component_edge_count",
    "node_count",
    "transaction_count",
    "time_span_source_units",
}
GOV_FIELDS = (
    "case_id_hash",
    "base_score",
    "calibrated_probability",
    "model_id",
    "model_fingerprint",
    "policy_fingerprint",
    "target_unit",
    "alert_tier",
    "alert",
    "abstain",
    "confidence",
)


def load(path: str, root: Path = ROOT) -> Any:
    """Read JSON or YAML with explicit UTF-8."""
    return yaml.safe_load((root / path).read_text(encoding="utf-8"))


def parent_checks(root: Path = ROOT, *, real_local: bool = True) -> list[dict[str, Any]]:
    """Replay historical parent bindings without changing the frozen parent."""
    out = []
    for row in read(root / "evaluation_registry/phase15_preflight.json")["parent_checks"]:
        if not real_local and row["path"].startswith("data/"):
            continue
        actual = file_sha256(root / row["path"])
        require(actual == row["expected_sha256"], "Phase14 changed: " + row["path"])
        out.append({"path": row["path"], "sha256": actual})
    return out


def select_strata(rows: list[dict[str, Any]], count: int = 6) -> list[dict[str, Any]]:
    """Round-robin sorted governance strata with salted stable-hash ordering only."""
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[row["alert_tier"]].append(row)
    for group in groups.values():
        group.sort(key=lambda r: fingerprint([SNAPSHOT, r["case_id_hash"]]))
    result: list[dict[str, Any]] = []
    while len(result) < count and any(groups.values()):
        for key in sorted(groups):
            if groups[key] and len(result) < count:
                result.append(groups[key].pop(0))
    require(len(result) == count, "insufficient eligible cases")
    return result


def graph_envelope(
    status: str = "UNAVAILABLE_EVIDENCE_GATED", evidence: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Serialize explicit absence, or require complete provenance for supported evidence."""
    require(
        status
        in {
            "SUPPORTED",
            "UNAVAILABLE_EVIDENCE_GATED",
            "UNAVAILABLE_MODEL_NOT_GRAPH_DEPENDENT",
            "UNAVAILABLE_NO_APPROVED_EXPLAINER",
        },
        "invalid graph status",
    )
    if status == "SUPPORTED":
        require(
            evidence is not None
            and all(
                evidence.get(k)
                for k in (
                    "model_fingerprint",
                    "explanation_fingerprint",
                    "source_subgraph",
                    "explainer_version",
                )
            ),
            "graph provenance required",
        )
    else:
        require(evidence is None, "unavailable graph cannot contain evidence")
    return {"schema_version": "1.0.0", "status": status, "evidence": evidence}


def render(case: dict[str, Any], family: str) -> tuple[str, dict[str, Any]]:
    """Render fixed templates from whitelisted evidence, never from retrieved content."""
    dataset = case["dataset"]
    if dataset == "amlsim" and family == "P094":
        raise ValueError("CAPABILITY_UNAVAILABLE_ARTIFACT_NOT_PERSISTED")
    require(family in FAMILIES.get(dataset, []), "NOT_APPLICABLE_SEMANTIC_POLICY")
    context = {
        "ethereum": "Ethereum account",
        "elliptic2": "Bitcoin Elliptic2 connected-component subgraph",
        "amlsim": "AMLSim synthetic source subgraph registered structural footprint",
    }[dataset]
    intent = "Retrieve AML investigation guidance and risk indicators."
    structured: dict[str, Any] = {}
    if family in {"P095", "P098"}:
        facts = case["structure"]
        require(
            bool(facts) and set(facts) <= FACTS and len(facts) <= 8,
            "unapproved structural semantics",
        )
        text = (
            context
            + ". "
            + "; ".join(
                k.replace("_", " ") + "=" + format(float(v), ".6g")
                for k, v in sorted(facts.items())
            )
            + ". "
            + intent
        )
        structured["structure"] = facts
        if family == "P098":
            motifs = case["motifs"][:3]
            require(bool(motifs), "motif evidence required")
            text += (
                " Synthetic STRUCTURAL PATTERN: "
                + ", ".join(m["motif_id"].replace("_", " ") for m in motifs)
                + ". These indicators are not proof of criminal activity."
            )
            structured["motifs"] = motifs
        return text, structured
    gov = case["governance"]
    require(
        bool(gov["policy_fingerprint"]) and bool(gov["model_fingerprint"]),
        "governance provenance required",
    )
    # Alert threshold state is the risk category. Full tiers would leak low confidence into P094.
    text = (
        context
        + ". Frozen governance risk category: "
        + ("above alert threshold" if gov["alert"] else "below alert threshold")
        + ". "
        + intent
    )
    structured["saved_prediction"] = {
        k: gov[k] for k in ("base_score", "model_id", "model_fingerprint", "policy_fingerprint")
    }
    if family == "P099":
        concepts = (
            ["manual review", "low confidence", "abstention"]
            if gov["abstain"]
            else ["high confidence", "priority review" if gov["alert"] else "deprioritized review"]
        )
        text += " Frozen governance: " + ", ".join(concepts) + "."
        structured["governance"] = gov
    if family == "P097":
        exp = case["explanation"]
        require(
            all(
                exp.get(k)
                for k in (
                    "explanation_checksum",
                    "model_fingerprint",
                    "target_hash",
                    "feature_order_fingerprint",
                )
            ),
            "TreeSHAP provenance required",
        )
        features = sorted(
            [f for f in exp["features"] if f["shap_value"] > 0],
            key=lambda f: (-f["shap_value"], f["feature_id"]),
        )[:5]
        safe = [f for f in features if f["semantics_status"] == "SEMANTICS_VERIFIED"]
        text += f" Saved TreeSHAP: {len(features)} selected model features increased the account-risk prediction."
        if safe:
            text += " Model features: " + ", ".join(f["display_name"] for f in safe) + "."
        text += " Unverified feature meanings are withheld. Attribution describes model behavior, not criminal causality."
        structured["explanation"] = {k: v for k, v in exp.items() if k != "features"} | {
            "features": features,
            "rendered_feature_names": len(safe),
        }
    return text, structured


def route_ids(chunks: list[dict[str, Any]], route: str) -> set[str]:
    """Resolve explicit registered source membership before ranking; no sanctions rows."""
    require(route in ROUTES, "unknown route")
    require(not set(ROUTES[route]) & {"OFAC_SDN", "OFAC_NON_SDN"}, "structured source prohibited")
    return {c["chunk_id"] for c in chunks if c["source_id"] in ROUTES[route]}


def build_cases(root: Path = ROOT) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Use saved governance, the complete SHAP cohort and registered structural matches."""
    import numpy as np

    bindings: dict[str, str] = {}

    def bind(path: str, expected: str | None = None) -> None:
        checksum = file_sha256(root / path)
        require(expected is None or checksum == expected, "case source checksum: " + path)
        bindings[path] = checksum

    preflight = read(root / "evaluation_registry/phase15_preflight.json")
    for row in preflight["available_case_artifacts"]:
        bind(row["path"], row["expected_sha256"])
    audit = load("evaluation_registry/phase11_artifact_audit.yaml", root)
    bind("evaluation_registry/phase11_artifact_audit.yaml")
    bind("evaluation_registry/ethereum_feature_provenance.yaml")
    bind("evaluation_registry/phase11_governance_policies.yaml")
    bind("evaluation_registry/phase11_escalation_contract.yaml")
    bind("evaluation_registry/phase9a_artifact_registry.yaml")
    # Project only permitted fields; do not inspect outcome_cohort, source_label or summaries.
    exp_fields = (
        "explanation_checksum",
        "explanation_id",
        "model_fingerprint",
        "model_id",
        "target_hash",
        "feature_order_fingerprint",
        "features",
        "non_causal",
        "output_space",
    )
    explanations = {}
    for line in (
        (root / "artifacts/phase9a/canonical_local_explanations.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ):
        raw = json.loads(line)
        exp = {k: raw[k] for k in exp_fields}
        explanations[exp["target_hash"]] = exp
    crosswalk = audit["models"][0]["test"]["phase9a_id_crosswalk"]
    cases = []
    for dataset, name in (
        ("ethereum", "ethereum_hgb"),
        ("elliptic2", "elliptic2_topology_free_native_context"),
    ):
        policy = next(
            p
            for p in load("evaluation_registry/phase11_governance_policies.yaml", root)["models"][
                name
            ]
            if p["scenario"] == "MEDIUM_CAPACITY"
        )
        population = [
            {k: r[k] for k in GOV_FIELDS}
            for r in read(root / f"artifacts/phase11/{name}-cases.json")
            if r["policy_fingerprint"] == policy["config_checksum"]
        ]
        require(
            len({r["case_id_hash"] for r in population}) == len(population),
            "duplicate governance case",
        )
        if dataset == "ethereum":
            require(
                all(crosswalk[r["case_id_hash"]] in explanations for r in population),
                "complete SHAP mapping required",
            )
        for gov in select_strata(population):
            case = {
                "case_id": "p15-" + fingerprint([dataset, gov["case_id_hash"]])[:24],
                "dataset": dataset,
                "stratum": gov["alert_tier"],
                "governance": gov,
                "graph_explanation": graph_envelope(),
            }
            if dataset == "ethereum":
                exp = explanations[crosswalk[gov["case_id_hash"]]]
                require(exp["model_id"] == gov["model_id"], "SHAP model identity mismatch")
                case["explanation"] = exp
            cases.append(case)
    manifest = read(root / "data/prepared/elliptic2/manifest.json")
    bind("data/prepared/elliptic2/manifest.json")
    bind(manifest["artifact"], manifest["artifact_sha256"])
    split = audit["models"][2]["test"]["split_fingerprint"]
    with np.load(root / manifest["artifact"], allow_pickle=False) as source:
        mapping = {
            hashlib.sha256(f"MDA-F|{split}|{int(cid)}".encode()).hexdigest(): i
            for i, cid in enumerate(source["component_id"])
        }
        for case in cases:
            if case["dataset"] == "elliptic2":
                idx = mapping[case["governance"]["case_id_hash"]]
                case["structure"] = {
                    k: int(source[k][idx]) for k in ("component_node_count", "component_edge_count")
                }
    motif_path = "data/prepared/amlsim/motifs/matches.jsonl"
    motif_manifest = read(root / "data/prepared/amlsim/motifs/manifest.json")
    motif_registration = next(
        r
        for r in load("evaluation_registry/phase3_artifacts.yaml", root)["artifacts"]
        if r["artifact_id"] == "amlsim-motif-matches-v1"
    )
    bind("evaluation_registry/phase3_artifacts.yaml")
    require(
        motif_registration["source_fingerprint"] == motif_manifest["input_checksum"]
        and motif_registration["config_fingerprint"] == motif_manifest["configuration_checksum"],
        "motif source/config lineage mismatch",
    )
    # Historical registry byte checksum is stale (SRC-PHASE15C-003); preserve it,
    # bind the current manifest, and verify its exact saved match payload checksum.
    bind("data/prepared/amlsim/motifs/manifest.json")
    bind(motif_path, motif_manifest["checksum"])
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for line in (root / motif_path).read_text(encoding="utf-8").splitlines():
        raw = json.loads(line)
        groups[raw["subgraph_id"]].append(
            {
                k: raw[k]
                for k in (
                    "motif_id",
                    "motif_instance_id",
                    "detector_version",
                    "node_ids",
                    "edge_ids",
                    "time_range",
                )
            }
        )
    selected: list[str] = []
    for family in [
        "directed_cycle",
        "fan_in",
        "hub_and_spoke",
        "rapid_pass_through",
        "transfer_chain",
        "MULTI",
    ]:
        eligible = [
            sid
            for sid, rows in groups.items()
            if sid not in selected
            and (
                len({r["motif_id"] for r in rows}) > 1
                if family == "MULTI"
                else any(r["motif_id"] == family for r in rows)
            )
        ]
        require(bool(eligible), "motif family unavailable")
        sid = min(eligible, key=lambda s: fingerprint([SNAPSHOT, s]))
        selected.append(sid)
        rows = groups[sid]
        cid = "p15-" + fingerprint(["amlsim", sid])[:24]
        motifs = []
        names = sorted({r["motif_id"] for r in rows}, key=lambda n: (n != family, n))[:3]
        for name in names:
            row = min(
                [r for r in rows if r["motif_id"] == name], key=lambda r: r["motif_instance_id"]
            )
            motifs.append(
                {
                    "motif_id": name,
                    "motif_name": name.replace("_", " "),
                    "instance_hash": fingerprint(row["motif_instance_id"]),
                    "detector_version": row["detector_version"],
                    "source_subgraph": cid,
                    "evidence_type": "SYNTHETIC_STRUCTURAL_DIAGNOSTIC",
                    "status": "SUPPORTED_SYNTHETIC",
                }
            )
        # These are exact unions of saved matched footprints, not claims of full source subgraphs.
        structure = {
            "node_count": len({n for r in rows for n in r["node_ids"]}),
            "transaction_count": len({e for r in rows for e in r["edge_ids"]}),
            "time_span_source_units": max(r["time_range"]["maximum"] for r in rows)
            - min(r["time_range"]["minimum"] for r in rows),
        }
        cases.append(
            {
                "case_id": cid,
                "dataset": "amlsim",
                "stratum": family,
                "structure": structure,
                "structure_scope": "UNION_OF_REGISTERED_MATCH_FOOTPRINTS",
                "motifs": motifs,
                "graph_explanation": graph_envelope(),
            }
        )
    return cases, bindings
