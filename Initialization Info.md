---
name: Pipecat Persona Studio
overview: 在 Pipecat Host 中构建 "Persona Studio"：一个面向手机的虚拟形象实时 AI 会话助手。后端是 Pipecat Bot 加 FastAPI；Web 端是形象工坊、控制台和试聊；iOS 端是用 SwiftUI 写的实时通话 App。传输层统一用 SmallWebRTC；虚拟形象支持客户端 VRM 渲染和服务端数字人视频两种模式；服务商可插拔，国内和国际都支持。
todos:
  - id: m0-scaffold
    content: "M0: Set up the monorepo skeleton: backend (uv, Python 3.12), web (Next.js), iOS (Xcode + SPM pipecat-client-ios / small-webrtc), shared schema, README and startup script"
    status: pending
  - id: m1-voice-loop
    content: "M1: Build a fixed-config cascade bot with a SmallWebRTC /api/offer endpoint and a web playground for voice chat with captions"
    status: pending
  - id: m2-ios-call
    content: "M2: Build the iOS SwiftUI call screen with PipecatSession wrapper, mic permission, captions, interruption and backend address setting"
    status: pending
  - id: m3-vrm-avatar
    content: "M3: Implement client-side VRM avatars (web three-vrm, iOS VRMKit) with lip sync, the set_expression tool and avatar.expression server messages"
    status: pending
  - id: m4-personas-providers
    content: "M4: Persist PersonaConfig, build the provider registry (cn/intl), console persona CRUD, seed personas and the iOS persona list"
    status: pending
  - id: m5-tools-vision
    content: "M5: Add server tools (weather/search), client tools (reminder/location/photo) via RTVI, and camera vision (Lens persona)"
    status: pending
  - id: m6-flows
    content: "M6: Build the Coach Mia flow with Pipecat Flows and render the session.summary report card on both clients"
    status: pending
  - id: m7-video-avatar
    content: "M7: Add server-side video avatar mode (Simli first, then Tavus/HeyGen) with automatic video view switching on clients"
    status: pending
  - id: m8-s2s-observability
    content: "M8: Add realtime speech-to-speech mode (OpenAI Realtime / Gemini Live) plus session history, recording, transcripts and metrics charts"
    status: pending
  - id: m9-polish
    content: "M9: Polish error and reconnect handling, tune latency, and write docs/demo-script.md"
    status: pending
isProject: false
---

# Pipecat Persona Studio

## 1. 产品构想

一句话：在手机上和一个"有脸、有性格、能看见你、会做事"的 AI 角色实时语音对话。

三端分工：

- **iOS App（用户端）**：先选一个角色，然后进入通话界面。这里能看到虚拟形象，口型和表情会跟着说话同步；字幕逐词高亮；可以随时打断；能打开摄像头让角色看见你；还能调用手机能力（拍照、获取位置、添加提醒）。
- **Web 控制台（创作者端）**：用来创建和编辑角色，配置内容包括人设提示词、声音、形象（VRM 模型或数字人）、服务商组合、工具和对话流程（Flows）。可以在浏览器里试聊，查看会话记录、音频回放、延迟和 Token 指标。
- **后端（Pipecat）**：根据角色配置动态组装流水线，负责 SmallWebRTC 信令、会话和指标的存储，以及推送自定义 RTVI 消息（表情、动作、会话总结）。

内置 3 个示例角色，每个用来展示一组能力：

- **小澄（日常助手）**：展示工具调用。服务端执行的工具有天气查询和网页搜索；在手机端执行的工具有添加提醒和获取位置。
- **Coach Mia（英语口语陪练）**：展示 Pipecat Flows 的结构化对话，流程是"热身 -> 场景角色扮演 -> 纠错反馈 -> 总结"，结束时推送学习报告。
- **Lens（视觉导览）**：展示摄像头视觉理解，可以识别物体、读出菜单、描述场景。默认使用服务端数字人视频模式。

## 2. 覆盖的 Pipecat 能力清单

