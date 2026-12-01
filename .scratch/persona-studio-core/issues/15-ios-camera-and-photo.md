# 15: iOS 摄像头与拍照

**Spec:** `.scratch/persona-studio-core/spec.md`

**What to build:** 手机用户在和 Lens 通话时打开摄像头，把镜头对准菜单或物体，问"这是什么"，Lens 会根据手机画面回答。

角色调用 `client.take_photo` 时，App 会从当前摄像头取一帧，压缩后作为结果返回。

**Blocked by:** 13, 14

**Status:** ready-for-agent

- [ ] 通话页有摄像头开关，显示本地预览的小窗口，可以切换前置和后置摄像头
- [ ] 首次打开时请求相机权限；用户拒绝后有提示
- [ ] 打开摄像头后，Lens 通过 `look_at_camera` 能看到手机画面
- [ ] `client.take_photo` 的真实实现：从当前摄像头取一帧，压缩后作为结果返回；摄像头未打开时返回失败，并附带原因
- [ ] 在真机上验证：Lens 能正确描述手机画面中的物体或文字
