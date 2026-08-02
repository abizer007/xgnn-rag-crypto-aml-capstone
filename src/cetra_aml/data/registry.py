"""Dataset registry resolving all eleven dedicated adapter implementations."""

from __future__ import annotations

from pathlib import Path
from typing import TypeAlias

from cetra_aml.data.adapters import (
    AmazonFraudGraphAdapter,
    AMLSimAdapter,
    AMLworldAdapter,
    Elliptic2Adapter,
    EllipticAdapter,
    EllipticPlusPlusAdapter,
    EthereumFraudAdapter,
    IBMAmlSyntheticAdapter,
    IEEECISAdapter,
    PaySimAdapter,
    YelpChiAdapter,
)
from cetra_aml.data.base import BaseDatasetAdapter
from cetra_aml.data.local import project_root, role_records
from cetra_aml.data.specs import SPECS

AdapterType: TypeAlias = type[BaseDatasetAdapter]

ADAPTERS: dict[str, AdapterType] = {
    "elliptic": EllipticAdapter,
    "elliptic_plus_plus": EllipticPlusPlusAdapter,
    "amlsim": AMLSimAdapter,
    "ibm_aml_synthetic": IBMAmlSyntheticAdapter,
    "elliptic2": Elliptic2Adapter,
    "ethereum_fraud": EthereumFraudAdapter,
    "amlworld": AMLworldAdapter,
    "ieee_cis": IEEECISAdapter,
    "paysim": PaySimAdapter,
    "yelpchi": YelpChiAdapter,
    "amazon_fraud_graph": AmazonFraudGraphAdapter,
}


def dataset_ids() -> tuple[str, ...]:
    """Return all registered dataset identifiers in stable order."""
    return tuple(ADAPTERS)


def adapter_for(
    dataset_id: str,
    *,
    raw_root: Path = Path("data/raw"),
    processed_root: Path = Path("data/processed"),
    interim_root: Path = Path("data/interim"),
    manifest_root: Path = Path("data/manifests"),
) -> BaseDatasetAdapter:
    """Instantiate one dedicated adapter with configurable local roots."""
    try:
        adapter_type = ADAPTERS[dataset_id]
        spec = SPECS[dataset_id]
    except KeyError as exc:
        raise KeyError(f"unknown dataset: {dataset_id}") from exc
    raw_override: Path | None = None
    try:
        role = next(
            item for item in role_records() if item.get("canonical_identifier") == dataset_id
        )
        folder = role.get("local_folder")
        if isinstance(folder, str) and (raw_root / folder).is_dir():
            raw_override = raw_root / folder
        elif isinstance(folder, str) and raw_root == Path("data/raw"):
            candidate = project_root() / "data" / folder
            if candidate.is_dir():
                raw_override = candidate
    except (FileNotFoundError, StopIteration, ValueError):
        raw_override = None
    return adapter_type(
        spec,
        raw_root=raw_root,
        processed_root=processed_root,
        interim_root=interim_root,
        manifest_root=manifest_root,
        raw_directory_override=raw_override,
    )