- 传输：用 `SmallWebRTCTransport` 传输音视频，信令走 `/api/offer`
- 级联流水线：STT -> LLM -> TTS，配合上下文聚合器（`LLMContextAggregatorPair`）
- 端到端语音模型：OpenAI Realtime、Gemini Live（作为角色可选的"模式"）
- 轮次判断：Silero VAD 加 Smart Turn v3，支持打断（interruptions）和用户沉默检测（user idle）
- 函数调用：服务端执行的工具，以及通过 RTVI 交给客户端执行的工具（`onLLMFunctionCall`）
- 视觉：从视频流中截取用户画面帧，交给多模态 LLM
- RTVI 2.0：`botOutput` 逐词进度、转写、说话状态事件，以及自定义 server message
- Pipecat Flows：节点式对话状态机
- 数字人视频：`SimliVideoService`、`TavusVideoService`、`HeyGenVideoService`
- 可观测性：MetricsFrame（TTFB 和处理耗时）、Token 用量、`AudioBufferProcessor` 录音、转写持久化，可选 OpenTelemetry
- 自定义服务：在缺少官方集成的国内 STT/TTS 上，演示如何继承 `STTService` 或 `TTSService` 自己实现

## 3. 架构

```mermaid
flowchart LR
  subgraph clients [Clients]
    iosApp["iOS App (SwiftUI)"]
    webApp["Web Console (Next.js)"]
  end
  subgraph backend [Backend]
    api["FastAPI: personas, sessions, offer"]
    builder[PipelineBuilder]
    bot["Pipecat Pipeline per session"]
    db[(SQLite)]
  end
  providers["STT / LLM / TTS / S2S / Avatar providers"]
  iosApp -->|"SmallWebRTC + RTVI"| api
  webApp -->|"SmallWebRTC + RTVI"| api
  webApp -->|REST| api
  api --> builder --> bot
  bot --> providers
  bot --> db
  api --> db
```

一次会话的流水线（级联模式）：

```mermaid
flowchart LR
  tin[transport.input] --> rtvi[RTVIProcessor] --> stt[STT] --> ua[UserAggregator] --> llm[LLM] --> tts[TTS] --> av["AvatarVideo (optional)"] --> tout[transport.output] --> aa[AssistantAggregator]
```

客户端模式下的虚拟形象由两部分驱动：

- 口型：根据 `onRemoteAudioLevel` 的音量，在客户端估算嘴部开合。如果拿到逐词时间戳，再叠加元音近似（a/i/u/e/o 五个口型）。
- 表情和动作：LLM 调用服务端工具 `set_expression(emotion, intensity)` 或 `play_gesture(name)`，后端把结果作为 RTVI server message 推给客户端，两端渲染相同的 VRM 表情。

## 4. 目录结构

```
Pipecat Host/
  backend/            # uv + Python 3.12（本机是 3.15，pipecat 暂不支持，需 uv 固定 3.12）
    app/main.py              # FastAPI 入口、CORS、静态资源（VRM 模型）
    app/api/                 # personas.py, sessions.py, webrtc.py (offer/ICE)
    app/bot/builder.py       # 根据 PersonaConfig 组装 Pipeline
    app/bot/providers/       # registry.py + 各服务商工厂（cn / intl）+ 自定义服务
    app/bot/tools/           # 服务端工具、客户端工具声明、avatar 表情工具
    app/bot/flows/           # Coach Mia 的 Flows 定义
    app/bot/observers.py     # 转写、指标、录音落库
    app/models.py            # SQLModel：Persona, Session, Turn, MetricSample
    seeds/personas/*.json    # 3 个示例角色
    .env.example
  web/                # Next.js (App Router) + Tailwind + shadcn/ui
    app/(console)/personas, sessions, playground
    lib/pipecat.ts           # @pipecat-ai/client-js + small-webrtc-transport
    components/avatar/VrmAvatar.tsx  # three + @pixiv/three-vrm
  ios/PersonaStudio/  # Xcode 项目，SwiftUI，iOS 17+
    Core/PipecatSession.swift        # PipecatClient + SmallWebRTCTransport 封装
    Core/AvatarDriver.swift          # 把音量和 server message 映射成口型、表情
    Features/PersonaList, Call, History
    Avatar/VRMAvatarView.swift       # VRMKit (VRMRealityKit)
  shared/
    persona.schema.json      # 三端共用的角色配置结构
    rtvi-messages.md         # 自定义消息协议：avatar.expression / avatar.gesture / session.summary / tool.ui
  docs/demo-script.md
```

## 5. 关键设计

**PersonaConfig（共享结构，草案）**

```json
{
  "id": "xiaocheng", "name": "小澄", "language": "zh",
  "mode": "cascade | realtime",
  "providers": { "stt": "deepgram|aliyun|...", "llm": "openai|qwen|doubao|...", "tts": "cartesia|minimax|...", "realtime": "openai|gemini" },
  "voice": { "id": "...", "speed": 1.0 },
  "avatar": { "type": "vrm|simli|tavus|heygen", "vrmUrl": "/assets/vrm/xc.vrm", "videoAvatarId": "..." },
  "systemPrompt": "...", "tools": ["weather", "web_search", "set_expression", "client.add_reminder"],
  "flow": null, "vision": false
}
```

