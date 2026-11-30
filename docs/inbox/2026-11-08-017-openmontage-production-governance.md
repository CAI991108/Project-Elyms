---
id: 2026-11-08-017
title: OpenMontage：生产治理 —— 质量门、决策审计、预算控制
captured: 2026-11-08T14:19+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/inbox/2026-11-08-016-img2threejs-quality-gates.md", "docs/inbox/2026-11-08-010-video-use-readable-timeline.md", "docs/inbox/2026-11-08-007-impeccable-design-vocabulary.md"]
---

## 原始材料

> https://github.com/OpenMontageInc/OpenMontage
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：World's first open-source, agentic video production system. 12 production pipelines, 100+ tools, 700+ agent skill and production-knowledge files.

## 我看到的是什么

- **规模**：78,370 star / 10,433 fork；2026-03-29 建仓，最后 push 2026-11-08；163 MB、2,281 个文件；Python / TypeScript；**AGPL-3.0**。
- **12 条管线**：animated-explainer、animation、avatar-spokesperson、character-animation、cinematic、clip-factory、documentary-montage、hybrid、localization-dub、podcast-repurpose、screen-demo、talking-head。
- **统一流程**：research → proposal → script → scene_plan → assets → edit → compose；每阶段有 director skill。
- **agent-first**：没有代码编排器，AI coding assistant 就是编排器；读 YAML manifest + Markdown skill，调 Python 工具，自审，checkpoint JSON，请求人工批准。
- **三层知识**：tools + pipeline_defs（有什么）、skills（怎么用）、.agents/skills（深层技术知识）。
- **治理**：
  - 强制人工审批门：proposal、script、scene plan、assets、publish；checkpoint writer 拒绝没有批准记录的「completed」。
  - 预合成校验：delivery promise 违背、slideshow risk 过高、renderer family 缺失时阻止渲染。
  - 渲染后自检：ffprobe、4 个位置抽帧、黑帧/坏 overlay、音频静音/削波、字幕存在、delivery promise 是否兑现；不过不给看。
  - slideshow risk 评分：6 个维度（重复、装饰性画面、弱运动、镜头意图、排版依赖、无依据的电影化声明）。
  - 源素材检查：用户素材先 probe 分辨率/编码/声道/时长，再决策。
  - 决策审计：provider、style、music、voice、renderer、fallback 全部记录备选、置信度、理由。
  - 预算控制：estimate → reserve → reconcile；observe/warn/cap；单次阈值（默认 $0.50）；总预算上限（默认 $10）。
- **7 维 provider 评分**：task fit 30%、quality 20%、control 15%、reliability 15%、cost 10%、latency 5%、continuity 5%。
- **Backlot**：本地制作看板，阶段、剧本页、场景卡、provider 决策、花费都在墙上。
- **参考视频分析**：粘贴一个喜欢的视频，产出「保留什么 / 改什么 / 成本 / 样片」。

## 机制假设

### 观察

1. **管线即 manifest**：YAML 写阶段、工具、审阅标准、成功门；agent 按 manifest 执行。
2. **审批门是强制的**：checkpoint 没有批准记录就不能标 completed；被覆盖的 checkpoint 归档，审计链保留。
3. **预合成校验**：在花 GPU 之前拦住「计划坏了」。
4. **渲染后自检**：ffprobe + 抽帧 + 音频 + 字幕 + promise；过不了不给看。
5. **slideshow risk**：专门防「会动的 PPT」。
6. **决策审计**：每个选择都留备选、置信度、理由。
7. **预算治理**：先估、再锁、后对账；阈值与上限可配。
8. **三层知识**：能力 / 规范 / 深层知识分开。

### 推测（标「推测」）

- 这套治理和介质无关；渲染器/生成栈才是它的业务。我们的片子是代码逐帧渲染，不需要它的 provider 层，但**需要它的门**。
- 我们的 #7/#11 现在缺的正是：强制审批、预合成校验、渲染后自检、决策审计、预算控制。
- 「delivery promise」可以映射到宪章：**TUI 字符格、无 3D、不绑骨、真彩 + 半块、片子用更大画布**；预合成校验就检查这些。
- 「slideshow risk」对我们是真实风险：一个 TUI 角色片很容易变成「会动的卡片」；6 维评分可以借。
- AGPL：读、学、借鉴可以；把代码或 skill 文本抄进我们的仓库不行。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **强制审批门** | 片子制作的 checkpoint：proposal / script / shot plan / assets / publish | 低 |
| 2 | **预合成校验** | #11：delivery promise、slideshow risk、renderer family | 低 |
| 3 | **渲染后自检** | #11：ffprobe、抽帧、音频、字幕、promise | 低 |
| 4 | **slideshow risk 评分** | 防止「会动的 PPT」；6 维可改 | 低 |
| 5 | **决策审计** | 片子的每个风格/技术选择留备选与理由 | 低 |
| 6 | **预算控制** | TTS / LLM / API 的成本上限与阈值 | 低 |
| 7 | **checkpoint 状态** | 可恢复；与 img2threejs 的 state 同构 | 低 |
| 8 | **三层知识** | 我们的 docs/skills 分层：能力 / 规范 / 深层知识 | 低 |
| 9 | **管线 manifest + director skill** | #7 的结构：每阶段一个 skill + 成功门 | 中 |
| 10 | **参考视频分析** | 片子方向：保留/改/成本/样片 | 低 |

**明确不吸纳**：

- **AI 图片/视频生成 provider 层**：我们的片子是代码逐帧渲染。
- **Remotion / React 合成引擎**：不是我们的介质。
- **talking-head / avatar / podcast / localization 管线**：不是我们的片子。
- **AGPL 代码或 skill 文本**：不抄进仓库。
- **把整个系统当依赖**：太重，且许可不合。

### 与宪章 / ADR 的关系

- **§3**：Remotion/React 是独立渲染器；不是我们的帧缓冲核心。
- **§4**：TUI 底线仍是真彩 + 半块；治理不改变介质。
- **ADR-0001**：character-animation/rigging 不做。
- **AGPL**：读可以，抄不行；要接就作为独立工具。

### 怎么验证

- 给 10 秒样片加三道门：预合成校验（delivery promise + slideshow risk）、渲染后自检（ffprobe + 抽帧 + 音频）、决策日志。
- 写一份我们自己的 pipeline manifest：research → proposal → script → shot plan → assets → frames → edit → compose → review，每阶段一个成功门。
- 定义我们的 delivery promise：TUI 字符格、无 3D、不绑骨、真彩 + 半块、片子画布更大。

## 影响面

- **阶段**：P1（治理）；P2（工具化）。
- **模块**：制作流程、QA、预算、状态；不是渲染器。
- **冲突**：AGPL、AI 生成栈、Remotion。

## 待确认

- [ ] 片子要不要强制审批门？如果要，哪几个阶段停？
- [ ] 我们的 delivery promise 具体写哪几条？
- [ ] 要不要预算控制？（TTS/LLM/API 会花钱）
- [ ] 要不要一份 pipeline manifest？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章无冲突（治理层）；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「流程 / 门」→ 候选 task。暂不建票。
