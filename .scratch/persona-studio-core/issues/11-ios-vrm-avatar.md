# 11: iOS 端 VRM 形象

**Spec:** `.scratch/persona-studio-core/spec.md`

**What to build:** 手机用户在通话页看到全屏的 VRM 形象，表现和 Web 试聊页一致：

- 说话时嘴巴随声音开合；
- 待机时眨眼、呼吸；
- 倾听和思考时有不同的姿态；
- 根据 `avatar.*` 消息做表情和动作。

渲染方案采用第 02 个 ticket 原型得出的结论。

**Blocked by:** 02, 05, 10

**Status:** ready-for-agent

- [ ] 按第 02 个 ticket 的结论实现渲染：VRMKit 原生渲染，或 WKWebView 复用 Web 渲染器
- [ ] iOS 端形象驱动器是原生的纯逻辑模块，接口语义和 Web 端一致；无论采用哪种渲染方案，驱动器都留在原生侧
- [ ] 通话页全屏显示当前角色配置的 VRM 模型，字幕和控制按钮叠在形象上方
- [ ] 口型、待机、姿态、表情、动作的表现与 Web 端一致
- [ ] XCTest 使用共享示例消息加脚本化的音量序列，覆盖与 Web 端相同的形象状态断言
- [ ] iOS 端的解析测试能解析共享契约里的全部示例消息
