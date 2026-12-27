# 91 · 主题索引：按「我遇到的现象」查篇目

> **用途**：术语表 [90-glossary](90-glossary.md) 按「名字」查；本页按「症状 / 问题」查。
> **用法**：找到最像你的现象 → 先读「先读」那篇（通常 10–15 分钟）→ 还不够再看「再读」。
> 一列没找到，试搜关键词；还是没有，欢迎提 Issue。

---

## 1. 调用与输出

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 同一个问题每次回答都不一样 | [C1-2 采样参数](01-stage-0-model-api/01-c1-call-parameters/02-sampling-temperature-top-p.md) | [C1-1 参数全景](01-stage-0-model-api/01-c1-call-parameters/01-parameter-map.md) |
| 输出被硬截断了（`finish_reason=length`） | [C1-3 输入、长度与停止](01-stage-0-model-api/01-c1-call-parameters/03-input-length-stop.md) | [C4-4 解析容错](01-stage-0-model-api/04-c4-streaming-structured-output/04-parsing-fallback-and-quiz.md) |
| 传了 `temperature` 却报 400 | [C1-1 §5 参数支持度](01-stage-0-model-api/01-c1-call-parameters/01-parameter-map.md) | [C22-1 推理预算](06-stage-5-production-engineering/03-c22-model-selection-routing/01-selection-dimensions.md) |
| 模型老不按 JSON 格式输出 | [C4-3 strict 模式](01-stage-0-model-api/04-c4-streaming-structured-output/03-json-schema-strict.md) | [C4-4 解析容错](01-stage-0-model-api/04-c4-streaming-structured-output/04-parsing-fallback-and-quiz.md) |
| 返回的 JSON 解析动不动失败 | [C4-4 解析容错](01-stage-0-model-api/04-c4-streaming-structured-output/04-parsing-fallback-and-quiz.md) | [C4-3 strict 模式](01-stage-0-model-api/04-c4-streaming-structured-output/03-json-schema-strict.md) |
| 流式输出时 `tool_calls` 拼不起来 | [C4-2 流式工具调用拼接](01-stage-0-model-api/04-c4-streaming-structured-output/02-streaming-tool-calls.md) | [C9-1 消息数组怎么拼](03-stage-2-minimal-agent-loop/00-c9-tool-calling-react/01-tool-calling-protocol-detail.md) |

## 2. 成本

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 账单突然翻倍，不知道钱花哪了 | [C3-3 成本结构](01-stage-0-model-api/03-c3-tokenization-cost/03-cost-breakdown.md) | [C21-1 单位任务成本](06-stage-5-production-engineering/02-c21-cost-engineering/01-unit-cost-accounting.md) |
| 一次任务到底花多少钱算不清 | [C21-1 单位任务成本](06-stage-5-production-engineering/02-c21-cost-engineering/01-unit-cost-accounting.md) | [C3-3 成本结构](01-stage-0-model-api/03-c3-tokenization-cost/03-cost-breakdown.md) |
| 想降本但不知道从哪下手 | [C21-4 模型分级](06-stage-5-production-engineering/02-c21-cost-engineering/04-model-tiering-and-quiz.md) | [C3-4 降本优先级](01-stage-0-model-api/03-c3-tokenization-cost/04-context-budget-and-quiz.md) |
| 开了缓存，却没省多少 | [C2-5 利用 KV Cache](01-stage-0-model-api/02-c2-kv-cache/05-agent-practice-kv-cache.md) | [C21-3 缓存命中率](06-stage-5-production-engineering/02-c21-cost-engineering/03-cache-hit-monitoring.md) |
| 缓存命中率挺高，总成本却没降 | [C21-3 缓存命中率](06-stage-5-production-engineering/02-c21-cost-engineering/03-cache-hit-monitoring.md) | [C7-2 裁剪与缓存](02-stage-1-prompt-context/01-c7-context-management/02-truncation-and-kv-cache.md) |
| 换了模型，token 数和账单对不上 | [C3-1 BPE 与 6 个坑](01-stage-0-model-api/03-c3-tokenization-cost/01-bpe-tokenization-pitfalls.md) | [C3-2 怎么数 token](01-stage-0-model-api/03-c3-tokenization-cost/02-counting-tokens.md) |
| 长上下文调用贵得离谱 | [C22-4 长上下文成本曲线](06-stage-5-production-engineering/03-c22-model-selection-routing/04-long-context-open-source-and-quiz.md) | [C14-1 什么时候不需要 RAG](04-stage-3-memory-state/01-c14-rag-long-term-memory/01-when-not-to-rag.md) |

