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

router = APIRouter()

_handler = SmallWebRTCRequestHandler(
    ice_servers=[IceServer(urls=url) for url in default_stun_urls()],
    connection_mode=ConnectionMode.MULTIPLE,
)


async def _on_connection(connection) -> None:
    asyncio.create_task(run_webrtc_session(connection))


@router.post("/api/offer")
async def offer(request: SmallWebRTCRequest) -> dict:
    missing = missing_provider_keys()
    if missing:
        raise HTTPException(
            status_code=503,
            detail=f"Missing provider keys: {', '.join(missing)}",
        )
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
