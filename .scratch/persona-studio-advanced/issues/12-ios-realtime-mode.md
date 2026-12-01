# 12: iOS 端到端语音模式适配

**What to build:** 手机用户和端到端语音模式的角色通话时，体验和级联模式一致。字幕方面：服务商提供逐词数据时高亮当前词，不提供时显示整句，不会出现字幕缺失或卡住的情况。

**Blocked by:** 11；persona-studio-core 的 04

**Status:** ready-for-agent

- [ ] iOS 的角色配置结构加入对话模式字段（支持 `cascade` 和 `realtime`）和端到端语音服务商字段，iOS 契约测试保持通过
- [ ] 通话页能处理整句的 `botOutput`：显示整句，不做高亮
- [ ] iOS 解析测试覆盖整句 `botOutput` 的示例
