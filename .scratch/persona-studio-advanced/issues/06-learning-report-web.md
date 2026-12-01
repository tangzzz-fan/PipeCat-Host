# 06: 学习报告（后端 + Web）

**What to build:** 和 Coach Mia 的练习进入总结阶段后，试聊页弹出一张学习报告卡片，内容包括：

- 粗略的水平评估；
- 做得好的地方；
- 纠错列表（原句、更好的说法、简短解释）；
- 推荐词汇；
- 下次练习建议。

之后在控制台的会话详情页，也能看到这次会话的学习报告。

**Blocked by:** 01, 05

**Status:** ready-for-agent

- [ ] 总结节点让大模型调用一个结构化的提交函数，后端把结果作为 `session.summary` 消息推给客户端
- [ ] `session.summary` 的字段为 `level`、`strengths`、`corrections`（原句、改进说法、解释）、`vocabulary`（词、释义）、`nextSteps`
- [ ] 共享契约补充 `session.summary` 的协议说明和示例 JSON，示例能通过共享 Schema 校验
- [ ] Web 解析测试覆盖 `session.summary` 示例
- [ ] 学习报告保存到会话记录里，会话详情接口返回它
- [ ] 试聊页和控制台的会话详情页都展示学习报告卡片
- [ ] RTVI 切面测试覆盖：进入总结后，发出一条结构正确的 `session.summary`
- [ ] HTTP 切面测试覆盖：会话结束后，通过会话详情接口能读出这份学习报告
