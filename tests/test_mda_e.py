"""Focused offline tests for the MDA-E native-feature graph utility gate."""

from __future__ import annotations

import json
import sqlite3
import struct
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml
from jsonschema import Draft202012Validator
from sklearn.ensemble import HistGradientBoostingClassifier

from cetra_aml.data.mda_e import (
    EDGE_FEATURE_COUNT,
    NODE_FEATURE_COUNT,
    Elliptic2NativeIndex,
    SplitAwareFeatureProcessor,
)
from cetra_aml.data.mda_e_packed import PackedContext
from cetra_aml.evaluation.mda_e import (
    epoch_random_seed,
    freeze_configuration,
    frozen_configuration_id,
    initialize_firewall,
    reserve_test_access,
    serialize_evidence,
    topology_control,
)
from cetra_aml.models.subgraph import EdgeAwareSubgraphClassifier

ROOT = Path(__file__).resolve().parents[1]


def _blob(count: int, offset: float = 0.0) -> bytes:
    return struct.pack(f"<{count}f", *(offset + index for index in range(count)))


def _index(path: Path, *, omit_node: int | None = None) -> Elliptic2NativeIndex:
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE nodes (node_id INTEGER PRIMARY KEY, features BLOB NOT NULL);
        CREATE TABLE edges (
          source_row INTEGER PRIMARY KEY, source INTEGER NOT NULL, target INTEGER NOT NULL,
          tx_id INTEGER NOT NULL, features BLOB NOT NULL
        );
        CREATE INDEX edges_source_index ON edges(source, target, tx_id, source_row);
        CREATE INDEX edges_target_index ON edges(target, source, tx_id, source_row);
        """
    )
    connection.execute("INSERT INTO metadata VALUES (?, ?)", ("index_version", '"fixture"'))
    for node in (10, 20, 30, 40):
        if node != omit_node:
            connection.execute("INSERT INTO nodes VALUES (?, ?)", (node, _blob(43, float(node))))
    edges = [(1, 10, 20, 100), (2, 20, 30, 101), (3, 40, 10, 102), (4, 10, 10, 103)]
    connection.executemany(
        "INSERT INTO edges VALUES (?, ?, ?, ?, ?)",
        [(row, source, target, tx, _blob(95, float(row))) for row, source, target, tx in edges],
    )
    connection.commit()
    connection.close()
    return Elliptic2NativeIndex(path)


def test_exact_native_feature_registry_and_prohibited_fields() -> None:
    registry = yaml.safe_load(
        (ROOT / "evaluation_registry/mda_e_elliptic2_feature_registry.yaml").read_text(
            encoding="utf-8"
        )
    )
    assert len(registry["node_fields"]) == NODE_FEATURE_COUNT == 43
    assert len(registry["edge_fields"]) == EDGE_FEATURE_COUNT == 95
    assert [row["source_column_name"] for row in registry["node_fields"]] == [
        f"feat#{index}" for index in range(1, 44)
    ]
    assert [row["source_column_name"] for row in registry["edge_fields"]] == [
        f"feat#{index}" for index in range(1, 96)
    ]
    excluded = {row["source_column_name"] for row in registry["excluded_source_columns"]}
    assert excluded == {"clId", "clId1", "clId2", "txId", "ccId", "ccLabel"}
    for row in [*registry["node_fields"], *registry["edge_fields"]]:
        assert row["model_eligible"] or row["exclusion_reason"] == "TRAIN_CONSTANT"


def test_train_only_processor_ignores_validation_and_test_statistics() -> None:
    first = np.asarray([[1.0, 2.0], [3.0, np.nan], [100.0, 200.0]], dtype=np.float32)
    second = first.copy()
    second[2] = [-1000.0, -2000.0]
    train = np.asarray([0, 1], dtype=np.int64)
    processor_first = SplitAwareFeatureProcessor.fit(first, train)
    processor_second = SplitAwareFeatureProcessor.fit(second, train)
    assert processor_first.fingerprint == processor_second.fingerprint
    np.testing.assert_array_equal(
        processor_first.transform(first)[:2], processor_second.transform(second)[:2]
    )
    assert processor_first.audit()["validation_or_test_statistics_used"] is False
    without_indicators = SplitAwareFeatureProcessor.fit(first, train, add_missing_indicators=False)
    assert without_indicators.transform(first).shape[1] == int(without_indicators.keep.sum())


def test_disk_lookups_and_deterministic_bounded_one_hop(tmp_path: Path) -> None:
    index = _index(tmp_path / "native.sqlite")
    nodes = index.lookup_nodes([30, 10, 10])
    assert [node.identifier for node in nodes] == [10, 30]
    edges = index.incident_edges([10])
    assert [(edge.source, edge.target, edge.transaction_id) for edge in edges] == [
        (10, 10, 103),
        (10, 20, 100),
        (40, 10, 102),
    ]
    first = index.bounded_one_hop([10], maximum_added_nodes=1, maximum_edges=2)
    second = index.bounded_one_hop([10], maximum_added_nodes=1, maximum_edges=2)
    assert first.node_ids.tolist() == [10, 20]
    assert first.edge_index.shape == (2, 2)
    assert first.edge_features.shape == (2, 95)
    assert first.audit["added_node_count"] <= 1
    assert first.audit["edge_count"] <= 2
    assert first.audit["fingerprint"] == second.audit["fingerprint"]
    np.testing.assert_array_equal(first.edge_features, second.edge_features)


def test_missing_selected_endpoint_fails_closed(tmp_path: Path) -> None:
    index = _index(tmp_path / "missing.sqlite", omit_node=20)
    with pytest.raises(ValueError, match="missing 1 selected endpoints"):
        index.bounded_one_hop([10], maximum_added_nodes=1, maximum_edges=3)


def test_controls_are_reproducible_and_feature_preserving() -> None:
    edges = np.asarray([[0, 1, 2], [1, 2, 0]], dtype=np.int64)
    features = np.arange(15, dtype=np.float32).reshape(3, 5)
    real = topology_control(edges, features, "real", seed=42)
    none = topology_control(edges, features, "none", seed=42)
    shuffled = topology_control(edges, features, "shuffled", seed=42)
    repeated = topology_control(edges, features, "shuffled", seed=42)
    np.testing.assert_array_equal(real.edge_features, features)
    np.testing.assert_array_equal(none.edge_index[0], none.edge_index[1])
    np.testing.assert_array_equal(none.edge_features, features)
    np.testing.assert_array_equal(shuffled.edge_features, features)
    np.testing.assert_array_equal(shuffled.edge_index, repeated.edge_index)
    np.testing.assert_array_equal(np.sort(shuffled.edge_index[1]), np.sort(edges[1]))
    assert shuffled.audit["labels_used"] is False
    assert shuffled.audit["node_features_changed"] is False


def _packed_fixture(tmp_path: Path) -> PackedContext:
    arrays = {
        "component_index": np.asarray([0, 1], dtype=np.int64),
        "shard_component_offsets": np.asarray([0, 2], dtype=np.int64),
        "node_offsets": np.asarray([0, 4, 6], dtype=np.int64),
        "edge_offsets": np.asarray([0, 3, 4], dtype=np.int64),
        "node_features": np.arange(24, dtype=np.float32).reshape(6, 4),
        "edge_features": np.arange(12, dtype=np.float32).reshape(4, 3),
        "edge_index": np.asarray([[0, 1, 2, 0], [1, 2, 3, 1]], dtype=np.int64),
        "core_mask": np.asarray([True, True, False, False, True, False], dtype=np.bool_),
    }
    shuffled = arrays["edge_index"][1].copy()
    for component, start, stop in ((0, 0, 3), (1, 3, 4)):
        rng = np.random.default_rng((42 * 1_000_003 + component * 97_409) % (2**63 - 1))
        shuffled[start:stop] = shuffled[start:stop][rng.permutation(stop - start)]
    arrays["shuffled_target_s42"] = shuffled
    records = {}
    for name, array in arrays.items():
        path = tmp_path / f"{name}.npy"
        np.save(path, array, allow_pickle=False)
        records[name] = {
            "path": path.relative_to(tmp_path).as_posix(),
            "shape": list(array.shape),
            "dtype": str(array.dtype),
            "sha256": "NOT_CHECKED_FIXTURE",
        }
    manifest = {
        "counts": {"components": 2, "nodes": 6, "edges": 4},
        "arrays": records,
        "fingerprint": "fixture",
    }
    return PackedContext.open(tmp_path, manifest, verify_checksums=False)


def test_packed_control_batches_preserve_alignment_without_sqlite_or_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    packed = _packed_fixture(tmp_path)
    monkeypatch.setattr(
        sqlite3,
        "connect",
        lambda *_args, **_kwargs: pytest.fail("packed batch fetch opened SQLite"),
    )
    partition = np.asarray([0, 1], dtype=np.int64)
    labels = np.asarray([0, 1], dtype=np.int64)
    batches = {
        control: next(
            packed.batches(
                partition,
                partition_labels=labels,
                batch_size=1024,
                seed=42,
                epoch=-1,
                control=control,
            )
        )
        for control in ("real", "none", "shuffled")
    }
    for key in ("component_ids", "labels", "nodes", "edge_features", "batch", "core_mask"):
        torch.testing.assert_close(batches["real"][key], batches["none"][key])
        torch.testing.assert_close(batches["real"][key], batches["shuffled"][key])
    torch.testing.assert_close(batches["none"]["edges"][0], batches["none"]["edges"][1])
    assert not torch.equal(batches["real"]["edges"], batches["shuffled"]["edges"])
    torch.testing.assert_close(
        torch.sort(batches["real"]["edges"][1]).values,
        torch.sort(batches["shuffled"]["edges"][1]).values,
    )
    assert all(tensor.device.type == "cpu" for tensor in batches["real"].values())


def test_inference_epoch_sentinel_maps_to_a_valid_reproducible_seed() -> None:
    assert epoch_random_seed(42, -1) == 42
    assert epoch_random_seed(42, 0) == 42
    assert epoch_random_seed(42, 3) == 3069
    np.random.default_rng(epoch_random_seed(42, -1))
    with pytest.raises(ValueError, match="epoch must be at least -1"):
        epoch_random_seed(42, -2)


def test_firewall_rejects_prefreeze_and_duplicate_access(tmp_path: Path) -> None:
    path = tmp_path / "firewall.yaml"
    configuration = {"model": "edge_graphsage", "seed": 42, "partition": "test"}
    configuration_id = frozen_configuration_id(configuration)
    initialize_firewall(path, [configuration])
    with pytest.raises(PermissionError, match="requires a frozen"):
        reserve_test_access(path, configuration_id)
    freeze_configuration(path, configuration_id)
    run_id = reserve_test_access(path, configuration_id)
    with pytest.raises(PermissionError, match="duplicate"):
        reserve_test_access(path, configuration_id)
    assert run_id.startswith("mda-e-test-")


def test_edge_aware_model_consumes_aligned_edge_attributes_and_backpropagates() -> None:
    torch.manual_seed(7)
    model = EdgeAwareSubgraphClassifier(4, 3, 8, layers=2, dropout=0.0).eval()
    nodes = torch.randn(4, 4)
    edge_index = torch.tensor([[0, 1, 2], [1, 2, 3]], dtype=torch.long)
    edge_features = torch.randn(3, 3)
    batch = torch.zeros(4, dtype=torch.long)
    logits_first, representation = model(nodes, edge_index, edge_features, batch, 1)
    logits_second, _ = model(nodes, edge_index, edge_features + 10.0, batch, 1)
    assert not torch.equal(logits_first, logits_second)
    (logits_first.square().mean() + representation.square().mean()).backward()
    assert all(
        parameter.grad is not None and torch.isfinite(parameter.grad).all()
        for parameter in model.parameters()
    )


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA-specific MDA-E smoke")
def test_edge_aware_cuda_smoke_uses_cuda_for_expensive_state() -> None:
    device = torch.device("cuda:0")
    model = EdgeAwareSubgraphClassifier(4, 3, 8, layers=2, dropout=0.1).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    nodes = torch.randn(4, 4, device=device)
    edge_index = torch.tensor([[0, 1, 2], [1, 2, 3]], dtype=torch.long, device=device)
    edge_features = torch.randn(3, 3, device=device)
    batch = torch.zeros(4, dtype=torch.long, device=device)
    labels = torch.ones(1, device=device)
    logits, _ = model(nodes, edge_index, edge_features, batch, 1)
    loss = torch.nn.functional.binary_cross_entropy_with_logits(logits, labels)
    loss.backward()
    optimizer.step()
    assert all(parameter.device == device for parameter in model.parameters())
    assert loss.device == device
    assert all(
        parameter.grad is not None and parameter.grad.device == device
        for parameter in model.parameters()
    )
    assert all(
        state["exp_avg"].device == device and state["exp_avg_sq"].device == device
        for state in optimizer.state.values()
    )


def test_evidence_serialization_and_hypothesis_registry(tmp_path: Path) -> None:
    evidence_path = tmp_path / "evidence.json"
    fingerprint = serialize_evidence(
        evidence_path,
        {"schema_version": "1.0.0", "status": "SMOKE", "test_accessed": False},
    )
    payload = json.loads(evidence_path.read_text(encoding="utf-8"))
    assert payload["evidence_fingerprint"] == fingerprint
    hypotheses = yaml.safe_load(
        (ROOT / "evaluation_registry/mda_e_hypotheses.yaml").read_text(encoding="utf-8")
    )
    assert set(hypotheses["hypotheses"]) == {f"HME.{index}" for index in range(1, 7)}
    assert "PROVEN" not in hypotheses["allowed_statuses"]


def test_feature_only_control_trains_without_topology() -> None:
    values = np.asarray([[0.0, 1.0], [0.2, 1.2], [1.0, 0.0], [1.2, 0.2]], dtype=np.float32)
    labels = np.asarray([0, 0, 1, 1], dtype=np.int64)
    processor = SplitAwareFeatureProcessor.fit(values, np.arange(4, dtype=np.int64))
    model = HistGradientBoostingClassifier(max_iter=5, random_state=42).fit(
        processor.transform(values), labels
    )
    probabilities = model.predict_proba(processor.transform(values))[:, 1]
    assert probabilities.shape == (4,)
    assert np.isfinite(probabilities).all()


def test_default_loader_is_streaming_and_context_cache_contains_no_labels() -> None:
    data_source = (ROOT / "src/cetra_aml/data/mda_e.py").read_text(encoding="utf-8")
    cache_source = (ROOT / "scripts/run_mda_e.py").read_text(encoding="utf-8")
    assert "import pandas" not in data_source
    assert ".read_text" not in data_source[data_source.index("def build_native_index") :]
    build_context_source = cache_source[cache_source.index("def build_context") :]
    assert 'data["label"]' not in build_context_source
    assert "label=" not in build_context_source


def test_mda_e_evidence_validates_against_schema() -> None:
    schema = json.loads(
        (ROOT / "src/cetra_aml/schemas/mda_e_evidence.schema.json").read_text(encoding="utf-8")
    )
    evidence = json.loads(
        (ROOT / "evaluation_registry/mda_e_evidence.json").read_text(encoding="utf-8")
    )
    Draft202012Validator(schema).validate(evidence)


def test_compute_blocked_closure_preserves_test_firewall() -> None:
    evidence = json.loads(
        (ROOT / "evaluation_registry/mda_e_evidence.json").read_text(encoding="utf-8")
    )
    utility = json.loads(
        (ROOT / "evaluation_registry/mda_e_graph_utility.json").read_text(encoding="utf-8")
    )
    firewall = yaml.safe_load(
        (ROOT / "evaluation_registry/mda_e_firewall.yaml").read_text(encoding="utf-8")
    )
    if evidence["status"] == "BLOCKED_COMPUTE":
        assert evidence["test_accessed"] is False
        assert not [row for row in evidence["results"] if row["partition"] == "test"]
        assert utility["decision"] == "E-PATH-4_DATA_OR_COMPUTE_BLOCKED"
        assert firewall["canonical_test_evaluations"] == []
