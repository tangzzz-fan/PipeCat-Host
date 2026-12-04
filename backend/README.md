# Backend

FastAPI + Pipecat 级联流水线（Deepgram → OpenAI → Cartesia），SmallWebRTC 信令：

- `GET /health`
- `GET/POST /api/personas` 列表与新建
- `GET/PUT/DELETE /api/personas/{id}` 详情、更新、删除
- `POST /api/personas/{id}/copy` 复制
- `GET /static/...` 内置头像等静态资源
- `POST /api/offer` WebRTC offer / answer（`request_data.persona_id`）
- `PATCH /api/offer` ICE candidates

```bash
uv sync
uv run uvicorn backend.api.app:app --reload --port 7860
uv run pytest
```

Python 固定 3.12（见 `.python-version`）。本机默认的 3.15 不在 Pipecat 支持范围内。
