"""RTVI protocol-boundary tests for the walking-skeleton voice loop.

These tests drive a fake client against the pipeline builder. They never
call a real STT, LLM, or TTS provider.
"""

from __future__ import annotations

import pytest

from backend.bot.harness import RTVISession, run_rtvi_session

# Known-good literals from ticket 01 (independent of implementation constants).
_GREETING = "你好，我是小澄。今天想聊点什么？"
_REPLY = "现在晴，二十度。"


def _bot_output_text(session: RTVISession) -> str:
    chunks: list[str] = []
    for message in session.outbound:
        if message.get("type") != "bot-output":
            continue
        data = message.get("data") or {}
        text = data.get("text")
        if text:
            chunks.append(text)
    return "".join(chunks)


@pytest.mark.asyncio
async def test_bot_greets_after_client_ready() -> None:
    async with run_rtvi_session() as session:
        await session.mark_client_ready()
        await session.wait_until(
            lambda: any(m.get("type") == "bot-ready" for m in session.outbound)
            and _GREETING in _bot_output_text(session)
        )


@pytest.mark.asyncio
async def test_user_utterance_gets_a_bot_reply() -> None:
    async with run_rtvi_session() as session:
        await session.mark_client_ready()
        await session.wait_until(lambda: _GREETING in _bot_output_text(session))
        await session.user_says("今天天气怎么样")
        await session.wait_until(lambda: _REPLY in _bot_output_text(session))
