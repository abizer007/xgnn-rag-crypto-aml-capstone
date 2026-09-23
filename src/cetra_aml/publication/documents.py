"""Evidence-bound cards, failure records and responsible-use publication text."""

from __future__ import annotations

from typing import Any

from .contracts import Asset, Sources, digest, evidence_class, literal
from .tables import COMMON, EV, SEEDS, projection

RESPONSIBLE_USE = """# Responsible use — CETRA-AML

CETRA-AML is a research and investigation-support system. It is not an autonomous
criminality detector, autonomous sanctions engine, legal decision system, replacement
for AML investigators, mechanism for automatic account closure, mechanism for automatic
SAR filing, or proof of money laundering. No model is currently validated for autonomous
operational deployment.

Human review is required for high-risk predictions, low-confidence predictions,
abstentions, report interpretation, regulatory application and case escalation.
Reviewers must independently verify source applicability and preserve uncertainty.

## Interpretation boundaries

- Model score != guilt; calibrated probability != legal probability.
- SHAP != causality; motif != criminal proof.
- Retrieved document != applicability; citation != semantic entailment.
- Historical case candidate != case match.
- Deprioritized != benign; abstention != safe. Unknown labels remain unknown.

## Jurisdiction and evidence

Regulatory/legal sources are jurisdiction- and date-sensitive. FATF global standards
are not automatically domestic law. Enforcement allegations are not convictions.
Structured OFAC records are separate from narrative retrieval. Structured sanctions
matching is not implemented as a live decision service. Frozen snapshots cannot
establish present sanctions status or legal applicability. This is a system-use
boundary, not legal advice or an update of source currentness.

## Scientific limits

Temporal drift, cross-chain shift, new laundering patterns, different exchange behavior,
feature schema changes, label quality and unknown entities can invalidate model behavior.
Graph topology should not be assumed to improve prediction universally: graph utility is
conditional and dataset-dependent. AMLSim provides controlled synthetic evidence, not
real criminal truth, real-world crime prevalence, operational detection accuracy or
regulatory performance. Historical test exposure and mixed CPU/CUDA seed execution
limit interpretation. Anonymous feature semantics must not be replaced with invented
behavioral names. Cross-dataset and Bitcoin-to-Ethereum transfer remain unevaluable.

Human relevance evaluation remains incomplete: no completed qrels or canonical retriever.
Retrieved evidence is not guaranteed complete, exhaustive, legally controlling or
authoritatively applicable. Generated investigation reports are not currently validated
for operational use. Real grounded-report generation and blinded human semantic-support
evaluation remain incomplete; no hallucination-performance claim exists. Provider/resource
failure cannot be replaced with synthetic claims of scientific success.

## Privacy and failure handling

Keep restricted evidence local. Use pseudonymous/checksummed case identifiers, minimize
case-level disclosure, and keep raw wallet addresses, personal information, secrets and
API keys out of publication outputs and logs. Dataset/corpus terms remain binding;
local access does not grant redistribution rights. Do not export partial human annotations.

Fail closed on missing sources, checksum mismatch, unknown semantics, unavailable
explanations, provider failure or insufficient evidence. Quarantine the affected artifact,
retain an auditable failure receipt and require human resolution. Never fill gaps with
guesses or silently map unknown/abstained examples to benign. No automated adverse action
is authorized by a risk score, attribution, motif, retrieved passage or generated report.

See [failure catalogue](failure_case_catalogue.md), [publication inventory](../publication_registry/phase23_publication_manifest.yaml)
and [reproduction requirements](../reproducibility/README.md).
"""


