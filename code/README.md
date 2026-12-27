# code/ · 可运行锚点

把正文里最关键的几段代码做成**离线可跑、有测试**的最小实现。全部只用 Python 标准库（Python 3.10+），不联网、不花一分钱 API 费。

```bash
python code/run_all_tests.py        # 一次跑完 7 个锚点（约 1 秒）
```

| 目录 | 对应篇目 | 跑通什么 |
|---|---|---|
| [`c3-cost/`](./c3-cost/) | C3-3 成本结构 | 四类 token × 四种单价；循环输入 `n·B + S·n(n−1)/2`；缓存省 35% / 68%、前缀重写贵 67%（复现正文所有数字） |
| [`c9-react/`](./c9-react/) | C9-3 实现、C9-4 终止条件 | 最小 ReAct 循环：3 个工具（查 / 写 / 算）、错误回传自纠、`max_steps` / `budget` / `loop_detected` 三种保险 |
| [`c12-mcp/`](./c12-mcp/) | C12-1~3 MCP | 纯标准库 MCP stdio server + client：`initialize` → `tools/list` → `tools/call`，含 `isError` 与 `-32602` 两种错法 |
| [`c14-rag/`](./c14-rag/) | C14-2~4 RAG | 句级切分 + TF-IDF 检索 + 重排 + 引用 doc_id + 低分拒答（4 篇小语料、6 个测试） |
| [`c19-trace/`](./c19-trace/) | C19-2 trace / span | 9 字段 span 记录器：父子关系、耗时、异常记 error、错误样本必留的采样 |
| [`c20-eval/`](./c20-eval/) | C20-2 / C20-3 评测 | judge 输出三级容错解析；一致率 + Cohen's kappa + `false_pass` / `false_fail`（含「90% 一致率但 kappa=0」反例） |
| [`c26-workflow/`](./c26-workflow/) | C26-3 实现、C15-1/2 | 状态外置 + 审批闸 + 花前判预算 + 三态幂等（`intent` 不盲重做）+ 崩溃恢复 |

## 怎么用

- 每个目录的 README 都有「对应篇目 / 运行命令 / 文件表」；先读对应文章，再改代码做实验。
- 测试全部用**替身**（剧本模型、小语料、临时文件），不接真实 API——这是阶段 2「把模型响应录成 fixture」的做法（C9-3 §5）。
- 想接真实模型：只替换各目录里的模型调用（如 `c9-react` 的 `ScriptedModel` → 你的 SDK），循环/校验/记账逻辑不动。

## 它不是什么

- 不是框架，不追求生产可用；每个锚点控制在 60–180 行，够用即止。
- 与三个 capstone 的 starter 分开：这里是一篇一个锚点，`../capstones/` 才是完整项目骨架。
