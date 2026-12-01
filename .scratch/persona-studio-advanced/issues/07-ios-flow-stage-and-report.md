# 07: iOS 当前阶段与学习报告

**What to build:** 手机用户和 Coach Mia 通话时：

- 通话页上方显示当前所处的阶段：热身、场景选择、角色扮演、反馈或总结；
- 练习结束时，弹出学习报告卡片，内容和 Web 端一致。

**Blocked by:** 06；persona-studio-core 的 06

**Status:** ready-for-agent

- [ ] iOS 的角色配置结构加入对话流程字段，iOS 契约测试保持通过
- [ ] 通话页根据 `flow.node` 显示当前阶段；没有对话流程的角色不显示阶段
- [ ] 收到 `coach.report` 后，弹出学习报告卡片
- [ ] 学习报告卡片做成可复用的视图
- [ ] iOS 解析测试覆盖 `flow.node` 和 `coach.report` 的示例
