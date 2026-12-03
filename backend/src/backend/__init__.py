"""Persona Studio backend."""

from backend.api.app import app


def main() -> None:
    import uvicorn

    from backend.config import load_settings

    settings = load_settings()
    uvicorn.run(
        "backend.api.app:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


__all__ = ["app", "main"]
