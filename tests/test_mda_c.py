from __future__ import annotations

from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml

from cetra_aml.evaluation.drift import DriftReference
from cetra_aml.evaluation.graph_utility import controlled_edges
from cetra_aml.evaluation.mda_b import _fit_transform
from cetra_aml.evaluation.mda_c import forward_blocks
from cetra_aml.models.cetra_guard import CETRAGuard, build_reliability_vector, guard_loss
from cetra_aml.models.portability import (
    PortableTransactionModel,
    SparseNodeClassifier,
    build_causal_context,
)
from cetra_aml.utils.compute import resolve_device


def _reliability(count: int, width: int = 12) -> torch.Tensor:
    return torch.linspace(-1.0, 1.0, count * width).reshape(count, width)


def test_guard_residual_invariants_and_unavailable_fallback() -> None:
    model = CETRAGuard(12, 4, correction_bound=1.5)
    feature = torch.tensor([-2.0, 0.0, 2.0])
    temporal = torch.tensor([5.0, 0.0, -5.0])
    available = model(feature, temporal, _reliability(3))
    unavailable = model(feature, temporal, _reliability(3), graph_available=False)
    assert torch.allclose(unavailable.final_logit, feature, atol=0.0, rtol=0.0)
    assert torch.all(unavailable.gate == 0)
    assert torch.all(torch.abs(available.correction) <= 1.5)
    equal = model(feature, feature, _reliability(3))
    assert torch.all(equal.correction == 0)


def test_guard_outputs_and_gradients_are_finite() -> None:
    model = CETRAGuard(12, 8, correction_bound=2.0)
    output = model(torch.randn(8), torch.randn(8), torch.randn(8, 12))
    losses = guard_loss(
        output,
        torch.tensor([0.0, 1.0] * 4),
        no_harm_margin=0.0,
        no_harm_weight=2.0,
        correction_weight=0.01,
    )
    losses.total.backward()  # type: ignore[no-untyped-call]
    assert torch.isfinite(losses.total)
    assert all(parameter.grad is not None for parameter in model.parameters())
    assert all(
        torch.isfinite(parameter.grad).all()
        for parameter in model.parameters()
        if parameter.grad is not None
    )
    assert model.parameter_count() < 1000


def test_reliability_vector_is_label_free_and_finite() -> None:
    feature = torch.tensor([-1.0, 1.0])
    temporal = torch.tensor([0.5, -0.5])
    first = build_reliability_vector(
        feature,
        temporal,
        torch.tensor([[0.0, 1.0, 1.0], [2.0, 0.0, 2.0]]),
        torch.tensor([0.2, 0.4]),
        torch.tensor([0.1, 0.3]),
        torch.tensor([0.2, 0.3]),
    )
    labels = torch.tensor([0, 1])
    labels[:] = 1 - labels
    second = build_reliability_vector(
        feature,
        temporal,
        torch.tensor([[0.0, 1.0, 1.0], [2.0, 0.0, 2.0]]),
        torch.tensor([0.2, 0.4]),
        torch.tensor([0.1, 0.3]),
        torch.tensor([0.2, 0.3]),
    )
    assert first.shape == (2, 12)
    assert torch.equal(first, second)
    assert torch.isfinite(first).all()


def test_drift_reference_is_train_only_and_future_spike_is_monotonic() -> None:
    train = np.asarray([[0.0, 0.0], [1.0, 1.0], [-1.0, -1.0]], dtype=np.float64)
    reference = DriftReference.fit(train)
    identical = reference.score(np.asarray([[0.0, 0.0]], dtype=np.float64))[0]
    extreme = reference.score(np.asarray([[100.0, -100.0]], dtype=np.float64))[0]
    labels = np.asarray([0, 1], dtype=np.int64)
    before = reference.score(np.asarray([[0.5, 0.5]], dtype=np.float64))
    labels[:] = labels[::-1]
    after = reference.score(np.asarray([[0.5, 0.5]], dtype=np.float64))
    assert identical < extreme
    np.testing.assert_array_equal(before, after)


