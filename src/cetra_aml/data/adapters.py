"""Dedicated source-specific Phase 2 dataset adapters."""

from __future__ import annotations

import csv
import json
import random
import shutil
from collections.abc import Sequence
from pathlib import Path

from cetra_aml.data.base import BaseDatasetAdapter
from cetra_aml.data.fixtures import fixture_for
from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.models import JsonRecord


def _dict_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _canonical_shell(adapter: BaseDatasetAdapter) -> JsonRecord:
    return {
        "schema_version": "1.0.0",
        "metadata": {
            "dataset_id": adapter.dataset_name,
            "dataset_version": adapter.dataset_version,
            "provenance": adapter.spec.provenance,
            "fixture": False,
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


class EllipticAdapter(BaseDatasetAdapter):
    """Preserve Elliptic transaction IDs, directed flow, time steps, and unknowns."""

    def feature_count_note(self) -> JsonRecord:
        """Document the source's 166-feature versus 167-column ambiguity."""
        return {
            "feature_values": 166,
            "raw_columns_with_transaction_id": 167,
            "time_step_is_in_feature_values": True,
            "note": "The paper describes 166 features; raw feature rows also carry a transaction identifier, yielding 167 columns. Some secondary descriptions count the time/index column differently.",
        }

    def prepare_real_payload(self) -> JsonRecord:
        """Parse the verified three-table Elliptic raw structure without normalization."""
        payload = _canonical_shell(self)
        feature_path, edge_path, class_path = (
            self.raw_directory / name for name in self.required_raw_files()
        )
        nodes: list[JsonRecord] = []
        temporal: list[JsonRecord] = []
        with feature_path.open("r", encoding="utf-8-sig", newline="") as stream:
            for internal_index, feature_row in enumerate(csv.reader(stream)):
                if len(feature_row) < 3:
                    raise ValueError(
                        f"Elliptic feature row {internal_index} has fewer than 3 columns"
                    )
                source_id = feature_row[0]
                time_step = int(float(feature_row[1]))
                nodes.append(
                    {
                        "id": source_id,
                        "source_id": source_id,
                        "internal_index": internal_index,
                        "time_step": time_step,
                        "features": [float(value) for value in feature_row[1:]],
                    }
                )
                temporal.append({"unit_id": source_id, "time_step": time_step})
        # DictReader preserves headers; resolve the two documented columns by position.
        raw_edges = _dict_rows(edge_path)
        edges: list[JsonRecord] = []
        for edge_row in raw_edges:
            values = list(edge_row.values())
            if len(values) >= 2:
                edges.append({"source": values[0], "target": values[1], "directed": True})
        labels: list[JsonRecord] = []
        for class_row in _dict_rows(class_path):
            values = list(class_row.values())
            if len(values) < 2:
                continue
            source_label = values[1]
            mapped = {"1": "illicit", "2": "licit", "unknown": "unknown"}.get(
                source_label.lower(), "unknown"
            )
            labels.append({"unit_id": values[0], "label": mapped, "original_label": source_label})
        feature_count = (
            len(nodes[0]["features"]) if nodes and isinstance(nodes[0]["features"], list) else 0
        )
        payload.update(
            {
                "nodes": nodes,
                "edges": edges,
                "labels": labels,
                "temporal_index": temporal,
                "feature_schema": [
                    {
                        "name": f"feature_{index:03d}",
                        "position": index,
                        "group": "local" if index < 94 else "aggregated",
                        "source_name": "UNPUBLISHED_FEATURE_NAME",
                    }
                    for index in range(feature_count)
                ],
            }
        )
        return payload


class EllipticPlusPlusAdapter(BaseDatasetAdapter):
    """Keep Elliptic++ transaction, address, and entity representations independent."""

    def compare_with_elliptic(self) -> JsonRecord:
        """Report compatibility without authorizing concatenation."""
        return {
            "dataset_id": self.dataset_name,
            "other": "elliptic",
            "automatic_concatenation_permitted": False,
            "compatible": ["Bitcoin provenance", "transaction-flow semantics"],
            "incompatible_or_unverified": [
                "node universe",
                "address features",
                "entity graph",
                "feature names",
                "label coverage",
                "release snapshot",
            ],
        }


class AMLSimAdapter(BaseDatasetAdapter):
    """Represent AMLSim output and create deterministic CETRA-only smoke scenarios."""

    def generate_contract_scenario(
        self, output_root: Path, *, size: str = "tiny", seed: int = 7
    ) -> JsonRecord:
        """Generate a deterministic contract scenario, never a claimed AMLSim run."""
        sizes = {"tiny": 3, "development": 25, "research": 100, "stress": 500}
        if size not in sizes:
            raise ValueError(f"unsupported scenario size: {size}")
        rng = random.Random(seed)
        payload = fixture_for(self.dataset_name)
        transactions = []
        for index in range(sizes[size]):
            transactions.append(
                {
                    "transaction_id": f"contract-{index:06d}",
                    "sender": f"acct-{rng.randrange(8):02d}",
                    "receiver": f"acct-{rng.randrange(8):02d}",
                    "timestamp": index,
                    "transaction_type": "TRANSFER",
                    "amount": round(rng.uniform(1.0, 100.0), 2),
                    "suspicious": index == 0,
                }
            )
        payload["transactions"] = transactions
        metadata = payload["metadata"]
        if isinstance(metadata, dict):
            metadata.update(
                {
                    "generator": "CETRA_CONTRACT_FIXTURE_NOT_AMLSIM",
                    "scenario_size": size,
                    "seed": seed,
                    "configuration_checksum": stable_sha256({"size": size, "seed": seed}),
                }
            )
        destination = output_root / "amlsim" / f"contract-{size}-{seed}.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
        )
        return {
            "dataset_id": self.dataset_name,
            "status": "CONTRACT_SCENARIO_GENERATED",
            "path": destination.as_posix(),
            "configuration_checksum": stable_sha256({"size": size, "seed": seed}),
            "not_official_amlsim_output": True,
        }


class IBMAmlSyntheticAdapter(BaseDatasetAdapter):
    """Adapt IBM AML-Data separately from AMLSim and retain source labels."""

    def prepare_real_payload(self) -> JsonRecord:
        """Parse the verified IBM AML transaction columns without typology inference."""
        payload = _canonical_shell(self)
        rows = _dict_rows(self.raw_directory / self.required_raw_files()[0])
        entities: dict[str, JsonRecord] = {}
        transactions: list[JsonRecord] = []
        edges: list[JsonRecord] = []
        labels: list[JsonRecord] = []
        for index, row in enumerate(rows):
            transaction_id = f"source-row-{index}"
            sender = f"{row.get('From Bank', '')}:{row.get('Account', '')}"
            receiver = f"{row.get('To Bank', '')}:{row.get('Account.1', '')}"
            entities.setdefault(
                sender, {"id": sender, "source_id": sender, "bank_id": row.get("From Bank")}
            )
            entities.setdefault(
                receiver, {"id": receiver, "source_id": receiver, "bank_id": row.get("To Bank")}
            )
            transaction: JsonRecord = {
                "transaction_id": transaction_id,
                "timestamp": row.get("Timestamp"),
                "sender": sender,
                "receiver": receiver,
                "amount_received": row.get("Amount Received"),
                "receiving_currency": row.get("Receiving Currency"),
                "amount_paid": row.get("Amount Paid"),
                "payment_currency": row.get("Payment Currency"),
                "payment_format": row.get("Payment Format"),
                "is_laundering": row.get("Is Laundering"),
                "source_row_index": index,
            }
            transactions.append(transaction)
            edges.append(
                {
                    "source": sender,
                    "target": receiver,
                    "directed": True,
                    "transaction_id": transaction_id,
                }
            )
            labels.append(
                {
                    "unit_id": transaction_id,
                    "label": "laundering" if row.get("Is Laundering") == "1" else "licit",
                    "source_field": "Is Laundering",
                }
            )
        payload.update(
            {
                "nodes": list(entities.values()),
                "entities": list(entities.values()),
                "transactions": transactions,
                "edges": edges,
                "labels": labels,
            }
        )
        return payload


class Elliptic2Adapter(BaseDatasetAdapter):
    """Expose metadata, fixture, subset, and full-scale modes without eager loading."""

    MODES = ("metadata", "fixture", "subset", "full")

    def estimate_preparation(
        self, *, mode: str, row_count: int, average_row_bytes: int = 128
    ) -> JsonRecord:
        """Estimate storage before streaming preparation."""
        if mode not in self.MODES:
            raise ValueError(f"unsupported Elliptic2 mode: {mode}")
        free = shutil.disk_usage(
            self.processed_root.parent if self.processed_root.parent.exists() else Path.cwd()
        ).free
        estimated = row_count * average_row_bytes * 2
        return {
            "dataset_id": self.dataset_name,
            "mode": mode,
            "row_count": row_count,
            "estimated_bytes": estimated,
            "free_bytes": free,
            "storage_sufficient": free >= estimated,
            "streaming_required": mode == "full",
            "default_chunk_size": 100_000,
        }


class EthereumFraudAdapter(BaseDatasetAdapter):
    """Preserve account-oriented Ethereum semantics and source label provenance."""

    def prepare_real_payload(self) -> JsonRecord:
        """Parse account rows while preserving every original source feature name."""
        payload = _canonical_shell(self)
        rows = _dict_rows(self.raw_directory / self.required_raw_files()[0])
        nodes: list[JsonRecord] = []
        labels: list[JsonRecord] = []
        for index, row in enumerate(rows):
            address = row.get("Address") or row.get("address")
            if not address:
                raise ValueError(f"Ethereum account row {index} has no Address")
            label = row.get("FLAG") or row.get("flag")
            features = {
                key: value
                for key, value in row.items()
                if key not in {"Address", "address", "FLAG", "flag"}
            }
            nodes.append(
                {
                    "id": address,
                    "source_id": address,
                    "internal_index": index,
                    "node_type": "ethereum_account",
                    "features": features,
                }
            )
            labels.append(
                {
                    "unit_id": address,
                    "label": "illicit" if label == "1" else "licit" if label == "0" else "unknown",
                    "original_label": label,
                    "provenance": self.spec.source_url,
                }
            )
        payload.update(
            {
                "nodes": nodes,
                "labels": labels,
                "feature_schema": [
                    {"name": key, "position": index, "group": "account_history"}
                    for index, key in enumerate(rows[0])
                    if key not in {"Address", "address", "FLAG", "flag"}
                ]
                if rows
                else [],
            }
        )
        return payload


class AMLworldAdapter(BaseDatasetAdapter):
    """Represent the published AMLworld expectation while access remains blocked."""


class IEEECISAdapter(BaseDatasetAdapter):
    """Keep IEEE-CIS natively tabular and merge identity only on TransactionID."""

    def merge_identity(
        self, transactions: Sequence[JsonRecord], identities: Sequence[JsonRecord]
    ) -> JsonRecord:
        """Left-join identity fields by the documented TransactionID key without imputation."""
        identity_by_id = {
            str(row["TransactionID"]): row for row in identities if "TransactionID" in row
        }
        merged: list[JsonRecord] = []
        missing = 0
        for transaction in transactions:
            key = str(transaction.get("TransactionID"))
            row = dict(transaction)
            identity = identity_by_id.get(key)
            if identity is None:
                missing += 1
            else:
                for field, value in identity.items():
                    if field != "TransactionID":
                        row[field] = value
            merged.append(row)
        return {
            "rows": merged,
            "rows_without_identity": missing,
            "join_key": "TransactionID",
            "imputation_applied": False,
        }

    def prepare_real_payload(self) -> JsonRecord:
        """Parse and left-join source tables using TransactionID only."""
        payload = _canonical_shell(self)
        transaction_rows = _dict_rows(self.raw_directory / self.required_raw_files()[0])
        identity_rows = _dict_rows(self.raw_directory / self.required_raw_files()[1])
        transactions: list[JsonRecord] = [
            {**row, "transaction_id": row["TransactionID"]} for row in transaction_rows
        ]
        identities: list[JsonRecord] = [dict(row) for row in identity_rows]
        merged = self.merge_identity(transactions, identities)
        labels = [
            {
                "unit_id": row["TransactionID"],
                "label": "fraud"
                if row.get("isFraud") == "1"
                else "non_fraud"
                if row.get("isFraud") == "0"
                else "unknown",
                "original_label": row.get("isFraud"),
            }
            for row in transaction_rows
        ]
        payload.update(
            {
                "transactions": merged["rows"],
                "entities": identities,
                "labels": labels,
                "metadata": {
                    **payload["metadata"],  # type: ignore[dict-item]
                    "identity_join_key": "TransactionID",
                    "rows_without_identity": merged["rows_without_identity"],
                    "imputation_applied": False,
                },
            }
        )
        return payload


class PaySimAdapter(BaseDatasetAdapter):
    """Preserve PaySim transaction and fraud flags as synthetic mobile-money data."""

    def prepare_real_payload(self) -> JsonRecord:
        """Parse PaySim1 rows without graph construction or source-field loss."""
        payload = _canonical_shell(self)
        rows = _dict_rows(self.raw_directory / self.required_raw_files()[0])
        transactions: list[JsonRecord] = []
        labels: list[JsonRecord] = []
        for index, row in enumerate(rows):
            transaction_id = f"step-{row.get('step', 'unknown')}-row-{index}"
            transactions.append(
                {**row, "transaction_id": transaction_id, "source_row_index": index}
            )
            source_label = row.get("isFraud")
            labels.append(
                {
                    "unit_id": transaction_id,
                    "label": "fraud"
                    if source_label == "1"
                    else "non_fraud"
                    if source_label == "0"
                    else "unknown",
                    "source_field": "isFraud",
                    "original_label": source_label,
                }
            )
        payload.update({"transactions": transactions, "labels": labels})
        return payload


class YelpChiAdapter(BaseDatasetAdapter):
    """Preserve YelpChi review features, labels, and each native relation."""


class AmazonFraudGraphAdapter(BaseDatasetAdapter):
    """Preserve the CARE-GNN Amazon benchmark variant and its relations."""
