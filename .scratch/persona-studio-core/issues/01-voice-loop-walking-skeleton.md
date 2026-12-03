# 01: 最小语音闭环

**What to build:** 演示者用一条命令启动后端和 Web，打开浏览器的试聊页，点击"连接"后：

- 角色会主动说开场白；
- 用户开口说话后，角色用语音回答。

服务商先写死为一套国际组合，传输只用 SmallWebRTC。

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] 仓库搭好后端、Web、iOS 三个应用并列的骨架，并预留共享契约目录
- [x] 后端由 uv 管理，固定 Python 3.12
- [x] Web 使用 Next.js（App Router）+ Tailwind + shadcn/ui，接入 Pipecat 官方 JS 客户端、React 绑定和 SmallWebRTC 传输
- [x] 提供环境变量模板，列出国际组合需要的 Key
- [x] 一条命令同时启动后端和 Web
- [x] 客户端提交 WebRTC offer 后拿到 answer，并能补充提交 ICE candidate；只依赖 STUN，不提供 TURN
- [x] 后端为每条连接启动一条级联流水线（语音识别 -> 大模型 -> 语音合成），启用 Silero VAD 和 Smart Turn
- [x] 每次会话生成一个会话标识；后端日志能看到会话的开始、结束、所用服务商和错误
- [x] 试聊页能连接、断开，并显示连接状态
- [x] 搭好 RTVI 协议边界的测试环境：
  - 不需要任何真实 API Key；
  - 假识别直接注入文本，假大模型按剧本输出，假合成输出带逐词时间戳的静音音频；
  - 用一个假客户端记录全部 RTVI 出站消息。
- [x] RTVI 切面测试覆盖：角色就绪后发出开场白；用户说一句话后，角色有回复输出
