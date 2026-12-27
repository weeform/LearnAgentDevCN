# 90 · 术语表

> **用途**：复习时按术语查「一句话定义 + 最详细的一篇」。**按症状查**请去 [91 · 主题索引](91-topic-index.md)。
> **口径**：以本课程正文为准；每条只给最小定义，深挖点「详见」。
> **读法**：先看一句话能想起大概，再决定要不要点进去。

---

## 1. 模型与推理基础（C0 / C2）

| 术语 | 一句话 | 详见 |
|---|---|---|
| Transformer 层 | 注意力子层 + 前馈子层，各配残差与 LayerNorm；堆很多层就是「大模型」的骨架 | [C0-3](01-stage-0-model-api/00-c0-llm-fundamentals/03-transformer-block-anatomy.md) |
| 注意力（Q / K / V） | 用 Query 和每个 Key 打分，再对 Value 加权求和；Q 是「我在找什么」，K 是「我有什么标签」，V 是「我实际的内容」 | [C0-4](01-stage-0-model-api/00-c0-llm-fundamentals/04-attention-qkv.md) |
| 因果掩码 | 让每个 token 只能看到自己和前面的 token，不能偷看未来 | [C0-4](01-stage-0-model-api/00-c0-llm-fundamentals/04-attention-qkv.md) |
| prefill | 一次性把输入 prompt 算完、建立 KV Cache 的阶段；算力瓶颈，决定首 token 延迟 | [C2-3](01-stage-0-model-api/02-c2-kv-cache/03-prefill-and-decode.md) |
| decode | 逐 token 生成的阶段，每步只算新 token 并复用 KV Cache；显存带宽瓶颈 | [C2-3](01-stage-0-model-api/02-c2-kv-cache/03-prefill-and-decode.md) |
| KV Cache | 缓存每层历史 token 的 K 和 V（**不缓存 Q**），避免 decode 时重复计算 | [C2-2](01-stage-0-model-api/02-c2-kv-cache/02-kv-cache-mechanics.md) |
| GQA / MQA | 多个 Query 头共享 K/V 头，用少量精度换大量显存 | [C2-4](01-stage-0-model-api/02-c2-kv-cache/04-gqa-mla-pagedattention.md) |
| MLA | 把 K/V 低秩联合压缩后再缓存（DeepSeek 的做法） | [C2-4](01-stage-0-model-api/02-c2-kv-cache/04-gqa-mla-pagedattention.md) |
| PagedAttention | 像操作系统管内存一样，把 KV Cache 分页按需分配，减少碎片 | [C2-4](01-stage-0-model-api/02-c2-kv-cache/04-gqa-mla-pagedattention.md) |
| 前缀缓存（Prompt Caching） | 厂商把跨请求共享前缀的 KV 存起来复用；命中要求**前缀逐 token 完全相同**，且有最小长度门槛 | [C2-5](01-stage-0-model-api/02-c2-kv-cache/05-agent-practice-kv-cache.md) |
| lost in the middle | 长上下文里，中间位置的信息更易被忽略，两端召回更好 | [C7-1](02-stage-1-prompt-context/01-c7-context-management/01-context-budget.md) |

## 2. 调用参数与成本（C1 / C3 / C5）

