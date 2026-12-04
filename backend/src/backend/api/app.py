"""FastAPI application for Persona Studio."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend.api.personas import router as personas_router
from backend.api.webrtc import router as webrtc_router
from backend.config import load_settings, repo_root
from backend.personas.store import get_store, reset_store


@asynccontextmanager
async def lifespan(_app: FastAPI):
    reset_store()
    store = get_store()
    _app.state.personas = store
    yield
    reset_store()


settings = load_settings()

app = FastAPI(title="Persona Studio", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.web_origin, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(webrtc_router)
app.include_router(personas_router)
app.mount(
    "/static",
    StaticFiles(directory=repo_root() / "shared" / "static"),
    name="static",
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    if isinstance(exc.detail, dict) and "errors" in exc.detail:
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def request_validation_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [
        {
            "field": ".".join(str(part) for part in error.get("loc", ()) if part != "body"),
            "message": error.get("msg", "invalid"),
        }
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"errors": errors})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

