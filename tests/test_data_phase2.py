from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from cetra_aml.data.__main__ import main
from cetra_aml.data.adapters import (
    AMLSimAdapter,
    Elliptic2Adapter,
    EllipticAdapter,
    EllipticPlusPlusAdapter,
    IEEECISAdapter,
)
from cetra_aml.data.fixtures import fixture_for
from cetra_aml.data.integrity import safe_extract
from cetra_aml.data.models import DatasetLifecycle, NotApplicable, validate_transition
from cetra_aml.data.registry import ADAPTERS, adapter_for, dataset_ids
from cetra_aml.data.specs import SPECS
from cetra_aml.data.validation import validate_payload
from cetra_aml.schema_validation import load_schema, validate_record

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "elliptic",
    "elliptic_plus_plus",
    "amlsim",
    "ibm_aml_synthetic",
    "elliptic2",
    "ethereum_fraud",
    "amlworld",
    "ieee_cis",
    "paysim",
    "yelpchi",
    "amazon_fraud_graph",
}


def configured_adapter(dataset_id: str, root: Path):
    return adapter_for(
        dataset_id,
        raw_root=root / "raw",
        processed_root=root / "processed",
        interim_root=root / "interim",
        manifest_root=root / "manifests",
    )


def test_registry_resolves_exactly_eleven_dedicated_adapters(tmp_path: Path) -> None:
    assert set(dataset_ids()) == EXPECTED
    assert set(ADAPTERS) == EXPECTED
    assert len({type(configured_adapter(key, tmp_path)) for key in EXPECTED}) == 11


def test_all_adapters_implement_common_protocol(tmp_path: Path) -> None:
    operations = {
        "describe",
        "metadata",
        "discover",
        "inspect",
        "source_manifest",
        "required_raw_files",
        "detect_local_files",
        "acquire",
        "verify_checksums",
        "extract",
        "validate_raw",
        "prepare",
        "validate_prepared",
        "load_metadata",
        "load_nodes",
        "load_edges",
        "load_labels",
        "load_subgraphs",
        "load_typologies",
        "statistics",
        "status",
        "clean_interim",
        "fingerprint",
        "load",
    }
    for key in EXPECTED:
        adapter = configured_adapter(key, tmp_path)
        assert all(callable(getattr(adapter, name)) for name in operations)


def test_every_adapter_exposes_complete_capabilities() -> None:
    fields = set(SPECS["elliptic"].capabilities.to_dict())
    assert len(fields) == 15
    assert all(set(spec.capabilities.to_dict()) == fields for spec in SPECS.values())


def test_every_adapter_has_card_and_tracked_fixture() -> None:
    for key in EXPECTED:
        assert (ROOT / "data_registry" / "dataset_cards" / f"{key}.md").is_file() or (
            key == "elliptic_plus_plus"
            and (ROOT / "data_registry/dataset_cards/elliptic_plus_plus.md").is_file()
        )
        marker = ROOT / "tests" / "fixtures" / "datasets" / f"{key}.json"
        assert json.loads(marker.read_text(encoding="utf-8"))["dataset_id"] == key
        assert fixture_for(key)["metadata"]["dataset_id"] == key  # type: ignore[index]


def test_required_raw_file_detection_and_missing_errors(tmp_path: Path) -> None:
    adapter = configured_adapter("elliptic", tmp_path)
    detected = adapter.detect_local_files()
    assert detected["complete"] is False
    validation = adapter.validate_raw()
    assert validation["error_count"] == 3
    assert {item["code"] for item in validation["issues"]} == {"MISSING_REQUIRED_FILE"}  # type: ignore[union-attr]


def test_missing_checksum_manifest_fails(tmp_path: Path) -> None:
    result = configured_adapter("elliptic", tmp_path).verify_checksums()
    assert result["valid"] is False
    assert result["issues"][0]["code"] == "CHECKSUM_MANIFEST_MISSING"  # type: ignore[index]


