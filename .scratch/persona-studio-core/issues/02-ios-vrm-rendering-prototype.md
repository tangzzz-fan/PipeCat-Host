# 02: iOS VRM 渲染方案原型

**Spec:** `.scratch/persona-studio-core/spec.md`

**What to build:** 用一个一次性的原型回答一个设计问题：在 iOS 上渲染 VRM 形象，该用 VRMKit 原生渲染，还是退回到 WKWebView 加载 Web 端那套 three-vrm 渲染器？

原型要能在真机上加载一个内置的 VRM 模型，并用一个模拟的形象状态驱动它，例如随正弦波开合的嘴巴、定时眨眼、切换 `happy` 和 `surprised` 表情。用户在真机上对比两种方案的效果后做选择。

原型代码保留在 `prototype/ios-vrm` 分支上，不合并进主干；结论写进本 ticket，作为第 11 个 ticket 的输入。

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] 核实 VRMKit 当前是否支持 VRM 1.0、维护状况如何，以及能否设置表情权重和口型权重
- [ ] 做出 VRMKit 方案的最小原型，在真机上加载模型并由模拟的形象状态驱动
- [ ] 做出 WKWebView 方案的最小原型：原生侧通过 JS 桥逐帧推送模拟的形象状态，驱动网页里的 three-vrm 渲染
- [ ] 记录两种方案在真机上的帧率、首次加载耗时和视觉效果
- [ ] 用户在真机上看过两种方案后做出选择，结论追加到本 ticket 末尾的 `## Answer` 下
- [ ] 原型代码推送到 `prototype/ios-vrm` 分支，不合并进主干
