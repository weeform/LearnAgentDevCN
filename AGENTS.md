# 大模型与 Agent 开发学习

> 一套自学的 Agent 开发课程库，按 **阶段 → 课程 → 单篇** 三层组织。当前已整理阶段 0–6 共 128 篇正文（另含 27 篇课程索引）。
> 目标：**系统掌握 Agent 开发**；大模型理论只学「够用」的那一层。
> 主场景：手机端通勤阅读，每篇 8–15 分钟。

本仓库已全部本地化：文档内的原资料库链接**已全部改写为本地相对路径**，离线可读、可被 Agent 直接检索引用。

---

## 1. 快速上手

| 你想做什么 | 读哪个文件 |
|---|---|
| 先看全局学路线 | `00-curriculum-overview.md` |
| 想最快做出一个能用的 Agent | `00-curriculum-overview.md` 第 5.2 节「MVP 路径：最短能用的 20 篇」 |
| 找下一课读到哪了 | `progress.md`（本地文件，见第 5 节的自举规则） |
| 想知道课程还缺什么 | `08-review-course-health-check.md` |
| 按名字查术语 | `90-glossary.md`（一句话 + 最详细的一篇） |
| 按现象查读哪篇 | `91-topic-index.md` |
| 想动手跑代码 / 做项目 | `code/README.md`（7 个离线锚点，`python code/run_all_tests.py`）· `capstones/README.md`（3 个 starter，`python capstones/run_acceptance.py`） |
| 手机在线读 | <https://weeform.github.io/LearnAgentDevCN/>（`python scripts/build_site.py` 本地构建，依赖见 `requirements-dev.txt`） |
| 进入阶段 0（正文已整理） | `01-stage-0-model-api/README.md` |

阅读顺序约定：**先 `00`，再按阶段号推进**；只想先做出来一遍的，走 `00` 第 5.2 节的 20 篇 MVP 路径，跳过哪些、什么时候回来补都写在那里。每篇正文末尾有 3 道思考题（参考思路折叠），末尾是「下一篇」或「自测」，读完立刻知道接哪篇。

---

## 2. 目录地图

### 顶层

| 路径 | 内容 | 状态 |
|---|---|---|
| `README.md` | 资料库使用约定、进度规则、更新规则 | 已完成 |
| `00-curriculum-overview.md` | 学习路径总纲：课程地图、依赖关系与 MVP 路径、各阶段大纲 | 已完成 |
| `01-stage-0-model-api/` | 阶段 0 · 模型调用与参数原理 | 已整理（6 门课 / 27 篇） |
| `02-stage-1-prompt-context/` | 阶段 1 · Prompt 与上下文工程 | 已整理（3 门课 / 14 篇） |
| `03-stage-2-minimal-agent-loop/` | 阶段 2 · Agent 最小闭环 | 已整理（4 门课 / 20 篇） |
| `04-stage-3-memory-state/` | 阶段 3 · 记忆与状态 | 已整理（3 门课 / 15 篇） |
| `05-stage-4-multi-agent-orchestration/` | 阶段 4 · 多 Agent 与编排 | 已整理（3 门课 / 13 篇） |
| `06-stage-5-production-engineering/` | 阶段 5 · 工程化（观测 / 评测 / 成本 / 安全） | 已整理（5 门课 / 24 篇） |
| `07-stage-6-capstone/` | 阶段 6 · 实战项目 | 已整理（3 门课 / 15 篇） |
| `08-review-course-health-check.md` | 全课程体检：必修缺口、应强化项、待拍板事项 | 已完成 |
| `90-glossary.md` | 术语表：按名字查，一句话 + 最详细的一篇 | 已完成 |
| `91-topic-index.md` | 主题索引：按症状 / 问题反查篇目 | 已完成 |
| `code/` | 7 个离线可运行的最小代码锚点 + 测试（`run_all_tests.py`） | 已完成 |
| `capstones/` | 三个结课项目的 starter + 验收测试（`run_acceptance.py`） | 已完成 |
| `scripts/build_site.py` | 生成静态阅读站到 `site/`（GitHub Pages；`site/` 已 gitignore） | 已完成 |
| `.github/workflows/pages.yml` | push main 自动构建并部署 GitHub Pages | 已完成 |
| `requirements-dev.txt` | 构建阅读站所需依赖（仅 `markdown`） | 已完成 |
| `book/planning/` | 书稿筹备相关草稿（不纳入版本库） | 进行中 |
| `progress.template.md` | 进度看板**骨架模板**（入库共享） | 已完成 |
| `progress.md` | 进度看板**本地副本**（gitignore，每人各自生成） | 本地生成 |
| `scripts/init-progress.py` | 从模板生成本地 `progress.md` 的幂等脚本 | 已完成 |
| `LICENSE` | MIT 许可证 | 已完成 |
| `.gitignore` | 排除 `progress.md`、`book/`、`.workbuddy/memory/` 等本地文件 | 已完成 |
| `.gitattributes` | 统一 LF 换行，避免跨平台 diff 全量变更 | 已完成 |

### 已展开阶段内部（阶段 0–6）

