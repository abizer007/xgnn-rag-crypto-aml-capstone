"""JSON Schema loading and validation helpers."""

from __future__ import annotations

import json
from importlib.resources import files
from typing import cast

from jsonschema import Draft202012Validator, FormatChecker  # type: ignore[import-untyped]


def load_schema(name: str) -> dict[str, object]:
    """Load a packaged schema by stem or filename."""
    filename = name if name.endswith(".schema.json") else f"{name}.schema.json"
    raw = files("cetra_aml.schemas").joinpath(filename).read_text(encoding="utf-8")
    return cast(dict[str, object], json.loads(raw))


def validate_record(instance: object, schema_name: str) -> None:
    """Raise ``jsonschema.ValidationError`` for an invalid record."""
    Draft202012Validator(load_schema(schema_name), format_checker=FormatChecker()).validate(
        instance
    )
