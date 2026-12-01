# 04: OpenTelemetry 链路追踪

**What to build:** 开发者在环境变量里配置一个 OTLP 地址后，每次会话的流水线链路追踪都会发到这个地址，可以在本地 Jaeger 里看到每一轮、每个服务的耗时。

不配置这个地址时，链路追踪完全关闭。

**Blocked by:** persona-studio-core 的 01

**Status:** ready-for-agent

- [ ] 配置了 OTLP 地址时，开启 Pipecat 的链路追踪，并导出到这个地址；没配置时，不开启
- [ ] 环境变量模板中加入 OTLP 地址的配置项
- [ ] 文档写明如何在本地启动 Jaeger，以及如何查看一次会话的链路
- [ ] 测试覆盖：没有配置 OTLP 地址时，会话照常完成开场白和一轮对话