每个课程目录都有一份 `README.md`（该课导览 + 篇目清单）。

`01-stage-0-model-api/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c0-llm-fundamentals/` | C0 · 大模型工作原理速成（前置课） | 5 |
| `01-c1-call-parameters/` | C1 · 大模型调用参数与原理 | 5 |
| `02-c2-kv-cache/` | C2 · KV Cache 机制与 Agent 上下文复用 | 5 |
| `03-c3-tokenization-cost/` | C3 · Token、分词与成本模型 | 4 |
| `04-c4-streaming-structured-output/` | C4 · 流式输出与结构化输出 | 4 |
| `05-c5-reliability/` | C5 · 稳定性：错误、重试、限流与降级 | 4 |

`02-stage-1-prompt-context/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c6-system-prompt-patterns/` | C6 · System Prompt 工程与提示词模式 | 6 |
| `01-c7-context-management/` | C7 · 上下文管理与压缩 | 4 |
| `02-c8-prompt-security/` | C8 · 提示词安全与注入防御 | 4 |

`03-stage-2-minimal-agent-loop/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c9-tool-calling-react/` | C9 · 工具调用协议与 ReAct 手写 | 5 |
| `01-c10-tool-design/` | C10 · 工具设计：粒度、描述、参数校验与操作型工具 | 6 |
| `02-c11-agent-failure-recovery/` | C11 · Agent 失效模式与恢复 | 5 |
| `03-c12-mcp/` | C12 · 工具生态：MCP 与能力复用 | 4 |

`04-stage-3-memory-state/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c13-conversation-memory/` | C13 · 会话记忆与压缩 | 5 |
| `01-c14-rag-long-term-memory/` | C14 · 检索与长期记忆（RAG 全链路） | 5 |
| `02-c15-external-state-checkpoint/` | C15 · 外部状态与断点续跑 | 5 |

`05-stage-4-multi-agent-orchestration/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c16-decomposition-orchestration/` | C16 · 拆分信号与编排模式 | 5 |
| `01-c17-framework-evaluation/` | C17 · 框架横评与自研取舍 | 4 |
| `02-c18-agent-communication/` | C18 · Agent 间通信与结果聚合 | 4 |

`06-stage-5-production-engineering/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c19-observability/` | C19 · 可观测性：trace 与日志规范 | 5 |
| `01-c20-evaluation/` | C20 · 评测：评测集、LLM-as-judge、回归 | 6 |
| `02-c21-cost-engineering/` | C21 · 成本工程：预算、分级与告警 | 4 |
| `03-c22-model-selection-routing/` | C22 · 模型选型与路由 | 4 |
| `04-c23-security/` | C23 · 安全：权限、沙箱与人工确认 | 5 |

`07-stage-6-capstone/`：

| 目录 | 课程 | 篇数 |
|---|---|---|
| `00-c24-knowledge-base-qa/` | C24 · 知识库问答 Agent（RAG + 引用） | 5 |
| `01-c25-data-analysis/` | C25 · 数据分析 Agent（代码执行 + 沙箱） | 5 |
| `02-c26-automation-workflow/` | C26 · 自动化工作流 Agent（多步 + 长时任务） | 5 |

---

## 3. 编号与命名规则

修改或新增内容时必须遵守：

1. **三层编号**：阶段 = `NN-stage-N-*`；课程 = `NN-cN-*` 目录；单篇 = `NN-*.md`。
2. **两位补零**：`00` `01` … `09`，保证按字典序排列 == 阅读顺序（这是刻意设计的，不要把 `9` 写成 `09` 之外的形式）。
3. **纯英文 kebab-case 文件名**。中文标题写在文档一级标题里，不体现在文件名上。
4. **推荐阅读顺序 ≠ 字典序**。`C0` 是 `C1`/`C2` 的原理前置，但排在 `00`；`C2` 标了「可跳」。顺序问题一律以 `00-curriculum-overview.md` 第 5 节「依赖关系与 MVP 路径」为准：想按部就班看 5.1 主干，想尽快做出东西看 5.2 的 20 篇，判断「某个阶段能不能先跳」看 5.3 的触发信号。
5. **C 编号全局连续**，不按阶段重新从 1 开始——阶段 1 从 C6 起、阶段 2 从 C9 起、阶段 3 从 C13 起、阶段 4 从 C16 起、阶段 5 从 C19 起、阶段 6 从 C24 起。这样「C3」永远只指一门课，不会重名。
6. 各课程目录内的 `README.md` 是该课索引；因其字母序排在末尾，读目录时**先看 README 再看编号篇目**。

---

## 4. 与 AI 协作时的纪律

在本仓库里工作时，遵循以下约定：

