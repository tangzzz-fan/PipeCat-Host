# Persona Studio

Pipecat 全系列 Demo：iOS 通话、Web 控制台试聊、FastAPI + Pipecat 后端。传输只用 SmallWebRTC。

## 一条命令启动

```bash
cp .env.example .env   # 填入 Deepgram / OpenAI / Cartesia Key
./scripts/dev.sh
```

打开 http://localhost:3000 ，点击「连接」，允许麦克风后即可和角色说话。后端健康检查：http://localhost:7860/health

## 仓库布局

| 目录 | 说明 |
| --- | --- |
| `backend/` | FastAPI + Pipecat 1.17，Python 3.12（uv） |
| `web/` | Next.js 试聊页（App Router + Tailwind + shadcn） |
| `ios/` | SwiftUI 用户端骨架 |
| `shared/` | 三端共享契约（角色配置、RTVI 示例） |

## 后端测试

```bash
cd backend
uv run pytest
```

RTVI 协议边界测试不需要任何真实 API Key。