## 3. 上下文与记忆

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 聊久了就开始忘事 / 答非所问 | [C13-2 压缩三法](04-stage-3-memory-state/00-c13-conversation-memory/02-compression-strategies.md) | [C7-3 摘要与压缩](02-stage-1-prompt-context/01-c7-context-management/03-summarization-and-compression.md) |
| 上下文快爆了 | [C7-1 上下文预算](02-stage-1-prompt-context/01-c7-context-management/01-context-budget.md) | [C13-3 工具返回黑洞](04-stage-3-memory-state/00-c13-conversation-memory/03-tool-result-budget.md) |
| 改了 system prompt 开头一个字，延迟暴涨 | [C2-5 利用 KV Cache](01-stage-0-model-api/02-c2-kv-cache/05-agent-practice-kv-cache.md) | [C7-2 裁剪与缓存](02-stage-1-prompt-context/01-c7-context-management/02-truncation-and-kv-cache.md) |
| 工具返回一大坨 JSON，把窗口撑爆了 | [C13-3 工具返回黑洞](04-stage-3-memory-state/00-c13-conversation-memory/03-tool-result-budget.md) | [C7-4 上下文装配](02-stage-1-prompt-context/01-c7-context-management/04-context-assembly-and-quiz.md) |
| 检索结果放前面还是后面？好像影响速度 | [C7-4 上下文装配](02-stage-1-prompt-context/01-c7-context-management/04-context-assembly-and-quiz.md) | [C15-3 上下文分区](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) |
| 该用长上下文，还是上 RAG？ | [C14-1 什么时候不需要 RAG](04-stage-3-memory-state/01-c14-rag-long-term-memory/01-when-not-to-rag.md) | [C14-3 混合检索](04-stage-3-memory-state/01-c14-rag-long-term-memory/03-retrieval-and-vector-db.md) |
| RAG 答非所问 / 检索不到依据 | [C14-2 切分与 Embedding](04-stage-3-memory-state/01-c14-rag-long-term-memory/02-chunking-and-embedding.md) | [C14-3 混合检索](04-stage-3-memory-state/01-c14-rag-long-term-memory/03-retrieval-and-vector-db.md) |
| 记忆过时了、前后矛盾 | [C14-4 重排与记忆维护](04-stage-3-memory-state/01-c14-rag-long-term-memory/04-rerank-and-memory-maintenance.md) | [C13-2 压缩三法](04-stage-3-memory-state/00-c13-conversation-memory/02-compression-strategies.md) |
| 任务跑一半挂了，只能从头来 | [C15-2 断点续跑](04-stage-3-memory-state/02-c15-external-state-checkpoint/02-checkpoint-resume.md) | [C15-1 任务状态机](04-stage-3-memory-state/02-c15-external-state-checkpoint/01-task-state-machine.md) |
| 重启后不记得之前做到哪 | [C15-1 任务状态机](04-stage-3-memory-state/02-c15-external-state-checkpoint/01-task-state-machine.md) | [C15-2 断点续跑](04-stage-3-memory-state/02-c15-external-state-checkpoint/02-checkpoint-resume.md) |
| 子任务把主上下文搞脏了 | [C15-4 子 Agent 隔离](04-stage-3-memory-state/02-c15-external-state-checkpoint/04-subagent-context-isolation.md) | [C16-1 拆分信号](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/01-when-to-decompose.md) |
| 想复用一套「流程 / 做法」（不只是工具） | [C15-3 §4 SKILL.md](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) | [C12-1 MCP 是什么](03-stage-2-minimal-agent-loop/03-c12-mcp/01-what-is-mcp.md) |