- **先读后答**。涉及具体知识点（如 KV Cache、SSE、temperature）时，先读对应文档再回答，**不要凭通识作答**。文档里有大量本课程自定义的口径、公式和取舍结论。
- **引用要落地**。给出结论时附上本地相对路径引用，形如 `见 02-c2-kv-cache/03-prefill-and-decode.md`。不要用已失效的资料库 URL。
- **按层定位**。先在 `00-curriculum-overview.md` 定位该知识点属于哪个阶段/课程，再进具体篇目，不要全库 grep 后拼凑答案。
- **区分「已有正文」与「仅大纲」**。阶段 0–6（`01`～`07` 目录）均已补全正文，不再有「仅大纲」阶段；被问到任何阶段的内容时，先读对应篇目再答，不要凭通识作答。
- **尊重「够用即止」原则**。用户明确不想在理论上过度展开；除非问到原理本身，回答优先给工程结论、取舍和代码。
- **不要擅自重排或修改编号**。任何结构调整先在对话里提方案。
- **动进度前先自举**。读写 `progress.md` 之前，若该文件不存在，必须先从模板生成，详见第 5 节。
- **不要把隐私写进共享文档**。本机绝对路径、Token、云端会话 URL 之类一律不写入入库文件。`.workbuddy/memory/` 与 `progress.md` 已被 `.gitignore` 排除，适合放个人笔记；反过来也不要把该私有的内容写进 README / 课程正文。

---

## 5. 学习进度（模板 + 本地自举）

本仓库是**公开多人共用**的：`progress.md` 记录的是「这个 clone 的主人」的进度，
所以它可以被每个人随意改动，但**永远不该被提交**。做法是双文件分工：

| 文件 | 是否入库 | 内容 | 谁来维护 |
|---|---|---|---|
| `progress.template.md` | ✅ 入库 | 全量篇目的空勾选骨架 + 使用说明 | **课程维护者**：增改篇目时同步这里 |
| `progress.md` | ❌ gitignore | 个人的真实勾选状态、备注 | **每个学习者自己**（脚本生成后手改） |

### 自举规则（读、写进度前必做）

```
1. 判断 progress.md 是否存在
2. 不存在 → 运行 `python scripts/init-progress.py`（幂等，已有则不覆盖）
           等价于手动 `cp progress.template.md progress.md`
3. 之后所有进度的读、写、更新，一律操作 progress.md
```

**不要用模板文件去回答「读到哪了」**——模板永远是全未勾选状态，读了它就等于把进度重置了。
也不要图省事跳过这一步直接新建空文件，否则会丢掉模板里 86 篇篇目的完整勾选清单。

### 进度只落在 progress.md（唯一真相源）

- **学习进度**（进行中 / 已读完 / 在读 / 未开始）**只允许写在 `progress.md`**。
- 总纲 `00-curriculum-overview.md`、阶段 README、课程 README 等**共享文档**里，一律只写
  「已有正文 / 仅大纲」这类**课程内容状态**（正文写没写），**不写「谁读到哪了」**。
- 改完进度后，不要顺手去改共享文档里的状态；课程内容状态只有在「正文真的增删」时才动。

### 日常更新

读完一篇就在 `progress.md` 里改该行状态，并顺手记一条：读完了 / 卡在哪 / 想深挖什么。
累积 3 条「想深挖」就考虑新开一个专题目录。

> 背景：`08-review-course-health-check.md` 第四节指出「进度与验收机制是空的」，这套模板 + 脚本是为补上这个缺口而建的。

---

## 6. 扩展规则（新增内容时）

- **新主题 = 新目录**，不往已有目录里塞散文档。
- 一个主题超过 3 篇文档，**必须**建子目录。
- 新增后同步更新**四处**：`00-curriculum-overview.md` 的课程地图、`progress.template.md`（骨架模板，**不是**个人的 `progress.md`）、`progress.md`（若本地已存在则补上新篇目）、本级 `README.md`。
- 每篇保持现有体例：开头讲清「这解决什么问题」；正文末尾一节「小结」，接「思考题」（3 问 + 折叠参考思路），最后给「下一篇」或「自测」。
- 思考题由 `scripts/add-thinking-questions.py` 批量插入（幂等：已有「## 思考题」的篇目自动跳过）。新篇目补题时，把内容写成 JSON（`{路径: {q: [...], hint: [...]}}`）再跑脚本，不要手工逐篇改。
- 课末「速查表 + 自测」篇不重复加思考题——自测题的定位就是该课的出口检验。

---

## 7. 来源、仓库与同步

- 本仓库由云端资料库节点「大模型与 Agent 开发学习」整体导出而成，导出的层级结构与原库一致。
- **开源地址**：`https://github.com/weeform/LearnAgentDevCN.git`（public，MIT）。默认分支 `main`。
- **提交前自检**：`git status` 里不该出现 `progress.md`、`.workbuddy/memory/`、`.tmp_probe/`。若出现了说明 `.gitignore` 没生效，先修规则再提交。
- **云端副本仍存在**，但两边（本机 / 云端 / GitHub）都不会自动同步。若在某一边更新了内容，需显式同步到另一边，避免双份漂移。
- 导出时已剥离导出工具的内部协议尾巴；若将来重新导出，需做同样的清理。

---

## 8. 可用技能

| 技能 | 路径 | 用途 |
|---|---|---|
| `course-tutor` | `.workbuddy/skills/course-tutor/SKILL.md` | 基于本仓库做讲解、答疑、出题与复习调度 |
