# 03: iOS VRM 渲染方案原型

**What to build:** 用户在 iPhone 真机上对比两种渲染 VRM 形象的方案，然后选出一种：

- VRMKit 原生渲染；
- WKWebView 加载 Web 端的 three-vrm 渲染器。

两个原型都加载同一个 VRM 模型，并用模拟的形象状态驱动它：嘴巴随正弦波开合、定时眨眼、在 `happy` 和 `surprised` 两个表情之间切换。

这是一个一次性原型，用来回答设计问题，结论是第 12 个 ticket 的输入。它需要用户在真机上做判断。

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [ ] 核实 VRMKit 当前是否支持 VRM 1.0、维护状况如何，以及能否设置表情权重和口型权重
- [ ] 做出 VRMKit 方案的最小原型，用模拟的形象状态驱动
- [ ] 做出 WKWebView 方案的最小原型，原生侧通过 JS 桥逐帧推送模拟的形象状态
- [ ] 在真机上记录两种方案的帧率、首次加载耗时和视觉效果
- [ ] 用户做出选择，结论和理由追加到本文件末尾的 `## Comments` 下
- [ ] 原型代码推送到 `prototype/ios-vrm` 分支，不合并进主干
