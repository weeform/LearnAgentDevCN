# c20-eval · judge 解析容错 + 一致率 / kappa

对应：`06-stage-5-production-engineering/01-c20-evaluation/02-llm-as-judge-design.md`、`03-judge-bias.md`

```bash
cd code/c20-eval
python -m unittest -v test_judge.py
```

| 函数 | 作用 |
|---|---|
| `build_judge_prompt(question, answer, rubric)` | 判据先于打分；强制 JSON 输出 |
| `parse_judge(raw)` | 三级解析：直接 `json.loads` → 去 ```json 围栏 → 抠最外层 `{}`；全失败抛 `JudgeParseError`，不静默当不通过 |
| `cohen_kappa(human, pred)` | 二分标签 kappa |
| `agreement(human, pred)` | 原始一致率 + kappa + `false_pass` / `false_fail` 计数 |

**测试里的反例值得记住**：9 个通过 + 1 个不通过、judge 全判通过 → 原始一致率 90%，kappa 却是 0（`false_pass = 1`）。这就是 C20-3 说的「类别不平衡会把 raw agreement 虚抬」。