def build_cards(s: Sources) -> list[Asset]:
    """Build task/model-specific cards and all registered dataset cards."""
    cards: list[Asset] = []
    path = EV + "phase21_predictive_results.json"
    models: dict[tuple[str, str, str], list[int]] = {}
    for i, r in enumerate(s.read(path)["results"]):
        models.setdefault((r["dataset"], r["model"], r["split"]), []).append(i)
    for (dataset, model, split), indices in sorted(models.items()):
        rows = []
        for i in indices:
            r = s.read(path)["results"][i]
            fields = {
                k: k
                for k in [
                    "model",
                    "dataset",
                    "task_id",
                    "target_unit",
                    "split",
                    "seed",
                    "configuration",
                    "metrics",
                    "threshold_source",
                    "model_fingerprint",
                    "dataset_fingerprint",
                    "split_fingerprint",
                    "feature_fingerprint",
                    "resources",
                    "status",
                ]
                if k in r
            }
            rows.append(projection(s, path, f"/results/{i}", fields))
        note = (
            COMMON
            + " "
            + SEEDS
            + " Research detector estimating task-specific risk for evaluation/investigator review. Human review required; model score != guilt. No autonomous adverse action. Calibration/explanation support is not implied by a predictive result. See exact fingerprint-matched support below. Intrinsic explanations unavailable."
        )
        if dataset == "amlsim":
            note += " CONTROLLED_SYNTHETIC_EVIDENCE: not validated as a deployable real-world AML detector."
        if dataset == "ethereum_fraud":
            note += " All native feature semantics remain unverified; do not manufacture behavioral feature names."
        if dataset == "elliptic2":
            note += " Anonymous native fields; native-context/topology-free models are not explainable GNNs."
        rows[0]["evidence_class"] = literal(evidence_class(dataset))
        rows[0]["card_version"] = literal("phase23-card-v1")
        rows[0]["input_training_temporal_policy"] = literal(
            "Frozen configuration and split fingerprints above; preprocessing fitted on training only. No Phase23 refit. Unknown labels are never benign."
        )
        calibration = EV + "phase22_p179.json"
        matched = [
            j
            for j, c in enumerate(s.read(calibration)["results"])
            if c["model_fingerprint"]
            == s.read(path)["results"][indices[0]].get("model_fingerprint")
        ]
        rows[0]["calibration_support"] = literal(
            "FINGERPRINT_MATCHED_FROZEN_PHASE11" if matched else "UNAVAILABLE_FOR_THIS_FINGERPRINT"
        )
        for j in matched:
            rows.append(
                projection(
                    s,
                    calibration,
                    f"/results/{j}",
                    {
                        "calibration_method": "selected_calibrator",
                        "calibration_results": "calibrated_no_abstention",
                        "governance_caveats": "limitations",
                    },
                )
            )
        rows[0]["explanation_support"] = literal(
            "TreeSHAP historical Phase9A Ethereum HGB only; no intrinsic/causal or investigator-usefulness claim"
            if dataset == "ethereum_fraud" and model == "histogram_gradient_boosting"
            else "NOT_ESTABLISHED_FOR_THIS_CONFIGURATION"
        )
        name = digest([dataset, model, split])[:12]
        cards.append(Asset("model_" + name, f"{dataset} / {model} / {split}", rows, note, "P189"))
    # Phase22 architectures and component configurations have their own bound cards.
    path = EV + "phase22_seed_results.json"
    for i, r in enumerate(s.read(path)["studies"]):
        rows = [
            projection(
                s,
                path,
                f"/studies/{i}",
                {
                    k: k
                    for k in [
                        "model",
                        "mean",
                        "std",
                        "median",
                        "minimum",
                        "maximum",
                        "completed_seeds",
                        "missing_or_failed_seeds",
                    ]
                },
            )
        ]
        rows[0]["evidence_class"] = literal("CONTROLLED_SYNTHETIC")
        for j, run in enumerate(r["per_seed"]):
            rows.append(
                projection(
                    s,
                    path,
                    f"/studies/{i}/per_seed/{j}",
                    {
                        k: k
                        for k in [
                            "model",
                            "dataset",
                            "seed",
                            "configuration",
                            "checkpoint",
                            "split_fingerprint",
                            "feature_fingerprint",
                            "metrics",
                            "resources",
                            "device",
                        ]
                        if k in run
                    },
                )
            )
        cards.append(
            Asset(
                "model_phase22_" + r["model"],
                "AMLSim / " + r["model"],
                rows,
                "CONTROLLED_SYNTHETIC_EVIDENCE; not validated as a deployable real-world AML detector. "
                + SEEDS
                + " Research/investigation support only; human review required. No intrinsic explanation or calibration claimed. P170 direct temporal channel only; P174 relation values only; P175 subgraph BCE only. Unknown labels remain unknown. See component-value table and failure catalogue for negative findings.",
                "P189",
            )
        )

    dp, rp = "data_registry/datasets.yaml", "data_registry/dataset_roles.yaml"
    roles = s.read(rp)["roles"]
    for i, d in enumerate(s.read(dp)["datasets"]):
        j = next(j for j, r in enumerate(roles) if r["canonical_identifier"] == d["id"])
        row = projection(
            s,
            dp,
            f"/datasets/{i}",
            {k: k for k in d if k not in {"raw_data_path", "processed_data_path"}},
        )
        row.update(
            {
                "role_" + k: s.cell(rp, f"/roles/{j}/{k}")
                for k in roles[j]
                if k not in {"source_urls", "source_txt_path"}
            }
        )
        row["evidence_class"] = literal(evidence_class(d["id"], roles[j]["origin"]))
        row["redistribution"] = literal(
            "NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved"
        )
        used = [
            r["id"]
            for r in s.read(EV + "phase21_predictive_results.json")["results"]
            if r["dataset"] == d["id"]
        ]
        row["current_use"] = literal(
            "Phase21 predictive evidence; see dataset-specific table rows"
            if used
            else "No eligible Phase21 predictive result; registry remains in scope"
        )
        note = "Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. "
        if d["id"] in {"yelpchi", "amazon_fraud_graph", "ieee_cis"}:
            note += "Generic fraud/spam benchmark, not cryptocurrency AML ground truth. "
        if d["id"] == "amlsim":
            note += "Synthetic generator/scenario typologies, not real criminal truth; controlled component/mechanistic studies only. "
        if d["id"] == "ethereum_fraud":
            note += "Source audit documents duplicate/conflicting address labels; no claim that every source label is unambiguous. Native feature semantics unverified. "
        note += "Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied."
        cards.append(Asset("dataset_" + d["id"], d["canonical_name"], [row], note, "P190"))

    path = "knowledge_registry/phase13_normalized_snapshot.json"
    corpus_fields = [
        "snapshot_id",
        "parent_source_snapshot",
        "fingerprint",
        "source_count",
        "document_count",
        "structured_resource_count",
        "chunk_count",
        "anchor_count",
        "parser_fingerprint",
        "normalization_fingerprint",
        "chunking_fingerprint",
        "rights",
        "human_review_status",
    ]
    row = projection(s, path, "", {k: k for k in corpus_fields})
    row.update(
        projection(
            s,
            path,
            "/quality",
            {k: k for k in ["pages_processed", "native_text_pages", "ocr_pages", "empty_pages"]},
        )
    )
    rows = [row]
    sp = "knowledge_registry/phase12_v2_sources.json"
    for i, _ in enumerate(s.read(sp)["sources"]):
        rows.append(
            projection(
                s,
                sp,
                f"/sources/{i}",
                {
                    k: k
                    for k in [
                        "source_id",
                        "authority_type",
                        "source_kind",
                        "jurisdiction",
                        "publication_date",
                        "publication_date_note",
                        "document_version",
                        "procedural_status",
                        "currentness",
                        "licensing_status",
                        "redistribution_status",
                        "canonical_grounding_allowed",
                    ]
                },
            )
        )
    rows.append(
        projection(
            s,
            "knowledge_registry/phase14_retrieval_snapshot.json",
            "",
            {k: k for k in ["snapshot_id", "parent_fingerprint", "fingerprint", "chunk_count"]},
        )
    )
    cards.append(
        Asset(
            "knowledge_corpus_card",
            "Knowledge corpus card",
            rows,
            "Native extraction and normalization; OCR use is reported above, not inferred. Deduplication and exclusion diagnostics remain in the bound Phase13 manifest. Structured OFAC resources are separate from narrative retrieval; no live sanctions matching. Dates/currentness/procedural status are source-scoped; allegations are not convictions. Retrieval engineering exists but human relevance evaluation is incomplete: no final human qrels, canonical retriever or claim of grounding effectiveness. Restricted documents, raw text, private annotations and model weights are excluded from this publication package.",
            "P191",
        )
    )
    return cards


