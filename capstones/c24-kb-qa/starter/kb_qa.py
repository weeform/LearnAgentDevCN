"""C24 知识库问答的最小基线：TF-IDF 检索 + 句级抽取 + 低分拒答。

这是「先跑通最小闭环」的起点（C24-3 §1）。
升级路线（对应 C24-2/3/4）：切 chunk 混合检索 → rerank → LLM 生成带引用回答 → 50 题评测。
"""
from __future__ import annotations

import json
import math
import os
import re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
_CJK = re.compile(r"[\u4e00-\u9fff]+")
_WORD = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    text = text.lower()
    terms = _WORD.findall(text)
    for run in _CJK.findall(text):
        if len(run) == 1:
            terms.append(run)
        else:
            terms.extend(run[i:i + 2] for i in range(len(run) - 1))
    return terms


def split_sentences(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<=[。！？!?])", text) if p.strip()]


def load_docs(path: str | None = None) -> list[dict]:
    path = path or os.path.join(BASE, "data", "docs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_eval_set(path: str | None = None) -> list[dict]:
    path = path or os.path.join(BASE, "data", "eval_set.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class KBQA:
    """最小基线：以整篇文档为检索单位（真实项目按 C24-2 切 chunk + 混合检索 + rerank）。"""

    def __init__(self, docs: list[dict], *, min_score: float = 0.12):
        self.docs = docs
        self.min_score = min_score
        self._tf = [Counter(tokenize(d["title"] + "。" + d["text"])) for d in docs]
        df = Counter()
        for tf in self._tf:
            df.update(tf.keys())
        n = len(docs)
        self._idf = {t: math.log((1 + n) / (1 + c)) + 1 for t, c in df.items()}
        self._vec = [self._normalize(tf) for tf in self._tf]

    def _normalize(self, tf: Counter) -> dict[str, float]:
        total = sum(tf.values()) or 1
        vec = {t: (c / total) * self._idf.get(t, 1.0) for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, query: str) -> list[tuple[float, dict]]:
        q = self._normalize(Counter(tokenize(query)))
        scored = []
        for doc, vec in zip(self.docs, self._vec):
            score = sum(q.get(t, 0.0) * vec.get(t, 0.0) for t in q)
            scored.append((round(score, 4), doc))
        scored.sort(key=lambda item: -item[0])
        return scored

    def answer(self, question: str) -> dict:
        hits = self.search(question)
        top_score, top_doc = hits[0]
        if top_score < self.min_score:
            return {"answer": "未在知识库中找到依据，无法回答。", "citations": [], "refused": True}
        sentence = self._best_sentence(question, top_doc["text"])
        return {"answer": sentence, "citations": [top_doc["id"]], "refused": False}

    @staticmethod
    def _best_sentence(question: str, text: str) -> str:
        q = set(tokenize(question))
        sentences = split_sentences(text)
        if not sentences:
            return text
        return max(sentences, key=lambda s: len(q & set(tokenize(s))) / (len(q) or 1))


if __name__ == "__main__":
    kb = KBQA(load_docs())
    for row in load_eval_set():
        print(row["id"], row["question"], "→", kb.answer(row["question"]))
