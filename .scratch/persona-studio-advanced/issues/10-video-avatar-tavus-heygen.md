# 10: 数字人视频模式：Tavus 与 HeyGen

**What to build:** 角色创作者在编辑页，除了 Simli，还可以选择 Tavus 或 HeyGen 作为数字人服务。配好对应的 Key 后，在试聊页和 iPhone 上的体验与 Simli 一致；没配 Key 的服务显示为禁用，并说明原因。

**Blocked by:** 08, 09

**Status:** ready-for-agent

- [ ] 在服务商注册表中注册 Tavus 和 HeyGen 两个数字人视频服务，在环境变量模板中加入它们的 Key
- [ ] 两个服务各自需要的参数，可以在编辑页填写，并能通过保存时的校验
- [ ] 接入任何一个服务都不需要改动客户端。如果某个服务必须改客户端才能接入（例如由服务商托管房间），本 ticket 不接入它，在本文件末尾的 `## Comments` 下记录原因，并在同一个 feature 目录下另开新 ticket
- [ ] HTTP 切面测试覆盖：两个服务的可用性随环境变量变化
