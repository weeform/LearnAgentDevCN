"""C3-3 成本算例的可运行版：公式 + 价格快照。

只依赖标准库。测试：python -m unittest -v test_cost.py
价格快照与 C3-3 同步；价格会变，公式不变。
"""
from __future__ import annotations

PRICE_SNAPSHOT = "2026-11-01"  # 见 C3-3 §3 的价格表

# 单位：美元 / 百万 token。键为 C3-3 表中的模型名。
PRICES = {
    "gpt-6-astra":      {"in": 10.0, "cached": 1.0,   "out": 50.0},
    "gpt-6.1-sol":      {"in": 2.0,  "cached": 0.1,   "out": 10.0},
    "gpt-6-luna":       {"in": 0.1,  "cached": 0.01,  "out": 0.5},
    "claude-fable-5.1": {"in": 10.0, "cached": 0.25,  "out": 50.0},
    "claude-opus-5.5":  {"in": 4.0,  "cached": 0.2,   "out": 20.0},
    # Haiku 5.5 按提示长度分级：超过 100K token 时三档单价升到 0.5 / 0.05 / 2.5
    "claude-haiku-5.5": {"in": 0.1,  "cached": 0.01,  "out": 0.5},
    "claude-haiku-4.5": {"in": 1.0,  "cached": 0.1,   "out": 5.0},
    "deepseek-flash":   {"in": 0.15, "cached": 0.003, "out": 0.6},
}

CACHE_WRITE_MULTIPLIER = 1.25  # 5 分钟缓存写入价 = 输入价 × 1.25（C3-3 §1）


def call_cost(model: str, *, in_full: int = 0, in_cached: int = 0,
              in_write: int = 0, out: int = 0) -> float:
    """一次调用的成本（美元）：四类 token 各乘各的单价。"""
    p = PRICES[model]
    return (
        in_full * p["in"]
        + in_cached * p["cached"]
        + in_write * p["in"] * CACHE_WRITE_MULTIPLIER
        + out * p["out"]
    ) / 1_000_000


def loop_input_tokens(prefix_tokens: int, step_new_tokens: int, steps: int) -> int:
    """n 步循环的总输入：n·B + S·n(n−1)/2（C3-3 §5）。"""
    return steps * prefix_tokens + step_new_tokens * steps * (steps - 1) // 2


def loop_cost(model: str, *, prefix_tokens: int, step_new_tokens: int,
              steps: int, out_per_step: int) -> float:
    """无缓存的 Agent 循环成本（美元）。"""
    inp = loop_input_tokens(prefix_tokens, step_new_tokens, steps)
    return call_cost(model, in_full=inp, out=steps * out_per_step)


def cached_loop_cost(model: str, *, prefix_tokens: int, step_new_tokens: int,
                     steps: int, out_per_step: int) -> float:
    """每步前缀都命中缓存：前缀按缓存读价，其余按全价。"""
    cached = prefix_tokens * steps
    rest = loop_input_tokens(prefix_tokens, step_new_tokens, steps) - cached
    return call_cost(model, in_cached=cached, in_full=rest, out=steps * out_per_step)


def rewrite_prefix_cost(model: str, *, prefix_tokens: int, step_new_tokens: int,
                        steps: int, out_per_step: int) -> float:
    """反例：前缀每步重写（按缓存写入价 1.25×）。"""
    written = prefix_tokens * steps
    rest = loop_input_tokens(prefix_tokens, step_new_tokens, steps) - written
    return call_cost(model, in_write=written, in_full=rest, out=steps * out_per_step)


def saving_ratio(no_cache: float, with_cache: float) -> float:
    """省下来的比例：0.35 表示省 35%。"""
    return 1 - with_cache / no_cache


if __name__ == "__main__":
    print(f"价格快照：{PRICE_SNAPSHOT}")
    for model in ("gpt-6.1-sol", "gpt-6-astra", "gpt-6-luna"):
        c = loop_cost(model, prefix_tokens=2500, step_new_tokens=700,
                      steps=10, out_per_step=200)
        print(f"{model:16s} 10 步循环 ${c:.4f}")