def build_failures(s: Sources, tables: list[Asset]) -> Asset:
    """Catalogue observed scientific failures separately from upstream resource blockers."""
    rows: list[dict[str, dict[str, Any]]] = []

    def add(
        category: str,
        phase: str,
        subject: str,
        evidence: dict[str, Any],
        kind: str,
        implication: str,
    ) -> None:
        rows.append(
            {
                "failure_id": literal(f"F23-{len(rows) + 1:03d}"),
                "category": literal(category),
                "phase": literal(phase),
                "dataset_task_component": literal(subject),
                "observed_behavior": evidence,
                "kind": literal(kind),
                "cause": literal(
                    "UNKNOWN unless established in source; no inferred causal attribution"
                ),
                "certainty": literal("OBSERVED"),
                "implication": literal(implication),
                "mitigation_status": literal("Disclose; no new scientific work in Phase23"),
                "publication_suitability": literal("AGGREGATE_ONLY_NO_CASE_IDENTIFIERS"),
            }
        )

    path = EV + "phase21_predictive_results.json"
    for i, r in enumerate(s.read(path)["results"]):
        if r["metrics"]["predicted_positive_count"] == 0:
            add(
                "THRESHOLD_POSITIVE_COLLAPSE",
                "Phase21",
                r["dataset"] + "/" + r["model"],
                s.cell(path, f"/results/{i}/metrics"),
                "SCIENTIFIC_FAILURE",
                "Fixed threshold can predict no positives despite a ranking score; scope is one saved result set.",
            )
    path = EV + "phase22_negative_findings.json"
    for i, r in enumerate(s.read(path)["collapsed_runs"]):
        add(
            "THRESHOLD_POSITIVE_COLLAPSE",
            "Phase22",
            "amlsim/" + r["model"],
            s.cell(path, f"/collapsed_runs/{i}"),
            "SCIENTIFIC_FAILURE",
            "One registered Phase22 run; do not pool its denominator with Phase21.",
        )
    for i, r in enumerate(s.read(path)["comparisons"]):
        add(
            "COMPONENT_VALUE_AND_INSTABILITY",
            "Phase22",
            r["id"],
            s.cell(path, f"/comparisons/{i}"),
            "SCIENTIFIC_FAILURE" if r["value"] != "MATERIAL_POSITIVE" else "SCIENTIFIC_CONTEXT",
            "Retain negative/unstable findings and weak auxiliary value; no universal architecture or successful contrastive-pretraining claim.",
        )
    for table in tables:
        if table.id == "blocked_studies":
            for row in table.rows:
                add(
                    "MISSING_SCIENTIFIC_PREREQUISITE",
                    "Phase21/22",
                    row["task"]["value"],
                    row["blocker"],
                    "ENGINEERING_BLOCKER",
                    str(row["required_missing_evidence"]["value"]),
                )
    for category, file, pointer, implication in [
        (
            "GRAPH_UTILITY_NOT_SUPPORTED",
            "phase21_graph_utility.json",
            "/evidence/aggregates",
            "Matched historical development evidence only; topology is not universally useful.",
        ),
        (
            "TEMPORAL_GENERALIZATION",
            "phase21_temporal_results.json",
            "/results",
            "Different test populations; no causal attribution to split alone.",
        ),
        (
            "BETWEEN_RUN_VARIABILITY",
            "phase21_seed_results.json",
            "/studies",
            "Mixed device and seed variation; no pure seed causal interpretation.",
        ),
        (
            "TYPOLOGY_AND_SIMULATOR_LIMITS",
            "phase21_typology_results.json",
            "/limitations",
            "Simulator-grounded typology evidence, not real crime ground truth.",
        ),
        (
            "EXPLANATION_LIMITS",
            "phase21_explanation_results.json",
            "/limitations",
            "No causal SHAP or intrinsic explanation claim.",
        ),
    ]:
        # Seed studies contain checkpoints and trace data; bind only aggregate fields.
        if category == "BETWEEN_RUN_VARIABILITY":
            for i, r in enumerate(s.read(EV + file)["studies"]):
                add(
                    category,
                    "Phase21",
                    r["dataset"] + "/" + r["model"],
                    s.cell(EV + file, f"/studies/{i}/std"),
                    "SCIENTIFIC_CONTEXT",
                    implication,
                )
        else:
            add(
                category,
                "Phase21",
                "See bound source scope",
                s.cell(EV + file, pointer),
                "SCIENTIFIC_FAILURE",
                implication,
            )
    for i, r in enumerate(s.read(EV + "phase22_p179.json")["results"]):
        add(
            "CALIBRATION_TRADEOFF",
            "Phase11/22",
            r["model"],
            s.cell(EV + "phase22_p179.json", f"/results/{i}/delta"),
            "SCIENTIFIC_FAILURE",
            "Probability quality and ranking can change differently; abstention requires review.",
        )
    for key in [
        "decision_name",
        "local_execution_status",
        "canonical_reports_successful",
        "report_quality_evaluation",
    ]:
        add(
            "PROVIDER_RESOURCE_AND_REPORT_BLOCKER",
            "Phase17",
            "Qwen real-context report generation",
            s.cell(EV + "phase17_evidence.json", "/payload/" + key),
            "ENGINEERING_BLOCKER",
            "Real reports remain absent; no provider recovery or report-quality claim in Phase23.",
        )
    add(
        "QWEN_CUDA_OOM",
        "Phase17",
        "Qwen diagnostic real-context attempt",
        s.cell(EV + "phase17_diagnostic.json", "/payload/diagnostic/failure"),
        "ENGINEERING_BLOCKER",
        "Established runtime CUDA out-of-memory receipt; not a scientific model-quality finding.",
    )
    return Asset(
        "failure_catalogue",
        "Failure-case catalogue",
        rows,
        "Scientific failure modes and engineering/resource prerequisites are separate. Observations do not establish causes. No raw wallet addresses or private case content. Phase21/22 threshold-collapse populations are reported separately.",
        "P188",
    )
