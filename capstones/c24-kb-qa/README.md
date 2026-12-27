# C24 capstone · 知识库问答 Agent（RAG + 引用）

对应：`07-stage-6-capstone/00-c24-knowledge-base-qa/`（C24-1 需求、C24-2 设计、C24-3 实现、C24-4 评测、C24-5 复盘）

## 目录

| 路径 | 内容 |
|---|---|
| `starter/kb_qa.py` | 最小基线：中文二元组 TF-IDF 检索整篇文档 → 取最相关一句 → 低分拒答；`answer(q) -> {"answer", "citations", "refused"}` |
| `starter/data/docs.json` | 6 篇小语料（退货 / 换货 / 配送 / 积分 / 发票 / 礼品卡） |
| `starter/data/eval_set.json` | 10 题小样本：8 道可答（带 gold_doc + keyword）、2 道不可答 |
| `tests/test_acceptance.py` | 5 个验收用例 |

## 跑

```bash
cd capstones/c24-kb-qa
python -m unittest discover -s tests -p "test_*.py" -v
cd starter && python kb_qa.py      # 看 10 题各自的回答
```

## 验收口径（已落成测试）

- 8 道可答题：**不拒答** + `citations` 含 `gold_doc` + 答案含关键信息 → 小样本可溯源率 100%（C24-1 要求 ≥ 95%，8 题只能全对）
- 2 道不可答题：**必须拒答**，`citations` 为空
- `citations` 必须是语料里真实存在的 doc id

这套 starter 的定位是 C24-3 §1 的「先跑通最小闭环」。基线很浅，正好暴露 C24 要讲的问题：

| 升级 | 对应 |
|---|---|
| 整篇检索 → 切 chunk（边界贴语义）+ 混合检索（向量 + 关键词） | C24-2 §2/§3、C14-2/3 |
| rerank 重排 top 候选 | C24-2 §3、C14-4 |
| 规则抽取 → LLM 生成 + 引用约束 prompt + 引用解析回链 | C24-3 §5/§6 |
| 拒答：阈值 + prompt 双保险（阈值口径要标定） | C24-2 §5 |
| 评测：50 题、可溯源率 / 拒答准确率自动算、≥3 个失败案例、成本拆解 | C24-4 |
| 作品集：三个关键取舍 + 如果重做会改哪里 | C24-5 |

> 注意：基线用「整篇当向量」是为了让第一版 10 行跑通。真做项目时，**先切 chunk**，否则「引用到整篇文档」等于没引用到依据。
