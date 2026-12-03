"""RTVI protocol-boundary tests for captions, word progress, and barge-in.

These tests drive a fake client against the pipeline builder. They never
call a real STT, LLM, or TTS provider.
"""

from __future__ import annotations

import asyncio

import pytest

from backend.bot.fakes import FakeLLM
from backend.bot.harness import RTVISession, run_rtvi_session

# Known-good literals from ticket 02 (independent of implementation constants).
_GREETING = "你好，我是小澄。今天想聊点什么？"
_REPLY_WORD_PREFIXES = ("现在晴", "现在晴，二十度")
_LONG_REPLY = "alpha bravo charlie delta echo foxtrot golf hotel"
_FIRST_LONG_WORD = "alpha"
_LAST_LONG_WORD = "hotel"


def _bot_output_text(session: RTVISession) -> str:
    chunks: list[str] = []
    for message in session.outbound:
        if message.get("type") != "bot-output":
            continue
        text = (message.get("data") or {}).get("text")
        if text:
            chunks.append(text)
    return "".join(chunks)


def _progress_accumulated(session: RTVISession) -> list[str]:
    prefixes: list[str] = []
    for message in session.outbound:
        if message.get("type") != "bot-output":
            continue
        data = message.get("data") or {}
        progress = data.get("spoken_progress") or {}
        accumulated = progress.get("accumulated_text")
        status = data.get("spoken_status")
        if accumulated and status in ("in-progress", "completed"):
            prefixes.append(accumulated)
    return prefixes


@pytest.mark.asyncio
async def test_user_utterance_emits_ordered_word_bot_output() -> None:
    async with run_rtvi_session() as session:
        await session.mark_client_ready()
        await session.wait_until(lambda: _GREETING in _bot_output_text(session))
        await session.user_says("今天天气怎么样")
        await session.wait_until(
            lambda: any(
                prefix.startswith(_REPLY_WORD_PREFIXES[1])
                for prefix in _progress_accumulated(session)
            )
        )
        spoken = [
            prefix
            for prefix in _progress_accumulated(session)
            if prefix.startswith(_REPLY_WORD_PREFIXES[0])
        ]
        assert spoken[0] == _REPLY_WORD_PREFIXES[0]
        assert any(prefix.startswith(_REPLY_WORD_PREFIXES[1]) for prefix in spoken)


@pytest.mark.asyncio
async def test_user_interrupt_stops_bot_output() -> None:
    async with run_rtvi_session(llm=FakeLLM(reply=_LONG_REPLY)) as session:
        await session.mark_client_ready()
        await session.wait_until(lambda: _GREETING in _bot_output_text(session))
        await session.user_says("慢慢说")
        await session.wait_until(
            lambda: any(_FIRST_LONG_WORD in prefix for prefix in _progress_accumulated(session))
        )
        await session.user_starts_speaking()
        await asyncio.sleep(1.0)
        spoken_after = " ".join(_progress_accumulated(session))
        assert _LAST_LONG_WORD not in spoken_after