def test_future_values_cannot_change_train_preprocessing() -> None:
    first = np.asarray([[1.0], [3.0], [100.0]], dtype=np.float32)
    second = np.asarray([[1.0], [3.0], [-1000.0]], dtype=np.float32)
    transformed_first, audit_first = _fit_transform(first, np.asarray([0, 1]))
    transformed_second, audit_second = _fit_transform(second, np.asarray([0, 1]))
    np.testing.assert_array_equal(transformed_first[:2], transformed_second[:2])
    assert audit_first["mean_checksum"] == audit_second["mean_checksum"]


def test_graph_controls_are_deterministic_causal_and_feature_preserving() -> None:
    edges = np.asarray([[0, 1, 2, 0], [2, 2, 3, 3]], dtype=np.int64)
    times = np.asarray([1, 1, 2, 3], dtype=np.uint8)
    real, real_audit = controlled_edges(edges, times, "real", seed=42)
    none, none_audit = controlled_edges(edges, times, "none", seed=42)
    shuffled, shuffled_audit = controlled_edges(edges, times, "shuffled", seed=42)
    repeated, repeated_audit = controlled_edges(edges, times, "shuffled", seed=42)
    assert real.shape == shuffled.shape
    assert none.shape == (2, 0)
    assert np.all(times[shuffled[0]] <= times[shuffled[1]])
    np.testing.assert_array_equal(shuffled, repeated)
    assert shuffled_audit["checksum"] == repeated_audit["checksum"]
    assert real_audit["labels_used"] is False
    assert none_audit["node_features_changed"] is False


def test_future_edge_cannot_change_earlier_temporal_or_gate_input() -> None:
    features = np.arange(12, dtype=np.float32).reshape(4, 3)
    times = np.asarray([1, 2, 3, 4], dtype=np.uint8)
    base = build_causal_context(features, times, np.asarray([[0], [1]]), strict_temporal=True)
    future = build_causal_context(
        features,
        times,
        np.asarray([[0, 2], [1, 3]]),
        strict_temporal=True,
    )
    np.testing.assert_array_equal(base.temporal[:2], future.temporal[:2])
    np.testing.assert_array_equal(base.structural[:2], future.structural[:2])
    first = build_reliability_vector(
        torch.zeros(2),
        torch.zeros(2),
        torch.from_numpy(base.structural[:2, [0, 1, 4]]).double(),
        torch.zeros(2, dtype=torch.double),
        torch.zeros(2, dtype=torch.double),
        torch.tensor([1.0, 2.0], dtype=torch.double) / 49.0,
    )
    second = build_reliability_vector(
        torch.zeros(2),
        torch.zeros(2),
        torch.from_numpy(future.structural[:2, [0, 1, 4]]).double(),
        torch.zeros(2, dtype=torch.double),
        torch.zeros(2, dtype=torch.double),
        torch.tensor([1.0, 2.0], dtype=torch.double) / 49.0,
    )
    assert torch.equal(first, second)


def test_forward_cross_fitting_provenance_is_strictly_earlier() -> None:
    blocks = forward_blocks()
    assert len(blocks) == 5
    assert all(block.train_end < block.predict_start <= block.predict_end <= 41 for block in blocks)
    assert all(first.predict_end == second.train_end for first, second in pairwise(blocks))


def test_mda_c_registry_never_exposes_legacy_holdout() -> None:
    root = Path(__file__).resolve().parents[1]
    folds = yaml.safe_load((root / "evaluation_registry/mda_c_folds.yaml").read_text())
    config = yaml.safe_load((root / "configs/models/mda_c/canonical.yaml").read_text())
    assert folds["maximum_timestep"] == 41
    assert folds["legacy_steps_42_49_accessible"] is False
    assert config["maximum_timestep"] == 41
    assert config["compute"]["device"] == "cuda"
    assert config["compute"]["allow_cpu_fallback"] is False


