"""Shared-schema contract: the seed persona must validate."""

from __future__ import annotations

import json
from pathlib import Path

import jsonschema

_REPO = Path(__file__).resolve().parents[2]
_SCHEMA = json.loads((_REPO / "shared" / "persona.schema.json").read_text())
_SEED = json.loads((_REPO / "shared" / "seeds" / "xiaocheng.json").read_text())


def test_seed_xiaocheng_matches_shared_schema() -> None:
    jsonschema.validate(instance=_SEED, schema=_SCHEMA)
    assert _SEED["id"] == "xiaocheng"
    assert _SEED["name"] == "小澄"
    assert _SEED["greeting"] == "你好，我是小澄。今天想聊点什么？"