def test_invalid_checksum_fails(tmp_path: Path) -> None:
    adapter = configured_adapter("paysim", tmp_path)
    adapter.raw_directory.mkdir(parents=True)
    filename = adapter.required_raw_files()[0]
    (adapter.raw_directory / filename).write_text("source bytes", encoding="utf-8")
    manifest = tmp_path / "manifests/paysim.raw.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        json.dumps({"files": [{"path": filename, "sha256": "0" * 64}]}), encoding="utf-8"
    )
    result = adapter.verify_checksums()
    assert result["valid"] is False
    assert result["issues"][0]["code"] == "CHECKSUM_MISMATCH"  # type: ignore[index]


def test_safe_archive_extraction_rejects_traversal(tmp_path: Path) -> None:
    archive = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("../escape.txt", "bad")
    with pytest.raises(ValueError, match="unsafe archive member"):
        safe_extract(archive, tmp_path / "out")


def test_duplicate_identifier_and_orphan_edge_detection() -> None:
    payload = fixture_for("elliptic")
    payload["nodes"].append(dict(payload["nodes"][0]))  # type: ignore[union-attr,index]
    payload["edges"].append({"source": "missing", "target": "tx-a", "directed": True})  # type: ignore[union-attr]
    codes = {item["code"] for item in validate_payload(payload, SPECS["elliptic"])["issues"]}  # type: ignore[union-attr]
    assert {"DUPLICATE_NODE_ID", "ORPHAN_EDGE_SOURCE"} <= codes


def test_unknown_labels_remain_unknown_through_preparation(tmp_path: Path) -> None:
    adapter = configured_adapter("elliptic", tmp_path)
    adapter.prepare(fixture=True)
    labels = adapter.load_labels()
    assert any(row["label"] == "unknown" for row in labels)  # type: ignore[union-attr]


def test_label_domain_validation() -> None:
    payload = fixture_for("elliptic")
    payload["labels"][0]["label"] = "benign_by_assumption"  # type: ignore[index]
    codes = {item["code"] for item in validate_payload(payload, SPECS["elliptic"])["issues"]}  # type: ignore[union-attr]
    assert "INVALID_LABEL_DOMAIN" in codes


def test_timestamp_validation() -> None:
    payload = fixture_for("ibm_aml_synthetic")
    payload["transactions"][0]["timestamp"] = "not-a-time"  # type: ignore[index]
    codes = {
        item["code"] for item in validate_payload(payload, SPECS["ibm_aml_synthetic"])["issues"]
    }  # type: ignore[union-attr]
    assert "INVALID_TIMESTAMP" in codes


def test_subgraph_membership_validation() -> None:
    payload = fixture_for("elliptic2")
    payload["subgraph_memberships"].append({"subgraph_id": "sg-1", "node_id": "missing"})  # type: ignore[union-attr]
    codes = {item["code"] for item in validate_payload(payload, SPECS["elliptic2"])["issues"]}  # type: ignore[union-attr]
    assert "MISSING_SUBGRAPH_NODE" in codes


def test_relation_type_validation_and_preservation() -> None:
    for key in ("yelpchi", "amazon_fraud_graph"):
        payload = fixture_for(key)
        assert len(payload["relations"]) == 2  # type: ignore[arg-type]
        assert validate_payload(payload, SPECS[key])["valid"] is True
    payload = fixture_for("yelpchi")
    payload["edges"][0]["relation"] = "invented"  # type: ignore[index]
    codes = {item["code"] for item in validate_payload(payload, SPECS["yelpchi"])["issues"]}  # type: ignore[union-attr]
    assert "UNDECLARED_RELATION_TYPE" in codes


def test_fixture_preparation_and_manifest_are_deterministic(tmp_path: Path) -> None:
    adapter = configured_adapter("paysim", tmp_path)
    adapter.prepare(fixture=True)
    first_payload = adapter.prepared_path.read_bytes()
    first_manifest = (tmp_path / "manifests/paysim.prepared.json").read_bytes()
    adapter.prepare(fixture=True, force=True)
    assert adapter.prepared_path.read_bytes() == first_payload
    assert (tmp_path / "manifests/paysim.prepared.json").read_bytes() == first_manifest


def test_fingerprint_is_stable_and_sensitive_to_raw_content(tmp_path: Path) -> None:
    adapter = configured_adapter("paysim", tmp_path)
    first = adapter.fingerprint()["fingerprint"]
    adapter.raw_directory.mkdir(parents=True)
    raw_file = adapter.raw_directory / adapter.required_raw_files()[0]
    raw_file.write_text("fixture-a", encoding="utf-8")
    second = adapter.fingerprint()["fingerprint"]
    raw_file.write_text("fixture-b", encoding="utf-8")
    third = adapter.fingerprint()["fingerprint"]
    assert len({first, second, third}) == 3