## 4. 稳定性与可靠性

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 动不动 429 / 被限流 | [C5-3 限流与降级](01-stage-0-model-api/05-c5-reliability/03-ratelimit-concurrency-degradation.md) | [C5-2 重试策略](01-stage-0-model-api/05-c5-reliability/02-retry-backoff-idempotency.md) |
| 请求超时了，不知道要不要重试 | [C5-1 错误全景](01-stage-0-model-api/05-c5-reliability/01-error-taxonomy.md) | [C5-2 重试策略](01-stage-0-model-api/05-c5-reliability/02-retry-backoff-idempotency.md) |
| 重试之后重复下单 / 重复发短信 | [C5-2 幂等](01-stage-0-model-api/05-c5-reliability/02-retry-backoff-idempotency.md) | [C23-4 幂等键设计](06-stage-5-production-engineering/04-c23-security/04-system-reliability-data-exfil.md) |
| 流式到一半断了 | [C4-1 SSE 协议](01-stage-0-model-api/04-c4-streaming-structured-output/01-sse-streaming.md) | [C11-3 超时处理](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/03-loop-guard-deadlock-timeout.md) |
| 循环停不下来 / 死循环 | [C9-4 循环终止条件](03-stage-2-minimal-agent-loop/00-c9-tool-calling-react/04-loop-termination.md) | [C11-3 三道保险](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/03-loop-guard-deadlock-timeout.md) |
| 报错了，模型不会自己改 | [C11-2 错误回传与自纠](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/02-error-feedback-self-correction.md) | [C11-1 失效模式全景](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/01-failure-taxonomy.md) |
| 工具静默失败 / 结果被污染 | [C11-1 失效模式全景](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/01-failure-taxonomy.md) | [C11-4 什么时候不该用 Agent](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/04-when-not-to-use-agent.md) |

## 5. Prompt 与安全

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 写的「你是资深…」人设没效果 | [C6-2 约束 > 角色](02-stage-1-prompt-context/00-c6-system-prompt-patterns/02-constraints-over-persona.md) | [C6-1 五段式模板](02-stage-1-prompt-context/00-c6-system-prompt-patterns/01-system-prompt-five-part.md) |
| prompt 改来改去，说不清哪版更好 | [C6-5 Prompt 版本与回归](02-stage-1-prompt-context/00-c6-system-prompt-patterns/05-prompt-versioning-and-regression.md) | [C20-4 评测进 CI](06-stage-5-production-engineering/01-c20-evaluation/04-eval-in-ci-regression.md) |
| 网页 / 文档里出现奇怪指令 | [C8-2 间接注入防御](02-stage-1-prompt-context/02-c8-prompt-security/02-indirect-injection-defense.md) | [C8-1 注入全景](02-stage-1-prompt-context/02-c8-prompt-security/01-injection-taxonomy.md) |
| 怕工具越权 / 删库 / 乱花钱 | [C23-1 权限分级](06-stage-5-production-engineering/04-c23-security/01-least-privilege.md) | [C23-3 人工确认](06-stage-5-production-engineering/04-c23-security/03-human-in-the-loop.md) |
| 怕数据被模型自己发出去 | [C23-4 数据外泄](06-stage-5-production-engineering/04-c23-security/04-system-reliability-data-exfil.md) | [C8-3 防御清单](02-stage-1-prompt-context/02-c8-prompt-security/03-defense-checklist.md) |
| 接了来源不明的 MCP server / 技能包 | [C12-4 MCP 安全](03-stage-2-minimal-agent-loop/03-c12-mcp/04-mcp-security-and-quiz.md) | [C15-3 §4 安全面](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) |
| 代码执行怕逃逸 | [C23-2 沙箱执行](06-stage-5-production-engineering/04-c23-security/02-sandbox-execution.md) | [C25-3 沙箱实现](07-stage-6-capstone/01-c25-data-analysis/03-implementation.md) |

