# 12: 客户端工具：服务端转交与 Web 模拟

**Spec:** `.scratch/persona-studio-core/spec.md`

**What to build:** 角色创作者为"小澄"勾选客户端工具（`client.add_reminder`、`client.get_location`）后，在试聊页说"明天早上八点提醒我开会"，就能走完整个流程：

- 后端把工具调用通过 RTVI 转交给浏览器；
- 浏览器用模拟实现返回成功；
- 角色确认"已经帮你加好了"。

如果客户端在规定时间内没有返回结果，角色会向用户解释失败了。

**Blocked by:** 08

**Status:** ready-for-agent

- [ ] 工具模块支持名字以 `client.` 开头的客户端工具：服务端不执行，通过 RTVI 标准的函数调用消息转交客户端，再把客户端返回的结果交给大模型
- [ ] 客户端未在超时时间内返回时，给大模型返回失败结果
- [ ] 客户端工具执行期间同样推送 `tool.status`
- [ ] 试聊页为 `client.add_reminder` 和 `client.get_location` 提供模拟实现：添加提醒返回成功，获取位置返回固定坐标和城市名
- [ ] 事件面板中能看到客户端工具调用及其结果
- [ ] RTVI 切面测试覆盖：`client.*` 工具调用被转交，假客户端返回结果后角色继续说话；客户端超时时有对应处理
