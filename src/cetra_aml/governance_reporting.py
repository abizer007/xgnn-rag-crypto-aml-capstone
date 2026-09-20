"""Deterministic Phase 11 reporting and evidence registration, without test inference."""

from __future__ import annotations

import time
from collections import Counter
from pathlib import Path
from typing import Any, cast

import jsonschema  # type: ignore[import-untyped]
import numpy as np
import yaml

from cetra_aml import governance as g
from cetra_aml.data.local import sha256_file


def table(headers: list[str], rows: list[list[Any]]) -> str:
    """Render a stable, compact Markdown table."""

    def cell(value: Any) -> str:
        return f"{value:.6f}" if isinstance(value, float) else str(value)

    return "\n".join(
        ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
        + ["| " + " | ".join(cell(x) for x in row) + " |" for row in rows]
    )


def supplement(root: Path) -> None:
    """Persist missing validation curve diagnostics without changing frozen decisions."""
    path = "evaluation_registry/phase11_validation_diagnostics.json"
    if (root / path).exists():
        return
    started = time.perf_counter()
    result: dict[str, Any] = {
        "schema_version": "1.0.0",
        "models": {},
        "purpose": "VALIDATION_ONLY_CURVE_EXPORT_AFTER_FREEZE_NO_DECISION_CHANGE",
    }
    frozen = g.read(g.FIREWALL, root)
    for model in g.read(g.AUDIT, root)["models"]:
        key = model["key"]
        ids, labels, p = g.scores(model["validation"], root)
        # Original stage saved folds and aggregate metrics, but not held-out vectors.
        # Replay tiny calibrator fits once to export required validation curves.
        cv, outputs = g.crossfit(p, labels)
        state = frozen["models"][key]
        g.require(cv["selected"] == state["selected"], "crossfit replay selection mismatch")
        for m in g.METHODS:
            g.require(
                abs(
                    cv["methods"][m]["mean_fold_brier"]
                    - state["validation_crossfit"]["methods"][m]["mean_fold_brier"]
                )
                <= 1e-12,
                "crossfit replay mismatch",
            )
        outpath = f"artifacts/phase11/{key}-crossfit-probabilities.npz"
        np.savez_compressed(root / outpath, case_id_hash=ids, label=labels, **outputs)
        selected = outputs[state["selected"]]
        result["models"][key] = {
            "artifact": {"path": outpath, "sha256": sha256_file(root / outpath)},
            "reliability": {
                m: {
                    f"{kind}_{bins}": g.reliability(labels, outputs[m], bins, kind)
                    for kind in ("equal_width", "equal_mass")
                    for bins in (5, 10, 15)
                }
                for m in g.METHODS
            },
            "abstention": {
                str(c): g.abstention(labels, selected, state["thresholds"]["confidence"][str(c)])
                for c in g.COVERAGES
            },
            "capacity": [
                {
                    "threshold": state["thresholds"]["capacity"][str(b)],
                    **g.capacity(labels, selected >= state["thresholds"]["capacity"][str(b)], b),
                }
                for b in g.BUDGETS
            ],
        }
    result["elapsed_seconds"] = time.perf_counter() - started
    result["calibrator_fit_replay_count"] = 30
    g.write(path, result, root)


