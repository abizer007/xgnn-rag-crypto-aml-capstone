from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from cetra_aml.data.__main__ import execute, parser
from cetra_aml.data.graphs import (
    account_transaction_graph,
    bipartite_graph,
    connected_components,
    structural_features,
    transaction_node_graph,
    validate_graph,
)
from cetra_aml.data.integrity import safe_extract
from cetra_aml.data.leakage import LeakagePolicy, audit_split
from cetra_aml.data.local import (
    discover_local_datasets,
    inventory_local_files,
    parse_source_file,
    role_records,
)
from cetra_aml.data.motifs import RISK_DISCLAIMER, detect_motifs, validate_motif_library
from cetra_aml.data.split_registry import (
    SplitImmutabilityError,
    build_split_manifest,
    validate_registered_split,
    write_immutable_manifest,
)
from cetra_aml.data.splits import (
    SplitConfig,
    entity_disjoint_split,
    group_aware_split,
    rolling_temporal_folds,
    stratified_random_split,
    subgraph_disjoint_split,
    temporal_split,
    typology_held_out_split,
    validate_split,
)
from cetra_aml.data.temporal import causal_transaction_features, validate_causality
from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]


def test_dataset_roles_cover_every_local_folder_and_nested_care_benchmarks() -> None:
    report = discover_local_datasets(ROOT / "data")
    assert report["valid"] is True
    mapping = {row["local_folder"]: row["canonical_identifiers"] for row in report["mappings"]}
    assert mapping["CARE-GNN"] == ["amazon_fraud_graph", "yelpchi"]
    assert mapping["Elliptic++"] == ["elliptic_plus_plus"]
    assert mapping["IBM AML"] == ["ibm_aml_synthetic"]
    assert len(role_records()) == 13


def test_source_parser_handles_spaces_multiple_urls_notes_and_malformed(tmp_path: Path) -> None:
    folder = tmp_path / "Folder With Spaces+Plus"
    folder.mkdir()
    source = folder / "source.txt"
    source.write_text(
        "https://example.test/a\nhttps://example.test/b\nrelease note\nhttp//broken\n",
        encoding="utf-8",
    )
    report = parse_source_file(source)
    assert report["multiple_urls"] is True
    assert report["notes"] == ["release note"]
    assert report["malformed"] == ["http//broken"]


def test_inventory_detects_html_saved_as_csv_and_zero_file(tmp_path: Path) -> None:
    # The registry does not map this temporary folder, but content detection is independent.
    (tmp_path / "Elliptic").mkdir()
    (tmp_path / "Elliptic" / "bad.csv").write_text("<html>login</html>", encoding="utf-8")
    (tmp_path / "Elliptic" / "empty.csv").touch()
    rows = inventory_local_files(tmp_path)
    assert any(row["html_disguised_as_data"] for row in rows)
    assert any(row["zero_byte"] for row in rows)


def test_archive_traversal_and_corruption_fail_closed(tmp_path: Path) -> None:
    unsafe = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(unsafe, "w") as bundle:
        bundle.writestr("../escape.txt", "bad")
    with pytest.raises(ValueError, match="unsafe archive member"):
        safe_extract(unsafe, tmp_path / "out")
    corrupt = tmp_path / "corrupt.zip"
    corrupt.write_bytes(b"PK\x03\x04partial")
    with pytest.raises(ValueError, match="unsupported archive"):
        safe_extract(corrupt, tmp_path / "out2")


def _records() -> list[dict[str, object]]:
    return [
        {
            "id": f"t{index}",
            "label": "fraud" if index % 4 == 0 else "non_fraud",
            "timestamp": index // 2,
            "entities": [f"a{index}", f"b{index}"],
        }
        for index in range(20)
    ]


def test_random_split_is_deterministic_stratified_and_disjoint() -> None:
    first = stratified_random_split(_records(), SplitConfig(seed=9))
    second = stratified_random_split(_records(), SplitConfig(seed=9))
    assert first == second
    assert validate_split(first, _records())["valid"] is True
    assert first["label_distributions"]["train"]["fraud"] > 0


