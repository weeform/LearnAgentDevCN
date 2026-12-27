# c3-cost · 成本算例的可运行版

对应：`01-stage-0-model-api/03-c3-tokenization-cost/03-cost-breakdown.md`

把 C3-3 的公式做成一个 60 行的模块：四类 token × 四种单价、循环的平方增长、缓存的两组算例、前缀重写的反例。

```bash
cd code/c3-cost
python -m unittest -v test_cost.py
python cost.py
```

| 文件 | 内容 |
|---|---|
| `cost.py` | `PRICES` 快照 + `call_cost` / `loop_input_tokens` / `loop_cost` / `cached_loop_cost` / `rewrite_prefix_cost` |
| `test_cost.py` | 复现 C3-3 的三组算例：$0.0090 / $0.0180 / $0.0450；10 步 $0.1330 / $0.6650 / $0.0067；缓存省 35% / 68%；前缀重写贵 67% |

**注意**：价格为 2026-11-01 快照（与 C3-3 同步）。换价只需改 `PRICES`，公式与测试口径不动——这就是「公式稳定，价格不稳」。
