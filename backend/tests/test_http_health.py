"""HTTP seam: health check and WebRTC offer contract."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.api.app import app


def test_health_ok() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_offer_rejects_empty_body() -> None:
    client = TestClient(app)
    response = client.post("/api/offer", json={})
    assert response.status_code == 422


def test_ice_patch_unknown_peer() -> None:
    client = TestClient(app)
    response = client.patch(
        "/api/offer",
        json={
            "pc_id": "missing",
            "candidates": [],
        },
    )
    assert response.status_code == 404
