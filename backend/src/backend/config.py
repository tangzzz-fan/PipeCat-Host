"""Process configuration loaded from the environment."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

_REPO_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(_REPO_ROOT / ".env")
load_dotenv(_REPO_ROOT / "backend" / ".env")


def repo_root() -> Path:
    return _REPO_ROOT


@dataclass(frozen=True)
class Settings:
    deepgram_api_key: str | None
    openai_api_key: str | None
    cartesia_api_key: str | None
    cartesia_voice_id: str
    openai_model: str
    host: str
    port: int
    web_origin: str


def load_settings() -> Settings:
    return Settings(
        deepgram_api_key=os.getenv("DEEPGRAM_API_KEY") or None,
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        cartesia_api_key=os.getenv("CARTESIA_API_KEY") or None,
        cartesia_voice_id=os.getenv("CARTESIA_VOICE_ID", "a0e99841-438c-4a64-b679-ae501e7d6091"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1"),
        host=os.getenv("BACKEND_HOST", "0.0.0.0"),
        port=int(os.getenv("BACKEND_PORT", "7860")),
        web_origin=os.getenv("WEB_ORIGIN", "http://localhost:3000"),
    )


def missing_provider_keys(settings: Settings | None = None) -> list[str]:
    settings = settings or load_settings()
    missing: list[str] = []
    if not settings.deepgram_api_key:
        missing.append("DEEPGRAM_API_KEY")
    if not settings.openai_api_key:
        missing.append("OPENAI_API_KEY")
    if not settings.cartesia_api_key:
        missing.append("CARTESIA_API_KEY")
    return missing
