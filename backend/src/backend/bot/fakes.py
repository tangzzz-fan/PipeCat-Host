"""Test doubles for STT, LLM, and TTS.

These processors stay inside the same pipeline the live bot uses. The RTVI
tests observe their effects only through outbound RTVI messages.
"""

from __future__ import annotations

from pipecat.frames.frames import (
    AggregatedTextFrame,
    AggregatedTextProgressFrame,
    Frame,
    LLMContextFrame,
    LLMFullResponseEndFrame,
    LLMFullResponseStartFrame,
    LLMTextFrame,
    TTSAudioRawFrame,
    TTSSpeakFrame,
    TTSStartedFrame,
    TTSStoppedFrame,
    TTSTextFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.utils.text.base_text_aggregator import TextType

from backend.bot.constants import SCRIPTED_REPLY

_SILENCE_SAMPLE_RATE = 24000
_SILENCE_MS = 80
_WORD_PTS_STEP_NS = 80_000_000


class FakeSTT(FrameProcessor):
    """Pass-through recognizer. Tests inject transcription frames directly."""

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        await self.push_frame(frame, direction)


class FakeLLM(FrameProcessor):
    """Scripted LLM: every user turn gets ``SCRIPTED_REPLY``."""

    def __init__(self, *, reply: str = SCRIPTED_REPLY, **kwargs) -> None:
        super().__init__(**kwargs)
        self._reply = reply

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame):
            await self.push_frame(LLMFullResponseStartFrame(), direction)
            await self.push_frame(LLMTextFrame(text=self._reply), direction)
            await self.push_frame(LLMFullResponseEndFrame(), direction)
            return
        await self.push_frame(frame, direction)


class SilentTTS(FrameProcessor):
    """Speak text as silence plus word-timestamped TTS text frames."""

    def __init__(self, *, sample_rate: int = _SILENCE_SAMPLE_RATE, **kwargs) -> None:
        super().__init__(**kwargs)
        self._sample_rate = sample_rate

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)
        if isinstance(frame, TTSSpeakFrame):
            await self._speak(frame.text, direction)
            return
        if isinstance(frame, LLMTextFrame) and frame.text.strip():
            await self._speak(frame.text, direction)
            await self.push_frame(frame, direction)
            return
        await self.push_frame(frame, direction)

    async def _speak(self, text: str, direction: FrameDirection) -> None:
        await self.push_frame(TTSStartedFrame(), direction)
        segment = AggregatedTextFrame(text=text, text_type=TextType.SENTENCE)
        segment.will_be_spoken = True
        await self.push_frame(segment, direction)

        pts = 0
        cursor = 0
        for word in _words(text):
            idx = text.find(word, cursor)
            if idx < 0:
                idx = cursor
            end = idx + len(word)
            word_frame = TTSTextFrame(text=word, text_type=TextType.WORD)
            word_frame.will_be_spoken = True
            word_frame.pts = pts
            word_frame.segment_id = segment.id
            await self.push_frame(word_frame, direction)

            progress = AggregatedTextProgressFrame(
                segment_id=segment.id,
                context_id=None,
                text=text,
                text_type=TextType.SENTENCE,
                accumulated_text=text[:end],
                remaining_text=text[end:],
            )
            progress.pts = pts
            await self.push_frame(progress, direction)
            pts += _WORD_PTS_STEP_NS
            cursor = end

        silence = b"\x00" * int(self._sample_rate * 2 * _SILENCE_MS / 1000)
        audio = TTSAudioRawFrame(
            audio=silence,
            sample_rate=self._sample_rate,
            num_channels=1,
        )
        audio.pts = pts
        await self.push_frame(audio, direction)
        stopped = TTSStoppedFrame()
        stopped.pts = pts
        await self.push_frame(stopped, direction)


def _words(text: str) -> list[str]:
    for separator in ("。", "，", "、", " ", ",", "."):
        text = text.replace(separator, " ")
    return [part for part in text.split() if part]
