"""Engineering metric references must remain distinct from relevance evaluation."""

import yaml

from cetra_aml.knowledge.provenance import ROOT


def test_phase14_engineering_metrics_are_registered_and_not_primary():
    registry = yaml.safe_load(
        (ROOT / "evaluation_registry/metrics.yaml").read_text(encoding="utf-8")
    )
    metrics = {m["id"]: m for m in registry["metrics"]}
    expected = {"index_integrity", "citation_lineage", "backend_parity", "engineering_latency"}
    tasks = yaml.safe_load(
        (ROOT / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    for task in tasks:
        if task["phase"] == 14:
            assert set(task["evaluation_metrics"]) == expected
    for key in expected:
        assert metrics[key]["primary_eligible"] is False
        assert metrics[key]["family"] == "retrieval_engineering"
        assert metrics[key]["implementation_status"] == "IMPLEMENTED_PHASE_14"


def test_future_relevance_metrics_remain_separate():
    registry = yaml.safe_load(
        (ROOT / "evaluation_registry/metrics.yaml").read_text(encoding="utf-8")
    )
    metrics = {m["id"]: m for m in registry["metrics"]}
    for key in ("recall_at_k", "precision_at_k", "mrr", "ndcg"):
        assert metrics[key]["family"] != "retrieval_engineering"
