---
id: 2026-11-08-011
title: Hindsight：agent 记忆 —— 遗忘是降权，不是删除
captured: 2026-11-08T14:08+08:00
source: 链接
phase: P1
status: distilled
related: ["persona/L1-character.md", "persona/L0-invariants.md", "docs/inbox/2026-11-08-003-code-rendered-tui-pv.md"]
---

## 原始材料

> https://github.com/vectorize-io/hindsight
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Hindsight: Agent Memory That Learns. Most agent memory systems focus on recalling conversation history. Hindsight is focused on making agents that learn, not just remember.

## 我看到的是什么

- **规模**：59,765 star / 7,336 fork；2025-10-30 建仓，最后 push 2026-11-07；475 MB、5,237 个文件；Python 为主，另有 TS / Rust / Go；**MIT**。
- **形态**：agent memory server + 多语言客户端 + MCP + 集成；可 Docker / pip / Helm / Cloud 部署；支持 25+ LLM provider（含 deepseek、ollama、lmstudio）。
- **论文与评测**：arXiv 2512.12818；LongMemEval 基准；结果由 Virginia Tech 与 Washington Post 独立复现（README 声明）。
- **记忆类型**：world facts（世界事实）、experiences（自身经历）、observations（带证据的 consolidat​ed 信念）、mental models（对世界的学习性理解）。
- **三个操作**：
  - **retain**：LLM 抽取事实、时间、实体、关系，归一化后入库；
  - **recall**：semantic / BM25 / graph / temporal 四路并行，RRF + cross-encoder 重排；
  - **reflect**：在记忆上做更深的分析，形成新连接。
- **Observations**：后台把相关事实合并成「去重后的信念」，保留证据原文与 proof count；新证据是**refine**，不是覆盖。
- **Mental models / knowledge pages**：对一个问题的「常备答案」；读取是数据库读，不调 LLM；后台持续重写。agent 可以在启动时加载一页「已沉淀的知识」。
- **Decision models**：hs-decide-1-flash（0.8B，Apache-2.0）、hs-rerank-1（114M，MIT）、hs-embed-1（112M，MIT）；用小型专用模型做「这条事实是不是新的/重不重要」这类小判断，减少大 LLM 调用。
- **Banks**：隔离的记忆库，一用户/一 agent/一项目一个；带 disposition traits（怀疑、字面、共情）影响 reflect；支持 bank 模板。
- **遗忘相关**：recency decay 可配 linear（365 天）或 exponential（90 天半衰期）；记忆按时间衰减影响力，但不删除。
- **Memory Defense**：可选的 PII / secret 扫描（45 种模式），命中可脱敏或拦截。

## 机制假设

### 观察

1. **记忆是分层的**：原始 fact / experience → observation（带证据的信念）→ mental model（常备答案）。
2. **recall 是多路召回**：语义、关键词、图、时间四路，再融合重排；时间是第一等公民。
3. **遗忘 = 降权**：recency decay 让旧记忆在排序里变弱，但不是删除；被 cue 到仍能召回。
4. **consolidation 是 refine**：新证据强化/削弱/扩展旧信念，不静默覆盖。
5. **mental model 是数据库读**：启动时加载一页沉淀知识，不用每次重新检索。
6. **小模型做小判断**：decision model 把「新/旧/无关」这类判断从大 LLM 手里拿走。
7. **bank 隔离 + disposition**：一个脑一个库；人格倾向影响 reflect。

### 推测（标「推测」）

- **L1-5 几乎可以逐字映射**：「昨天的事忘了没关系；发生过、被提起时再想起来就好」= 原始经历 retain → 细节随时间 decay → observation/mental model 保留 gist → 被 cue 时 recall 回来。
- **L1-6 是记忆之上的行为**：「遗忘不是失职，不因忘记而道歉到停不下来」——记忆系统可以静默失败，人格层不把「没检索到」翻译成道歉。
- **mental model 是启动页**：她不需要每次从零检索「我是谁、你是谁」，启动时读一页沉淀知识即可。
- **decision model 回答了「LLM 卡在哪一环」的一部分**：不是所有记忆判断都要大 LLM。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **四种记忆类型**（world / experience / observation / mental model） | L1-5 的机制词表；persona 的记忆分层 | 低 |
| 2 | **retain / recall / reflect** | 角色运行时的记忆 API | 中 |
| 3 | **recency decay**（linear / exponential） | 「遗忘」的实现：降权不删除 | 低 |
| 4 | **observation + 证据 + proof count** | 「被提起时能想起来」+ 信念一致性 | 中 |
| 5 | **mental model 启动页** | 启动时加载「我是谁 / 你是谁 / 我们聊过什么」 | 低 |
| 6 | **disposition traits** | L2 情境人格（怀疑 / 字面 / 共情） | 低 |
| 7 | **bank 隔离** | 多用户 / 多设备记忆隔离 | 中 |
| 8 | **decision model** | 降低记忆链路的 LLM 成本 | 中 |
| 9 | **Memory Defense** | P3 的隐私 / PII 边界 | 中 |
| 10 | **LongMemEval + 论文** | 记忆设计的证据与评测方法 | 低 |

**明确不吸纳**：

- **P1 就上完整 server + DB + LLM 栈**：太重；L1-5 目前还是「机制待定」。
- **Hindsight Cloud**：托管服务，不是我们的形态。
- **把它的具体检索算法当依赖**：我们只需要词表与设计。
- **用它做片子管线**：与影像无关。

### 与 L1-5 / L1-6 / 宪章的关系

- **L1-5**：机制「待定」；Hindsight 给了一个可执行的候选：原始经历保留、细节降权、gist 沉淀、cue 召回。
- **L1-6**：是记忆之上的行为约束；记忆系统可以静默失败，人格层不把失败变成过度道歉。
- **宪章**：「不把曳尔沐定死」——记忆是机制，不是人格定义；L1-5 仍然是原则，Hindsight 只是实现候选。
- **地图雾「LLM 卡在哪一环」**：Hindsight 是一个数据点——抽取/反思用大 LLM，判断用小模型。

### 怎么验证

- 写一页 L1-5 的记忆规格：什么被 retain、什么 decay、什么 consolidate、什么靠 cue 召回。
- 做一个「启动页」原型：她是谁、你是谁、我们聊过什么；启动只读，不检索。
- 测 recency：N 天后提一个旧 cue，她还能不能想起来；细节忘了、gist 还在不在。
- 测 L1-6：recall 为空时，她的回复是否仍然友好、不过度道歉。

## 影响面

- **阶段**：P1（persona 记忆机制）；P3（运行时实现、多模态记忆）。
- **模块**：persona、记忆、运行时；不是片子渲染。
- **冲突**：无；隐私/PII 是 P3 的边界。
- **与 #7 的关系**：无关；它服务于「她是谁」，不是「片子怎么出」。

## 待确认

- [ ] L1-5 现在就要落机制，还是继续放在雾里？
- [ ] 记忆范围：按用户、按会话、还是按设备？
- [ ] 什么该忘、什么该留？细节 vs gist 的边界。
- [ ] 用 Hindsight 本体，还是只借它的词表与衰减模型？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 L1-5/L1-6 不冲突；Q2 不是决定；Q3 能成句；Q4 P1（机制）/ P3（实现）；Q5 产物是「机制规格 / 原型」→ 候选 research + prototype。暂不建票，等本轮投稿批量结算。
