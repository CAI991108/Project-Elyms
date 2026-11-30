---
id: 2026-11-08-019
title: EverOS：Markdown 原生的可移植记忆层
captured: 2026-11-08T14:25+08:00
source: 链接
phase: P3
status: distilled
related: ["docs/inbox/2026-11-08-011-hindsight-agent-memory.md", "persona/L1-character.md", "docs/CHARTER.md"]
---

## 原始材料

> https://github.com/EverMind-AI/EverOS
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：One portable memory layer for every AI agent: local-first, Markdown-native, user-owned, and self-evolving across apps, tools, and workflows.

## 我看到的是什么

- **规模**：13,848 star / 965 fork；2025-10-28 建仓，最后 push 2026-11-07；18 MB、1,179 个文件；Python；**Apache-2.0**。
- **形态**：可移植记忆层；local-first、Markdown 原生、用户所有、自演化；**DSH 插件**、MCP、知识 Wiki。
- **存储三段**：Markdown 是唯一真相；SQLite 存状态/审计/队列；LanceDB 存向量 + BM25 + 标量。删掉 .index/ 不丢记忆，能从 .md 重建。
- **两条轨**：用户轨（user.md profile、episodes、atomic facts、foresights）与 agent 轨（cases、skills）。
- **管线**：消息 → buffer → 边界检测 → LLM 抽取 MemCell → episode / agent case → 异步索引。
- **Reflection**：离线、每周一次，把相似 Episode 合并成一条完整叙事，旧片段软归档；lossy，官方明确说别跑太勤。
- **正交检索**：app / project / user / agent / session。
- **三种存储策略**：daily-log append、skill-named dir、single-file rewrite。
- **依赖**：Python 3.12+；需要 OpenAI 兼容的 LLM 与 embedding（默认 OpenRouter）。

## 机制假设

### 观察

1. **Markdown 是真相**：索引是可重建的派生层；.md 就是导出。
2. **用户轨 / agent 轨分开**：profile/episodes vs cases/skills。
3. **Episode → Cluster → Reflection**：相似事件聚簇，反思合并成叙事，旧片段软归档。
4. **反思是有损的、定时的**：默认每周一次；跑太勤会让叙事变差。
5. **正交检索**：app/project/user/agent/session 分区。
6. **DSH 插件 + MCP**：可以直接接入当前环境。
7. **local-first、user-owned**：隐私友好。

### 推测（标「推测」）

- L1-5「昨天的事忘了没关系；被提起时再想起来」几乎可以逐字映射：细节留在 Episode，默认权重降低；recall 能翻到旧 Episode/Cluster；Reflection 只保留一条完整叙事。
- L1-6 是记忆之上的行为：Reflection 可以失败/跳过，人格层不把「没检索到」翻译成道歉。
- 对我们的仓库，EverOS 比 Hindsight 更顺：Markdown + DSH + 本地；Hindsight 的词表（observation/mental model）仍然有用。
- 它不是 P1 的片子管线；它是 P3 的角色运行时，或者 P1 的 agent 记忆实验。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **Markdown 为源 + 可重建索引** | 记忆/资产文档的架构：.md 是导出，索引只是加速 | 低 |
| 2 | **Episode → Cluster → Reflection** | L1-5 的机制候选 | 中 |
| 3 | **用户轨 / agent 轨** | persona 与 agent 学习分开 | 低 |
| 4 | **三种存储策略** | 记忆种类：日誌、技能目录、单文件 | 低 |
| 5 | **正交检索** | 多用户/多项目隔离 | 低 |
| 6 | **DSH 插件** | 当前环境的 agent 记忆实验 | 低 |
| 7 | **知识 Wiki** | persona / GLOSSARY 的 source-backed 页面 | 低 |
| 8 | **local-first / user-owned** | 隐私姿态 | 低 |

**明确不吸纳**：

- **P1 的片子管线**：无关。
- **替换 docs/issues**：它是索引层，不是替代品。
- **现在就把角色记忆全量上**：L1-5 还是「机制待定」。
- **强依赖 OpenRouter**：可以换本地/OpenAI 兼容端点。

### 与 L1-5 / L1-6 / 宪章的关系

- **L1-5**：机制候选；Episode/Reflection 是「遗忘细节、保留 gist」的具体实现。
- **L1-6**：行为层；记忆可以静默失败。
- **宪章**：Markdown-native 与 docs-first 一致；不把角色定死。
- **阶段**：P3 运行时；P1 只做 agent 记忆实验。

### 怎么验证

- 装 DSH 插件，让它记一条项目决定，隔一个会话再问；看 recall 是否准、是否会把细节压成 gist。
- 写一页 L1-5 的记忆规格：Episode 记什么、Reflection 合并什么、什么软归档。
- 用一组合成 Episode 跑一次 Reflection：看它是否保留 gist、归档细节。
- 测「被 cue 才想起」：隔几天提一个旧事件，看能不能召回。

## 影响面

- **阶段**：P3（角色运行时）；P1（agent 记忆实验）。
- **模块**：记忆、persona、agent 工作流。
- **冲突**：无。

## 待确认

- [ ] 要不要现在装 DSH 插件，给我们的 agent 做项目记忆？
- [ ] L1-5 要不要从「雾」升级成机制规格？
- [ ] 现在需要多用户隔离吗？
- [ ] LLM / embedding 用哪个 provider？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章无冲突；Q2 不是决定；Q3 能成句；Q4 P3（机制）/ P1（agent 实验）；Q5 产物是「运行时 / 规格」→ 候选 prototype（P3）+ 小实验（P1）。暂不建票。
