# c26-workflow · 状态外置 + 断点续跑骨架

对应：`07-stage-6-capstone/02-c26-automation-workflow/03-implementation.md`（C15-1/2、C23-4 的同款原则）

把「状态全部落在一个 JSON 文件里」的最小实现：先审批 → 花前判预算 → 三态幂等（`None` / `intent` / `done`）→ 每批落盘。

```bash
cd code/c26-workflow
python -m unittest -v test_workflow.py
```

| 文件 | 内容 |
|---|---|
| `workflow.py` | `Workflow.run(fetch, apply, approve=...)`；状态字段 `status / batches_done / idem / spent_usd / pending_approval / report`；原子写（tmp + `os.replace`） |
| `test_workflow.py` | 5 个用例：审批闸 → 跑完；重放幂等；第 2 批崩溃留 `intent` → 恢复进入 `needs_reconcile`；重启跳已完成批；预算熔断不越线 |

**为什么 `intent` 不自动重做**：`fetch→apply` 写完但没来得及记 `done` 时，结果未知；自动重做可能写两遍。交人对账（`needs_reconcile`）比「赌它幂等」安全——这正是 C26-3 §4 的取舍。
