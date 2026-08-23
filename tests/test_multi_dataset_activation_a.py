"""Offline contract tests for Multi-Dataset Activation A."""

from __future__ import annotations

import numpy as np

from cetra_aml.data.activation_a import (
    AMBIGUOUS_LABEL,
    UNKNOWN_LABEL,
    _disambiguated_header,
    _fit_preprocessing,
    _stratified_split,
    _temporal_split,
    ethereum_duplicate_groups,
)


def test_unknown_and_ambiguous_labels_never_enter_supervised_split() -> None:
    labels = np.asarray([0, 0, 0, 1, 1, 1, UNKNOWN_LABEL, AMBIGUOUS_LABEL], dtype=np.int8)
    first = _stratified_split(labels, seed=42, train_fraction=0.5, validation_fraction=0.25)
    second = _stratified_split(labels, seed=42, train_fraction=0.5, validation_fraction=0.25)
    supervised = np.concatenate(list(first.values()))
    assert np.all(np.isin(labels[supervised], [0, 1]))
    assert 6 not in supervised
    assert 7 not in supervised
    assert all(np.array_equal(first[key], second[key]) for key in first)
    assert not set(first["train"]) & set(first["validation"])
    assert not set(first["train"]) & set(first["test"])


def test_temporal_split_is_contiguous_and_class_supported() -> None:
    labels = np.asarray([0, 1, -1, 0, 1, 0, 1, 0, 1], dtype=np.int8)
    native_order = np.asarray([1, 1, 2, 3, 3, 4, 4, 5, 5], dtype=np.uint8)
    split = _temporal_split(labels, native_order, train_end=1, validation_end=3)
    assert native_order[split["train"]].max() <= 1
    assert native_order[split["validation"]].min() > 1
    assert native_order[split["validation"]].max() <= 3
    assert native_order[split["test"]].min() > 3
    assert all(set(labels[indices].tolist()) == {0, 1} for indices in split.values())


def test_preprocessing_uses_training_rows_only() -> None:
    features = np.asarray([[0.0, 4.0], [2.0, 4.0], [1000.0, 9.0]], dtype=np.float32)
    mean, scale, selected = _fit_preprocessing(features, np.asarray([0, 1], dtype=np.int64))
    assert mean.tolist() == [1.0, 4.0]
    assert scale.tolist() == [1.0, 1.0]
    assert selected.tolist() == [True, False]


def test_ethereum_conflicting_labels_are_explicitly_classified() -> None:
    rows = [
        {"Address": "0xabc", "FLAG": "0", "feature": "1"},
        {"Address": "0xABC", "FLAG": "1", "feature": "2"},
        {"Address": "0xdef", "FLAG": "0", "feature": "1"},
        {"Address": "0xdef", "FLAG": "0", "feature": "2"},
        {"Address": "0x123", "FLAG": "1", "feature": "3"},
    ]
    duplicates, conflicting, feature_conflicts, exact_extra = ethereum_duplicate_groups(rows)
    assert set(duplicates) == {"0xabc", "0xdef"}
    assert conflicting == {"0xabc"}
    assert feature_conflicts == {"0xdef"}
    assert exact_extra == 0


def test_duplicate_source_headers_remain_distinguishable() -> None:
    assert _disambiguated_header(["Address", "FLAG", "ERC20", "ERC20"]) == [
        "Address",
        "FLAG",
        "ERC20",
        "ERC20.1",
    ]