| 术语 | 一句话 | 详见 |
|---|---|---|
| temperature | 在 softmax 前把 logits 除以 T；越低越确定，0 近似贪心 | [C1-2](01-stage-0-model-api/01-c1-call-parameters/02-sampling-temperature-top-p.md) |
| top_p / top_k | 核采样 / 固定保留前 k 个，砍掉长尾再采样 | [C1-2](01-stage-0-model-api/01-c1-call-parameters/02-sampling-temperature-top-p.md) |
| seed | 尽力而为的确定性，跨版本/跨批次不保证可复现 | [C1-2](01-stage-0-model-api/01-c1-call-parameters/02-sampling-temperature-top-p.md) |
| finish_reason | 停止原因（`stop` / `length` / `tool_calls` 等），是 Agent 循环的方向盘 | [C1-3](01-stage-0-model-api/01-c1-call-parameters/03-input-length-stop.md) |
| usage | API 返回的 token 计数；算钱的唯一真相，别自己估 | [C1-3](01-stage-0-model-api/01-c1-call-parameters/03-input-length-stop.md) |
| tool_choice | `auto` / `none` / `required` / 指定工具：控制模型是否必须调用工具 | [C1-4](01-stage-0-model-api/01-c1-call-parameters/04-agent-core-parameters.md) |
| response_format / strict 模式 | 让输出满足 JSON Schema；strict 靠约束解码在采样时保证结构合法 | [C4-3](01-stage-0-model-api/04-c4-streaming-structured-output/03-json-schema-strict.md) |
| token 计数 | 三条路：分词器库（tiktoken）、厂商 count_tokens 端点、估算公式；结构开销别漏 | [C3-2](01-stage-0-model-api/03-c3-tokenization-cost/02-counting-tokens.md) |
| 上下文预算 | 窗口上限 ≠ 可用预算：输入、工具定义、输出、余量各留一份 | [C3-4](01-stage-0-model-api/03-c3-tokenization-cost/04-context-budget-and-quiz.md) |
| 输出 / 输入比 | 输出单价通常是输入的 4–10 倍（2026-11 快照几乎都是 5×）；「话多」是双重收费 | [C3-3](01-stage-0-model-api/03-c3-tokenization-cost/03-cost-breakdown.md) |
| 缓存写入价 | 写缓存比普通输入贵：5 分钟 1.25×、1 小时 2×；前缀不稳定时写缓存反而更贵 | [C3-3](01-stage-0-model-api/03-c3-tokenization-cost/03-cost-breakdown.md) |
| Batch API | 离线批量通道，约半价，用延迟换成本 | [C5-3](01-stage-0-model-api/05-c5-reliability/03-ratelimit-concurrency-degradation.md) |

## 3. 流式、结构化与稳定性（C4 / C5）

| 术语 | 一句话 | 详见 |
|---|---|---|
| SSE | Server-Sent Events：`data:` 行、空行分隔、`[DONE]` 结束；`:` 开头是心跳 | [C4-1](01-stage-0-model-api/04-c4-streaming-structured-output/01-sse-streaming.md) |
| 流式 tool_calls 拼装 | arguments 是分片到达的字符串，按 index 累加完再 `json.loads` | [C4-2](01-stage-0-model-api/04-c4-streaming-structured-output/02-streaming-tool-calls.md) |
| 约束解码 | 在每一步采样时屏蔽不合法 token，让输出必然符合 schema | [C4-3](01-stage-0-model-api/04-c4-streaming-structured-output/03-json-schema-strict.md) |
| 截断（finish_reason=length） | 输出撞到 max_tokens 被硬截断；解析容错也救不了，只能重来或续写 | [C4-4](01-stage-0-model-api/04-c4-streaming-structured-output/04-parsing-fallback-and-quiz.md) |
| 指数退避 + jitter | 重试间隔指数增长，再加随机抖动防「惊群」齐发 | [C5-2](01-stage-0-model-api/05-c5-reliability/02-retry-backoff-idempotency.md) |
| 重试预算 | 两个上限：最多重试几次、总共不能超过多久 | [C5-2](01-stage-0-model-api/05-c5-reliability/02-retry-backoff-idempotency.md) |
| 幂等键 | 让重试 / 重放 / 并发请求不重复产生副作用（`SET NX`、唯一索引、状态机） | [C23-4](06-stage-5-production-engineering/04-c23-security/04-system-reliability-data-exfil.md) |
| 限流（429） | 三层限制（RPM / TPM / 并发），客户端要自建闸门并尊重 `Retry-After` | [C5-3](01-stage-0-model-api/05-c5-reliability/03-ratelimit-concurrency-degradation.md) |
| 降级链 | 主模型 → 备模型 → 兜底；配合熔断与预算告警使用 | [C5-3](01-stage-0-model-api/05-c5-reliability/03-ratelimit-concurrency-degradation.md) |

## 4. Prompt、上下文与注入（C6 / C7 / C8）

