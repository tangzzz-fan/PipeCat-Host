"""A transport that records outbound RTVI messages and writes audio as a no-op.

Used by the RTVI harness so ``BaseOutputTransport`` still times text frames
the same way a live WebRTC output transport would.
"""

from __future__ import annotations

import asyncio
from typing import Any

from pipecat.frames.frames import (
    OutputAudioRawFrame,
    OutputTransportMessageFrame,
    OutputTransportMessageUrgentFrame,
    StartFrame,
)
from pipecat.transports.base_input import BaseInputTransport
from pipecat.transports.base_output import BaseOutputTransport
from pipecat.transports.base_transport import BaseTransport, TransportParams


class FakeClient:
    """Records every RTVI message the output transport would send to a peer."""

    def __init__(self) -> None:
        self.messages: list[dict[str, Any]] = []
        self.changed = asyncio.Event()

    def record(self, message: Any) -> None:
        if isinstance(message, dict) and message.get("label") == "rtvi-ai":
            self.messages.append(message)
            self.changed.set()


class NullInputTransport(BaseInputTransport):
    """Input side of the harness transport."""

    async def start(self, frame: StartFrame) -> None:
        await super().start(frame)
        await self.set_transport_ready(frame)


class NullOutputTransport(BaseOutputTransport):
    """Output side that accepts audio immediately and records RTVI messages."""

    def __init__(self, params: TransportParams, client: FakeClient, **kwargs) -> None:
        super().__init__(params, **kwargs)
        self._client = client

    async def start(self, frame: StartFrame) -> None:
        await super().start(frame)
        await self.set_transport_ready(frame)

    async def write_audio_frame(self, frame: OutputAudioRawFrame) -> bool:
        return True

    async def send_message(
        self, frame: OutputTransportMessageFrame | OutputTransportMessageUrgentFrame
    ) -> None:
        self._client.record(frame.message)


class NullTransport(BaseTransport):
    """Paired null input/output processors for tests."""

    def __init__(
        self,
        params: TransportParams | None = None,
        *,
        client: FakeClient | None = None,
    ) -> None:
        super().__init__(name="NullTransport")
        self.client = client or FakeClient()
        self._params = params or TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            audio_out_end_silence_secs=0,
            audio_out_auto_silence=False,
        )
        self._input: NullInputTransport | None = None
        self._output: NullOutputTransport | None = None

    def input(self) -> NullInputTransport:
        if self._input is None:
            self._input = NullInputTransport(self._params, name="NullInput")
        return self._input

    def output(self) -> NullOutputTransport:
        if self._output is None:
            self._output = NullOutputTransport(
                self._params, client=self.client, name="NullOutput"
            )
        return self._output
