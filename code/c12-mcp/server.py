"""最小 MCP stdio server（纯标准库，JSON-RPC 2.0 over stdio）。

这不是生产实现——生产直接上 FastMCP（C12-3）。写它是为了把 C12-1 的
「Host / Client / Server」「tools/list」「tools/call」摊开来看清协议长什么样。
传输用换行分隔的 JSON-RPC 消息（MCP stdio 传输）。

它走的是 legacy 握手（initialize → notifications/initialized）；
2026-07-28 的无状态化修订见 C12-1 §6 的版本说明。
"""
from __future__ import annotations

import json
import sys

PROTOCOL_VERSION = "2025-11-25"

TOOL_SPECS = [
    {"name": "add", "description": "计算两个数的和",
     "inputSchema": {"type": "object",
                     "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                     "required": ["a", "b"]}},
    {"name": "lookup_course", "description": "按课程编号查课程标题（如 C9 / C10 / C12）",
     "inputSchema": {"type": "object",
                     "properties": {"code": {"type": "string"}},
                     "required": ["code"]}},
    {"name": "word_count", "description": "统计一段文本的字符数",
     "inputSchema": {"type": "object",
                     "properties": {"text": {"type": "string"}},
                     "required": ["text"]}},
]

COURSES = {
    "C9": "工具调用协议与 ReAct 手写",
    "C10": "工具设计：粒度、描述、参数校验与操作型工具",
    "C12": "工具生态：MCP 与能力复用",
}


class RpcError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


def _text(text: str, is_error: bool = False) -> dict:
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def _arg(args: dict, key: str, typ):
    if key not in args:
        raise ValueError(f"缺少参数: {key}")
    value = args[key]
    if isinstance(value, bool) or not isinstance(value, typ):
        raise ValueError(f"参数 {key} 类型错误")
    return value


def call_tool(name: str, args: dict) -> dict:
    """执行工具。未知工具抛 JSON-RPC error；参数问题返回 isError=True 的 result。"""
    if name == "add":
        try:
            total = float(_arg(args, "a", (int, float))) + float(_arg(args, "b", (int, float)))
            return _text(f"{total:g}")
        except ValueError as exc:
            return _text(str(exc), True)
    if name == "lookup_course":
        try:
            code = _arg(args, "code", str).upper()
        except ValueError as exc:
            return _text(str(exc), True)
        if code not in COURSES:
            return _text(f"没有 {code} 这门课", True)
        return _text(f"{code} · {COURSES[code]}")
    if name == "word_count":
        try:
            return _text(json.dumps({"chars": len(_arg(args, "text", str))}, ensure_ascii=False))
        except ValueError as exc:
            return _text(str(exc), True)
    raise RpcError(-32602, f"Unknown tool: {name}")


def handle(msg: dict) -> dict:
    method, params = msg.get("method"), msg.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "learn-mcp-demo", "version": "0.1.0"}}
    if method == "tools/list":
        return {"tools": TOOL_SPECS}
    if method == "tools/call":
        return call_tool(params.get("name", ""), params.get("arguments") or {})
    raise RpcError(-32601, f"Method not found: {method}")


def serve() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "id" not in msg:          # notification（如 notifications/initialized）不需要回
            continue
        try:
            resp = {"jsonrpc": "2.0", "id": msg["id"], "result": handle(msg)}
        except RpcError as exc:
            resp = {"jsonrpc": "2.0", "id": msg["id"],
                    "error": {"code": exc.code, "message": str(exc)}}
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    serve()
