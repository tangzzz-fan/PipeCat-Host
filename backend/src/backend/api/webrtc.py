"""SmallWebRTC offer and ICE candidate endpoints."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from loguru import logger
from pipecat.transports.smallwebrtc.connection import IceServer
from pipecat.transports.smallwebrtc.request_handler import (
    ConnectionMode,
    SmallWebRTCPatchRequest,
    SmallWebRTCRequest,
    SmallWebRTCRequestHandler,
)

from backend.bot.session import default_stun_urls, run_webrtc_session
from backend.config import missing_provider_keys
from backend.personas.store import get_store

router = APIRouter()

_handler = SmallWebRTCRequestHandler(
    ice_servers=[IceServer(urls=url) for url in default_stun_urls()],
    connection_mode=ConnectionMode.MULTIPLE,
)

_DEFAULT_PERSONA_ID = "xiaocheng"


def _persona_id(request: SmallWebRTCRequest) -> str:
    data = request.request_data
    if isinstance(data, dict):
        value = data.get("persona_id")
        if isinstance(value, str) and value.strip():
            return value.strip()
    return _DEFAULT_PERSONA_ID


@router.post("/api/offer")
async def offer(request: SmallWebRTCRequest) -> dict:
    persona_id = _persona_id(request)
    if get_store().get(persona_id) is None:
        raise HTTPException(status_code=404, detail=f"persona not found: {persona_id}")
    missing = missing_provider_keys()
    if missing:
        raise HTTPException(
            status_code=503,
            detail=f"Missing provider keys: {', '.join(missing)}",
        )

    async def _on_connection(connection) -> None:
        asyncio.create_task(run_webrtc_session(connection, persona_id=persona_id))

    try:
        answer = await _handler.handle_web_request(request, _on_connection)
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to handle WebRTC offer")
        raise HTTPException(status_code=500, detail="failed to negotiate WebRTC offer")
    if answer is None:
        raise HTTPException(status_code=500, detail="no SDP answer")
    return answer


@router.patch("/api/offer")
async def ice_candidates(request: SmallWebRTCPatchRequest) -> dict:
    await _handler.handle_patch_request(request)
    return {"status": "ok"}
