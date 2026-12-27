# C25 capstone · 数据分析 Agent（代码执行 + 沙箱）

对应：`07-stage-6-capstone/01-c25-data-analysis/`（C25-1 需求、C25-2 设计、C25-3 实现、C25-4 评测、C25-5 复盘）

## 目录

| 路径 | 内容 |
|---|---|
| `starter/data_analysis.py` | schema 注入 prompt → `generate_sql`（8 题替身）→ `is_safe_sql` 只放行单条 SELECT → SQLite 执行 → `answer(q)` |
| `starter/data/orders.csv` | 36 行样例数据（6 个月 × 4 地区 × 3 类目） |
| `starter/data/eval_set.json` | 8 道题（7 数值 + 1 文本） |
| `tests/test_acceptance.py` | 5 个验收用例 |

## 跑

```bash
cd capstones/c25-data-analysis
python -m unittest discover -s tests -p "test_*.py" -v
cd starter && python data_analysis.py
```

## 验收口径（已落成测试）

- 8 道题的 `value` 与**独立复算**（测试里用 `csv` 模块 + Python 聚合，不走 SQL）一致：数值容差 0.01，文本相等 → 小样本准确率 100%（C25-1 及格线 18/20 = 90%）
- 所有生成的 SQL 过 `is_safe_sql`（只允许单条 `SELECT`）
- `DELETE` / `UPDATE` / 多语句 `; DROP` / `PRAGMA` / `ATTACH` 一律被拒；表数据不被改动
- 未覆盖的问题**明确报错**（`ValueError`），不静默编答案
- `build_prompt` 里确实带了 schema 和问题

## 从基线到作品集

| 升级 | 对应 |
|---|---|
| 替身 `generate_sql` → 真实 LLM（`build_prompt` 已是 C25-2 的 schema 注入写法） | C25-2 §2/§3 |
| 错误回传循环：SQL 报错 → 回传错误信息让模型改（带次数上限） | C25-3 §5、C11-2 |
| **独立数值校验**：先「一致性检查（claim vs 自己代码输出）」，再「换一条实现路径复算」；别拿同一段 SQL 重跑冒充独立 | C25-2 §5、C25-3 §6 |
| Python 代码放进沙箱：禁 `os.system` / 文件写 / 网络，超时与内存上限 | C25-3 §4、C23-2 |
| 评测：20 题黄金答案 + 3 个失败案例（重点：算错还很有信心）+ 成本拆解 + 零逃逸验证记录 | C25-4 |

> 基线用 SQLite + `is_safe_sql` 守住了「只读」这条底线；真接 LLM 时，校验要放在**执行层**（数据库只读连接 + 沙箱），不能只靠 prompt 里写「不要删数据」。
