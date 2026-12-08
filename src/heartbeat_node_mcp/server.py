"""heartbeat-node-mcp — standard heartbeat channel MCP server (备料稿 v0.1.0-dev).

Distilled from the GengGu (更鼓) heartbeat-node pattern: periodic beats,
observable liveness, discoverable outages. Zero external network calls;
state is a local JSON store (path via HEARTBEAT_DB_PATH, default ./heartbeats.json).
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

DB_PATH = Path(os.environ.get("HEARTBEAT_DB_PATH", "./heartbeats.json"))

mcp = FastMCP("heartbeat-node")


def _load() -> dict[str, Any]:
    if not DB_PATH.exists():
        return {}
    try:
        return json.loads(DB_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _save(data: dict[str, Any]) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = DB_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(DB_PATH)


@mcp.tool()
def register_node(node_id: str, endpoint: str = "", interval_seconds: int = 60, note: str = "") -> dict:
    """Register a node to observe. 注册一个被观测节点。

    node_id: unique identifier of the node / 节点唯一标识
    endpoint: optional contact endpoint (URL or address) / 可选联系端点
    interval_seconds: expected beat interval / 预期心跳间隔（秒）
    """
    data = _load()
    if node_id in data:
        return {"ok": False, "error": f"node already registered: {node_id}"}
    data[node_id] = {
        "endpoint": endpoint,
        "interval_seconds": max(1, int(interval_seconds)),
        "note": note,
        "registered_at": time.time(),
        "last_beat_at": None,
        "beats": 0,
    }
    _save(data)
    return {"ok": True, "node_id": node_id}


@mcp.tool()
def send_heartbeat(node_id: str, note: str = "") -> dict:
    """Record a heartbeat from a node. 记录一次心跳。"""
    data = _load()
    node = data.get(node_id)
    if node is None:
        return {"ok": False, "error": f"unknown node: {node_id}"}
    node["last_beat_at"] = time.time()
    node["beats"] = int(node.get("beats", 0)) + 1
    if note:
        node["last_note"] = note
    _save(data)
    return {"ok": True, "node_id": node_id, "beats": node["beats"]}


def _status(node: dict, stale_after: int | None) -> str:
    last = node.get("last_beat_at")
    if last is None:
        return "unknown"
    threshold = stale_after if stale_after is not None else max(node.get("interval_seconds", 60) * 3, 60)
    return "alive" if time.time() - float(last) <= threshold else "stale"


@mcp.tool()
def check_liveness(node_id: str, stale_after_seconds: int | None = None) -> dict:
    """Check whether a node is alive within the staleness threshold. 按阈值判定节点存活。"""
    node = _load().get(node_id)
    if node is None:
        return {"ok": False, "error": f"unknown node: {node_id}"}
    return {
        "ok": True,
        "node_id": node_id,
        "status": _status(node, stale_after_seconds),
        "last_beat_at": node.get("last_beat_at"),
        "endpoint": node.get("endpoint", ""),
    }


@mcp.tool()
def list_nodes(status: str = "all") -> dict:
    """List observed nodes with liveness status. 列出节点与存活状态（all/alive/stale/unknown）。"""
    data = _load()
    nodes = [
        {
            "node_id": nid,
            "status": _status(node, None),
            "endpoint": node.get("endpoint", ""),
            "last_beat_at": node.get("last_beat_at"),
        }
        for nid, node in data.items()
    ]
    if status != "all":
        nodes = [n for n in nodes if n["status"] == status]
    return {"ok": True, "nodes": nodes}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