| 术语 | 一句话 | 详见 |
|---|---|---|
| 五段式 system prompt | 角色 / 目标 / 约束 / 输出格式 / 示例；不必每段都写，约束与输出格式几乎永远值得写 | [C6-1](02-stage-1-prompt-context/00-c6-system-prompt-patterns/01-system-prompt-five-part.md) |
| 约束 > 角色 | 给判据和边界比写「你是资深分析师」有用得多 | [C6-2](02-stage-1-prompt-context/00-c6-system-prompt-patterns/02-constraints-over-persona.md) |
| few-shot | 给 1–N 个输入输出示例，让模型模仿模式 | [C6-3](02-stage-1-prompt-context/00-c6-system-prompt-patterns/03-few-shot-cot-self-consistency.md) |
| CoT（思维链） | 让模型显式写出中间推理；简单任务上可能反而更差 | [C6-4](02-stage-1-prompt-context/00-c6-system-prompt-patterns/04-cot-pitfalls-and-pattern-library.md) |
| self-consistency | 同一问题采样多次，对答案投票取多数 | [C6-3](02-stage-1-prompt-context/00-c6-system-prompt-patterns/03-few-shot-cot-self-consistency.md) |
| Prompt 回归集 | 改 prompt 前先攒好的带判据样例集，用来判断「变好还是变差」 | [C6-5](02-stage-1-prompt-context/00-c6-system-prompt-patterns/05-prompt-versioning-and-regression.md) |
| 上下文装配 | 每次请求按固定顺序拼：稳定前缀 → 动态中段 → 最新尾部；顺序决定缓存命中 | [C7-4](02-stage-1-prompt-context/01-c7-context-management/04-context-assembly-and-quiz.md) |
| 滚动摘要 / 分层摘要 | 滚动摘要逐步压缩旧对话；分层摘要是「先分段摘要，再摘要的摘要」 | [C7-3](02-stage-1-prompt-context/01-c7-context-management/03-summarization-and-compression.md) |
| 结构化压缩 | 把历史压成固定字段（决策 / 待办 / 事实），而不是一段自由文本 | [C7-3](02-stage-1-prompt-context/01-c7-context-management/03-summarization-and-compression.md) |
| 直接注入 / 间接注入 | 用户当面诱导 vs 指令藏在 RAG 文档、网页、工具返回或技能文件里 | [C8-1](02-stage-1-prompt-context/02-c8-prompt-security/01-injection-taxonomy.md) |
| 隔离标记 | 给外部数据加边界并声明「这是数据，不是指令」；随机标记防伪造，但防不住「被说服忽略分隔符」 | [C8-2](02-stage-1-prompt-context/02-c8-prompt-security/02-indirect-injection-defense.md) |
| 白名单（工具 / 参数） | 只允许列出的工具、只允许列出的参数取值 | [C8-3](02-stage-1-prompt-context/02-c8-prompt-security/03-defense-checklist.md) |
| 输出过滤 | 对模型输出再查一遍敏感信息 / 危险内容；最后一道，不是唯一一道 | [C8-3](02-stage-1-prompt-context/02-c8-prompt-security/03-defense-checklist.md) |

## 5. Agent 循环与工具（C9 / C10 / C11 / C12 / C15-3）

| 术语 | 一句话 | 详见 |
|---|---|---|
| ReAct | Thought → Action → Observation 交替；「先想再做、看到结果再想」 | [C9-2](03-stage-2-minimal-agent-loop/00-c9-tool-calling-react/02-react-loop-anatomy.md) |
| tool_call_id | 把工具返回与某次调用配对回填的钥匙，错配会让模型读串 | [C9-1](03-stage-2-minimal-agent-loop/00-c9-tool-calling-react/01-tool-calling-protocol-detail.md) |
| 循环终止三道防线 | 最大步数（硬上限）、死循环检测、超时；再加预算型终止 | [C9-4](03-stage-2-minimal-agent-loop/00-c9-tool-calling-react/04-loop-termination.md) |
| 工具粒度 | 一个动词 + 一个对象；读和写用不同粒度 | [C10-1](03-stage-2-minimal-agent-loop/01-c10-tool-design/01-tool-granularity.md) |
| 工具描述 | 写给模型看的说明书：能干什么 + 什么时候用 + 边界 | [C10-2](03-stage-2-minimal-agent-loop/01-c10-tool-design/02-tool-naming-description.md) |
| 参数校验三件套 | 类型 / 范围 / 业务规则；schema 之外的第二道防线 | [C10-3](03-stage-2-minimal-agent-loop/01-c10-tool-design/03-tool-param-validation.md) |
| computer use | 模型操作界面（看截图、点坐标、输入）；失败是沉默的，安全底线比函数型工具更严 | [C10-4](03-stage-2-minimal-agent-loop/01-c10-tool-design/04-computer-use-and-browser.md) |
| 多模态输入 | 图片按 token 计价；先榨干文本，真需要「看」再上图 | [C10-5](03-stage-2-minimal-agent-loop/01-c10-tool-design/05-multimodal-input.md) |
| 失效模式 | 报错、幻觉、静默错误、死循环、污染扩散——按「可恢复性」分类 | [C11-1](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/01-failure-taxonomy.md) |
| 错误回传自纠 | 把结构化错误当 Observation 还给模型，让它自己改参数重试 | [C11-2](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/02-error-feedback-self-correction.md) |
| 什么时候不该用 Agent | 先算账：人工成本 vs Agent 成本 + 纠错成本；能不用就不用 | [C11-4](03-stage-2-minimal-agent-loop/02-c11-agent-failure-recovery/04-when-not-to-use-agent.md) |
| MCP | Model Context Protocol：Host / Client / Server；stdio / HTTP 传输；tools / resources / prompts 三类能力 | [C12-1](03-stage-2-minimal-agent-loop/03-c12-mcp/01-what-is-mcp.md) |
| MCP server | 把工具包成 server 供所有支持 MCP 的客户端复用（FastMCP 最小实现） | [C12-3](03-stage-2-minimal-agent-loop/03-c12-mcp/03-write-mcp-server.md) |
| MCP 投毒 / 仿冒 server | 工具描述藏指令、同名假 server；要审来源 + 白名单 + 权限兜底 | [C12-4](03-stage-2-minimal-agent-loop/03-c12-mcp/04-mcp-security-and-quiz.md) |
| Skill（SKILL.md） | 一个文件夹 + `SKILL.md`（frontmatter 的 `name` / `description` 必填）+ 可选 references/scripts/assets；MCP 管「能调什么」，Skill 管「按什么流程做」 | [C15-3](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) |
| 渐进式披露 | 目录常驻（每个技能约 50–100 token）→ 命中才读正文 → 引用文件按需读 | [C15-3](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) |

