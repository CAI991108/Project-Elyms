---
id: 2026-11-08-012
title: Dioxus：跨平台壳候选，不是 TUI 框架
captured: 2026-11-08T14:09+08:00
source: 链接
phase: P2
status: distilled
related: ["docs/CHARTER.md", "docs/inbox/2026-11-08-007-impeccable-design-vocabulary.md", "docs/adr/0001-no-skeleton-habit-bank.md"]
---

## 原始材料

> https://github.com/DioxusLabs/dioxus
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Fullstack app framework for web, desktop, and mobile.

## 我看到的是什么

- **规模**：39,672 star / 1,959 fork；2021-01-15 建仓，最后 push 2026-11-07；39 MB、1,534 个文件；Rust；**Apache-2.0 / MIT 双许可**。
- **形态**：一套代码跑 web / desktop / mobile / SSR；dx CLI、热重载、signals 状态、打包器。
- **Desktop**：默认 webview；实验性 WGPU 或 Freya(Skia)。
- **Mobile**：webview / WGPU / Skia；iOS / Android。
- **Web**：DOM / WASM / SSR / hydration。
- **没有终端应用渲染器**；packages/dx 里的 ratatui 只用于 CLI 自己的输出界面。
- 实验性原生渲染器（Blitz/WGPU）可以把 Dioxus 嵌进 Bevy、WGPU、嵌入式 Linux。

## 机制假设

### 观察

1. **单代码库、多平台**；渲染器可插拔（webview / WGPU / Skia / SSR）。
2. **desktop/mobile 默认 webview**，实验性原生渲染器才走 WGPU/Skia。
3. **dx CLI 的 ratatui 不是应用渲染**，只是构建工具的 TUI。
4. **signals 状态 + 热重载 + 打包器**，开发体验是卖点。
5. **HTML/CSS 样式 + shadcn 风格 primitives**。

### 推测（标「推测」）

- Dioxus 是**壳框架**，不是角色渲染器；如果用它，角色画布必须仍然是帧缓冲驱动。
- 对 TUI 本体，ratatui 仍是候选；Dioxus 不替代它。
- 对 P2/P3 的桌面/移动壳，Dioxus 是可信选项，但会锁定 Rust + HTML/CSS + 虚拟 DOM。
- 实验性 WGPU 渲染器对合成器壳有意思，但「实验性」不适合现在押注。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **壳与核心分离** | §3 纪律：壳可以另起渲染，角色必须走帧缓冲 | 低 |
| 2 | **单代码库跨 web/desktop/mobile** | P2/P3 的桌面与移动壳 | 中 |
| 3 | **可插拔渲染器**（webview / WGPU / Skia / SSR） | 「同一份 UI 状态，多种输出适配器」的模型 | 低 |
| 4 | **热重载与打包** | 开发体验 | 低 |

**明确不吸纳**：

- **当 TUI 框架用**：它不是。
- **用它重画角色**：第二条渲染路径，违反 §3。
- **现在就定框架**：P2/P3 的事，且会锁定 Rust + HTML/CSS。
- **实验性 WGPU 渲染器做合成器壳**：实验性，不适合现在押注。

### 与宪章 / ADR 的关系

- **§3**：壳可以另起渲染器；角色核心必须走帧缓冲。两者的边界要写清楚。
- **§4**：终端底线仍是真彩 + 半块；desktop/mobile 是另一个面。
- **ADR-0001**：无关。
- **阶段**：P2/P3，不是 P1。

### 怎么验证

- 如果 P2 要做桌面壳：用 Dioxus 起一个最小桌面应用，只把预渲染的帧缓冲图像/画布放进去，验证「壳不改角色渲染」。
- 和 ratatui 对比 TUI：Dioxus 不是候选，不用比。
- 只有合成器壳真的上桌时，才评估实验性 WGPU 渲染器。

## 影响面

- **阶段**：P2（桌面/移动壳）；P1 不需要。
- **模块**：壳、分发；不是核心渲染/片子。
- **冲突**：§3（若用 Dioxus 画角色）；否则无。

## 待确认

- [ ] 你想要的壳是桌面、移动，还是 TUI？
- [ ] P2 要不要押注 Rust + HTML/CSS？
- [ ] 壳是承载帧缓冲画布，还是重画角色？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章 §3 有张力（若用它画角色）；Q2 不是决定；Q3 能成句；Q4 P2；Q5 产物是「壳」→ 候选 parked（P2 壳）。暂不建票。
