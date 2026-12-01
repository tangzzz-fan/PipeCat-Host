# 10: 表情与动作（后端 + Web）

**Spec:** `.scratch/persona-studio-core/spec.md`

**What to build:** 角色创作者为角色勾选形象工具后，角色在对话中会根据内容做表情（开心、惊讶、难过等）和动作（点头、摇头、挥手、思考）。试聊页的形象会：

- 平滑地切换到新表情，并按时长衰减回 `neutral`；
- 收到动作后播放一次。

事件面板里能看到每条 `avatar.*` 消息。

**Blocked by:** 08, 09

**Status:** ready-for-agent

- [ ] 用工具模块注册两个形象工具：`set_expression(emotion, intensity)` 和 `play_gesture(name)`。执行时不访问外部服务，只推送对应的 `avatar.*` 消息，并给大模型返回"已执行"
- [ ] `avatar.expression` 的 `emotion` 取 VRM 1.0 预设集（`neutral`、`happy`、`angry`、`sad`、`relaxed`、`surprised`），并带 `intensity` 和 `durationMs`
- [ ] `avatar.gesture` 的动作集是 `nod`、`shake_head`、`wave`、`think`
- [ ] 共享契约中补充两种 `avatar.*` 消息的协议说明和示例 JSON
- [ ] 种子角色"小澄"默认勾选形象工具，提示词引导它在合适时机使用
- [ ] Web 端形象驱动器处理 `avatar.*` 消息：表情平滑过渡并按时长衰减，动作触发一次
- [ ] RTVI 切面测试覆盖：大模型调用形象工具后，客户端收到对应的 `avatar.*` 消息
- [ ] vitest 测试使用共享示例消息，覆盖解析、表情衰减、新表情平滑过渡、动作只触发一次