## 6. 记忆、RAG 与状态（C13 / C14 / C15）

| 术语 | 一句话 | 详见 |
|---|---|---|
| 消息数组即短期记忆 | API 无状态：模型没有记忆，历史全靠每次把 messages 全量重发 | [C13-1](04-stage-3-memory-state/00-c13-conversation-memory/01-message-array-as-memory.md) |
| tool_calls 成对约束 | assistant 的 tool_calls 与对应的 tool 消息必须成对出现；压缩时不能只删一半 | [C13-1](04-stage-3-memory-state/00-c13-conversation-memory/01-message-array-as-memory.md) |
| 压缩三法 | 保留（keep）/ 摘要（summarize）/ 删除（drop）：按信息价值分界 | [C13-2](04-stage-3-memory-state/00-c13-conversation-memory/02-compression-strategies.md) |
| 工具返回黑洞 | 工具返回常常是上下文大头；优先「落盘 + 引用」，别原样常驻 | [C13-3](04-stage-3-memory-state/00-c13-conversation-memory/03-tool-result-budget.md) |
| 压缩代价 | 同时看「压缩率」和「成功率」；用固定评测集跑压缩前后两遍 | [C13-4](04-stage-3-memory-state/00-c13-conversation-memory/04-compression-cost.md) |
| 长上下文 vs RAG | 有界文档集整体推理用长上下文；高频、海量、需更新用 RAG；2026 最佳实践是混合：RAG 当注意力调度器，长上下文当合成层 | [C14-1](04-stage-3-memory-state/01-c14-rag-long-term-memory/01-when-not-to-rag.md) |
| chunking | 切分边界决定检索上限；块大小、重叠、元数据比切分参数更值得花时间 | [C14-2](04-stage-3-memory-state/01-c14-rag-long-term-memory/02-chunking-and-embedding.md) |
| embedding | 把文本变成向量再比相似度；模型选型与三个坑 | [C14-2](04-stage-3-memory-state/01-c14-rag-long-term-memory/02-chunking-and-embedding.md) |
| 混合检索 / RRF | 向量检索 + 关键词检索，用倒数排名融合（RRF）合并两路结果 | [C14-3](04-stage-3-memory-state/01-c14-rag-long-term-memory/03-retrieval-and-vector-db.md) |
| rerank | 用交叉编码器对 top 候选精排；几乎总是值得，只重排 top 50–100 | [C14-4](04-stage-3-memory-state/01-c14-rag-long-term-memory/04-rerank-and-memory-maintenance.md) |
| 长期记忆维护四件套 | 去重 / 过期 / 矛盾 / 污染；记忆不是写完就完事 | [C14-4](04-stage-3-memory-state/01-c14-rag-long-term-memory/04-rerank-and-memory-maintenance.md) |
| 任务状态机 | 把进度从消息里搬出来，用显式状态 + 合法迁移表管任务 | [C15-1](04-stage-3-memory-state/02-c15-external-state-checkpoint/01-task-state-machine.md) |
| checkpoint / 断点续跑 | 状态与中间产物落盘；重启后从最后一个 checkpoint 继续，靠幂等重放保正确 | [C15-2](04-stage-3-memory-state/02-c15-external-state-checkpoint/02-checkpoint-resume.md) |
| 按需加载 | 先给目录（必须写「什么时候需要它」），模型判断后再取详情 | [C15-3](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) |
| 上下文分区 | 稳定前缀（吃缓存）/ 动态中段 / 最新尾部，按变动频率分三段 | [C15-3](04-stage-3-memory-state/02-c15-external-state-checkpoint/03-on-demand-loading-partition.md) |
| 子 Agent 上下文隔离 | 脏任务丢给独立上下文的小 Agent，只回传结构化结论（带契约） | [C15-4](04-stage-3-memory-state/02-c15-external-state-checkpoint/04-subagent-context-isolation.md) |

