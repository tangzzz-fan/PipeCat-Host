"""SQLite persistence for persona configs."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from backend.config import repo_root
from backend.personas.schema import validate_persona

_COLUMNS = ("id", "name", "bio", "avatar", "language", "system_prompt", "greeting")


class PersonaStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS personas (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    bio TEXT NOT NULL,
                    avatar TEXT NOT NULL,
                    language TEXT NOT NULL,
                    system_prompt TEXT NOT NULL,
                    greeting TEXT NOT NULL
                )
                """
            )

    def list(self) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT id, name, bio, avatar, language, system_prompt, greeting FROM personas ORDER BY name"
            ).fetchall()
        return [dict(row) for row in rows]

    def get(self, persona_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT id, name, bio, avatar, language, system_prompt, greeting FROM personas WHERE id = ?",
                (persona_id,),
            ).fetchone()
        return dict(row) if row else None

    def upsert(self, persona: dict[str, Any]) -> dict[str, Any]:
        errors = validate_persona(persona)
        if errors:
            raise PersonaValidationError(errors)
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO personas (id, name, bio, avatar, language, system_prompt, greeting)
                VALUES (:id, :name, :bio, :avatar, :language, :system_prompt, :greeting)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    bio = excluded.bio,
                    avatar = excluded.avatar,
                    language = excluded.language,
                    system_prompt = excluded.system_prompt,
                    greeting = excluded.greeting
                """,
                {column: persona[column] for column in _COLUMNS},
            )
        found = self.get(persona["id"])
        if found is None:
            raise RuntimeError(f"persona {persona['id']} missing after upsert")
        return found

    def create(self, persona: dict[str, Any]) -> dict[str, Any]:
        if self.get(persona.get("id", "")) is not None:
            raise PersonaConflictError(persona["id"])
        return self.upsert(persona)

    def update(self, persona_id: str, persona: dict[str, Any]) -> dict[str, Any]:
        if persona.get("id") != persona_id:
            raise PersonaValidationError(
                [{"field": "id", "message": "id in the body must match the path"}]
            )
        if self.get(persona_id) is None:
            raise PersonaNotFoundError(persona_id)
        return self.upsert(persona)

    def delete(self, persona_id: str) -> None:
        with self._connect() as connection:
            deleted = connection.execute(
                "DELETE FROM personas WHERE id = ?", (persona_id,)
            ).rowcount
        if deleted == 0:
            raise PersonaNotFoundError(persona_id)

    def copy(self, persona_id: str) -> dict[str, Any]:
        source = self.get(persona_id)
        if source is None:
            raise PersonaNotFoundError(persona_id)
        clone = dict(source)
        clone["id"] = self._unused_copy_id(source["id"])
        clone["name"] = f"{source['name']} 副本"
        return self.create(clone)

    def ensure_seeded(self) -> None:
        seeds_dir = repo_root() / "shared" / "seeds"
        for path in sorted(seeds_dir.glob("*.json")):
            seed = json.loads(path.read_text(encoding="utf-8"))
            persona_id = seed.get("id")
            if isinstance(persona_id, str) and self.get(persona_id) is None:
                self.upsert(seed)

    def _unused_copy_id(self, source_id: str) -> str:
        candidate = f"{source_id}-copy"
        index = 2
        while self.get(candidate) is not None:
            candidate = f"{source_id}-copy-{index}"
            index += 1
        return candidate


class PersonaValidationError(Exception):
    def __init__(self, errors: list[dict[str, str]]) -> None:
        super().__init__("persona validation failed")
        self.errors = errors


class PersonaNotFoundError(Exception):
    def __init__(self, persona_id: str) -> None:
        super().__init__(persona_id)
        self.persona_id = persona_id


class PersonaConflictError(Exception):
    def __init__(self, persona_id: str) -> None:
        super().__init__(persona_id)
        self.persona_id = persona_id


_STORE: PersonaStore | None = None


def _db_path() -> Path:
    raw = os.getenv("PERSONAS_DB_PATH")
    if raw:
        return Path(raw)
    return repo_root() / "backend" / "data" / "personas.db"


def get_store() -> PersonaStore:
    global _STORE
    desired = _db_path()
    if _STORE is None or _STORE._path != desired:
        _STORE = PersonaStore(desired)
        _STORE.ensure_seeded()
    return _STORE


def reset_store() -> None:
    global _STORE
    _STORE = None
