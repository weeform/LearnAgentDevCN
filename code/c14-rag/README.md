# c14-rag · 最小 RAG（切分 → 检索 → 重排 → 引用 / 拒答）

对应：`04-stage-3-memory-state/01-c14-rag-long-term-memory/`（C14-2 切分、C14-3 混合检索、C14-4 重排与维护）

零依赖、离线可跑：语料是 4 篇小文档（`data/corpus.json`），向量用中文二元组 TF-IDF 顶替（换真实 embedding 只改 `Index._vector` 与检索那 10 行）。

```bash
cd code/c14-rag
python -m unittest -v test_rag.py
python rag.py     # 看 4 个问题的引用与拒答
```

| 文件 | 内容 |
|---|---|
| `rag.py` | `tokenize` / `chunk_text`（句级切分 + 重叠）/ `Index`（TF-IDF + 余弦）/ `rerank`（向量分 + 词项覆盖）/ `answer`（低分拒答 + 引用 doc_id） |
| `data/corpus.json` | 4 篇小语料：退款、导出、套餐、SLA |
| `test_rag.py` | 6 个用例：切分覆盖、三类问题引用正确、域外问题拒答、重排顺序 |

**它故意没做的事**：不接向量库、不调 LLM 生成、不接 rerank 模型——那些是 C14/C24 的扩展；这里只把「检索质量决定答案质量」的主干跑通。
