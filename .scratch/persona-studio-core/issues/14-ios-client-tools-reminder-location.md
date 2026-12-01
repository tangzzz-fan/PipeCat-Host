# 14: iOS 客户端工具：提醒与位置

**What to build:** 手机用户对"小澄"说"明天早上八点提醒我开会"，系统"提醒事项"里就会真的多一条提醒；问"我现在在哪个城市"，会得到基于真实定位的回答。

首次使用时会弹出系统授权；用户拒绝后，角色会解释自己做不到。工具执行期间，通话页会显示"正在添加提醒…"这样的提示。

**Blocked by:** 06, 13

**Status:** ready-for-agent

- [ ] iOS 处理客户端工具调用：
  - `client.add_reminder` 通过 EventKit 写入"提醒事项"；
  - `client.get_location` 通过 CoreLocation 获取定位，并反查出城市名。
- [ ] 首次调用时请求对应的系统权限；用户拒绝时返回失败结果，并附带原因
- [ ] 通话页根据 `tool.status` 显示工具状态提示
- [ ] iOS 解析测试覆盖 `tool.status` 的示例