## 6. Agent 循环与工具

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 这个任务到底该不该用 Agent | [C11-4 什么时候不该用 Agent](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/04-when-not-to-use-agent.md) | [C16-1 拆分信号](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/01-when-to-decompose.md) |
| 工具拆太细还是太粗 | [C10-1 工具粒度](03-stage-2-minimal-agent-loop/01-c10-tool-design/01-tool-granularity.md) | [C10-2 命名与描述](03-stage-2-minimal-agent-loop/01-c10-tool-design/02-tool-naming-description.md) |
| 模型就不调工具 / 老调错工具 | [C10-2 命名与描述](03-stage-2-minimal-agent-loop/01-c10-tool-design/02-tool-naming-description.md) | [C1-4 tool_choice](01-stage-0-model-api/01-c1-call-parameters/04-agent-core-parameters.md) |
| 工具参数乱填 / 传错类型 | [C10-3 参数校验](03-stage-2-minimal-agent-loop/01-c10-tool-design/03-tool-param-validation.md) | [C10-2 命名与描述](03-stage-2-minimal-agent-loop/01-c10-tool-design/02-tool-naming-description.md) |
| 操作网页 / 点界面老失败 | [C10-4 computer use](03-stage-2-minimal-agent-loop/01-c10-tool-design/04-computer-use-and-browser.md) | [C10-5 多模态输入](03-stage-2-minimal-agent-loop/01-c10-tool-design/05-multimodal-input.md) |
| 该不该给它看图 / 截图 | [C10-5 多模态输入](03-stage-2-minimal-agent-loop/01-c10-tool-design/05-multimodal-input.md) | [C10-4 computer use](03-stage-2-minimal-agent-loop/01-c10-tool-design/04-computer-use-and-browser.md) |
| 工具想在多个项目 / 客户端复用 | [C12-1 MCP 是什么](03-stage-2-minimal-agent-loop/03-c12-mcp/01-what-is-mcp.md) | [C12-3 写 MCP server](03-stage-2-minimal-agent-loop/03-c12-mcp/03-write-mcp-server.md) |

## 7. 多 Agent

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 该不该拆成多个 Agent | [C16-1 拆分信号](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/01-when-to-decompose.md) | [C16-2 拆分的代价](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/02-decomposition-cost.md) |
| 拆完更贵、更慢、更难调 | [C16-2 拆分的代价](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/02-decomposition-cost.md) | [C16-3 路由与流水线](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/03-routing-pipeline.md) |
| 选 LangGraph 还是 AutoGen / CrewAI | [C17-1 三个维度](05-stage-4-multi-agent-orchestration/01-c17-framework-evaluation/01-evaluation-dimensions.md) | [C17-2 框架横评](05-stage-4-multi-agent-orchestration/01-c17-framework-evaluation/02-framework-comparison.md) |
| 用了框架出不来，想自研 | [C17-3 逃生舱与自研](05-stage-4-multi-agent-orchestration/01-c17-framework-evaluation/03-escape-hatch-and-diy.md) | [C17-1 三个维度](05-stage-4-multi-agent-orchestration/01-c17-framework-evaluation/01-evaluation-dimensions.md) |
| 两个 Agent 传话越传越歪 | [C18-3 避免传话游戏](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/03-avoid-telephone-game.md) | [C18-1 结构化 vs 自然语言](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/01-structured-vs-natural-language.md) |
| 并行结果合不起来 | [C18-2 扇出与聚合](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/02-fanout-aggregation.md) | [C18-3 避免传话游戏](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/03-avoid-telephone-game.md) |