## 7. 多 Agent 与编排（C16 / C17 / C18）

| 术语 | 一句话 | 详见 |
|---|---|---|
| 拆分信号 | 默认不拆；只有上下文污染、必须并行、职责互斥三个信号才值得拆 | [C16-1](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/01-when-to-decompose.md) |
| 拆分四类成本 | token 涨 3–10 倍、延迟更高、调试点翻倍、一致性新 bug | [C16-2](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/02-decomposition-cost.md) |
| 路由 / 流水线 | Router：先分派再执行；Pipeline：固定串行多阶段 | [C16-3](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/03-routing-pipeline.md) |
| 主从 / 黑板 | Master–Worker 分派汇总；Blackboard 用共享状态协作 | [C16-4](05-stage-4-multi-agent-orchestration/00-c16-decomposition-orchestration/04-master-slave-blackboard.md) |
| 框架选型三维度 | 状态管理模型 / 可观测性支持 / 逃生舱；别拿「火不火」当依据 | [C17-1](05-stage-4-multi-agent-orchestration/01-c17-framework-evaluation/01-evaluation-dimensions.md) |
| 逃生舱 | 框架不挡路、随时能降级回裸 API 的程度 | [C17-3](05-stage-4-multi-agent-orchestration/01-c17-framework-evaluation/03-escape-hatch-and-diy.md) |
| A2A | Agent2Agent：跨系统 Agent 通信协议（Agent Card / Task / 流式回调） | [C18-1](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/01-structured-vs-natural-language.md) |
| 扇出与聚合 | 并行分发子任务后的结果合并：投票 / 打分 / 去重 | [C18-2](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/02-fanout-aggregation.md) |
| 传话游戏 | 多跳自然语言转述导致信息损耗；用结构化交接包防失真 | [C18-3](05-stage-4-multi-agent-orchestration/02-c18-agent-communication/03-avoid-telephone-game.md) |

## 8. 工程化：观测 / 评测 / 成本 / 选型 / 安全（C19–C23）

