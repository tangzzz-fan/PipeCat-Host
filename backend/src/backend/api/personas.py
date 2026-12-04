"""HTTP API for persona CRUD."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request, Response

from backend.personas.store import (
    PersonaConflictError,
    PersonaNotFoundError,
    PersonaStore,
    PersonaValidationError,
    get_store,
)

router = APIRouter(prefix="/api/personas", tags=["personas"])


def _store(request: Request) -> PersonaStore:
    store = getattr(request.app.state, "personas", None)
    if store is None:
        store = get_store()
        request.app.state.personas = store
    return store


@router.get("")
def list_personas(request: Request) -> list[dict[str, Any]]:
    return _store(request).list()


@router.get("/{persona_id}")
def get_persona(persona_id: str, request: Request) -> dict[str, Any]:
    persona = _store(request).get(persona_id)
    if persona is None:
        raise HTTPException(status_code=404, detail="persona not found")
    return persona


@router.post("", status_code=201)
def create_persona(payload: dict[str, Any], request: Request) -> dict[str, Any]:
    try:
        return _store(request).create(payload)
    except PersonaValidationError as error:
        raise HTTPException(status_code=422, detail={"errors": error.errors}) from error
    except PersonaConflictError:
        raise HTTPException(status_code=409, detail="persona already exists") from None


@router.put("/{persona_id}")
def update_persona(persona_id: str, payload: dict[str, Any], request: Request) -> dict[str, Any]:
    try:
        return _store(request).update(persona_id, payload)
    except PersonaValidationError as error:
        raise HTTPException(status_code=422, detail={"errors": error.errors}) from error
    except PersonaNotFoundError:
        raise HTTPException(status_code=404, detail="persona not found") from None


@router.delete("/{persona_id}", status_code=204)
def delete_persona(persona_id: str, request: Request) -> Response:
    try:
        _store(request).delete(persona_id)
    except PersonaNotFoundError:
        raise HTTPException(status_code=404, detail="persona not found") from None
    return Response(status_code=204)


@router.post("/{persona_id}/copy", status_code=201)
def copy_persona(persona_id: str, request: Request) -> dict[str, Any]:
    try:
        return _store(request).copy(persona_id)
    except PersonaNotFoundError:
        raise HTTPException(status_code=404, detail="persona not found") from None