## 8. 工程化（观测 / 评测 / 选型 / 系统）

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 线上出问题查不到原因 | [C19-1 为什么必须可观测](06-stage-5-production-engineering/00-c19-observability/01-why-agent-observability.md) | [C19-2 trace / span 字段](06-stage-5-production-engineering/00-c19-observability/02-trace-span-structure.md) |
| 日志太多 / 不知道记什么字段 | [C19-2 trace / span 字段](06-stage-5-production-engineering/00-c19-observability/02-trace-span-structure.md) | [C19-3 日志与采样](06-stage-5-production-engineering/00-c19-observability/03-logging-sampling.md) |
| 改了 prompt，说不清是变好还是变差 | [C20-1 评测集怎么造](06-stage-5-production-engineering/01-c20-evaluation/01-building-eval-set.md) | [C20-2 judge 评分设计](06-stage-5-production-engineering/01-c20-evaluation/02-llm-as-judge-design.md) |
| judge 打的分看着不靠谱 | [C20-3 judge 偏差](06-stage-5-production-engineering/01-c20-evaluation/03-judge-bias.md) | [C20-2 judge 评分设计](06-stage-5-production-engineering/01-c20-evaluation/02-llm-as-judge-design.md) |
| 离线评测挺好，上线后质量悄悄掉了 | [C20-5 在线质量与数据飞轮](06-stage-5-production-engineering/01-c20-evaluation/05-online-quality-and-data-flywheel.md) | [C19-3 日志与采样](06-stage-5-production-engineering/00-c19-observability/03-logging-sampling.md) |
| 评测每次结果都不一样 | [C20-4 评测进 CI](06-stage-5-production-engineering/01-c20-evaluation/04-eval-in-ci-regression.md) | [C20-3 judge 偏差](06-stage-5-production-engineering/01-c20-evaluation/03-judge-bias.md) |
| 该用哪个模型？长上下文值不值？ | [C22-1 选型四维度](06-stage-5-production-engineering/03-c22-model-selection-routing/01-selection-dimensions.md) | [C22-4 长上下文成本曲线](06-stage-5-production-engineering/03-c22-model-selection-routing/04-long-context-open-source-and-quiz.md) |
| 路由省钱的账算不明白 | [C22-3 分级路由](06-stage-5-production-engineering/03-c22-model-selection-routing/03-tiered-routing.md) | [C21-4 模型分级](06-stage-5-production-engineering/02-c21-cost-engineering/04-model-tiering-and-quiz.md) |
| 长任务重复执行 / 预算超支 | [C23-4 系统级稳定性](06-stage-5-production-engineering/04-c23-security/04-system-reliability-data-exfil.md) | [C26-2 系统设计](07-stage-6-capstone/02-c26-automation-workflow/02-system-design.md) |

## 9. 三个 capstone 的专属问题

| 我遇到的现象 | 先读 | 再读 |
|---|---|---|
| 知识库回答不引用来源 / 乱编 | [C24-1 验收标准](07-stage-6-capstone/00-c24-knowledge-base-qa/01-requirements-and-acceptance.md) | [C24-2 系统设计](07-stage-6-capstone/00-c24-knowledge-base-qa/02-system-design.md) |
| 数据分析算错了还特别自信 | [C25-2 独立数值校验](07-stage-6-capstone/01-c25-data-analysis/02-system-design.md) | [C25-4 评测与失败案例](07-stage-6-capstone/01-c25-data-analysis/04-evaluation-and-cost.md) |
| 长时任务崩了续不上 / 怕重复写 | [C26-2 状态机与幂等](07-stage-6-capstone/02-c26-automation-workflow/02-system-design.md) | [C26-3 实现](07-stage-6-capstone/02-c26-automation-workflow/03-implementation.md) |

---

## 只是想动手跑一下？

- `code/` 有 7 个可运行锚点（离线测试秒过）：[code/README.md](code/README.md)
- `capstones/` 有三个项目的 starter + 验收脚本：[capstones/README.md](capstones/README.md)
- 找术语：[90-glossary.md](90-glossary.md) · 找路线：[00-curriculum-overview.md](00-curriculum-overview.md)
