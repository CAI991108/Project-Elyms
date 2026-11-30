---
id: 2026-11-08-029
title: Cua：computer-use 沙箱与驱动 —— 动作层参考
captured: 2026-11-08T14:38+08:00
source: 链接
phase: P3
status: distilled
related: ["docs/inbox/2026-11-08-023-page-agent-textual-dom.md", "docs/inbox/2026-11-08-015-cactus-on-device-multimodal.md", "docs/CHARTER.md"]
---

## 原始材料

> https://github.com/trycua/cua
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Scale computer-use 2.0 with open-source drivers, cross-OS sandboxes, and benchmarks for training, evaluation, and data generation.

## 我看到的是什么

- **规模**：31,965 star / 2,381 fork；2025-01-31 建仓，最后 push 2026-11-08；591 MB、11,417 个文件；Rust / Swift / Python / TypeScript。
- **组件**：
  - **Cua Spaces**：给 agent 的完整桌面；本地 macOS VM、Linux/Omarchy 镜像、云上（AWS/GCP/Modal）；多人协作、teleport 已登录应用。
  - **Cua Driver**：在 macOS/Windows/Linux 上检查与操作原生应用和浏览器；CLI/MCP/SDK。
  - **Lume**：Apple Silicon 上的本地 macOS/Linux VM。
  - **CUA-S1**：小的专用决策模型。
  - **Cua Bench**：创建任务、评测 agent、导出轨迹。
- **SDK/CLI**：gVisor 容器沙箱、Python/TS/Rust；也可通过 relay 操作自己的电脑。
- **许可**：大部分 MIT；Spaces / Driver Bench 是 **FSL-1.1-MIT**（源可用，两年后转 MIT）；可选 cua-som 是 **AGPL-3.0**；perception 扩展含 AGPL/OmniParser，分发/托管会触发 AGPL。

## 机制假设

### 观察

1. **沙箱优先**：agent 拿到的是 VM/容器桌面，不是宿主机。
2. **驱动抽象**：跨 OS 检查/操作原生应用与浏览器。
3. **Computer-Use 2.0**：agent 在代码、API、GUI 之间切换。
4. **Bench/轨迹**：评测 computer-use agent。
5. **混合许可**：MIT 核心、FSL Spaces、AGPL 可选组件。

### 推测（标「推测」）

- Cua 是 computer-use 平台，不是片子/TUI 工具；最多是 P3 的动作层。
- 最有价值的不是驱动，是**沙箱隔离**：给 agent 一台可丢弃的桌面，永远不要直接给宿主机。
- 我们的角色不需要操作电脑；如果将来要，沙箱 + 驱动是正确形状。
- 许可地雷多：Spaces/FSL、cua-som/AGPL、perception/AGPL；不要 vendor。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **沙箱优先** | P3 动作层的安全边界 | 低 |
| 2 | **驱动抽象** | 跨 OS 应用操作（如果要做） | 中 |
| 3 | **Bench/轨迹** | computer-use 评测 | 低 |
| 4 | **Computer-Use 2.0**（代码/API/GUI 同一任务） | 概念参考 | 低 |

**明确不吸纳**：

- **P1 片子/TUI**：无关。
- **让角色操作电脑**：目前没有这个计划。
- **Spaces / FSL 产品**：不需要。
- **AGPL 的 cua-som / perception**：避免。
- **整套 VM/驱动栈**：太重。

### 与宪章 / ADR 的关系

- 不冲突；不在渲染路径上。
- 如果将来给角色 computer-use，沙箱隔离是安全要求，不是可选项。
- **阶段**：P3；P1 不需要。

### 怎么验证

- 现在不需要验证。
- 如果 P3 要做 computer-use：先用 gVisor 容器跑一个简单任务，确认隔离与恢复；不要直接给宿主机。

## 影响面

- **阶段**：P3（动作层/安全）。
- **模块**：agent 工具、沙箱；不是片子。
- **冲突**：许可；安全。

## 待确认

- [ ] 角色要不要操作电脑？目前不需要。
- [ ] 如果要做，sandbox-first 是底线。
- [ ] 我们自己的 agent 需要更安全的工作区吗？（现在已经有 sandbox）

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章无冲突；Q2 不是决定；Q3 能成句；Q4 P3；Q5 产物是「动作层」→ 候选 parked（P3）。暂不建票。
