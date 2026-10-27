from __future__ import annotations

from typing import Any

from cetra_aml.evaluation.phase25e_evidence import consolidate_explainability
from cetra_aml.schema_validation import validate_record


def _case(cohort: str, deletion: float, random: float) -> dict[str, Any]:
    return {
        "cohort": cohort,
        "bounded_receptive_field_exactness_error": 0.0,
        "edge_occlusion": {
            "deletion_fidelity_absolute_probability_change": deletion,
            "random_deletion_fidelity_mean": random,
            "insertion_fidelity_absolute_probability_change_from_no_edges": deletion,
            "perturbation_top_k_jaccard": 1.0,
            "seed_101_vs_13_top_k_jaccard": 0.5,
            "sparsity_fraction": 0.5,
        },
    }


def test_explainability_recomputes_case_level_random_advantage() -> None:
    cases = [_case("true_positive", 0.2, 0.1) for _ in range(10)] + [
        _case("false_positive", 0.1, 0.2) for _ in range(10)
    ]
    source = {
        "status": "PASS_BOUNDED_OCCLUSION",
        "payload": {
            "cases": cases,
            "explainee": {"experiment_id": "example"},
            "comparison_seed_model": {"experiment_id": "comparison"},
            "aggregate": {
                "deletion_fidelity_mean": 0.15,
                "random_deletion_fidelity_mean": 0.15,
                "deletion_fidelity_advantage_over_random": 0.0,
                "insertion_fidelity_mean": 0.15,
                "reported_edge_sparsity_fraction_mean": 0.5,
                "perturbation_top_k_jaccard_mean": 1.0,
                "seed_top_k_jaccard_mean": 0.5,
                "maximum_exactness_error": 0.0,
            },
        },
    }
    result = consolidate_explainability(source)
    payload = result["payload"]
    assert result["test_partition_accessed"] is False
    assert payload["maximum_registered_recomputation_delta"] < 1e-12
    assert payload["case_level_deletion_advantage"]["positive_case_count"] == 10
    assert payload["case_level_deletion_advantage"]["negative_case_count"] == 10
    assert payload["cohort_counts"] == {"false_positive": 10, "true_positive": 10}
    validate_record(result, "phase25e_evidence")
