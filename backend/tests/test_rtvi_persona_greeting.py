"""RTVI seam: a session speaks the persona's stored greeting."""

from __future__ import annotations

import pytest

from backend.bot.harness import RTVISession, run_rtvi_session
from backend.personas.store import PersonaStore

_CUSTOM_GREETING = "自定义开场白，请点头。"


def _bot_output_text(session: RTVISession) -> str:
    chunks: list[str] = []
    for message in session.outbound:
        if message.get("type") != "bot-output":
            continue
        text = (message.get("data") or {}).get("text")
        if text:
            chunks.append(text)
    return "".join(chunks)


@pytest.mark.asyncio
async def test_session_uses_persona_greeting(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "personas.db"
    monkeypatch.setenv("PERSONAS_DB_PATH", str(db_path))
    store = PersonaStore(db_path)
    store.ensure_seeded()
    persona = dict(store.get("xiaocheng"))
    persona["greeting"] = _CUSTOM_GREETING
    store.upsert(persona)

    async with run_rtvi_session(persona_id="xiaocheng") as session:
        await session.mark_client_ready()
        await session.wait_until(lambda: _CUSTOM_GREETING in _bot_output_text(session))