def test_split_config_rejects_invalid_ratios() -> None:
    with pytest.raises(ValueError, match="sum to one"):
        SplitConfig(train_ratio=0.8, validation_ratio=0.2, test_ratio=0.2).validate()


def test_subgraph_disjoint_split_keeps_source_groups_together() -> None:
    records = [
        {"id": "a", "label": "fraud", "subgraph_id": "s1"},
        {"id": "b", "label": "fraud", "subgraph_id": "s1"},
        {"id": "c", "label": "fraud", "subgraph_id": "s2"},
        {"id": "d", "label": "fraud", "subgraph_id": "s3"},
    ]
    split = subgraph_disjoint_split(records)
    assignment = {
        identifier: partition
        for partition, identifiers in split["assignments"].items()
        for identifier in identifiers
    }
    assert assignment["a"] == assignment["b"]
    assert split["isolation"] == "SUBGRAPH_ID_DISJOINT"


def test_split_registry_is_schema_valid_checksum_verified_and_immutable(tmp_path: Path) -> None:
    ids = tmp_path / "ids.json"
    ids.write_text('["a", "b", "c"]\n', encoding="utf-8")
    from cetra_aml.data.integrity import sha256_file

    checksum = sha256_file(ids)
    partition = {
        "count": 1,
        "ids_file": "ids.json",
        "ids_checksum": checksum,
        "array": "ids",
        "selector": 0,
        "label_distribution": {"fraud": 1},
    }
    manifest = build_split_manifest(
        split_id="fixture_random_v1",
        dataset_id="fixture",
        dataset_fingerprint="d" * 64,
        strategy="RANDOM_STRATIFIED",
        seed=42,
        configuration_checksum="c" * 64,
        source_checksum_manifest="fixture-source.json",
        adapter_version="1.0.0",
        partitions={
            "train": dict(partition),
            "validation": dict(partition),
            "test": dict(partition),
        },
        constraints={
            "label_stratified": True,
            "entity_disjoint": False,
            "subgraph_disjoint": False,
            "temporal_ordered": False,
            "typology_disjoint": False,
        },
        unknown_label_policy="KEEP_AS_GRAPH_CONTEXT",
    )
    path = tmp_path / "manifest.json"
    first_checksum = write_immutable_manifest(path, manifest)
    assert write_immutable_manifest(path, manifest) == first_checksum
    assert validate_registered_split(path, repository_root=tmp_path)["valid"] is True
    changed = {**manifest, "dataset_fingerprint": "e" * 64}
    with pytest.raises(SplitImmutabilityError):
        write_immutable_manifest(path, changed)


def test_leakage_audit_detects_every_prohibited_contamination() -> None:
    common = {
        "label": "fraud",
        "timestamp": 2,
        "entities": ["shared-entity"],
        "subgraph_id": "shared-subgraph",
        "nodes": ["shared-node"],
        "component_id": "shared-component",
        "typology": "shared-typology",
        "feature_names": ["amount", "label"],
    }
    records = [{"id": name, **common} for name in ("train", "validation", "test")]
    report = audit_split(
        split_id="bad",
        dataset_id="fixture",
        assignments={"train": ["train"], "validation": ["validation"], "test": ["test"]},
        records=records,
        policy=LeakagePolicy(
            entity_disjoint=True,
            subgraph_disjoint=True,
            node_disjoint_subgraph=True,
            connected_component_disjoint=True,
            typology_disjoint=True,
            temporal_ordered=True,
        ),
    )
    assert report["passed"] is False
    codes = set(report["failures"])
    assert {
        "ENTITY_OVERLAP",
        "SUBGRAPH_OVERLAP",
        "NODE_OVERLAP",
        "CONNECTED_COMPONENT_OVERLAP",
        "TYPOLOGY_OVERLAP",
        "TIME_INVERSION",
        "DUPLICATE_RECORD_OVERLAP",
        "LABEL_DERIVED_FEATURE",
    } <= codes
    validate_record(report, "leakage_audit")


