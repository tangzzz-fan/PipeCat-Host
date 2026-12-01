# 07: iOS 当前阶段与学习报告

**What to build:** 手机用户和 Coach Mia 通话时：

- 通话页上方显示当前阶段（热身、场景选择、角色扮演、反馈、总结）；
- 练习结束时弹出学习报告卡片，内容和 Web 端一致；
- 关闭卡片后，会回到角色列表。

**Blocked by:** 06

**Status:** ready-for-agent

- [ ] iOS 端的角色配置结构加入对话流程字段，契约测试保持通过
- [ ] 通话页根据 `flow.node` 显示当前阶段；没有对话流程的角色不显示阶段
- [ ] 收到 `session.summary` 后，弹出学习报告卡片
- [ ] 学习报告卡片做成可以复用的视图，第 16 个 ticket（iOS 会话历史）会复用它
- [ ] iOS 解析测试覆盖 `flow.node` 和 `session.summary` 示例
