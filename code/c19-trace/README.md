# c19-trace · 最小 trace / span 记录器

对应：`06-stage-5-production-engineering/00-c19-observability/02-trace-span-structure.md`（阶段 2 README 里的「trace 最小做法」是它的 6 字段子集）

```bash
cd code/c19-trace
python -m unittest -v test_trace.py
```

```python
tracer = Tracer()
with tracer.span("agent.run", input="退款 A100") as root:
    with tracer.span("llm.call", model="gpt-6.1-sol") as llm:
        llm.tokens = {"in": 120, "out": 20}
    with tracer.span("tool.search_orders", input={"query": "A100"}) as tool:
        tool.output = '[{"id": "A100"}]'
print(tracer.spans)      # 每个 span：span_id / parent_id / name / start / end / duration_ms / input / output / tokens / model / status / error
print(summary(tracer.spans))
```

| 文件 | 内容 |
|---|---|
| `trace.py` | `Tracer`（自动父子关系 + 耗时 + 异常记 error）、`ErrorKeepingSampler`（正常 span 按比例采样，错误全留）、`summary` |
| `test_trace.py` | 3 个用例：嵌套与字段齐全、异常传播并落 error、采样保留失败样本 |

**注意**：`ErrorKeepingSampler` 是教学示意，不是生产级 head sampling；生产用 OpenTelemetry（C19-4）。
