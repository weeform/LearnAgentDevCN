"""C9-3 的最小 ReAct 循环（可离线跑的版本）。

- 循环与模型解耦：client 只需实现 complete(messages, tools) -> assistant 消息
- 四种停止原因：final / max_steps / budget / loop_detected
- 工具异常不抛出，而是作为 ERROR 观察回传给模型（呼应 C11-2）

测试：python -m unittest -v test_react.py
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable

SYSTEM_PROMPT = (
    "你是一个会使用工具的助手。需要查询、计算或执行操作时调用工具；"
    "工具报错时根据错误信息修正参数再试；拿到足够信息后直接给出最终回答。"
)


@dataclass
class Tool:
    name: str
    description: str
    fn: Callable[..., Any]
    parameters: dict = field(default_factory=lambda: {"type": "object", "properties": {}})


@dataclass
class AgentResult:
    answer: str
    stop_reason: str          # final | max_steps | budget | loop_detected
    steps: int
    trace: list = field(default_factory=list)
    messages: list = field(default_factory=list)


class ScriptedModel:
    """离线替身模型：按剧本逐轮返回 assistant 消息（每条可带 usage）。"""

    def __init__(self, turns):
        self._turns = list(turns)
        self._i = 0

    def complete(self, messages, tools):
        if self._i >= len(self._turns):
            return {"role": "assistant", "content": "（剧本已用完）"}
        turn = dict(self._turns[self._i])
        self._i += 1
        return turn


def _estimate_tokens(obj) -> int:
    # 粗估：4 个字符 ≈ 1 token；真实项目用 tiktoken / count_tokens（C3-2）
    return max(1, len(json.dumps(obj, ensure_ascii=False)) // 4)


def _execute_tool(tool: Tool, raw_args: str):
    try:
        args = json.loads(raw_args or "{}")
    except json.JSONDecodeError as exc:
        return json.dumps({"error": f"arguments 不是合法 JSON: {exc}"}, ensure_ascii=False), "error"
    if not isinstance(args, dict):
        return json.dumps({"error": "arguments 必须是 JSON 对象"}, ensure_ascii=False), "error"
    try:
        out = tool.fn(**args)
    except Exception as exc:  # 工具报错回传，而不是炸掉整个循环
        return f"ERROR {type(exc).__name__}: {exc}", "error"
    if isinstance(out, (dict, list)):
        out = json.dumps(out, ensure_ascii=False)
    return str(out), "ok"


def run_agent(question: str, client, tools, *, max_steps: int = 8,
              token_budget: int = 200_000) -> AgentResult:
    tool_map = {t.name: t for t in tools}
    specs = [{"name": t.name, "description": t.description, "parameters": t.parameters}
             for t in tools]
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    trace, tokens_used, repeats = [], 0, {}

    for step in range(1, max_steps + 1):
        resp = dict(client.complete(messages, specs))
        usage = resp.pop("usage", None) or {
            "prompt_tokens": _estimate_tokens(messages),
            "completion_tokens": _estimate_tokens(resp),
        }
        tokens_used += usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0)
        resp.setdefault("role", "assistant")
        resp.setdefault("content", None)
        messages.append(resp)
        trace.append({"step": step, "name": "llm.call",
                      "tokens": {"in": usage.get("prompt_tokens", 0),
                                 "out": usage.get("completion_tokens", 0)},
                      "status": "ok", "output": (resp.get("content") or "")[:200]})

        if tokens_used > token_budget:
            return AgentResult("", "budget", step, trace, messages)

        tool_calls = resp.get("tool_calls") or []
        if not tool_calls:
            return AgentResult(resp.get("content") or "", "final", step, trace, messages)

        for call in tool_calls:
            fn = call.get("function", {})
            name, raw_args = fn.get("name", ""), fn.get("arguments", "{}")
            sig = (name, raw_args)
            repeats[sig] = repeats.get(sig, 0) + 1
            if repeats[sig] >= 3:   # 同一工具同一参数第 3 次：判死循环
                trace.append({"step": step, "name": f"tool.{name}", "input": raw_args,
                              "status": "error", "error": "loop_detected"})
                return AgentResult("", "loop_detected", step, trace, messages)

            if name not in tool_map:
                observation = f"ERROR unknown tool '{name}'. available: {sorted(tool_map)}"
                status = "error"
            else:
                observation, status = _execute_tool(tool_map[name], raw_args)
            trace.append({"step": step, "name": f"tool.{name}", "input": raw_args,
                          "output": observation[:200], "status": status})
            messages.append({"role": "tool", "tool_call_id": call.get("id", ""),
                             "name": name, "content": observation})

    return AgentResult("", "max_steps", max_steps, trace, messages)
