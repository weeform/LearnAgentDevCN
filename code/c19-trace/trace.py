"""C19-2 的 trace / span 记录器（纯标准库）。

字段对齐 C19-2 §2 的 9 行表：span_id / parent_id / name / start / end / input /
output / tokens / model / status / error，外加派生字段 duration_ms。
测试：python -m unittest -v test_trace.py
"""
from __future__ import annotations

import random
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass

FIELDS = ("span_id", "parent_id", "name", "start", "end", "duration_ms",
          "input", "output", "tokens", "model", "status", "error")


@dataclass
class Span:
    name: str
    span_id: str
    parent_id: str | None = None
    start: float = 0.0
    end: float = 0.0
    duration_ms: float = 0.0
    input: object = None
    output: object = None
    tokens: dict | None = None
    model: str | None = None
    status: str = "ok"
    error: str | None = None

    def to_dict(self) -> dict:
        return {f: getattr(self, f) for f in FIELDS}


class Tracer:
    """用 with tracer.span(...) 包住一次模型调用 / 工具调用，自动记父子关系与耗时。"""

    def __init__(self, sampler=None):
        self.spans: list[dict] = []
        self._stack: list[Span] = []
        self.sampler = sampler or (lambda span: True)

    @contextmanager
    def span(self, name: str, *, input=None, model: str | None = None):
        parent = self._stack[-1].span_id if self._stack else None
        sp = Span(name=name, span_id=uuid.uuid4().hex[:8], parent_id=parent,
                  start=time.time(), input=input, model=model)
        self._stack.append(sp)
        try:
            yield sp
        except Exception as exc:
            sp.status = "error"
            sp.error = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            sp.end = time.time()
            sp.duration_ms = round((sp.end - sp.start) * 1000, 2)
            self._stack.pop()
            if self.sampler(sp):
                self.spans.append(sp.to_dict())


class ErrorKeepingSampler:
    """示意用：正常 span 按 rate 采样，error / timeout 一律保留（别丢失败样本）。"""

    def __init__(self, rate: float = 1.0, seed: int = 0):
        self.rate = rate
        self._rand = random.Random(seed)

    def __call__(self, span: Span) -> bool:
        if span.status != "ok":
            return True
        return self._rand.random() < self.rate


def summary(spans: list[dict]) -> dict:
    return {
        "spans": len(spans),
        "errors": sum(1 for s in spans if s["status"] == "error"),
        "tokens": {
            "in": sum((s.get("tokens") or {}).get("in", 0) for s in spans),
            "out": sum((s.get("tokens") or {}).get("out", 0) for s in spans),
        },
        "duration_ms": round(sum(s.get("duration_ms", 0.0) for s in spans), 2),
    }
