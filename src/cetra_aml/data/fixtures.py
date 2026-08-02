"""Small deterministic contract fixtures; these are never represented as source data."""

from __future__ import annotations

from copy import deepcopy

from cetra_aml.data.models import JsonRecord


def _empty(dataset_id: str, version: str, provenance: str) -> JsonRecord:
    return {
        "schema_version": "1.0.0",
        "metadata": {
            "dataset_id": dataset_id,
            "dataset_version": version,
            "provenance": provenance,
            "fixture": True,
        },
        "nodes": [],
        "edges": [],
        "transactions": [],
        "entities": [],
        "labels": [],
        "temporal_index": [],
        "subgraph_memberships": [],
        "subgraph_labels": [],
        "typologies": [],
        "relations": [],
        "feature_schema": [],
    }


def fixture_for(dataset_id: str) -> JsonRecord:
    """Return a fresh source-faithful, explicitly synthetic contract fixture."""
    if dataset_id == "elliptic":
        d = _empty(dataset_id, "fixture-1", "CONTRACT_FIXTURE")
        d["nodes"] = [
            {
                "id": "tx-a",
                "source_id": "tx-a",
                "internal_index": 0,
                "time_step": 1,
                "features": [0.1, 1.0],
            },
            {
                "id": "tx-b",
                "source_id": "tx-b",
                "internal_index": 1,
                "time_step": 2,
                "features": [0.2, 2.0],
            },
            {
                "id": "tx-c",
                "source_id": "tx-c",
                "internal_index": 2,
                "time_step": 2,
                "features": [0.3, 3.0],
            },
        ]
        d["edges"] = [
            {"source": "tx-a", "target": "tx-b", "directed": True},
            {"source": "tx-b", "target": "tx-c", "directed": True},
        ]
        d["labels"] = [
            {"unit_id": "tx-a", "label": "licit"},
            {"unit_id": "tx-b", "label": "illicit"},
            {"unit_id": "tx-c", "label": "unknown"},
        ]
        d["temporal_index"] = [
            {"unit_id": "tx-a", "time_step": 1},
            {"unit_id": "tx-b", "time_step": 2},
            {"unit_id": "tx-c", "time_step": 2},
        ]
        d["feature_schema"] = [
            {"name": "local_001", "group": "local", "position": 0},
            {"name": "aggregate_001", "group": "aggregated", "position": 1},
        ]
    elif dataset_id == "elliptic_plus_plus":
        d = _empty(dataset_id, "fixture-1", "CONTRACT_FIXTURE")
        d["nodes"] = [
            {
                "id": "tx-1",
                "source_id": "tx-1",
                "node_type": "transaction",
                "block": 10,
                "features": {"tx_fee": 0.01},
            },
            {
                "id": "addr-1",
                "source_id": "addr-1",
                "node_type": "address",
                "block": 10,
                "features": {"lifetime": 2},
            },
        ]
        d["edges"] = [
            {
                "source": "addr-1",
                "target": "tx-1",
                "directed": True,
                "relation": "address_transaction",
            }
        ]
        d["labels"] = [
            {"unit_id": "tx-1", "label": "unknown"},
            {"unit_id": "addr-1", "label": "illicit"},
        ]
        d["relations"] = [{"relation": "address_transaction", "directed": True}]
        d["feature_schema"] = [
            {"name": "tx_fee", "group": "transaction", "position": 0},
            {"name": "lifetime", "group": "address", "position": 0},
        ]
    elif dataset_id == "amlsim":
        d = _empty(dataset_id, "fixture-1", "SYNTHETIC_CONTRACT_FIXTURE")
        d["entities"] = [
            {"id": "acct-1", "entity_type": "account"},
            {"id": "acct-2", "entity_type": "account"},
        ]
        d["transactions"] = [
            {
                "transaction_id": "sim-1",
                "sender": "acct-1",
                "receiver": "acct-2",
                "timestamp": 1,
                "transaction_type": "TRANSFER",
                "amount": 10.0,
                "suspicious": True,
            }
        ]
        d["edges"] = [
            {"source": "acct-1", "target": "acct-2", "directed": True, "transaction_id": "sim-1"}
        ]
        d["typologies"] = [{"unit_id": "sim-1", "typology": "fan_out", "source_defined": True}]
    elif dataset_id == "ibm_aml_synthetic":
        d = _empty(dataset_id, "fixture-1", "SYNTHETIC_CONTRACT_FIXTURE")
        d["entities"] = [
            {"id": "bank-a:acct-1", "bank_id": "bank-a"},
            {"id": "bank-b:acct-2", "bank_id": "bank-b"},
        ]
        d["transactions"] = [
            {
                "transaction_id": "row-0",
                "timestamp": "2022-09-01T00:00:00",
                "sender": "bank-a:acct-1",
                "receiver": "bank-b:acct-2",
                "amount_paid": 100.0,
                "payment_currency": "USD",
                "amount_received": 100.0,
                "receiving_currency": "USD",
                "payment_format": "Wire",
                "is_laundering": 1,
            }
        ]
        d["labels"] = [{"unit_id": "row-0", "label": "laundering", "source_field": "Is Laundering"}]
    elif dataset_id == "elliptic2":
        d = _empty(dataset_id, "fixture-1", "CONTRACT_FIXTURE")
        d["nodes"] = [
            {"id": "cluster-a", "source_id": "cluster-a"},
            {"id": "cluster-b", "source_id": "cluster-b"},
            {"id": "cluster-c", "source_id": "cluster-c"},
        ]
        d["edges"] = [
            {"source": "cluster-a", "target": "cluster-b", "directed": True},
            {"source": "cluster-b", "target": "cluster-c", "directed": True},
        ]
        d["subgraph_memberships"] = [
            {"subgraph_id": "sg-1", "node_id": "cluster-a"},
            {"subgraph_id": "sg-1", "node_id": "cluster-b"},
            {"subgraph_id": "sg-2", "node_id": "cluster-b"},
            {"subgraph_id": "sg-2", "node_id": "cluster-c"},
        ]
        d["subgraph_labels"] = [
            {"subgraph_id": "sg-1", "label": "suspicious"},
            {"subgraph_id": "sg-2", "label": "licit"},
        ]
    elif dataset_id == "ethereum_fraud":
        d = _empty(dataset_id, "fixture-1", "CONTRACT_FIXTURE")
        d["nodes"] = [
            {
                "id": "0xabc",
                "source_id": "0xabc",
                "node_type": "ethereum_account",
                "features": {"sent_tnx": 4, "total_ether_sent": 2.5},
            },
            {
                "id": "0xdef",
                "source_id": "0xdef",
                "node_type": "ethereum_account",
                "features": {"sent_tnx": 1, "total_ether_sent": 0.1},
            },
        ]
        d["labels"] = [
            {"unit_id": "0xabc", "label": "illicit", "provenance": "fixture"},
            {"unit_id": "0xdef", "label": "licit", "provenance": "fixture"},
        ]
    elif dataset_id == "amlworld":
        d = _empty(
            dataset_id, "fixture-1", "SYNTHETIC_CONTRACT_FIXTURE_DERIVED_FROM_PUBLISHED_DESCRIPTION"
        )
        d["nodes"] = [
            {"id": "entity-1", "source_id": "entity-1"},
            {"id": "entity-2", "source_id": "entity-2"},
        ]
        d["edges"] = [{"source": "entity-1", "target": "entity-2", "directed": True}]
        d["labels"] = [
            {"unit_id": "entity-1", "label": "illicit"},
            {"unit_id": "entity-2", "label": "licit"},
        ]
    elif dataset_id == "ieee_cis":
        d = _empty(dataset_id, "fixture-1", "CONTRACT_FIXTURE")
        d["transactions"] = [
            {"TransactionID": "1", "TransactionDT": 100, "TransactionAmt": 20.0, "isFraud": 0},
            {"TransactionID": "2", "TransactionDT": 101, "TransactionAmt": 99.0, "isFraud": 1},
        ]
        d["entities"] = [{"TransactionID": "1", "DeviceType": "desktop"}]
        d["labels"] = [{"unit_id": "1", "label": "non_fraud"}, {"unit_id": "2", "label": "fraud"}]
    elif dataset_id == "paysim":
        d = _empty(dataset_id, "fixture-1", "SYNTHETIC_CONTRACT_FIXTURE")
        d["transactions"] = [
            {
                "transaction_id": "step1-row0",
                "step": 1,
                "type": "TRANSFER",
                "amount": 100.0,
                "nameOrig": "C1",
                "oldbalanceOrg": 100.0,
                "newbalanceOrig": 0.0,
                "nameDest": "C2",
                "oldbalanceDest": 0.0,
                "newbalanceDest": 100.0,
                "isFraud": 1,
                "isFlaggedFraud": 0,
            }
        ]
        d["labels"] = [{"unit_id": "step1-row0", "label": "fraud", "source_field": "isFraud"}]
    elif dataset_id in {"yelpchi", "amazon_fraud_graph"}:
        d = _empty(dataset_id, "fixture-1", "CROSS_DOMAIN_CONTRACT_FIXTURE")
        prefix = "review" if dataset_id == "yelpchi" else "user"
        d["nodes"] = [
            {"id": f"{prefix}-1", "source_id": f"{prefix}-1", "features": [1.0, 0.0]},
            {"id": f"{prefix}-2", "source_id": f"{prefix}-2", "features": [0.0, 1.0]},
        ]
        relation_a = "review_user" if dataset_id == "yelpchi" else "user_product_user"
        relation_b = "review_product" if dataset_id == "yelpchi" else "user_star_user"
        d["edges"] = [
            {
                "source": f"{prefix}-1",
                "target": f"{prefix}-2",
                "directed": False,
                "relation": relation_a,
            },
            {
                "source": f"{prefix}-2",
                "target": f"{prefix}-1",
                "directed": False,
                "relation": relation_b,
            },
        ]
        d["labels"] = [
            {"unit_id": f"{prefix}-1", "label": "fraud"},
            {"unit_id": f"{prefix}-2", "label": "non_fraud"},
        ]
        d["relations"] = [
            {"relation": relation_a, "directed": False},
            {"relation": relation_b, "directed": False},
        ]
    else:
        raise KeyError(dataset_id)
    return deepcopy(d)
