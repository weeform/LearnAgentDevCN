# c9-react · 最小 ReAct 循环

对应：`03-stage-2-minimal-agent-loop/00-c9-tool-calling-react/03-react-implementation.md`、`04-loop-termination.md`

循环与模型解耦：`client` 只要有一个 `complete(messages, tools)` 方法。仓库里用 `ScriptedModel`（剧本替身）做离线测试；接真实模型时把 `complete` 换成你的 SDK 调用即可。

```bash
cd code/c9-react
python -m unittest -v test_react.py
```

| 文件 | 内容 |
|---|---|
| `react.py` | `Tool` / `ScriptedModel` / `run_agent`：消息循环、tool 消息回填、工具异常回传（不炸循环）、四种停止原因 `final` / `max_steps` / `budget` / `loop_detected` |
| `test_react.py` | 3 个 mock 工具（查询 / 写入 / 计算）+ 6 个用例：正常跑通、报错后自纠、未知工具、最大步数、同调用三次判死循环、预算截停 |

**和正文的对应**：`trace` 的字段就是阶段 2 README「trace 的最小做法」那 6 个（`step` / `name` / `input` / `output` / `tokens` / `status`）的简化版。
