---
id: 2026-11-08-027
title: Cognee：知识图谱记忆 —— 关系层，不是遗忘层
captured: 2026-11-08T14:34+08:00
source: 链接
phase: P3
status: distilled
related: ["docs/inbox/2026-11-08-011-hindsight-agent-memory.md", "docs/inbox/2026-11-08-019-everos-markdown-memory.md", "docs/inbox/2026-11-08-022-mempalace-verbatim-memory.md"]
---

## 原始材料

> https://github.com/topoteretes/cognee
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Cognee is the open-source AI memory platform for agents. Give your AI agents persistent long-term memory with small models for free.

## 我看到的是什么

- **规模**：33,128 star / 3,480 fork；2023-08-16 建仓，最后 push 2026-11-07；180 MB、5,175 个文件；Python；**Apache-2.0**。
- **形态**：文档/代码/对话 → **知识图谱 + 向量**；实体/关系 + 可检索 chunk；session distillation 把接受的教训沉淀为长期记忆。
- **无 LLM 也能跑**：本地 GLiNER 抽取 + 本地嵌入；可选 LLM 生成答案。
- **存储**：图 + 向量 + 关系元数据；Cognee 1.0 可以把整层跑在单个 Postgres 上（demo；生产版 licensed）。
- **用途**：Company Brain、跨会话 agent 记忆、领域本体（ontology）。
- **接入**：MCP/插件、Docker、Cloud。
- **研究**：arXiv 2505.24478，知识图谱与 LLM 接口。

## 机制假设

### 观察

1. **Graph + vector**：实体/关系 + 语义 chunk 一起查。
2. **本地小模型抽取**：GLiNER 无需 LLM 就能建图；LLM 只用于生成答案。
3. **Session distillation**：把会话里接受的教训沉淀成永久记忆。
4. **Ontology**：可自定义数据模型。
5. **Postgres 单实例**：demo；生产版另售。
6. **Company Brain**：docs/tickets/code 进同一张图。

### 推测（标「推测」）

- Cognee 是记忆的**关系层**：回答「谁和谁有关、哪个决定连着什么」；它不负责遗忘/衰减。
- 对 L1-5，它不是单独够用的：EverOS 最接近完整，MemPalace 是精确召回，Hindsight 是衰减，Cognee 是关系。
- 对我们自己的项目，Company Brain 是最贴的用法；但仓库还小，docs + issues 已够，上图谱是过度设计。
- 本地 GLiNER 路径对隐私/成本友好；Postgres 图是 demo，不要当成生产承诺。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **Graph + vector 混合** | 关系 + 语义一起查 | 中 |
| 2 | **本地小模型抽取** | 无 LLM 建图；隐私/成本 | 低 |
| 3 | **Session distillation** | 把接受的教训沉淀为长期记忆 | 低 |
| 4 | **Ontology** | persona / 资产的关系模型 | 中 |
| 5 | **Company Brain 视角** | P2 的项目知识图谱 | 中 |
| 6 | **MCP/插件** | 接入当前环境 | 低 |

**明确不吸纳**：

- **P1 片子**：无关。
- **只靠 Cognee 做 L1-5**：它不遗忘。
- **现在就上图谱**：仓库规模不够。
- **生产 Postgres 图**：demo 与 licensed 要分清。

### 四条记忆系统的位置

| | Hindsight（011） | EverOS（019） | MemPalace（022） | Cognee（027） |
| --- | --- | --- | --- | --- |
| 核心 | 认知/巩固 | Markdown + 反思 | 逐字存档 | **知识图谱** |
| L1-5 | 衰减 | **最接近完整** | 召回那一半 | 关系那一半 |
| 我们 agent | 重 | 主候选 | 最轻 | 图查询时用 |

### 与 L1-5 / 宪章的关系

- L1-5 机制「待定」；Cognee 只补关系层，不补遗忘层。
- 宪章：不把角色定死；记忆是机制。
- **阶段**：P3（角色运行时）；P2（项目知识图谱）。

### 怎么验证

- 把 docs/issues 灌进 Cognee，问关系题（「这个 ADR 是怎么来的」「哪些投稿影响了这条约束」），和 grep 对比。
- 和 EverOS / MemPalace 同题对比，看关系查询是否真的更好。
- 不要四条一起上；选一条主、一条辅。

## 影响面

- **阶段**：P3（记忆）；P2（项目知识图谱）。
- **模块**：记忆、知识、agent 工作流。
- **冲突**：图谱栈较重；Postgres 图 demo/production 要分清。

## 待确认

- [ ] 我们现在需要关系查询吗？大概率不需要。
- [ ] 四条记忆系统里哪条主、哪条辅？结算时定。
- [ ] 项目知识图谱在我们的规模下值不值得？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章无冲突；Q2 不是决定；Q3 能成句；Q4 P3；Q5 产物是「记忆运行时 / 知识图谱」→ 候选 prototype（P3）。暂不建票。