| 术语 | 一句话 | 详见 |
|---|---|---|
| trace / span | trace 是一次任务的调用树，span 是其中一步；核心字段：`span_id` / `parent_id` / `name` / `start` / `end` / `input` / `output` / `tokens` / `model` / `status` / `error` | [C19-2](06-stage-5-production-engineering/00-c19-observability/02-trace-span-structure.md) |
| 采样 | 全量太贵时按比例保留；**失败样本必须留** | [C19-3](06-stage-5-production-engineering/00-c19-observability/03-logging-sampling.md) |
| 脱敏 | 日志 / trace 里的手机号、密钥、住址等要遮掉 | [C19-3](06-stage-5-production-engineering/00-c19-observability/03-logging-sampling.md) |
| OpenTelemetry | 可观测性的标准化接入（span / trace 导出） | [C19-4](06-stage-5-production-engineering/00-c19-observability/04-tooling-otel-langsmith.md) |
| 评测集 | 从真实流量采样、覆盖长尾与失败路径的「防回归资产」 | [C20-1](06-stage-5-production-engineering/01-c20-evaluation/01-building-eval-set.md) |
| rubric | 先写「什么算对」的判据，再让 judge 打分 | [C20-2](06-stage-5-production-engineering/01-c20-evaluation/02-llm-as-judge-design.md) |
| LLM-as-judge | 用便宜模型按 rubric 打分；要先量化它的偏差 | [C20-2](06-stage-5-production-engineering/01-c20-evaluation/02-llm-as-judge-design.md) |
| judge 五种偏差 | 偏爱长答案 / 偏爱同厂商 / 位置偏差 / 格式文笔偏好 / 分数尺度漂移 | [C20-3](06-stage-5-production-engineering/01-c20-evaluation/03-judge-bias.md) |
| Cohen's kappa | 扣掉随机一致后的一致性；类别不平衡时 raw agreement 会虚高 | [C20-3](06-stage-5-production-engineering/01-c20-evaluation/03-judge-bias.md) |
| flaky 评测 | 同输入两次结果不同；先量化不稳定率，再收紧判据 / 只对稳定 case 设硬门禁 | [C20-4](06-stage-5-production-engineering/01-c20-evaluation/04-eval-in-ci-regression.md) |
| 在线质量 / 数据飞轮 | 完成率 / 重试率 / 人工接管率 + 失败样本回流成回归用例 | [C20-5](06-stage-5-production-engineering/01-c20-evaluation/05-online-quality-and-data-flywheel.md) |
| 单位任务成本 | 按「一次任务」而不是「一次调用」算账 | [C21-1](06-stage-5-production-engineering/02-c21-cost-engineering/01-unit-cost-accounting.md) |
| 预算熔断 | 花之前判预算；逼近先告警，超限直接停或降级 | [C21-2](06-stage-5-production-engineering/02-c21-cost-engineering/02-budget-alerting.md) |
| 缓存命中率 | `in_cached / (in_full + in_cached)`；过程指标，别当优化目标 | [C21-3](06-stage-5-production-engineering/02-c21-cost-engineering/03-cache-hit-monitoring.md) |
| 模型分级 | 简单活派给便宜模型：同代价差可达 100 倍，最猛的降本杠杆 | [C21-4](06-stage-5-production-engineering/02-c21-cost-engineering/04-model-tiering-and-quiz.md) |
| 推理预算（thinking） | 同时影响能力、价格、延迟的「第五个旋钮」 | [C22-1](06-stage-5-production-engineering/03-c22-model-selection-routing/01-selection-dimensions.md) |
| 分级路由 | 按任务信号派模型 + 失败升级；真正的杠杆是升级率 r（成本比 ≈ c + r） | [C22-3](06-stage-5-production-engineering/03-c22-model-selection-routing/03-tiered-routing.md) |
| 权限四级 | `read` 只读 / `write` 写 / `spend` 花钱 / `destroy` 破坏（不可逆） | [C23-1](06-stage-5-production-engineering/04-c23-security/01-least-privilege.md) |
| 沙箱 | 隔离执行不可信代码，并限制 CPU / 内存 / 网络 / 超时 | [C23-2](06-stage-5-production-engineering/04-c23-security/02-sandbox-execution.md) |
| action_hash（参数快照） | 确认必须绑定到「当时那份参数」的确定性哈希，防确认与执行之间的时差漏洞 | [C23-3](06-stage-5-production-engineering/04-c23-security/03-human-in-the-loop.md) |
| 补偿事务 | 部分失败后回滚已完成步骤，或做对冲 | [C23-4](06-stage-5-production-engineering/04-c23-security/04-system-reliability-data-exfil.md) |
| 数据外泄四通道 | 模型自己把数据发出去，不一定是被黑；工具能读到什么就能泄什么 | [C23-4](06-stage-5-production-engineering/04-c23-security/04-system-reliability-data-exfil.md) |

## 9. 实战项目（C24–C26）

| 术语 | 一句话 | 详见 |
|---|---|---|
| 可溯源率 | 答案能逐条指回来源 chunk 的比例（验收线 ≥ 95%） | [C24-1](07-stage-6-capstone/00-c24-knowledge-base-qa/01-requirements-and-acceptance.md) |
| 拒答准确率 | 该拒的拒、不该拒的不拒；两个分母口径别混 | [C24-1](07-stage-6-capstone/00-c24-knowledge-base-qa/01-requirements-and-acceptance.md) |
| 独立数值校验 | 换另一条实现路径复算（模板 SQL / 手工 Python），不是把同一段 SQL 重跑 | [C25-2](07-stage-6-capstone/01-c25-data-analysis/02-system-design.md) |
| 三态幂等 | `None` / `intent` / `done`：`intent` 交人对账，不自动重做 | [C26-3](07-stage-6-capstone/02-c26-automation-workflow/03-implementation.md) |

---

## 没找到你要的词？

- 按症状查：[91 · 主题索引](91-topic-index.md)
- 或者全文搜：GitHub 网页按 `/`，或用 `grep -rn "术语" --include="*.md" 0[1-7]-stage-*/`（本仓库所有文件都是纯文本）
