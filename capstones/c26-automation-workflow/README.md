# C26 capstone · 自动化工作流 Agent（多步 + 长时任务）

对应：`07-stage-6-capstone/02-c26-automation-workflow/`（C26-1 需求、C26-2 设计、C26-3 实现、C26-4 评测、C26-5 复盘）

## 目录

| 路径 | 内容 |
|---|---|
| `starter/workflow.py` | `Workflow`：状态外置 JSON（原子写）、审批闸、花前判预算、三态幂等（`None` / `intent` / `done`）、`reconcile()` 人工对账、`report` |
| `starter/data/input_batches.json` | 5 批 × 4 条 = 20 条数据 |
| `tests/test_acceptance.py` | 5 个验收用例（含「写后崩溃」故障注入） |

## 跑

```bash
cd capstones/c26-automation-workflow
python -m unittest discover -s tests -p "test_*.py" -v
```

## 验收口径（已落成测试，对应 C26-1 三项）

| C26-1 验收 | 测试 | 断言 |
|---|---|---|
| 敏感步骤要确认 | `test_approval_gate_then_finish` | 不给 `approve=True` → 停在 `awaiting_approval`，下游 0 条 |
| 断点续跑 | `test_crash_after_write_then_reconcile_then_resume` | 写完 `b1` 后崩 → `idem["b1"]="intent"`；重启 → `needs_reconcile`（不自动重做）；`reconcile("b1","done")` 后续跑 → done，下游 20 条**无重复** |
| 超预算熔断 | `test_budget_stops_before_overspend` | 预算 0.011、每批 0.004 → 停在 `budget_stopped`，`spent_usd ≤ 0.011`，只写了 2 批 |
| 幂等 | `test_replay_writes_nothing_new` | 跑完再跑一遍，下游仍 20 条 |
| 对账入口防误用 | `test_reconcile_rejects_unknown_or_bad_outcome` | 对账不存在的批次 / 非法 outcome 抛 `ValueError` |

## 从基线到作品集

| 升级 | 对应 |
|---|---|
| 接真实下游（HTTP/数据库）+ 超时、重试、错误分类 | C26-2 §4、C23-4 |
| 每批的**成本估算**按实际 token 记账（现在 `cost_per_batch` 是常数） | C26-4 §2、C21 |
| 多任务同时跑：状态换 SQLite，幂等键带任务 id；预算按任务隔离 | C23-4、C26-3 §5 |
| 故障注入系统化：批中崩 / 批后崩 / 预算临界 / 审批拒绝 → 每条落断言 | C26-4 §1/§2 |
| 报告与复盘：25 批 token 分布、3 个失败案例、作品集故事线 | C26-4 §4、C26-5 |

> 最值钱的 20 行是 `intent` 的三态处理：崩在「写完但没记账」时**不自动重做**，交人对账——这是「至少一次」和「最多一次」之间唯一诚实的做法（C26-3 §4）。
