"""最小 MCP client：起 server 子进程，走完 initialize → tools/list → tools/call。

用法：python client.py
测试：python -m unittest -v test_mcp.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


class MCPError(Exception):
    def __init__(self, error: dict):
        super().__init__(f"[{error.get('code')}] {error.get('message')}")
        self.code = error.get("code")


class MCPClient:
    def __init__(self, server_path: str | None = None):
        server_path = server_path or os.path.join(os.path.dirname(__file__), "server.py")
        self.proc = subprocess.Popen(
            [sys.executable, server_path],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, encoding="utf-8", bufsize=1,
        )
        self._id = 0

    def _send(self, payload: dict) -> None:
        self.proc.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def request(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        rid = self._id
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}})
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("server 已退出")
            msg = json.loads(line)
            if msg.get("id") != rid:      # 忽略通知 / 其他响应
                continue
            if "error" in msg:
                raise MCPError(msg["error"])
            return msg["result"]

    def notify(self, method: str, params: dict | None = None) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params or {}})

    def initialize(self) -> dict:
        result = self.request("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "learn-mcp-demo-client", "version": "0.1.0"},
        })
        self.notify("notifications/initialized")
        return result

    def list_tools(self) -> list:
        return self.request("tools/list")["tools"]

    def call_tool(self, name: str, arguments: dict | None = None) -> dict:
        return self.request("tools/call", {"name": name, "arguments": arguments or {}})

    def close(self) -> None:
        try:
            self.proc.stdin.close()
        finally:
            try:
                self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.proc.kill()


if __name__ == "__main__":
    client = MCPClient()
    try:
        info = client.initialize()
        print("server:", info["serverInfo"], "protocol:", info["protocolVersion"])
        print("tools:", [t["name"] for t in client.list_tools()])
        print("call add:", client.call_tool("add", {"a": 2, "b": 3})["content"][0]["text"])
        print("call lookup_course:", client.call_tool("lookup_course", {"code": "C12"})["content"][0]["text"])
    finally:
        client.close()
