"""Fail-closed Phase22 evidence validation and separate readiness gates."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from cetra_aml.evaluation.phase21.contracts import ROOT, check_binding, digest, read
from cetra_aml.evaluation.phase21.metrics import metrics
from cetra_aml.evaluation.phase21.predictive import load_predictions
from cetra_aml.schema_validation import validate_record

from .contracts import TASKS, match, protocol


def blocked_contract(value: dict[str, Any]) -> None:
    """Reject fabricated metrics or completed scientific status in blocked lanes."""
    if value["blocker"] and (value["metrics"] is not None or value["status"] != "BLOCKED"):
        raise ValueError("BLOCKED_TASK_HAS_SCIENTIFIC_RESULT")


def validate(
    root: Path = ROOT,
    *,
    real_local: bool = False,
    core: bool = False,
    statistical: bool = False,
    scientific: bool = False,
) -> dict[str, Any]:
    """Check frozen protocol, ledger boundaries, exact run cells and data where available."""
    p = protocol(root, local=real_local)
    evidence = read(root / "evaluation_registry/phase22_evidence.json")
    if evidence["protocol_fingerprint"] != p["fingerprint"]:
        raise ValueError("EVIDENCE_PROTOCOL_MISMATCH")
    before = read(root / "evaluation_registry/phase22_ledger_baseline.json")["tasks"]
    after = read(root / "planning/master_work_breakdown.yaml")["tasks"]
    if len(after) != 200 or len({t["id"] for t in after}) != 200:
        raise ValueError("LEDGER_COVERAGE")
    for a, b in zip(before, after, strict=True):
        if a["id"] != b["id"] or (a["id"] not in TASKS and a != b):
            raise ValueError("OUT_OF_SCOPE_LEDGER_MUTATION")
        if a["id"] in TASKS and b["status"] != evidence["task_statuses"][a["id"]]:
            raise ValueError("LEDGER_EVIDENCE_MISMATCH")
    firewall = read(root / "evaluation_registry/phase22_firewall.yaml")
    if any(v is not False for k, v in firewall.items() if k != "schema_version"):
        raise ValueError("PHASE22_FIREWALL")
    rows = read(root / "evaluation_registry/phase22_statistics.json")["comparisons"]
    if len(rows) != len(p["comparisons"]):
        raise ValueError("MISSING_PREREGISTERED_COMPARISON")
    runs = [read(f) for f in (root / "evaluation_registry/phase22_runs").glob("*.json")]
    index = {r["run_id"]: r for r in runs}
    if len(index) != len(runs):
        raise ValueError("DUPLICATE_RUN")
    hist = read(root / "evaluation_registry/phase21_predictive_results.json")["results"]
    for r in runs:
        spec = next(x for x in p["models"] if x["id"] == r["model_id"])
        expected_id = "phase22-" + digest([p["fingerprint"], spec, r["seed"]])[:20]
        if (
            r["configuration"] != spec["configuration"]
            or r["seed"] not in p["seeds"]
            or r["run_id"] != expected_id
            or r["protocol_fingerprint"] != p["fingerprint"]
        ):
            raise ValueError("RUN_CONTRACT_CHANGED")
        if r["start_time"] < p["created_at"]:
            raise ValueError("EXECUTION_BEFORE_FREEZE")
        validate_record(
            read(root / f"evaluation_registry/phase22_experiments/{r['run_id']}.json"),
            "experiment_result",
        )
        if real_local and r["status"] == "VALID":
            check_binding(r["checkpoint"], root)
            pred, _ = load_predictions(r, hist, root)
            if metrics(pred) != r["metrics"]:
                raise ValueError("RAW_METRIC_PARITY_FAILURE")
    for row, spec in zip(rows, p["comparisons"], strict=True):
        validate_record(row, "phase22_ablation_result")
        if row["comparison"] != spec or row["protocol_fingerprint"] != p["fingerprint"]:
            raise ValueError("COMPARISON_NOT_PREREGISTERED")
        seeds = [v["seed"] for v in row["pairs"]]
        if len(seeds) != len(set(seeds)) or (row["status"] == "VALID" and seeds != p["seeds"]):
            raise ValueError("UNPAIRED_SEEDS")
        for pair in row["pairs"]:
            a, b = index[pair["parent_run"]], index[pair["variant_run"]]
            if a["model_id"] != spec["parent"] or b["model_id"] != spec["variant"]:
                raise ValueError("WRONG_PARENT_OR_VARIANT")
            if match(a, b, spec) != pair["shared_config_fingerprint"]:
                raise ValueError("SHARED_CONFIGURATION_CHANGED")
            if a["seed"] != pair["seed"]:
                raise ValueError("SEED_BINDING_CHANGED")
            for side, source in (("parent", a), ("variant", b)):
                if (
                    pair[side + "_prediction"] != source["prediction"]
                    or pair[side + "_metrics"] != source["metrics"]
                ):
                    raise ValueError("PAIR_SOURCE_CHANGED")
            for name, delta in pair["delta"].items():
                av, bv = a["metrics"][name], b["metrics"][name]
                expected = None if av is None or bv is None else bv - av
                if delta != expected:
                    raise ValueError("DELTA_CHANGED")
        if any(row[k] is not None for k in ("ci", "raw_p", "adjusted_p")):
            raise ValueError("UNSUPPORTED_AMLSIM_STATISTICS")
    for task in p["readiness"]:
        if task["blocker"]:
            blocked_contract(
                read(root / f"evaluation_registry/phase22_{task['task_id'].lower()}.json")
            )
    if evidence["task_statuses"]["P185"] == "complete":
        system = read(root / "evaluation_registry/phase22_p185.json")
        if system["before"] != system["after"] or system["package_count"] != 18:
            raise ValueError("PACKAGE_IDENTITY_MISMATCH")
        if real_local:
            for b in system["after"]:
                check_binding(b, root)
    if evidence["task_statuses"]["P179"] == "complete":
        for b in read(root / "evaluation_registry/phase22_p179.json")["bindings"]:
            check_binding(b, root)
    if scientific:
        raise ValueError("PHASE22_FULL_ABLATION_MATRIX_PENDING_UPSTREAM_HUMAN_EVIDENCE")
    if core and not evidence["core_ablation_ready"]:
        raise ValueError(
            "PARTIAL_CORE_ABLATIONS_COMPONENT_OR_DATA_BLOCKED: "
            + "; ".join(evidence["core_blockers"])
        )
    if statistical and not evidence["statistical_ready"]:
        raise ValueError(
            "PHASE22_STATISTICAL_INFERENCE_BLOCKED_NO_VALIDATED_AMLSIM_DEPENDENCE_GROUPS"
        )
    return {
        "status": "VALID",
        "decision": evidence["decision"],
        "runs": len(runs),
        "matched_comparisons": len(rows),
        "real_local": real_local,
        "core_ablation_ready": evidence["core_ablation_ready"],
        "statistical_ready": evidence["statistical_ready"],
        "scientific_ready": False,
    }
