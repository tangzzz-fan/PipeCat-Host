# 10: 数字人视频模式：Tavus 与 HeyGen

**What to build:** 角色创作者在编辑页，除了 Simli，还可以选择 Tavus 或 HeyGen 作为数字人服务。配置了对应 Key 后，在试聊页和 iPhone 上看到的体验和 Simli 一致；没配置的服务显示为禁用，并说明原因。

**Blocked by:** 08

**Status:** ready-for-agent

- [ ] 服务商注册表注册 Tavus 和 HeyGen 两个数字人视频服务，流水线组装器和客户端都不需要改动
- [ ] 环境变量模板加入 Tavus 和 HeyGen 需要的 Key
- [ ] 两个服务各自需要的参数在编辑页可以填写，并通过保存校验
- [ ] 如果某个服务的接入方式和 Simli 有本质差异（例如由服务商自己托管房间），把差异和处理方式追加到本文件末尾的 `## Comments` 下
- [ ] HTTP 切面测试覆盖：两个服务的可用性随环境变量变化
