"""C14 的最小 RAG：切分 → TF-IDF 向量检索 → 重排 → 带引用回答 / 拒答。

纯标准库，离线可跑；把 TF-IDF 换成真实 embedding 只改 Index 的向量部分（C14-3）。
测试：python -m unittest -v test_rag.py
"""
from __future__ import annotations

import json
import math
import os
import re
from collections import Counter

_CJK = re.compile(r"[\u4e00-\u9fff]+")
_WORD = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """中文字符二元组 + 英文/数字词。够用就好；换真 embedding 时这一步可以不要。"""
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


def chunk_text(text: str, max_chars: int = 70, overlap_sentences: int = 1) -> list[str]:
    """按句打包成块，块间用上一块的最后一句做重叠（C14-2）。"""
    chunks, cur = [], []
    for sent in split_sentences(text):
        if cur and sum(len(s) for s in cur) + len(sent) > max_chars:
            chunks.append("".join(cur))
            cur = cur[-overlap_sentences:] if overlap_sentences else []
        cur.append(sent)
    if cur:
        chunks.append("".join(cur))
    return chunks


def load_chunks(path: str | None = None) -> list[dict]:
    path = path or os.path.join(os.path.dirname(__file__), "data", "corpus.json")
    with open(path, encoding="utf-8") as fh:
        docs = json.load(fh)
    chunks = []
    for doc in docs:
        for i, text in enumerate(chunk_text(doc["text"])):
            chunks.append({"doc_id": doc["id"], "chunk_id": i, "text": text})
    return chunks


class Index:
    """TF-IDF 稀疏向量 + 余弦相似度（真实项目里换成 embedding 模型 + 向量库）。"""

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.n = len(chunks)
        self.term_freqs = [Counter(tokenize(c["text"])) for c in chunks]
        df = Counter()
        for tf in self.term_freqs:
            df.update(tf.keys())
        self.idf = {t: math.log((1 + self.n) / (1 + d)) + 1 for t, d in df.items()}

    def _vector(self, tf: Counter) -> dict[str, float]:
        total = sum(tf.values()) or 1
        vec = {t: (cnt / total) * self.idf.get(t, 1.0) for t, cnt in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, query: str, k: int = 3) -> list[dict]:
        q = self._vector(Counter(tokenize(query)))
        scored = []
        for chunk, tf in zip(self.chunks, self.term_freqs):
            vec = self._vector(tf)
            score = sum(q.get(t, 0.0) * vec.get(t, 0.0) for t in q)
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: -item[0])
        return [{"chunk": c, "score": round(s, 4)} for s, c in scored[:k]]


def rerank(query: str, results: list[dict], top_n: int = 2, alpha: float = 0.6) -> list[dict]:
    """交叉编码器的廉价替身：向量分 + 词项覆盖率（C14-4 的「重排」环节）。"""
    q_terms = set(tokenize(query))
    out = []
    for item in results:
        c_terms = set(tokenize(item["chunk"]["text"]))
        overlap = len(q_terms & c_terms) / (len(q_terms) or 1)
        out.append({**item, "rerank": round(alpha * item["score"] + (1 - alpha) * overlap, 4)})
    out.sort(key=lambda item: -item["rerank"])
    return out[:top_n]


def answer(question: str, index: Index, *, min_score: float = 0.05) -> dict:
    """最小问答：低分拒答，否则返回最相关块 + 来源 id。"""
    cands = index.search(question, k=5)
    if not cands or cands[0]["score"] < min_score:
        return {"answer": "知识库里没有找到依据，无法回答这个问题。", "citations": [], "refused": True}
    best = rerank(question, cands, top_n=1)[0]
    return {"answer": best["chunk"]["text"], "citations": [best["chunk"]["doc_id"]],
            "refused": False, "score": best["rerank"]}


if __name__ == "__main__":
    idx = Index(load_chunks())
    for q in ("退款多久到账", "可以导出笔记吗", "免费版能建多少篇笔记", "今天天气怎么样"):
        print(q, "→", answer(q, idx))
