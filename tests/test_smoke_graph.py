from __future__ import annotations

import random

import numpy as np

import cetra_aml
from cetra_aml.graph.smoke import build_tiny_fixture
from cetra_aml.utils.seeding import set_deterministic_seed


def test_package_import() -> None:
    assert cetra_aml.__version__ == "0.7.0"


def test_deterministic_seed_utility() -> None:
    first = set_deterministic_seed(42)
    a = (random.random(), np.random.random(), first.random())
    second = set_deterministic_seed(42)
    b = (random.random(), np.random.random(), second.random())
    assert a == b


def test_minimal_cpu_only_graph_smoke_fixture() -> None:
    graph = build_tiny_fixture()
    assert graph.node_ids == ("tx-a", "tx-b", "tx-c")
    assert len(graph.edges) == 2
    assert graph.timestamps == (1, 2)
