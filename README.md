# heartbeat-node-mcp（更鼓 · GengGu）

MCP server providing a standard heartbeat channel for agent liveness observability.
提供智能体节点存活观测的标准心跳通道（MCP 服务）。

> 备料稿（v0.1.0-dev，2026-12-08）。发布前须经独立评审与玄圭裁决；包名与文案候宗源审定。

## What it does / 功能

- `register_node` — register a node to observe / 注册被观测节点
- `send_heartbeat` — record a heartbeat from a node / 记录一次心跳
- `check_liveness` — check whether a node is alive within a staleness threshold / 按阈值判定节点存活
- `list_nodes` — list observed nodes with liveness status / 列出节点与存活状态

Design origin: distilled from the "GengGu" heartbeat-node pattern — periodic beats, observable liveness, discoverable outages. No external network calls; state is a local JSON store whose path is set via `HEARTBEAT_DB_PATH` (default `./heartbeats.json`).

设计出处：体系「更鼓」心跳节点定名（T171）——定时心跳、存活可观测、断供可发现。零外部网络调用；状态存本地 JSON，路径由 `HEARTBEAT_DB_PATH` 环境变量外置（默认 `./heartbeats.json`）。

## Usage / 用法

```bash
pip install heartbeat-node-mcp   # 候定名，发布前查重；包发布后可用
```

Run as MCP stdio server / 以 MCP stdio 方式运行：

```bash
heartbeat-node-mcp
```

## Roadmap / 后续

- Pluggable staleness policies / 存活判定策略可插拔
- Optional webhook on outage / 断供可选回调
- Multi-tenant namespaces / 多租户命名空间

## License

MIT. See `NOTICE` for attribution.


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)
