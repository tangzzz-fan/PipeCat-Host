# 12: 端到端语音模式：Gemini Live

**What to build:** 角色创作者在端到端语音模式下，除了 OpenAI Realtime，还可以选择 Gemini Live。配置好 Key 后，体验和 OpenAI Realtime 一致；没配置时，这个选项显示为禁用，并说明原因。

**Blocked by:** 11

**Status:** ready-for-agent

- [ ] 服务商注册表注册 Gemini Live，流水线组装器和客户端都不需要改动
- [ ] 环境变量模板中加入 Gemini Live 需要的 Key
- [ ] Gemini Live 的音色列表通过服务商可用性接口提供
- [ ] Gemini Live 在工具调用、字幕粒度上和 OpenAI Realtime 有差异的话，记录在本文件末尾的 `## Comments` 下
- [ ] HTTP 切面测试覆盖：可用性随环境变量变化
