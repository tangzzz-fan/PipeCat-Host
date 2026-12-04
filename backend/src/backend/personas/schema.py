"""Validate persona payloads against the shared JSON Schema."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from jsonschema import Draft202012Validator

from backend.config import repo_root


@lru_cache(maxsize=1)
def persona_schema() -> dict[str, Any]:
    path = repo_root() / "shared" / "persona.schema.json"
    return json.loads(path.read_text(encoding="utf-8"))


def validate_persona(payload: dict[str, Any]) -> list[dict[str, str]]:
    validator = Draft202012Validator(persona_schema())
    errors: list[dict[str, str]] = []
    for error in sorted(validator.iter_errors(payload), key=lambda item: list(item.path)):
        field = ".".join(str(part) for part in error.path) or error.schema_path[0]
        errors.append({"field": str(field), "message": error.message})
    return errors
