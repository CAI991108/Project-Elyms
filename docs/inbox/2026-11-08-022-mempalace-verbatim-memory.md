---
id: 2026-11-08-022
title: MemPalace：逐字存储 + 范围化检索的记忆宫殿
captured: 2026-11-08T14:27+08:00
source: 链接
phase: P3
status: distilled
related: ["docs/inbox/2026-11-08-011-hindsight-agent-memory.md", "docs/inbox/2026-11-08-019-everos-markdown-memory.md", "persona/L1-character.md"]
---

## 原始材料

> https://github.com/MemPalace/mempalace
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：The best-benchmarked open-source AI memory system. And it's free. Local-first AI memory. Verbatim storage, pluggable backend, 96.6% R@5 raw on LongMemEval — zero API calls.

## 我看到的是什么

- **规模**：60,459 star / 7,659 fork；2026-04-05 建仓，最后 push 2026-11-07；85 MB、850 个文件；Python；**MIT**。
- **哲学**：**逐字存储，不摘要、不抽取、不改写**；检索靠语义搜索 + 结构化范围。
- **宫殿结构**：人/项目 = wings，主题 = rooms，原始内容 = drawers；搜索可以先限定范围，而不是在扁平语料上跑。
- **后端可插拔**：默认 ChromaDB；接口在 backends/base.py；可以换。
- **本地/零 API**：默认 minilm 嵌入（~80 MB）或 embeddinggemma（~300 MB）；没有网络调用。
- **基准**：LongMemEval 96.6% R@5 raw；仓库里有多个 benchmark 脚本与结果。
- **接入**：MCP、DSH 插件、Claude/Codex/Cursor 插件、hooks、skills；Docker（CPU/GPU）；Termux 需 PRoot。
- **命令**：mine（把内容挖进宫殿）、search、status、init 等。

## 机制假设

### 观察

1. **逐字存档**：原文是唯一真相；不压缩、不摘要。
2. **范围化检索**：wings/rooms/drawers 让搜索先缩小范围。
3. **零 API**：本地嵌入，无需 LLM；隐私与成本友好。
4. **可插拔后端**：ChromaDB 只是默认。
5. **DSH 插件 + MCP**：可直接接入当前环境。
6. **基准强**：96.6% R@5 raw on LongMemEval。

### 推测（标「推测」）

- MemPalace 和 Hindsight/EverOS 是**三种不同哲学**：
  - Hindsight：抽取/巩固成 observation/mental model；
  - EverOS：Episode → Reflection，保留 gist；
  - MemPalace：逐字存档 + 范围检索，不丢原文。
- 对 L1-5，它提供的是「被提起时能想起来」这一半：精确召回；但没有「遗忘细节、保留 gist」的机制。
- 如果只用 MemPalace，她会是「记得所有原话」的角色，而不是「忘了细节但记得感觉」的角色。
- 对我们的 agent 记忆，它是最简单的一条：mine 文档/对话，search 范围；零 API。
- P1 片子不需要它；P3 角色运行时或 agent 记忆实验。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **逐字存档 + 范围检索** | 记忆的「原文层」：不丢原话 | 低 |
| 2 | **wings / rooms / drawers** | 按人/项目/主题组织记忆 | 低 |
| 3 | **零 API 的本地嵌入** | 隐私/成本 baseline | 低 |
| 4 | **可插拔后端** | 不锁死 ChromaDB | 低 |
| 5 | **benchmark 方法** | 记忆检索的评测 | 低 |
| 6 | **DSH 插件 / MCP** | 当前环境可试 | 低 |
| 7 | **mine 流程** | 把 docs/对话挖进记忆 | 低 |

**明确不吸纳**：

- **只靠它实现 L1-5**：它没有遗忘/巩固机制；需要配合 EverOS/Hindsight 的降权或反思。
- **把 ChromaDB 当唯一后端**：接口可换，先不锁。
- **P1 片子**：无关。
- **替代 docs/issues**：它是检索层，不是替代品。

### 与 L1-5 / L1-6 / 宪章的关系

- **L1-5**：提供「被提起时能想起来」的精确召回；缺「忘了细节」的衰减/巩固。
- **L1-6**：行为层；记忆可以静默失败。
- **宪章**：不把角色定死；记忆是机制。
- **阶段**：P3（角色运行时）；P1 只做 agent 记忆实验。

### 怎么验证

- 装 DSH 插件，mine 我们的 docs/对话，search 一个旧决定；看范围化检索是否比全库 grep 好。
- 用 L1-5 的场景测：隔几天提一个旧事件，看能否精确召回；再测「细节是否太多、像数据库而不是像人」。
- 和 EverOS/Hindsight 做同题对比：同一组记忆，看召回、遗忘、语气。

## 影响面

- **阶段**：P3（角色运行时）；P1（agent 记忆实验）。
- **模块**：记忆、persona、agent 工作流。
- **冲突**：无；与 EverOS/Hindsight 是互补/竞争关系。

## 待确认

- [ ] 我们只要「精确召回」，还是要「遗忘/巩固」？后者 MemPalace 不提供。
- [ ] 要不要现在试 DSH 插件，做项目记忆？
- [ ] 三条记忆系统里选哪条，还是组合？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章无冲突；Q2 不是决定；Q3 能成句；Q4 P3；Q5 产物是「运行时 / 实验」→ 候选 prototype（P3）。暂不建票。