def test_invalid_lifecycle_transitions_are_rejected() -> None:
    validate_transition(DatasetLifecycle.ACQUIRED, DatasetLifecycle.CHECKSUM_VERIFIED)
    with pytest.raises(ValueError, match="invalid dataset lifecycle transition"):
        validate_transition(
            DatasetLifecycle.REFERENCED_NOT_ACQUIRED, DatasetLifecycle.READY_FOR_SPLITTING
        )


def test_cli_list_status_and_validation_failure(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--raw-root", str(tmp_path / "raw"), "list"]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert len(listed) == 11
    assert main(["--raw-root", str(tmp_path / "raw"), "status"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 11
    assert main(["--raw-root", str(tmp_path / "raw"), "validate", "elliptic"]) == 1


def test_bounded_inspection_reports_presence_headers_and_limits(tmp_path: Path) -> None:
    adapter = configured_adapter("paysim", tmp_path)
    adapter.raw_directory.mkdir(parents=True)
    path = adapter.raw_directory / adapter.required_raw_files()[0]
    path.write_text(
        "step,type,amount,nameOrig,oldbalanceOrg,newbalanceOrig,nameDest,oldbalanceDest,newbalanceDest,isFraud,isFlaggedFraud\n"
        "1,TRANSFER,10,C1,10,0,C2,0,10,1,0\n"
        "2,PAYMENT,2,C2,10,8,M1,0,2,0,0\n",
        encoding="utf-8",
    )
    result = adapter.inspect(max_rows=1)
    assert result["discovery_state"] == "PRESENT"
    assert result["bounded"] is True
    assert result["limits"]["max_rows_per_file"] == 1  # type: ignore[index]
    assert result["files"][0]["sampled_rows"] == 1  # type: ignore[index]


def test_known_ibm_duplicate_account_header_is_reported_without_silent_loss(
    tmp_path: Path,
) -> None:
    adapter = configured_adapter("ibm_aml_synthetic", tmp_path)
    adapter.raw_directory.mkdir(parents=True)
    (adapter.raw_directory / "HI-Small_Trans.csv").write_text(
        "Timestamp,From Bank,Account,To Bank,Account,Amount Received,Receiving Currency,Amount Paid,Payment Currency,Payment Format,Is Laundering\n"
        "2022-09-01T00:00:00,B1,A1,B2,A2,10,USD,10,USD,Wire,1\n",
        encoding="utf-8",
    )
    (adapter.raw_directory / "HI-Small_accounts.csv").write_text(
        "Bank Name,Bank ID,Account Number,Entity ID,Entity Name\nB1,1,A1,E1,N1\n",
        encoding="utf-8",
    )
    (adapter.raw_directory / "HI-Small_Patterns.txt").write_text(
        "TEST FIXTURE - NOT RESEARCH DATA\n", encoding="utf-8"
    )
    validation = adapter.validate_raw()
    assert validation["valid"] is True
    assert any(item["code"] == "KNOWN_DUPLICATE_COLUMN_NAME" for item in validation["issues"])
    row = adapter.iter_transactions(max_rows=1)[0]  # type: ignore[attr-defined]
    assert row["Account"] == "A1"
    assert row["Account.1"] == "A2"


def test_elliptic2_streaming_api_is_bounded(tmp_path: Path) -> None:
    adapter = configured_adapter("elliptic2", tmp_path)
    assert isinstance(adapter, Elliptic2Adapter)
    adapter.raw_directory.mkdir(parents=True)
    tables = {
        "background_nodes.csv": "node_id,feature\nn1,1\nn2,2\n",
        "background_edges.csv": "source,target\nn1,n2\nn2,n1\n",
        "connected_components.csv": "subgraph_id,node_id\ns1,n1\ns1,n2\n",
        "edges.csv": "subgraph_id,source,target\ns1,n1,n2\n",
        "nodes.csv": "subgraph_id,node_id,label\ns1,n1,suspicious\n",
    }
    for filename, content in tables.items():
        (adapter.raw_directory / filename).write_text(content, encoding="utf-8")
    assert len(adapter.iter_nodes(max_rows=1)) == 1
    assert len(adapter.iter_edges(max_rows=1)) == 1
    assert len(adapter.iter_subgraphs(max_rows=1)) == 1
    assert adapter.inspect(max_rows=1)["limits"] == {"max_rows_per_file": 1, "max_files": 50}


def test_real_synthetic_and_cross_domain_provenance_validation() -> None:
    assert validate_payload(fixture_for("amlsim"), SPECS["amlsim"])["valid"] is True
    report = validate_payload(fixture_for("yelpchi"), SPECS["yelpchi"])
    assert report["valid"] is True
    assert any(item["code"] == "CROSS_DOMAIN_NOT_AML" for item in report["issues"])  # type: ignore[union-attr]


def test_elliptic_feature_count_ambiguity_is_explicit(tmp_path: Path) -> None:
    adapter = configured_adapter("elliptic", tmp_path)
    assert isinstance(adapter, EllipticAdapter)
    assert adapter.feature_count_note()["raw_columns_with_transaction_id"] == 167
    assert "166-versus-167" in (ROOT / "data_registry/dataset_cards/elliptic.md").read_text(
        encoding="utf-8"
    )


def test_elliptic_plus_plus_compatibility_report(tmp_path: Path) -> None:
    adapter = configured_adapter("elliptic_plus_plus", tmp_path)
    assert isinstance(adapter, EllipticPlusPlusAdapter)
    assert adapter.compare_with_elliptic()["automatic_concatenation_permitted"] is False


def test_amlsim_contract_generation_is_deterministic_and_honest(tmp_path: Path) -> None:
    adapter = configured_adapter("amlsim", tmp_path)
    assert isinstance(adapter, AMLSimAdapter)
    first = adapter.generate_contract_scenario(tmp_path / "generated", seed=9)
    content = Path(str(first["path"])).read_bytes()
    second = adapter.generate_contract_scenario(tmp_path / "generated", seed=9)
    assert Path(str(second["path"])).read_bytes() == content
    assert first["not_official_amlsim_output"] is True


def test_elliptic2_modes_and_storage_estimate(tmp_path: Path) -> None:
    adapter = configured_adapter("elliptic2", tmp_path)
    assert isinstance(adapter, Elliptic2Adapter)
    assert adapter.MODES == ("metadata", "fixture", "subset", "full")
    assert adapter.estimate_preparation(mode="full", row_count=100)["streaming_required"] is True


def test_ieee_cis_merge_is_keyed_left_join_without_imputation(tmp_path: Path) -> None:
    adapter = configured_adapter("ieee_cis", tmp_path)
    assert isinstance(adapter, IEEECISAdapter)
    payload = fixture_for("ieee_cis")
    result = adapter.merge_identity(payload["transactions"], payload["entities"])  # type: ignore[arg-type]
    assert result["join_key"] == "TransactionID"
    assert result["rows_without_identity"] == 1
    assert result["imputation_applied"] is False


def test_paysim_source_labels_are_preserved() -> None:
    payload = fixture_for("paysim")
    transaction = payload["transactions"][0]  # type: ignore[index]
    assert transaction["isFraud"] == 1
    assert transaction["isFlaggedFraud"] == 0


def test_verified_csv_parsers_preserve_source_semantics(tmp_path: Path) -> None:
    elliptic = configured_adapter("elliptic", tmp_path / "elliptic")
    elliptic.raw_directory.mkdir(parents=True)
    (elliptic.raw_directory / "elliptic_txs_features.csv").write_text(
        "tx-a,1,0.5\ntx-b,2,1.5\n", encoding="utf-8"
    )
    (elliptic.raw_directory / "elliptic_txs_edgelist.csv").write_text(
        "txId1,txId2\ntx-a,tx-b\n", encoding="utf-8"
    )
    (elliptic.raw_directory / "elliptic_txs_classes.csv").write_text(
        "txId,class\ntx-a,1\ntx-b,unknown\n", encoding="utf-8"
    )
    elliptic_payload = elliptic.prepare_real_payload()
    assert elliptic_payload is not None
    assert elliptic_payload["labels"][1]["label"] == "unknown"  # type: ignore[index]
    assert elliptic_payload["edges"][0]["directed"] is True  # type: ignore[index]

    ieee = configured_adapter("ieee_cis", tmp_path / "ieee")
    ieee.raw_directory.mkdir(parents=True)
    (ieee.raw_directory / "train_transaction.csv").write_text(
        "TransactionID,TransactionDT,TransactionAmt,isFraud\n1,100,20.5,1\n2,101,3.0,0\n",
        encoding="utf-8",
    )
    (ieee.raw_directory / "train_identity.csv").write_text(
        "TransactionID,DeviceType\n1,desktop\n", encoding="utf-8"
    )
    ieee_payload = ieee.prepare_real_payload()
    assert ieee_payload is not None
    assert ieee_payload["metadata"]["rows_without_identity"] == 1  # type: ignore[index]
    assert ieee_payload["transactions"][1].get("DeviceType") is None  # type: ignore[index]

    paysim = configured_adapter("paysim", tmp_path / "paysim")
    paysim.raw_directory.mkdir(parents=True)
    (paysim.raw_directory / paysim.required_raw_files()[0]).write_text(
        "step,type,amount,nameOrig,oldbalanceOrg,newbalanceOrig,nameDest,oldbalanceDest,newbalanceDest,isFraud,isFlaggedFraud\n1,TRANSFER,10,C1,10,0,C2,0,10,1,0\n",
        encoding="utf-8",
    )
    paysim_payload = paysim.prepare_real_payload()
    assert paysim_payload is not None
    assert paysim_payload["transactions"][0]["isFlaggedFraud"] == "0"  # type: ignore[index]

    ibm = configured_adapter("ibm_aml_synthetic", tmp_path / "ibm")
    ibm.raw_directory.mkdir(parents=True)
    (ibm.raw_directory / ibm.required_raw_files()[0]).write_text(
        "Timestamp,From Bank,Account,To Bank,Account.1,Amount Received,Receiving Currency,Amount Paid,Payment Currency,Payment Format,Is Laundering\n2022-09-01T00:00:00,B1,A1,B2,A2,10,USD,10,USD,Wire,1\n",
        encoding="utf-8",
    )
    ibm_payload = ibm.prepare_real_payload()
    assert ibm_payload is not None
    assert ibm_payload["labels"][0]["label"] == "laundering"  # type: ignore[index]
    assert ibm_payload["typologies"] == []

    ethereum = configured_adapter("ethereum_fraud", tmp_path / "ethereum")
    ethereum.raw_directory.mkdir(parents=True)
    (ethereum.raw_directory / ethereum.required_raw_files()[0]).write_text(
        "Address,FLAG,Sent_tnx,Total_Ether_Sent\n0xabc,1,4,2.5\n", encoding="utf-8"
    )
    ethereum_payload = ethereum.prepare_real_payload()
    assert ethereum_payload is not None
    assert ethereum_payload["labels"][0]["label"] == "illicit"  # type: ignore[index]
    assert ethereum_payload["edges"] == []


def test_not_applicable_is_typed_for_native_tabular_data(tmp_path: Path) -> None:
    adapter = configured_adapter("ieee_cis", tmp_path)
    adapter.prepare(fixture=True)
    assert isinstance(adapter.load_edges(), NotApplicable)


def test_twenty_phase2_schemas_are_packaged() -> None:
    names = {
        "dataset_metadata",
        "node_table",
        "edge_table",
        "transaction_table",
        "entity_table",
        "label_table",
        "temporal_index",
        "subgraph_membership_table",
        "subgraph_label_table",
        "typology_label_table",
        "relation_type_table",
        "feature_schema",
        "raw_dataset_manifest",
        "prepared_dataset_manifest",
        "dataset_statistics",
        "dataset_validation_report",
        "acquisition_report",
        "licence_record",
        "source_record",
        "dataset_fingerprint",
    }
    assert all(load_schema(name)["title"] for name in names)
    validate_record(
        {
            "schema_version": "1.0.0",
            "dataset_id": "elliptic",
            "stage": "raw",
            "valid": True,
            "error_count": 0,
            "warning_count": 0,
            "issues": [],
        },
        "dataset_validation_report",
    )
