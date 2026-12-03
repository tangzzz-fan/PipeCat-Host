"""Assemble a cascade STT → LLM → TTS pipeline with RTVI."""

from __future__ import annotations

from dataclasses import dataclass

from pipecat.frames.frames import TTSSpeakFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.transports.base_transport import BaseTransport
from pipecat.turns.user_turn_strategies import ExternalUserTurnStrategies, UserTurnStrategies

from backend.bot.constants import DEFAULT_GREETING
from backend.bot.fakes import FakeLLM, FakeSTT, SilentTTS


@dataclass(frozen=True)
class VoicePipeline:
    """A built pipeline plus the worker that runs it."""

    pipeline: Pipeline
    worker: PipelineWorker
    context: LLMContext


def build_voice_pipeline(
    transport: BaseTransport,
    *,
    stt: FrameProcessor | None = None,
    llm: FrameProcessor | None = None,
    tts: FrameProcessor | None = None,
    greeting: str = DEFAULT_GREETING,
    system_prompt: str = "你是小澄，一个友善的中文语音助手。",
    enable_vad: bool = False,
    observers: list | None = None,
    conversation_id: str | None = None,
) -> VoicePipeline:
    """Build a cascade voice pipeline.

    Tests pass fake STT/LLM/TTS and leave ``enable_vad`` off so turns are
    driven by injected frames. The live session enables Silero VAD and the
    default Smart Turn stop strategies.
    """
    stt = stt or FakeSTT()
    llm = llm or FakeLLM()
    tts = tts or SilentTTS()

    context = LLMContext(
        messages=[{"role": "system", "content": system_prompt}],
    )
    user_params = LLMUserAggregatorParams(
        user_turn_strategies=(
            UserTurnStrategies() if enable_vad else ExternalUserTurnStrategies()
        ),
        vad_analyzer=_silero_vad() if enable_vad else None,
    )
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context,
        user_params=user_params,
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            user_aggregator,
            llm,
            tts,
            transport.output(),
            assistant_aggregator,
        ]
    )
    worker = PipelineWorker(
        pipeline,
        params=PipelineParams(
            enable_metrics=False,
            enable_usage_metrics=False,
            audio_in_sample_rate=16000,
            audio_out_sample_rate=24000,
        ),
        observers=observers or [],
        conversation_id=conversation_id,
        idle_timeout_secs=None,
        cancel_on_idle_timeout=False,
        enable_turn_tracking=False,
        check_dangling_tasks=False,
    )
    _attach_greeting(worker, greeting)
    return VoicePipeline(pipeline=pipeline, worker=worker, context=context)


def _attach_greeting(worker: PipelineWorker, greeting: str) -> None:
    @worker.rtvi.event_handler("on_client_ready")
    async def on_client_ready(_rtvi) -> None:
        await worker.queue_frames([TTSSpeakFrame(text=greeting)])


def _silero_vad():
    from pipecat.audio.vad.silero import SileroVADAnalyzer

    return SileroVADAnalyzer()
