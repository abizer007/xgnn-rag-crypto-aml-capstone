"""Validate Phase 11 tracked evidence; --real-local verifies ignored artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path

import jsonschema
import numpy as np

from cetra_aml import governance as g


def validate(root: Path = g.ROOT, *, real_local: bool = False) -> None:
    """Validate frozen lineage, selection, accounting, privacy and honest task states."""
    evidence = g.read("evaluation_registry/phase11_evidence.json", root)
    audit = g.read(g.AUDIT, root)
    recovery = g.read(g.RECOVERY, root)
    firewall = g.read(g.FIREWALL, root)
    schema = g.read("src/cetra_aml/schemas/phase11_evidence.schema.json", root)
    case_schema = g.read("src/cetra_aml/schemas/phase11_case.schema.json", root)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.Draft202012Validator.check_schema(case_schema)
    for path in [g.RECOVERY, g.AUDIT, g.FIREWALL, "evaluation_registry/phase11_evidence.json"] + [
        a["path"] for a in evidence["artifacts"] if a["path"].startswith("evaluation_registry/")
    ]:
        jsonschema.validate(g.read(path, root), schema)
    for a in evidence["artifacts"]:
        if real_local or a["path"].startswith("evaluation_registry/"):
            g.checked(a["path"], a["sha256"], root)
    g.require(audit["status"] == "ARTIFACT_AUDIT_PASSED", "audit incomplete")
    g.require(g.stable_sha256(audit) == firewall["audit_fingerprint"], "audit altered")
    g.require(
        g.stable_sha256(g.read("evaluation_registry/phase11_protocol.yaml", root))
        == firewall["protocol_fingerprint"],
        "protocol altered",
    )
    g.require(
        firewall["status"] == "ASSESSED" and firewall["test_calibration_assessment_count"] == 1,
        "test firewall invalid",
    )
    g.require(
        g.stable_sha256(firewall["models"]) == firewall["frozen_payload_fingerprint"],
        "frozen payload changed",
    )
    g.require(
        firewall["assessment_timestamp"] > firewall["freeze_timestamp"], "assessment before freeze"
    )
    g.require(
        not firewall["invalidations"] and not firewall["test_score_transformed_before_freeze"],
        "invalid assessment",
    )
    trial = next(
        r
        for r in g.read("evaluation_registry/mda_d_development_trials.yaml", root)["trials"]
        if r["configuration_fingerprint"] == recovery["configuration_fingerprint"]
    )
    for field in ("mean", "scale"):
        g.require(
            recovery[field + "_checksum"]
            == recovery["expected_" + field + "_checksum"]
            == trial["preprocessing"][field + "_checksum"],
            "historical preprocessing mismatch",
        )
    g.require(
        recovery["preprocessing_fingerprint"] == trial["preprocessing"]["fingerprint"]
        and recovery["model_fingerprint"] == trial["checkpoint_checksum"],
        "recovery lineage mismatch",
    )
    g.require(
        recovery["historical_metrics"] == recovery["recovered_metrics"],
        "historical recovery parity failed",
    )
    for k, v in recovery["historical_metrics"].items():
        g.require(v == trial["validation_metrics"][k], "historical metric changed")
    g.require(
        g.stable_sha256(recovery["feature_order"]) == recovery["feature_order_fingerprint"],
        "feature ordering changed",
    )
    calibration = g.read("evaluation_registry/phase11_calibration_results.json", root)["models"]
    capacity = g.read("evaluation_registry/phase11_alert_capacity.json", root)["models"]
    abstention = g.read("evaluation_registry/phase11_abstention.json", root)["models"]
    policies = g.read("evaluation_registry/phase11_governance_policies.yaml", root)["models"]
    reliability = g.read("evaluation_registry/phase11_reliability.json", root)["models"]
    for model in audit["models"]:
        key = model["key"]
        state = firewall["models"][key]
        g.require(
            state["model_fingerprint"] == model["model_fingerprint"]
            and state["validation_checksum"] == model["validation"]["sha256"]
            and state["test_checksum"] == model["test"]["sha256"],
            "score lineage mismatch",
        )
        methods = state["validation_crossfit"]["methods"]
        selected = min(
            g.METHODS,
            key=lambda m: (
                methods[m]["mean_fold_brier"],
                methods[m]["log_loss"],
                methods[m]["ece"],
                abs(methods[m]["slope"] - 1) + abs(methods[m]["intercept"]),
                g.METHODS.index(m),
            ),
        )
        g.require(
            selected == state["selected"] == calibration[key]["selected"],
            "test-driven calibration selection",
        )
        g.require(
            g.stable_sha256(state["mappings"][selected]) == state["calibrator_fingerprint"],
            "calibrator changed",
        )
        for m in g.METHODS:
            g.require(
                state["mappings"][m]["fit_partition"] == "validation", "invalid fit partition"
            )
            g.require(
                abs(float(np.mean(methods[m]["fold_brier"])) - methods[m]["mean_fold_brier"])
                <= 1e-12,
                "fold aggregation mismatch",
            )
            for name in (
                "equal_width_5",
                "equal_width_10",
                "equal_width_15",
                "equal_mass_5",
                "equal_mass_10",
                "equal_mass_15",
            ):
                bins = reliability[key][m][name]
                g.require(
                    sum(b["count"] for b in bins) == model["test"]["rows"],
                    "reliability count mismatch",
                )
                for b in bins:
                    if b["count"]:
                        g.require(
                            0 <= b["wilson95"][0] <= b["observed_fraction"] + 1e-12
                            and b["observed_fraction"] <= b["wilson95"][1] + 1e-12
                            and b["wilson95"][1] <= 1,
                            "invalid Wilson interval",
                        )
        for c in g.COVERAGES:
            row = abstention[key][str(c)]
            g.require(
                row["confidence_threshold"] == state["thresholds"]["confidence"][str(c)],
                "abstention threshold altered",
            )
            g.require(
                row["retained_count"] + row["abstained_count"] == model["test"]["rows"],
                "cases disappeared",
            )
            g.require(
                row["abstained_positives"] + row["abstained_negatives"] == row["abstained_count"],
                "abstention class accounting",
            )
        for row in capacity[key]["capacity_by_calibrated_threshold"]:
            g.require(
                row["threshold"] == state["thresholds"]["capacity"][str(row["budget"])],
                "test-derived threshold",
            )
            g.require(row["tp"] + row["fp"] == row["alerts"], "alert accounting")
        for policy in policies[key]:
            g.require(
                g.stable_sha256({k: v for k, v in policy.items() if k != "config_checksum"})
                == policy["config_checksum"],
                "policy fingerprint mismatch",
            )
            g.require(
                policy["threshold"] == state["thresholds"]["capacity"][str(policy["budget"])],
                "policy threshold mismatch",
            )
        if real_local:
            ids, labels, p = g.scores(model["test"], root)
            g.scores(model["validation"], root)
            folds = g.read(
                str(
                    g.checked(
                        state["folds_artifact"]["path"], state["folds_artifact"]["sha256"], root
                    ).relative_to(root)
                ),
                root,
            )
            held = []
            for fold in folds:
                g.require(
                    not set(fold["fit_indices"]).intersection(fold["held_indices"]),
                    "crossfit overlap",
                )
                held.extend(fold["held_indices"])
            g.require(
                sorted(held) == list(range(model["validation"]["rows"])), "fold coverage invalid"
            )
            cases = g.read(f"artifacts/phase11/{key}-cases.json", root)
            mapped = g.apply_map(state["mappings"][selected], p)
            ranks = np.empty(len(ids), dtype=np.int64)
            ranks[g.rank_order(ids, mapped)] = np.arange(1, len(ids) + 1)
            for index, policy in enumerate(policies[key]):
                batch = cases[index * len(ids) : (index + 1) * len(ids)]
                g.require(len(batch) == len(ids), "missing case records")
                for i, case in enumerate(batch):
                    # Full deterministic replay proves all scalar values and decisions.
                    g.require(
                        case
                        == g.govern(
                            str(ids[i]),
                            float(p[i]),
                            float(mapped[i]),
                            policy,
                            int(ranks[i]),
                            case["explanation_reference"],
                        ),
                        "case replay mismatch",
                    )
                for case in batch[:1]:
                    jsonschema.validate(case, case_schema)
            for row in capacity[key]["capacity_by_calibrated_threshold"]:
                expected = g.capacity(labels, mapped >= row["threshold"], row["budget"])
                g.require(
                    all(row[k] == v for k, v in expected.items()), "capacity recomputation mismatch"
                )
    escalation = g.read("evaluation_registry/phase11_escalation_contract.yaml", root)
    g.require(
        escalation["status"] == "partial" and not escalation["llm_executed"], "P066 dishonesty"
    )
    ledger = g.read("planning/master_work_breakdown.yaml", root)["tasks"]
    for task in ledger:
        if task["id"] in evidence["task_statuses"]:
            g.require(
                task["status"] == ("partial" if task["id"] == "P066" else "complete"),
                "task status mismatch",
            )
    for record in g.read("evaluation_registry/phase11_experiment_records.json", root)["records"]:
        jsonschema.validate(
            record, g.read("src/cetra_aml/schemas/experiment_result.schema.json", root)
        )
    if real_local:
        g.recover(root)  # idempotent checksum validation, never reconstruction/inference
    print(
        "Phase 11 validation PASS ("
        + ("real-local" if real_local else "tracked evidence/offline")
        + ")"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    validate(real_local=parser.parse_args().real_local)
