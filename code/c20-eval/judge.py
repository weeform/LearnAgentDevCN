"""C20 的最小评测工具：judge 输出容错解析 + 一致率 / Cohen's kappa / 误判方向。

对应 C20-2（结构化输出 + 容错解析）与 C20-3（偏差与 kappa）。
测试：python -m unittest -v test_judge.py
"""
from __future__ import annotations

import json
import re


class JudgeParseError(Exception):
    pass


def _strip_fence(raw: str):
    m = re.match(r"^```(?:json)?\s*(.*?)\s*```$", raw.strip(), flags=re.S | re.I)
    if not m:
        raise ValueError("no code fence")
    return json.loads(m.group(1))


def _extract_json(raw: str):
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no json object")
    return json.loads(raw[start:end + 1])


def parse_judge(raw: str) -> dict:
    """三级解析：直接 loads → 去围栏 → 抠最外层 {}；都失败就明确抛错，别静默当不通过。"""
    for fn in (json.loads, _strip_fence, _extract_json):
        try:
            return fn(raw)
        except Exception:
            continue
    raise JudgeParseError(raw[:80])


def build_judge_prompt(question: str, answer: str, rubric: list[str]) -> str:
    rules = "\n".join(f"- {r}" for r in rubric)
    return (
        "你是评测裁判。请严格按下面的判据判断「回答」是否合格。\n"
        f"判据：\n{rules}\n\n问题：{question}\n回答：{answer}\n\n"
        '只输出一个 JSON 对象：{"pass": true, "reason": "一句话依据"}'
    )


def cohen_kappa(human: list, pred: list) -> float:
    """二分标签的 Cohen's kappa。"""
    if len(human) != len(pred) or not human:
        raise ValueError("human 与 pred 长度必须一致且非空")
    n = len(human)
    po = sum(1 for h, p in zip(human, pred) if bool(h) == bool(p)) / n
    h1 = sum(1 for h in human if bool(h)) / n
    p1 = sum(1 for p in pred if bool(p)) / n
    pe = h1 * p1 + (1 - h1) * (1 - p1)
    if pe == 1:
        return 1.0 if po == 1 else 0.0
    return (po - pe) / (1 - pe)


def agreement(human: list, pred: list) -> dict:
    """原始一致率 + kappa + 两类误判（false_pass 比 false_fail 更危险，见 C20-3）。"""
    n = len(human)
    if n == 0 or n != len(pred):
        raise ValueError("human 与 pred 长度必须一致且非空")
    raw = sum(1 for h, p in zip(human, pred) if bool(h) == bool(p)) / n
    return {
        "n": n,
        "raw_agreement": round(raw, 4),
        "kappa": round(cohen_kappa(human, pred), 4),
        "false_pass": sum(1 for h, p in zip(human, pred) if not h and p),
        "false_fail": sum(1 for h, p in zip(human, pred) if h and not p),
    }
