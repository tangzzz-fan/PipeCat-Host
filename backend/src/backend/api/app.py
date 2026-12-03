"""FastAPI application for Persona Studio."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.webrtc import router as webrtc_router
from backend.config import load_settings

settings = load_settings()

app = FastAPI(title="Persona Studio")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.web_origin, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(webrtc_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
