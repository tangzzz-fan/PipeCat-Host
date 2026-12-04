"""Run one SmallWebRTC session with the cascade voice pipeline."""

from __future__ import annotations

import os
import uuid

from loguru import logger
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.transcriptions.language import Language
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.smallwebrtc.connection import SmallWebRTCConnection
from pipecat.transports.smallwebrtc.transport import SmallWebRTCTransport
from pipecat.workers.runner import WorkerRunner

from backend.bot.constants import DEFAULT_PROVIDERS, STUN_URL
from backend.bot.pipeline import build_voice_pipeline
from backend.config import Settings, load_settings, missing_provider_keys


async def run_webrtc_session(
    webrtc_connection: SmallWebRTCConnection,
    *,
    settings: Settings | None = None,
    persona_id: str = "xiaocheng",
) -> None:
    """Start a cascade pipeline for one peer connection and run until it ends."""
    settings = settings or load_settings()
    missing = missing_provider_keys(settings)
    if missing:
        raise RuntimeError(f"missing provider keys: {', '.join(missing)}")

    from backend.personas.store import get_store

    persona = get_store().get(persona_id)
    if persona is None:
        raise RuntimeError(f"persona not found: {persona_id}")

    session_id = str(uuid.uuid4())
    logger.info(
        "session.start id={} providers={}",
        session_id,
        DEFAULT_PROVIDERS,
    )

    transport = SmallWebRTCTransport(
        webrtc_connection=webrtc_connection,
        params=TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            audio_out_end_silence_secs=0,
        ),
    )

    stt = DeepgramSTTService(api_key=settings.deepgram_api_key)
    llm = OpenAILLMService(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
    )
    tts = CartesiaTTSService(
        api_key=settings.cartesia_api_key,
        voice_id=settings.cartesia_voice_id,
        params=CartesiaTTSService.InputParams(language=Language.ZH),
    )
    built = build_voice_pipeline(
        transport,
        stt=stt,
        llm=llm,
        tts=tts,
        greeting=persona["greeting"],
        system_prompt=persona["system_prompt"],
        enable_vad=True,
        conversation_id=session_id,
    )
    worker = built.worker

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(_transport, _client) -> None:
        logger.info("session.end id={} providers={}", session_id, DEFAULT_PROVIDERS)
        await worker.cancel()

    runner = WorkerRunner(handle_sigint=False, handle_sigterm=False)
    try:
        await runner.add_workers(worker)
        await runner.run()
    except Exception:
        logger.exception("session.error id={} providers={}", session_id, DEFAULT_PROVIDERS)
        raise
    finally:
        logger.info("session.finished id={}", session_id)


def default_stun_urls() -> list[str]:
    return [os.getenv("STUN_URL", STUN_URL)]
