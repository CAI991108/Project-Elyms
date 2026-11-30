---
id: 2026-11-08-030
title: AIRI：活着的角色的架构 —— core / stage / memory / audio
captured: 2026-11-08T14:39+08:00
source: 链接
phase: P3
status: distilled
related: ["docs/inbox/2026-11-08-019-everos-markdown-memory.md", "docs/inbox/2026-11-08-021-voxcpm2-upstream-voice-design.md", "docs/inbox/2026-11-08-024-voicebox-local-voice-studio.md", "docs/adr/0001-no-skeleton-habit-bank.md"]
---

## 原始材料

> https://github.com/moeru-ai/airi
>
> 发起人原话（2026-11-08）：「最后一个。」
>
> 仓库自述：Self hosted, you-owned Grok Companion, a container of souls of waifu, cyber livings to bring them into our worlds, wishing to achieve Neuro-sama's altitude. Capable of realtime voice chat, Minecraft, Factorio playing. Web / macOS / Windows supported.

## 我看到的是什么

- **规模**：51,210 star / 5,155 fork；2024-12-01 建仓，最后 push 2026-11-08；140 MB、6,311 个文件；TypeScript / Vue / Electron / Capacitor；**MIT**。
- **apps**：stage-web（浏览器）、stage-tamagotchi（Electron 桌面）、stage-pocket（Capacitor 移动）、component-calling、ui-server-auth。
- **packages**：core-character、core-agent、memory-pgvector、pipelines-audio、server-runtime、model-driver-lipsync / magic-live2d / mediapipe、motion-driver-magic、plugin-sdk、provider-inference、speech-transformer-* 等。
- **services**：computer-use-mcp。
- **能力**：实时语音聊天、Live2D/VRM 身体、口型/表情/动作驱动、Minecraft/Factorio 游戏、记忆（pgvector）、多平台客户端。
- **DESIGN.md**：按 Google DESIGN.md 规范写的设计指南；stage 给角色留空间，设置页是「可读的决策序列」；颜色、字体、间距、组件、Do/Don't。
- **AGENTS.md**：项目级 agent 约定。

## 机制假设

### 观察

1. **core / stage 分层**：core-character、core-agent、memory、audio、server 是核心；stage-web / tamagotchi / pocket 是外壳。
2. **character 与 agent 分开**：角色（persona、avatar model、state）与 agent（工具、动作）是两个包。
3. **audio 是管线**：types、timeline、priority、playback、level、observe；不是一次 TTS 调用。
4. **身体是驱动**：lipsync、Live2D、MediaPipe、motion driver；可插拔。
5. **多 stage**：同一套核心，web/桌面/移动三种外壳。
6. **DESIGN.md 是共享契约**：跨 stage 的视觉规则。

### 推测（标「推测」）

- AIRI 最值得借的是**架构**，不是 Live2D 身体：core / stage 分离、character / agent 分离、audio 管线、记忆可插拔。
- 它的身体路线（Live2D/VRM/绑骨）正是 ADR-0001 拒绝的方向；我们不该借身体，只借「驱动可插拔」这个形状。
- 我们的 P2/P3 角色壳，几乎可以照它的分层：core-character（她是谁）+ core-agent（她能做什么）+ memory + audio + stage（TUI/桌面/移动）。
- 它的 DESIGN.md 结构可以直接拿来写我们的 TUI/片子版。
- audio 的 priority/timeline/playback/observe 对实时语音很重要；片子的配音是一次性生成，不需要实时，但 P3 需要。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **core / stage 分层** | P2/P3 的角色壳；与 §3 的适配器同构 | 低 |
| 2 | **character / agent 分离** | persona 与工具/动作分开 | 低 |
| 3 | **audio 管线**（priority/timeline/playback/level/observe） | P3 实时语音；片子配音的验收 | 中 |
| 4 | **记忆可插拔** | memory 作为包；接 011/019/022/027 | 低 |
| 5 | **多 stage**（web/desktop/mobile） | P2/P3 外壳 | 中 |
| 6 | **DESIGN.md 结构** | 我们的 TUI/片子设计契约 | 低 |
| 7 | **驱动可插拔** | 渲染后端/身体驱动；不绑死一种 | 低 |

**明确不吸纳**：

- **Live2D/VRM/绑骨**：ADR-0001 明确不做。
- **Vue / Electron / Capacitor 栈**：不是我们的介质。
- **Minecraft/Factorio/computer-use**：不是我们的片子。
- **整个 monorepo 当依赖**：太重。

### 与宪章 / ADR 的关系

- **§3**：core / stage 分层与「帧缓冲是唯一中间表示、输出端是适配器」同构；可以借。
- **§4**：我们的 stage 是字符格，不是 web/3D。
- **ADR-0001**：不借身体/绑骨，只借驱动可插拔的形状。
- **阶段**：P3（角色运行时）；P2（外壳）；P1 只借 DESIGN.md 结构。

### 怎么验证

- 如果 P3 要做角色壳：先画一张 core-character / core-agent / memory / audio / stage 的边界图，确认 §3 不被破坏。
- 如果 P1 要写 DESIGN.md：借 AIRI 的章节结构（Overview/Colors/Typography/Layout/Components/Do-Don't），换成字符格语言。
- 不要为了「像 AIRI」引入 Live2D。

## 影响面

- **阶段**：P3（角色运行时）；P2（外壳）；P1（DESIGN.md 结构）。
- **模块**：persona、agent、记忆、音频、壳。
- **冲突**：身体/绑骨路线与 ADR-0001 冲突；栈不匹配。

## 待确认

- [ ] P3 的角色壳要不要按 core/stage 分层？
- [ ] audio 管线现在要不要设计，还是等 P3？
- [ ] DESIGN.md 要不要借 AIRI 的章节结构？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 ADR-0001 有身体路线冲突（不借身体）；Q2 不是决定；Q3 能成句；Q4 P3；Q5 产物是「架构 / 设计契约」→ 候选 research（P3）。暂不建票。