def test_temporal_split_keeps_ties_and_detects_tampering() -> None:
    records = _records()
    manifest = temporal_split(records)
    assert validate_split(manifest, records)["valid"] is True
    assignment = {
        identifier: split
        for split, identifiers in manifest["assignments"].items()
        for identifier in identifiers
    }
    assert assignment["t0"] == assignment["t1"]
    manifest["assignments"]["train"].append(manifest["assignments"]["test"][0])
    assert validate_split(manifest, records)["valid"] is False


def test_inductive_group_rolling_and_typology_splits() -> None:
    records = _records()
    inductive = entity_disjoint_split(records)
    assert validate_split(inductive, records)["valid"] is True
    grouped_records = [{**record, "group": int(str(record["id"])[1:]) // 2} for record in records]
    grouped = group_aware_split(grouped_records, "group")
    assert validate_split(grouped, grouped_records)["valid"] is True
    assert len(rolling_temporal_folds(records, folds=2)) == 2
    typology_records = [
        {"id": "a", "label": "fraud", "typology": "fan_in"},
        {"id": "b", "label": "fraud", "typology": "cycle"},
        {"id": "c", "label": "non_fraud", "typology": "normal"},
    ]
    held = typology_held_out_split(typology_records, "cycle", validation_typology="fan_in")
    assert held["assignments"]["test"] == ["b"]
    with pytest.raises(ValueError, match="not present"):
        typology_held_out_split(typology_records, "invented")


def _graph_edges() -> list[dict[str, object]]:
    return [
        {"id": "e1", "source": "a", "target": "c", "amount": 5.0, "timestamp": 1},
        {"id": "e2", "source": "b", "target": "c", "amount": 7.0, "timestamp": 2},
        {"id": "e3", "source": "d", "target": "c", "amount": 8.0, "timestamp": 3},
        {"id": "e4", "source": "c", "target": "x", "amount": 4.0, "timestamp": 4},
        {"id": "e5", "source": "c", "target": "y", "amount": 5.0, "timestamp": 5},
        {"id": "e6", "source": "c", "target": "z", "amount": 6.0, "timestamp": 6},
    ]


def test_role_aware_graph_views_and_stable_identifiers() -> None:
    graph = account_transaction_graph("fixture", _graph_edges())
    validate_record(graph, "canonical_graph")
    assert graph["directed"] is True
    assert len({edge["edge_id"] for edge in graph["edges"]}) == len(graph["edges"])
    repeated = account_transaction_graph("fixture", _graph_edges())
    assert graph["edges"] == repeated["edges"]
    transaction_graph = transaction_node_graph(
        "elliptic", [{"id": "t1"}, {"id": "t2"}], [{"source": "t1", "target": "t2"}]
    )
    assert transaction_graph["representation"] == "transaction_as_node"
    bipartite = bipartite_graph("elliptic_plus_plus", [{"left": "a", "right": "t"}])
    assert {node["node_type"] for node in bipartite["nodes"]} == {"address", "transaction"}


def test_structural_features_respect_edge_visibility_and_isolates() -> None:
    graph = account_transaction_graph("fixture", _graph_edges())
    graph["nodes"].append(
        {
            "graph_id": graph["graph_id"],
            "node_id": "isolated",
            "node_type": "account",
            "dataset_id": "fixture",
        }
    )
    full = structural_features(graph)
    selected = {graph["edges"][0]["edge_id"]}
    restricted = structural_features(graph, allowed_edge_ids=selected)
    by_id = {row["node_id"]: row for row in full["features"]}
    restricted_by_id = {row["node_id"]: row for row in restricted["features"]}
    assert by_id["c"]["in_degree"] == 3
    assert restricted_by_id["c"]["in_degree"] == 1
    assert by_id["isolated"]["total_degree"] == 0
    assert any("isolated" in component for component in connected_components(graph))


def test_graph_validation_reports_direction_multiedges_self_loops_and_isolates() -> None:
    graph = account_transaction_graph(
        "fixture",
        [
            {"id": "e1", "source": "a", "target": "b", "timestamp": 1},
            {"id": "e2", "source": "a", "target": "b", "timestamp": 2},
            {"id": "e3", "source": "b", "target": "b", "timestamp": 3},
        ],
    )
    graph["nodes"].append(
        {
            "graph_id": graph["graph_id"],
            "node_id": "isolated",
            "original_entity_identifier": "isolated",
            "node_type": "account",
            "dataset_id": "fixture",
        }
    )
    report = validate_graph(graph)
    assert report["valid"] is True
    assert report["multi_edge_count"] == 1
    assert report["self_loop_count"] == 1
    assert report["isolated_node_count"] == 1
    graph["edges"][0]["destination_node"] = "missing"
    assert validate_graph(graph)["valid"] is False


def test_causal_windows_are_deterministic_and_future_safe() -> None:
    transactions = [
        {"id": "a", "source": "u", "target": "v", "timestamp": 1, "amount": 4},
        {"id": "b", "source": "u", "target": "w", "timestamp": 2, "amount": 6},
        {"id": "c", "source": "x", "target": "v", "timestamp": 2, "amount": 8},
    ]
    first = causal_transaction_features(transactions, windows=[1, 24], wall_clock=False)
    second = causal_transaction_features(
        list(reversed(transactions)), windows=[1, 24], wall_clock=False
    )
    assert first == second
    future = {"id": "future", "source": "u", "target": "v", "timestamp": 100, "amount": 999}
    assert (
        validate_causality(transactions, [*transactions, future], windows=[24], wall_clock=False)[
            "valid"
        ]
        is True
    )
    with pytest.raises(ValueError, match="explicit timezone"):
        causal_transaction_features(transactions, windows=[1], wall_clock=True)


def test_event_count_windows_use_only_prior_stable_events() -> None:
    transactions = [
        {"id": "a", "source": "u", "target": "v", "timestamp": 1, "amount": 4},
        {"id": "b", "source": "u", "target": "w", "timestamp": 2, "amount": 6},
        {"id": "c", "source": "u", "target": "x", "timestamp": 3, "amount": 8},
    ]
    result = causal_transaction_features(
        transactions, windows=[24], event_count_windows=[2], wall_clock=False
    )
    rows = {row["record_id"]: row for row in result["features"]}
    assert rows["a"]["last_2_events_outgoing_count"] == 0
    assert rows["c"]["last_2_events_outgoing_count"] == 2
    assert rows["c"]["last_2_events_outgoing_amount"] == 10


def _canonical_motif_edges(rows: list[tuple[str, str, float, float]]) -> list[dict[str, object]]:
    return [
        {
            "edge_id": f"e{index}",
            "source_node": source,
            "destination_node": target,
            "timestamp": timestamp,
            "amount": amount,
        }
        for index, (source, target, timestamp, amount) in enumerate(rows)
    ]


def test_motif_families_positive_negative_overlap_and_stable_ids() -> None:
    positive = _canonical_motif_edges(
        [
            ("a", "c", 1, 10),
            ("b", "c", 2, 10),
            ("d", "c", 3, 10),
            ("c", "x", 4, 9),
            ("c", "y", 5, 9),
            ("c", "z", 6, 9),
            ("x", "q", 7, 8),
            ("y", "q", 8, 8),
            ("z", "q", 9, 8),
            ("q", "a", 10, 7),
        ]
    )
    first = detect_motifs(positive, minimum_degree=3, rapid_delay=10)
    second = detect_motifs(positive, minimum_degree=3, rapid_delay=10)
    assert first == second
    motifs = {match["motif_id"] for match in first["matches"]}
    assert {
        "fan_in",
        "fan_out",
        "gather_scatter",
        "scatter_gather",
        "directed_cycle",
        "rapid_pass_through",
    } <= motifs
    assert len(first["matches"]) > len(motifs)
    assert all(match["interpretation"] == RISK_DISCLAIMER for match in first["matches"])
    negative = detect_motifs(_canonical_motif_edges([("a", "b", 1, 20)]))
    assert negative["matches"] == []


def test_peeling_chain_like_detector_requires_decreasing_path_and_side_outputs() -> None:
    edges = _canonical_motif_edges(
        [
            ("a", "b", 1, 100),
            ("b", "c", 2, 80),
            ("b", "x", 2, 5),
            ("c", "d", 3, 60),
            ("c", "y", 3, 5),
        ]
    )
    result = detect_motifs(edges, minimum_chain_hops=3)
    peeling = [match for match in result["matches"] if match["motif_id"] == "peeling_chain"]
    assert peeling
    assert peeling[0]["time_range"] == {"minimum": 1.0, "maximum": 3.0, "semantics": "source"}
    assert peeling[0]["interpretation"] == RISK_DISCLAIMER


def test_motif_registry_has_all_required_definitions_and_safe_wording() -> None:
    report = validate_motif_library()
    assert report == {"valid": True, "motif_count": 20, "issues": []}
    assert "proof" in RISK_DISCLAIMER


def test_feature_registry_is_versioned_unique_and_schema_valid() -> None:
    import yaml

    registry = yaml.safe_load(
        (ROOT / "data_registry" / "features.yaml").read_text(encoding="utf-8")
    )
    validate_record(registry, "feature_registry")
    identifiers = [feature["feature_id"] for feature in registry["features"]]
    assert len(identifiers) == len(set(identifiers))


@pytest.mark.parametrize(
    ("command", "dataset_id", "expected_status"),
    [
        ("build-splits", "ieee_cis", "BLOCKED_SCHEMA"),
        ("build-graph", "amlworld", "BLOCKED_ACCESS"),
    ],
)
def test_blocked_phase3_dataset_operations_fail_closed(
    command: str, dataset_id: str, expected_status: str
) -> None:
    args = parser().parse_args([command, "--dataset", dataset_id])
    payload, status = execute(args)
    assert status == 1
    assert payload["status"] == expected_status


def test_mda_a_promoted_operations_follow_current_capabilities() -> None:
    split_payload, split_status = execute(
        parser().parse_args(["build-splits", "--dataset", "elliptic2"])
    )
    assert split_status == 0
    assert split_payload["status"] == "SUBGRAPH_READY"
    graph_payload, graph_status = execute(
        parser().parse_args(["build-graph", "--dataset", "ethereum_fraud"])
    )
    assert graph_status == 0
    assert graph_payload["status"] == "UNSUPPORTED"


@pytest.mark.data_integration
def test_real_amlsim_phase3_artifacts_when_local() -> None:
    raw = ROOT / "data" / "AMLSim" / "transactions.csv"
    if not raw.is_file():
        pytest.skip("amlsim: local transactions.csv absent")
    manifest = json.loads(
        (ROOT / "data" / "prepared" / "amlsim" / "manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["fixture"] is False
    assert manifest["row_count"] == 1_323_234
    split = json.loads(
        (ROOT / "data_registry" / "split_indices" / "amlsim" / "metadata.json").read_text(
            encoding="utf-8"
        )
    )
    assert sum(split["counts"]["temporal"].values()) == manifest["row_count"]


def test_application_evidence_is_infrastructure_not_datasets(tmp_path: Path) -> None:
    (tmp_path / "investigations").mkdir()
    (tmp_path / "dashboard").mkdir()
    report = discover_local_datasets(tmp_path)
    assert report["valid"] is True
    assert "investigations" in report["infrastructure_folders"]
    assert "dashboard" in report["infrastructure_folders"]
    (tmp_path / "unregistered_dataset").mkdir()
    assert discover_local_datasets(tmp_path)["valid"] is False


def test_source_links_may_live_in_explicitly_linked_dataset_catalog() -> None:
    import runpy

    check = runpy.run_path(str(ROOT / "scripts/validate_phase3.py"))["missing_documented_sources"]
    url = "https://example.test/source"
    assert check({url}, "[Catalog](docs/dataset_catalog.md)", url) == []
    assert check({url}, "No catalog link", url) == [url]
    assert check({url}, "[Catalog](docs/dataset_catalog.md)", "Missing source") == [url]
