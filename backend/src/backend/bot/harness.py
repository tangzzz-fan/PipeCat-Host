"""RTVI test harness: fake client, recorded outbound messages, no API keys."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any, AsyncIterator

from pipecat.frames.frames import (
    InputTransportMessageFrame,
    ProposedUserStartedSpeakingFrame,
    TranscriptionFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.processors.frameworks.rtvi.models import PROTOCOL_VERSION
from pipecat.workers.runner import WorkerRunner

from backend.bot.null_transport import FakeClient, NullTransport
from backend.bot.pipeline import VoicePipeline, build_voice_pipeline

_CLIENT_READY = {
    "label": "rtvi-ai",
    "type": "client-ready",
    "id": "client-ready-1",
    "data": {
        "version": PROTOCOL_VERSION,
        "about": {"library": "persona-studio-test"},
    },
}


@dataclass
class RTVISession:
    """A running fake-client session against the voice pipeline."""

    pipeline: VoicePipeline
    client: FakeClient
    runner: WorkerRunner
    outbound: list[dict[str, Any]] = field(init=False)

    def __post_init__(self) -> None:
        self.outbound = self.client.messages

    async def mark_client_ready(self) -> None:
        await self.pipeline.worker.queue_frames(
            [InputTransportMessageFrame(message=dict(_CLIENT_READY))]
        )

    async def user_says(self, text: str) -> None:
        await self.pipeline.worker.queue_frames(
            [
                UserStartedSpeakingFrame(),
                TranscriptionFrame(text=text, user_id="test-user", timestamp="0"),
                UserStoppedSpeakingFrame(),
            ]
        )

    async def user_starts_speaking(self) -> None:
        await self.pipeline.worker.queue_frames([ProposedUserStartedSpeakingFrame()])

    async def wait_until(
        self,
        predicate: Callable[[], bool],
        *,
        timeout: float = 8.0,
    ) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if predicate():
                return
            try:
                await asyncio.wait_for(self.client.changed.wait(), timeout=0.1)
            except TimeoutError:
                pass
            self.client.changed.clear()
        raise TimeoutError(
            f"condition not met within {timeout}s; outbound={self.outbound!r}"
        )


@asynccontextmanager
async def run_rtvi_session(
    *,
    llm: FrameProcessor | None = None,
    persona_id: str | None = None,
) -> AsyncIterator[RTVISession]:
    """Start a pipeline with fakes and tear it down when the test ends."""
    extras: dict[str, str] = {}
    if persona_id is not None:
        from backend.personas.store import get_store

        persona = get_store().get(persona_id)
        if persona is None:
            raise RuntimeError(f"persona not found: {persona_id}")
        extras["greeting"] = persona["greeting"]
        extras["system_prompt"] = persona["system_prompt"]
    transport = NullTransport()
    built = build_voice_pipeline(transport, llm=llm, **extras)
    runner = WorkerRunner(handle_sigint=False, handle_sigterm=False)
    started = asyncio.Event()

    @built.worker.event_handler("on_pipeline_started")
    async def on_pipeline_started(_worker, _frame) -> None:
        started.set()

    await runner.add_workers(built.worker)
    run_task = asyncio.create_task(runner.run())
    try:
        await asyncio.wait_for(started.wait(), timeout=20)
        yield RTVISession(pipeline=built, client=transport.client, runner=runner)
    finally:
        await runner.cancel()
        try:
            await asyncio.wait_for(run_task, timeout=10)
        except TimeoutError:
            run_task.cancel()
            try:
                await run_task
            except asyncio.CancelledError:
                pass