def test_explicit_cpu_resolution_remains_supported() -> None:
    device, metadata = resolve_device("cpu")
    assert device.type == "cpu"
    assert metadata.resolved_device == "cpu"
    assert metadata.cpu_fallback_used is False


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA parity requires an NVIDIA runtime")
def test_cuda_cpu_forward_backward_parity_for_graph_temporal_and_guard() -> None:
    torch.manual_seed(7)
    features = torch.randn(7, 3)
    edges = torch.tensor([[0, 1, 2, 3], [1, 2, 3, 4]], dtype=torch.long)
    cpu_graph = SparseNodeClassifier("gcn", 3, 4, layers=1, dropout=0.0).eval()
    cuda_graph = SparseNodeClassifier("gcn", 3, 4, layers=1, dropout=0.0).cuda().eval()
    cuda_graph.load_state_dict(cpu_graph.state_dict())
    cpu_logits = cpu_graph(features, edges)
    cuda_logits = cuda_graph(features.cuda(), edges.cuda()).cpu()
    torch.testing.assert_close(cpu_logits, cuda_logits, rtol=2e-4, atol=2e-5)
    cpu_logits.sum().backward()  # type: ignore[no-untyped-call]
    cuda_graph(features.cuda(), edges.cuda()).sum().backward()  # type: ignore[no-untyped-call]
    assert all(
        torch.isfinite(parameter.grad).all()
        for parameter in cuda_graph.parameters()
        if parameter.grad is not None
    )

    cpu_temporal = PortableTransactionModel(
        3, 4, 2, 2, latent_dim=4, available_channels=("temporal",), dropout=0.0
    ).eval()
    cuda_temporal = (
        PortableTransactionModel(
            3, 4, 2, 2, latent_dim=4, available_channels=("temporal",), dropout=0.0
        )
        .cuda()
        .eval()
    )
    cuda_temporal.load_state_dict(cpu_temporal.state_dict())
    inputs = (torch.randn(7, 3), torch.randn(7, 4), torch.randn(7, 2), torch.randn(7, 2))
    cpu_temporal_logits = cpu_temporal(*inputs)[0]
    cuda_temporal_logits = cuda_temporal(*(value.cuda() for value in inputs))[0].cpu()
    torch.testing.assert_close(cpu_temporal_logits, cuda_temporal_logits, rtol=2e-4, atol=2e-5)

    cpu_guard = CETRAGuard(12, 4, 1.0).eval()
    cuda_guard = CETRAGuard(12, 4, 1.0).cuda().eval()
    cuda_guard.load_state_dict(cpu_guard.state_dict())
    feature = torch.randn(7)
    temporal = torch.randn(7)
    reliability = torch.randn(7, 12)
    expected = cpu_guard(feature, temporal, reliability).final_logit
    actual = cuda_guard(feature.cuda(), temporal.cuda(), reliability.cuda()).final_logit.cpu()
    torch.testing.assert_close(expected, actual, rtol=2e-4, atol=2e-5)


@pytest.mark.skipif(not torch.cuda.is_available(), reason="AMP smoke requires an NVIDIA runtime")
def test_cuda_amp_smoke_is_finite_but_fp32_remains_canonical() -> None:
    model = CETRAGuard(12, 4, 1.0).cuda()
    with torch.autocast(device_type="cuda", dtype=torch.float16):
        output = model(
            torch.randn(8, device="cuda"),
            torch.randn(8, device="cuda"),
            torch.randn(8, 12, device="cuda"),
        )
    assert torch.isfinite(output.final_logit).all()
    root = Path(__file__).resolve().parents[1]
    config = yaml.safe_load((root / "configs/models/mda_c/canonical.yaml").read_text())
    assert config["compute"]["mixed_precision"] == "fp32"
