"""HTTP seam: persona CRUD, validation, and seed fill-missing."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.api.app import app

_SEED_GREETING = "你好，我是小澄。今天想聊点什么？"
_NEW_PERSONA = {
    "id": "lens",
    "name": "Lens",
    "bio": "一个会看摄像头的助手。",
    "avatar": "/static/avatars/xiaocheng.png",
    "language": "zh-CN",
    "system_prompt": "你是 Lens。",
    "greeting": "镜头已打开。",
}


@pytest.fixture
def client(tmp_path, monkeypatch) -> TestClient:
    monkeypatch.setenv("PERSONAS_DB_PATH", str(tmp_path / "personas.db"))
    if hasattr(app.state, "personas"):
        delattr(app.state, "personas")
    with TestClient(app) as test_client:
        yield test_client
    if hasattr(app.state, "personas"):
        delattr(app.state, "personas")


def test_list_includes_seeded_xiaocheng(client: TestClient) -> None:
    response = client.get("/api/personas")
    assert response.status_code == 200
    personas = response.json()
    ids = [item["id"] for item in personas]
    assert ids.count("xiaocheng") == 1
    xiaocheng = next(item for item in personas if item["id"] == "xiaocheng")
    assert xiaocheng["name"] == "小澄"
    assert xiaocheng["greeting"] == _SEED_GREETING


def test_get_persona(client: TestClient) -> None:
    response = client.get("/api/personas/xiaocheng")
    assert response.status_code == 200
    assert response.json()["id"] == "xiaocheng"


def test_create_update_delete_persona(client: TestClient) -> None:
    created = client.post("/api/personas", json=_NEW_PERSONA)
    assert created.status_code == 201
    assert created.json()["id"] == "lens"

    updated = client.put(
        "/api/personas/lens",
        json={**_NEW_PERSONA, "name": "Lens Plus"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Lens Plus"

    deleted = client.delete("/api/personas/lens")
    assert deleted.status_code == 204
    missing = client.get("/api/personas/lens")
    assert missing.status_code == 404


def test_copy_persona(client: TestClient) -> None:
    response = client.post("/api/personas/xiaocheng/copy")
    assert response.status_code == 201
    body = response.json()
    assert body["id"] != "xiaocheng"
    assert body["name"] == "小澄 副本"
    assert body["greeting"] == _SEED_GREETING


def test_create_rejects_invalid_persona(client: TestClient) -> None:
    response = client.post("/api/personas", json={"id": "bad", "name": ""})
    assert response.status_code == 422
    errors = response.json()["errors"]
    assert errors
    assert all("field" in item and "message" in item for item in errors)


def test_seed_fills_missing_and_does_not_overwrite(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("PERSONAS_DB_PATH", str(tmp_path / "personas.db"))

    def open_client() -> TestClient:
        if hasattr(app.state, "personas"):
            delattr(app.state, "personas")
        return TestClient(app)

    with open_client() as client:
        original = client.get("/api/personas/xiaocheng").json()
        renamed = client.put(
            "/api/personas/xiaocheng",
            json={**original, "name": "小澄改过"},
        )
        assert renamed.status_code == 200
        deleted = client.delete("/api/personas/xiaocheng")
        assert deleted.status_code == 204
        assert client.get("/api/personas/xiaocheng").status_code == 404

    with open_client() as client:
        restored = client.get("/api/personas/xiaocheng")
        assert restored.status_code == 200
        assert restored.json()["name"] == "小澄"
        kept = client.put(
            "/api/personas/xiaocheng",
            json={**restored.json(), "name": "小澄改过"},
        )
        assert kept.status_code == 200

    with open_client() as client:
        again = client.get("/api/personas/xiaocheng")
        assert again.status_code == 200
        assert again.json()["name"] == "小澄改过"


def test_builtin_avatar_is_served(client: TestClient) -> None:
    response = client.get("/static/avatars/xiaocheng.png")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/")


def test_offer_unknown_persona_is_404(client: TestClient) -> None:
    response = client.post(
        "/api/offer",
        json={
            "sdp": "v=0",
            "type": "offer",
            "request_data": {"persona_id": "does-not-exist"},
        },
    )
    assert response.status_code == 404
