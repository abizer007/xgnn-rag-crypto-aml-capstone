from __future__ import annotations

from cetra_aml.schema_validation import validate_record


def test_experiment_metadata_schema_validation() -> None:
    record = {
        "schema_version": "1.0.0",
        "experiment_id": "EXP-001",
        "hypothesis": "contract smoke",
        "changed_variable": "none",
        "expected_observation": "schema accepts complete metadata",
        "stopping_rule": "single validation",
        "git_commit": "0" * 40,
        "configuration_checksum": "a" * 64,
        "dataset_checksum": "PENDING_VERIFICATION",
        "split_identifier": "synthetic-contract-only",
        "feature_manifest_identifier": "synthetic-contract-only",
        "seed": 7,
        "model": "none",
        "loss": "none",
        "imbalance_strategy": "none",
        "calibration_method": "none",
        "hardware": "CPU",
        "software_environment": "test",
        "start_time": "2026-08-01T00:00:00Z",
        "elapsed_time": 0.01,
        "peak_ram": 1.0,
        "peak_vram": 0.0,
        "checkpoint_path": "NOT_APPLICABLE",
        "predictions_path": "NOT_APPLICABLE",
        "explanations_path": "NOT_APPLICABLE",
        "retrieval_outputs_path": "NOT_APPLICABLE",
        "metrics": {},
        "failure_status": "SUCCEEDED",
    }
    validate_record(record, "experiment_result")


def test_prediction_schema_validation() -> None:
    validate_record(
        {
            "schema_version": "1.0.0",
            "prediction_id": "pred-1",
            "target_id": "tx-1",
            "target_type": "node",
            "predicted_label": "risk",
            "risk_score": 0.7,
            "model_id": "model-contract",
            "dataset_id": "synthetic-fixture",
            "split_id": "fixture",
        },
        "prediction_output",
    )


def test_explanation_schema_validation() -> None:
    validate_record(
        {
            "schema_version": "1.0.0",
            "explanation_id": "exp-1",
            "prediction_id": "pred-1",
            "method": "contract",
            "node_scores": {"tx-1": 1.0},
            "edge_scores": {},
            "feature_scores": {},
        },
        "explanation_mask",
    )


def test_retrieval_result_schema_validation() -> None:
    validate_record(
        {
            "schema_version": "1.0.0",
            "passage_id": "pass-1",
            "document_id": "doc-1",
            "title": "fixture",
            "publisher": "fixture",
            "source_location": "fixture",
            "checksum": "x",
            "text": "fixture text",
            "rank": 1,
            "score": 1.0,
        },
        "retrieved_passage",
    )


def test_report_schema_validation() -> None:
    validate_record(
        {
            "schema_version": "1.0.0",
            "report_id": "rep-1",
            "prediction_id": "pred-1",
            "corpus_version": "fixture",
            "retrieval_configuration_checksum": "x",
            "status": "INSUFFICIENT_EVIDENCE",
            "model_output": {},
            "documentary_evidence": [],
            "analyst_conclusions": [],
            "citations": [],
            "unsupported_claims": [],
            "citation_failures": [],
        },
        "investigation_report",
    )
