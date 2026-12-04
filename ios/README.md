# iOS

SwiftUI 用户端。最低 iOS 17，通过 SPM 依赖 `PipecatClientIOS` 和 SmallWebRTC 传输。

用 [XcodeGen](https://github.com/yonaskolb/XcodeGen) 生成工程：

```bash
cd ios
xcodegen generate
open PersonaStudio.xcodeproj
```

打开 App 后首屏是角色列表。设置页填写局域网后端地址（例如 `http://192.168.1.10:7860`），点一个角色即进入通话。工程允许明文 HTTP 访问局域网。