def report(root: Path = g.ROOT) -> dict[str, Any]:
    """Register honest model-specific conclusions and render the Phase 11 handoff."""
    evidence = g.read("evaluation_registry/phase11_evidence.json", root)
    g.require(
        g.read(g.FIREWALL, root)["status"] == "ASSESSED", "report requires completed assessment"
    )
    supplement(root)
    recovery = g.read(g.RECOVERY, root)
    audit = g.read(g.AUDIT, root)
    frozen = g.read(g.FIREWALL, root)
    calibration = g.read("evaluation_registry/phase11_calibration_results.json", root)["models"]
    capacity = g.read("evaluation_registry/phase11_alert_capacity.json", root)["models"]
    abstention = g.read("evaluation_registry/phase11_abstention.json", root)["models"]
    diagnostic = g.read("evaluation_registry/phase11_validation_diagnostics.json", root)
    claims: dict[str, Any] = {
        "C11-1": {
            "statement": "Post-hoc calibration improves Ethereum probability quality.",
            "status": "NOT_SUPPORTED",
            "scope": "Validation-selected identity; both alternatives worsen validation Brier.",
        },
        "C11-2": {
            "statement": "Platt improves Elliptic2 topology-free probability quality.",
            "status": "SUPPORTED",
            "scope": "Crossfit selection and single canonical saved-score assessment.",
        },
        "C11-3": {
            "statement": "Calibration preserves ranking for all methods.",
            "status": "NOT_SUPPORTED",
            "scope": "Platt preserves order; isotonic creates ties and reduces AP, including selected HGB isotonic.",
        },
        "C11-4": {
            "statement": "Confidence abstention provides uniformly useful automatic resolution.",
            "status": "NOT_SUPPORTED",
            "scope": "Elliptic2 abstentions contain most positives; manual-review burden must remain visible.",
        },
        "C11-5": {
            "statement": "Frozen capacity thresholds expose positive-capture/review-burden tradeoffs.",
            "status": "SUPPORTED",
            "scope": "Experimental per-task scenarios; threshold drift and ties can exceed nominal capacity.",
        },
        "C11-6": {
            "statement": "Deterministic escalation separates risk from future review.",
            "status": "SUPPORTED",
            "scope": "Local decision contract only; no grounded LLM execution.",
        },
    }
    for claim in claims.values():
        claim.update(
            evidence=[
                "phase11_calibration_results.json",
                "phase11_abstention.json",
                "phase11_alert_capacity.json",
            ],
            causal_claim=False,
            deployment_claim=False,
        )
    g.write(
        "evaluation_registry/research_claims_phase11.yaml",
        {"schema_version": "1.0.0", "claims": claims},
        root,
    )
    hypotheses = {
        "H11.1": {
            "status": "NOT_SUPPORTED",
            "finding": "Neither calibrator improves Ethereum crossfit Brier.",
        },
        "H11.2": {
            "status": "SUPPORTED_CANONICAL_ASSESSMENT",
            "finding": "Elliptic2 topology-free Platt improves validation and test Brier.",
        },
        "H11.3": {
            "status": "SUPPORTED_CANONICAL_ASSESSMENT",
            "finding": "Restricted to topology-free Platt: test probability quality improves with unchanged ranking; not universal.",
        },
        "H11.4": {
            "status": "INCONCLUSIVE",
            "finding": "Retained quality alone cannot establish benefit when abstention removes rare positives; policy-specific diagnostics only.",
        },
        "H11.5": {
            "status": "SUPPORTED_CANONICAL_ASSESSMENT",
            "finding": "All reported frozen-threshold scenarios exceed analytical random-review expectation at the same realized alert count.",
        },
        "H11.6": {
            "status": "SUPPORTED_SINGLE_PROTOCOL",
            "finding": "Deterministic hashes, thresholds, case replay and schema tests; no deployment claim.",
        },
    }
    g.write(
        "evaluation_registry/phase11_hypotheses.yaml",
        {"schema_version": "1.0.0", "hypotheses": hypotheses},
        root,
    )
    escalation = {
        "schema_version": "1.0.0",
        "task": "P066",
        "status": "partial",
        "decision_contract": "MODEL_AGNOSTIC_ESCALATION_CONTRACT_COMPLETE",
        "llm_execution": "DEFERRED_TO_PHASES_17_19",
        "schema": "src/cetra_aml/schemas/phase11_case.schema.json",
        "rules": {
            "HIGH_RISK": "p >= frozen capacity threshold",
            "LOW_CONFIDENCE": "max(p,1-p) < frozen confidence threshold",
            "ABSTENTION": "manual review; never drop or auto-clear",
        },
        "combined_review": "union(alert, abstain); report capacity overruns",
        "future_route": "INVESTIGATOR_OR_GROUNDED_LLM",
        "future_reviewer_may_change_frozen_score": False,
        "llm_executed": False,
    }
    g.write("evaluation_registry/phase11_escalation_contract.yaml", escalation, root)
    statuses = {f"P{i:03}": "partial" if i == 66 else "complete" for i in range(60, 69)}
    ledger_path = root / "planning/master_work_breakdown.yaml"
    ledger = yaml.safe_load(ledger_path.read_text(encoding="utf-8"))
    for task in ledger["tasks"]:
        if task["id"] in statuses:
            task.update(
                status=statuses[task["id"]],
                artifacts=[
                    "docs/phase_11_report.md",
                    "docs/risk_governance_contract.md",
                    "evaluation_registry/phase11_evidence.json",
                ],
                models_or_tools=["FROZEN_SCORE_POSTHOC_CPU_GOVERNANCE"],
                datasets=["ethereum_fraud", "elliptic2"],
            )
            task["blocking_conditions"] = (
                ["Actual grounded LLM execution deferred to Phases 17-19"]
                if task["id"] == "P066"
                else []
            )
    # Replace only nine task blocks; preserve all unrelated ledger formatting/content.
    text = ledger_path.read_text(encoding="utf-8")
    for task in ledger["tasks"]:
        if task["id"] in statuses:
            start = text.index("- id: " + task["id"] + "\n")
            end = text.find("\n- id: ", start + 1)
            replacement = yaml.safe_dump(
                [task], sort_keys=False, allow_unicode=True, width=100
            ).rstrip()
            text = text[:start] + replacement + text[end:]
    ledger_path.write_text(text, encoding="utf-8")
    counts = dict(Counter(str(t["status"]).lower() for t in ledger["tasks"]))
    evidence.update(
        status="VERIFIED"
        if evidence.get("verification", {}).get("status") == "PASS"
        else "IMPLEMENTED_PENDING_FINAL_VERIFICATION",
        decision="GOV-PATH-3_GOVERNANCE_MODEL_SPECIFIC",
        task_statuses=statuses,
        ledger={**counts, "total": 200},
        ledger_raw_status_counts=dict(Counter(t["status"] for t in ledger["tasks"])),
        validation_curve_export_seconds=diagnostic["elapsed_seconds"],
        recovery_evidence=g.RECOVERY,
        calibration_fit_replays=30,
        rationale="Ethereum retains identity; Elliptic2 calibrates well; confidence-only abstention is unsuitable for automatic rare-positive resolution.",
    )
    records = []
    for model in audit["models"]:
        key = model["key"]
        records.append(
            {
                "schema_version": "1.0.0",
                "experiment_id": "phase11-" + key,
                "hypothesis": "Validation-selected calibration and deterministic capacity governance",
                "changed_variable": "post-hoc calibration mapping; base predictor frozen",
                "expected_observation": "probability quality and review burden without a required favorable outcome",
                "stopping_rule": "one preregistered saved-score assessment; reject lineage mismatch",
                "git_commit": evidence["git_commit"],
                "configuration_checksum": frozen["protocol_fingerprint"],
                "dataset_checksum": model["validation"]["sha256"],
                "split_identifier": model["split_fingerprint"],
                "feature_manifest_identifier": model["model_fingerprint"],
                "seed": 42,
                "model": model["model_id"],
                "loss": "Brier selection; calibration logistic likelihood or isotonic squared error",
                "imbalance_strategy": "none; empirical validation prevalence",
                "calibration_method": calibration[key]["selected"],
                "hardware": "CPU; no CUDA",
                "software_environment": f"Python {evidence['python']}; sklearn {evidence['sklearn']}",
                "start_time": "UNKNOWN_NOT_RECORDED_PER_MODEL",
                "elapsed_time": evidence["calibration_seconds"] + evidence["assessment_seconds"],
                "peak_ram": -1,
                "peak_vram": 0,
                "peak_ram_scope": "UNMEASURED_MINUS_ONE_SENTINEL; elapsed_time is whole three-model calibration/assessment stage, not per-model runtime",
                "checkpoint_path": g.FIREWALL,
                "predictions_path": f"artifacts/phase11/{key}-cases.json",
                "explanations_path": "evaluation_registry/phase9a_local_explanations.json"
                if key == "ethereum_hgb"
                else "UNAVAILABLE",
                "retrieval_outputs_path": "NOT_EXECUTED",
                "metrics": calibration[key]["test"][calibration[key]["selected"]],
                "failure_status": "SUCCEEDED",
            }
        )
    recovery_record = next(
        record for record in records if record["experiment_id"] == "phase11-ethereum_hgb"
    ).copy()
    recovery_record.update(
        experiment_id="phase11-ethereum-artifact-recovery",
        hypothesis="Exact historical preprocessing checksums and validation metric parity",
        changed_variable="No scientific state changed; missing historical artifacts reconstructed",
        configuration_checksum=recovery["configuration_fingerprint"],
        dataset_checksum=recovery["dataset_fingerprint"],
        calibration_method="NONE_ARTIFACT_RECOVERY",
        start_time=recovery["recovery_timestamp"],
        elapsed_time=recovery["elapsed_seconds"],
        peak_ram_scope="UNMEASURED_MINUS_ONE_SENTINEL; timestamp is completion timestamp; elapsed is recovery stage",
        checkpoint_path="configs/models/phase9a/canonical.yaml",
        predictions_path=recovery["artifacts"]["predictions"]["path"],
        metrics=recovery["recovered_metrics"],
    )
    records.append(recovery_record)
    for record in records:
        jsonschema.validate(
            record, g.read("src/cetra_aml/schemas/experiment_result.schema.json", root)
        )
    g.write(
        "evaluation_registry/phase11_experiment_records.json",
        {"schema_version": "1.0.0", "records": records},
        root,
    )
    # Refresh hashes only for generated reporting additions, never frozen source evidence.
    paths = [a["path"] for a in evidence["artifacts"]]
    paths += [
        g.RECOVERY,
        g.AUDIT,
        "evaluation_registry/phase11_protocol.yaml",
        "evaluation_registry/phase11_validation_diagnostics.json",
        "evaluation_registry/research_claims_phase11.yaml",
        "evaluation_registry/phase11_hypotheses.yaml",
        "evaluation_registry/phase11_escalation_contract.yaml",
        "evaluation_registry/phase11_experiment_records.json",
    ]
    paths += [m["artifact"]["path"] for m in diagnostic["models"].values()]
    evidence["artifacts"] = [
        {"path": p, "sha256": sha256_file(root / p)} for p in sorted(set(paths))
    ]
    g.write("evaluation_registry/phase11_evidence.json", evidence, root)
    contract = """# Risk governance contract — Phase 11 v1

The versioned case schema is `src/cetra_aml/schemas/phase11_case.schema.json`.
Layer 1 `base_score` is immutable. Layer 2 `calibrated_probability` is a frozen
task-specific map. Layer 3 is the separate alert, abstention, rank, tier and escalation decision.
Probabilities from Ethereum account targets and Elliptic2 component targets are not interchangeable.

Calibration selection uses mean five-fold held-out Brier, then log loss, equal-width ECE,
joint logistic calibration slope/intercept quality, then identity/Platt/isotonic simplicity.
Brier is mean((p-y)^2), not a ranking metric. Platt uses logit(clip(p,1e-12,1-1e-12)),
logistic C=1e6, max_iter=1000 and tolerance 1e-10; isotonic uses clipped interpolation.
Raw logits are not consistently available across models, so the same recorded probability-logit
transformation is used. These are STANDARD_CALIBRATION methods, with no novelty claim.
All three full-validation mappings were frozen before their preregistered test comparison.
Calibration slope/intercept are descriptive joint logistic diagnostics with C=1e6;
their fitting on assessment labels never changes any prediction or policy.

Reliability uses equal-width and quantile bins, 5/10/15 bins with 10 primary.
Quantile duplicate edges collapse; empty bins carry null means and intervals, never fabricated rates.
95% Wilson intervals describe bin event-rate uncertainty, not individual risk credible intervals.
FINAL PERFORMANCE BOOTSTRAP CONFIDENCE INTERVALS REMAIN PHASE 21.

Confidence=max(p,1-p); normalized entropy=-(p log p+(1-p) log(1-p))/log(2),
with epsilon clipping at endpoints. Neither is epistemic uncertainty.
Abstain when confidence<c, with c from the lower validation confidence quantile for target coverage.
Targets are not guaranteed under distribution shift. Precision/recall/F1 among retained cases
use retained denominators; overall_positive_capture divides retained TP by all original positives.
Abstention routes to MANUAL_REVIEW, never disappears and never means legitimate.

Alert thresholds are inclusive validation order statistics at ceil(budget*N).
Ties may exceed capacity; frozen thresholds may produce a different test alert fraction.
Capacity-by-rank uses deterministic descending calibrated scores, then lexicographic hashes;
top-K is assessment-only descriptive ranking and does not set a deployed threshold.
Precision=TP/alerts; recall=TP/all positives; reviews_per_tp=alerts/TP (null at TP=0).
recall_per_100_alerts=100*recall/alerts. Capture lift at nominal budget=recall/budget.
Actual-alert lift=recall/actual alert fraction avoids understating burden when capacity overruns.
Random expected TP=review fraction*total positives. No monetary costs are assumed.

LOW/MEDIUM/HIGH_CAPACITY use 1/5/10% budgets; combined policies use the 90% validation
coverage threshold. Alert+confident gives TIER_A_PRIORITY_REVIEW; alert+abstain gives
TIER_B_REVIEW; nonalert+abstain gives TIER_C_LOW_CONFIDENCE_REVIEW; otherwise
TIER_D_DEPRIORITIZED. Combined workload is the union of alerts and abstentions.
No tier auto-clears a case. These are experimental scenarios, not staffing recommendations.

P066 deterministically escalates alert or abstained cases; reasons are HIGH_RISK,
LOW_CONFIDENCE and ABSTENTION. The future route is INVESTIGATOR_OR_GROUNDED_LLM.
No LLM, retrieval index, legal conclusion or query generator executes. Later reviewers cannot
alter the frozen score. Phase 12 may consume the schema as a case input contract.
Ethereum links tracked Phase 9A explanation IDs through checksum-verified source ID ordering;
no SHAP recomputation. Cases outside that tracked subset explicitly lack a reference.
Elliptic2 explanation status remains UNAVAILABLE_SEMANTICS_LIMITED.

Every policy carries model/calibrator fingerprints, thresholds, scenario, version and config checksum.
The complete private case arrays remain ignored; tracked records contain only hashed identifiers.
The recovered historical preprocessing is float64 with exact original checksums; the older float32
prepared artifact is CHECKSUM_MISMATCH_NOT_USED_FOR_MDA_D and is preserved for its original purpose.
"""
    (root / "docs/risk_governance_contract.md").write_text(contract, encoding="utf-8")
    sections = [
        "# Phase 11 — calibration, uncertainty and alert governance",
        "## Ethereum artifact reconstruction",
        table(
            ["State", "Historical expected", "Reconstructed", "Match"],
            [
                [
                    name,
                    recovery["expected_" + name + "_checksum"],
                    recovery[name + "_checksum"],
                    True,
                ]
                for name in ("mean", "scale")
            ],
        ),
        f"Float64; training split `{recovery['split_fingerprint']}`; feature order `{recovery['feature_order_fingerprint']}`. Validation/test statistics used: false. Exact checksum-gated historical reconstruction; no new preprocessing policy.",
        "## Validation prediction recovery",
        table(
            ["Metric", "Historical", "Recovered"],
            [
                [k, recovery["historical_metrics"][k], v]
                for k, v in recovery["recovered_metrics"].items()
            ],
        ),
        f"Maximum delta {recovery['maximum_metric_delta']}. Prediction SHA256 `{recovery['artifacts']['predictions']['sha256']}`; label `{recovery['label_checksum']}`; ID `{recovery['id_checksum']}`. Model 90983d5261aa: model fit 0, preprocessor fit API calls 0, test inference 0. Historical statistics were reconstructed from immutable train only.",
        "## 1. Status and scope",
        "GOV-PATH-3 — GOVERNANCE_MODEL_SPECIFIC. Eight tasks complete, P066 partial; exact final checks are recorded in phase_11_verification.md. No predictive model changed. Phase 9 graph explainers and Phase 10 remain evidence-gated.",
        "## 2-5. Entering evidence, eligible models and calibration lineage",
        "ARTIFACT_AUDIT_PASSED. See phase11_artifact_audit.yaml for exact frozen model IDs, validation/test checksums, split fingerprints, label and ID checksums. Eligibility is Ethereum HGB, MDA-F F0 HGB and F1 topology-free native context encoder. Elliptic historical protocol remains excluded; AMLSim synthetic evidence is separate.",
        "CROSS_FITTED_CALIBRATION_ON_REUSED_VALIDATION_PARTITION: validation was used for predictive development; it is out-of-base-fit but not pristine. No original base-model OOF exists.",
        "## 6-9. Methods, Platt, isotonic and validation-only selection",
        "Five stratified folds, seed 42. Select smallest mean fold Brier, with frozen probabilistic tie breakers. All full-validation maps and thresholds freeze before saved-test transformation; no test method promotion. No materiality floor. No ranking optimization.",
    ]
    for key, result in calibration.items():
        sections += [
            f"### {key} — selected {result['selected']}",
            table(
                [
                    "Method",
                    "CV Brier",
                    "Test Brier",
                    "LogLoss",
                    "ECE",
                    "Adaptive ECE",
                    "Slope",
                    "Intercept",
                    "PR-AUC",
                    "ROC-AUC",
                ],
                [
                    [
                        m + (" SELECTED" if m == result["selected"] else ""),
                        result["validation"][m]["mean_fold_brier"],
                        *[
                            result["test"][m][n]
                            for n in (
                                "brier",
                                "log_loss",
                                "ece",
                                "adaptive_ece",
                                "slope",
                                "intercept",
                                "pr_auc",
                                "roc_auc",
                            )
                        ],
                    ]
                    for m in g.METHODS
                ],
            ),
        ]
    sections += [
        "## 10-12. Reliability, intervals and canonical assessment",
        "Both Elliptic2 models improve Brier and ECE substantially. Ethereum retains identity and shows a test calibration slope below 1 despite very strong discrimination. Isotonic's ties reduce AP; no claim of universal ranking preservation is supported. Equal-width and equal-mass curves with Wilson 95% intervals and class-conditioned histograms are in phase11_reliability.json. Validation curve data are in phase11_validation_diagnostics.json. Plot styling is deferred; complete machine-readable curves are provided. Sparse bins have wide descriptive intervals. No formal significance or bootstrap comparison was run.",
        "## 13-14. Predictive confidence and abstention",
        "Confidence=max(p,1-p), not epistemic uncertainty. Retained-case quality does not erase abstained positives. At 90% target coverage, the topology-free model abstains on 404/415 positives; those cases remain manual-review obligations. This is not successful automatic resolution of rare suspicious cases.",
    ]
    sections.append(
        table(
            [
                "Model",
                "Target",
                "Coverage",
                "Abstained",
                "Abstained +",
                "Brier retained",
                "Precision",
                "Recall retained",
                "F1",
                "All-positive capture",
                "Error",
            ],
            [
                [
                    key,
                    c,
                    *[
                        abstention[key][str(c)][n]
                        for n in (
                            "coverage",
                            "abstained_count",
                            "abstained_positives",
                            "retained_brier",
                            "precision",
                            "recall",
                            "f1",
                            "overall_positive_capture",
                            "error_rate",
                        )
                    ],
                ]
                for key in calibration
                for c in (0.95, 0.9, 0.8)
            ],
        )
    )
    sections += [
        "## 15-16. Alert budgets and investigator capacity",
        "LOW/MEDIUM/HIGH scenarios are 1/5/10%; all predefined budgets follow. Thresholds stay unchanged from cross-fitted validation. Nominal budgets differ from actual workload; isotonic ties and distribution shift can cause overruns. See separate ranking and combined-governance tables in the machine-readable capacity artifact.",
        table(
            [
                "Model",
                "Budget",
                "Threshold",
                "Alerts",
                "Fraction",
                "TP",
                "FP",
                "Precision",
                "Recall",
                "Lift nominal",
                "Reviews/TP",
            ],
            [
                [
                    key,
                    r["budget"],
                    r["threshold"],
                    *[
                        r[n]
                        for n in (
                            "alerts",
                            "alert_fraction",
                            "tp",
                            "fp",
                            "precision",
                            "recall",
                            "capture_lift_at_budget",
                            "reviews_per_tp",
                        )
                    ],
                ]
                for key in calibration
                for r in capacity[key]["capacity_by_calibrated_threshold"]
            ],
        ),
        "## 17-20. Escalation, explanation linkage and cross-task interpretation",
        "P066 is a deterministic local contract only. Existing tracked Ethereum TreeSHAP examples have ID references; other references remain unavailable. No SHAP recomputation. Elliptic2 has no fabricated attribution or graph explanation. Calibrated probabilities are task-specific and do not constitute equivalent evidence across datasets. No case is declared legitimate, criminal or confirmed laundering.",
        "## 21. Hypotheses",
        table(
            ["ID", "Status", "Finding"],
            [[k, v["status"], v["finding"]] for k, v in hypotheses.items()],
        ),
        "## 22. Claims",
        table(["ID", "Status", "Scope"], [[k, v["status"], v["scope"]] for k, v in claims.items()]),
        "## 23. Compute and credit discipline",
        f"CPU only. Recovery {recovery['elapsed_seconds']:.3f}s; calibration {evidence['calibration_seconds']:.3f}s; assessment {evidence['assessment_seconds']:.3f}s; validation-curve export {diagnostic['elapsed_seconds']:.3f}s. Base-model training 0, new test inference 0, CUDA runs 0, large-data rebuilds 0. One replay of 30 tiny calibrator fits exported held-out vectors omitted from the initial freeze output; it reproduced frozen selection evidence and changed no decisions. Peak RAM was not measured (experiment-schema -1 sentinel), VRAM 0. A JSON scientific-notation/YAML parser mismatch blocked the first assessment before reservation or transformation; fixed by parsing JSON natively, with no protocol change. Full regression count and commands are in phase_11_verification.md.",
        "## 24. Limitations",
        "\n".join("- " + s for s in g.LIMITATIONS),
        "## 25. Task ledger and source conflicts",
        table(["Task", "Status"], [[k, v] for k, v in statuses.items()]),
        f"Ledger: {counts}; total 200. P060-P065 plus P067-P068 is eight completions, not the brief's seven. Immutable canonical numbering is preserved. Phase 11 bypasses deferred graph-explanation dependencies under the explicit evidence-gated user scope; Phase 9/10 tasks are not promoted.",
        "## 26. Phase 12 readiness",
        "The governed case schema is ready as an input contract. Phase 12 corpus work is not implemented. Downstream consumers must preserve task-specific probability semantics, abstentions and missing explanations. Final performance inference remains Phase 21.",
        "## Repository changes and reproduction",
        "New code: src/cetra_aml/governance.py and governance_reporting.py; schemas: phase11_case and phase11_evidence; targeted tests and Phase 11 validator; evaluation_registry/phase11_* and recovery evidence; docs/phase_11_report.md and risk_governance_contract.md. The ledger and generated execution plan are updated. Existing dirty MDA-E/MDA-F work is preserved.",
        'Clean clone: Python 3.11; `python -m pip install -e ".[dev,phase4,phase5,phase6,phase7,phase8,explainability]"`; run `python -m pytest tests/test_phase11.py -q` and `python scripts/validate_phase11.py`. Real-local recovery additionally requires lawful checksum-matching prepared Ethereum data, immutable indices and the frozen checkpoint; governance needs only registered saved score files and small checkpoints for checksum verification. Commands: `python -m cetra_aml.governance recover`, `audit`, `calibrate`, `assess`, `report`, in order. Completed valid stages verify existing evidence. No caches are rebuilt. Real-local files are ignored, so a clean clone alone cannot reproduce scientific results.',
        "Registered datasets unchanged: Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, Amazon Fraud. Unresolved source semantics, dataset terms and missing local primary PDFs remain in source_audit.yaml. Phase 1 itself implemented contracts only: no real integration, training, retrieval index, generated investigation report or dashboard; later phases supply the current research code.",
    ]
    (root / "docs/phase_11_report.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    return cast(dict[str, Any], evidence)
