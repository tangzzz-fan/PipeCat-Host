# 13: 端到端语音模式：Gemini Live

**What to build:** 在端到端语音模式下，角色创作者除了 OpenAI Realtime，还可以选择 Gemini Live。配好 Key 后，在试聊页和 iPhone 上的体验，都和 OpenAI Realtime 一致；没配 Key 时，这个选项显示为禁用，并说明原因。

**Blocked by:** 11

**Status:** ready-for-agent

- [ ] 在服务商注册表中注册 Gemini Live，流水线组装器和客户端都不需要改动；把它的 Key 加入环境变量模板
- [ ] Gemini Live 的音色列表，通过服务商可用性接口提供
- [ ] Gemini Live 的错误码映射覆盖四类：Key 无效、欠费或额度用完、限流、服务不可达；映射不到的使用通用文案
- [ ] Gemini Live 在工具调用、字幕粒度、指标上如果和 OpenAI Realtime 有差异，记录在本文件末尾的 `## Comments` 下
- [ ] HTTP 切面测试覆盖：可用性随环境变量变化
