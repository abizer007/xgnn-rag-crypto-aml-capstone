"""Validate Phase 13 without network, models, embeddings or retrieval."""

import argparse
import json

import jsonschema
import yaml

from cetra_aml.knowledge.corpus_quality import validate
from cetra_aml.knowledge.provenance import ROOT, read, require


def validate_acceptance() -> None:
    """Validate versioned policies and six unique research acceptance records."""
    for definition, relative in (
        ("claims", "evaluation_registry/research_claims_phase13.yaml"),
        ("hypotheses", "evaluation_registry/phase13_hypotheses.yaml"),
        ("policy", "knowledge_registry/phase13_chunking_policy.yaml"),
    ):
        schema = read(ROOT / "src/cetra_aml/schemas/phase13_acceptance.schema.json")
        schema["$ref"] = "#/$defs/" + definition
        value = yaml.safe_load((ROOT / relative).read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(value)
        if definition != "policy":
            require(len({r["id"] for r in value[definition]}) == 6, "duplicate acceptance ID")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-ready", action="store_true")
    args = parser.parse_args()
    validate_acceptance()
    print(
        json.dumps(validate(real_local=args.real_local, require_ready=args.require_ready), indent=2)
    )