**服务商注册表**：在 `app/bot/providers/registry.py` 里，每个服务商写一个工厂 `make_stt/llm/tts(cfg) -> FrameProcessor`，所需 API Key 从 `.env` 读取。

- 国内：Qwen 走 DashScope 的 OpenAI 兼容接口；豆包走火山方舟的 OpenAI 兼容接口；TTS 用 MiniMax。STT 优先用 Pipecat 已有的、对中文效果好的服务；如果用阿里或火山的 ASR，就自己实现一个自定义 `STTService`。
- 国际：OpenAI、Deepgram、Cartesia、ElevenLabs；端到端模式用 OpenAI Realtime 和 Gemini Live。
- 接口 `GET /api/providers` 返回当前有哪些服务商可用（以是否配置了 Key 为准），控制台据此禁用不可用的选项。

**会话启动**：客户端请求 `POST /api/offer?persona_id=...`。后端交给 `SmallWebRTCRequestHandler` 处理，创建连接后，在后台任务里 `run_bot(connection, persona)`。每次会话生成一个 `session_id`，转写、指标和录音都挂在它下面。

**客户端工具**：在 LLM 的工具列表里声明 `client.`* 工具。服务端注册一个转发处理器，把这类调用经 RTVI 交给客户端执行。iOS 在 `onLLMFunctionCall` 里完成提醒、位置、拍照等操作后返回结果；Web 端做降级实现。

**虚拟形象两种模式切换**：

- `avatar.type == "vrm"`：流水线里不接视频服务，客户端在本地渲染 VRM。
- 其他取值：在 TTS 之后接对应的数字人服务，并开启 `video_out_enabled`；客户端检测到 bot 的视频轨道（`onTrackStarted`）就切换成视频视图。

## 6. 里程碑

- **M0 基础搭建**：monorepo 骨架、`.env.example`、后端 uv 项目、Next.js 初始化、Xcode 项目（通过 SPM 引入 `pipecat-client-ios` 和 `pipecat-client-ios-small-webrtc`）、根目录 README 和一键启动脚本
- **M1 最小语音闭环**：后端实现一个写死配置的级联 Bot 和 `/api/offer`，Web 试聊页能语音对话、能看到字幕
- **M2 iOS 通话**：SwiftUI 通话页，包括连接、麦克风权限、字幕、打断、局域网 IP 配置
- **M3 客户端虚拟形象**：Web 用 three-vrm，iOS 用 VRMKit，实现口型同步、`set_expression` 工具和 server message 推送，以及待机眨眼和呼吸动画
- **M4 角色与可插拔服务商**：PersonaConfig 落库、服务商注册表、控制台的角色增删改查和服务商选择、种子角色、iOS 角色列表
- **M5 工具与视觉**：服务端工具（天气、搜索）、客户端工具（提醒、位置、拍照），摄像头画面接多模态 LLM（Lens 角色）
- **M6 Flows**：Coach Mia 的多节点对话流程，结束时推送 `session.summary`，iOS 和 Web 展示学习报告卡片
- **M7 数字人视频模式**：接入 Simli（优先）和 Tavus/HeyGen，两端都能自动切换成视频视图
- **M8 端到端语音模式与可观测性**：接 OpenAI Realtime 和 Gemini Live；做会话列表、转写回放、录音、TTFB 和 Token 图表
- **M9 打磨与演示**：错误和重连处理、延迟优化（预热、语音合成文本聚合）、`docs/demo-script.md` 演示脚本

## 7. 风险与约束

- Pipecat 需要 Python 3.10 到 3.13，后端用 `uv python pin 3.12`。
- iOS 真机要能访问 Mac 的局域网 IP：需要配置 ATS 例外，并在 App 设置里填写后端地址。SmallWebRTC 在局域网内只需要 STUN，跨网络部署时再考虑 TURN。
- 国内 STT 和 TTS 不一定有官方 Pipecat 集成，可能要自己写服务（这本身也是一个演示点）。服务商 API Key 需要你提供，至少一套国内或一套国际组合即可跑通。
- VRM 模型需要准备授权合适的素材（比如 VRoid Hub 上允许二次使用的模型），数字人模式需要 Simli、Tavus 或 HeyGen 账号。
- 每个阶段完成后先在 Web 上验证，再接 iOS，以降低调试成本。