---
id: 2026-11-08-025
title: Remotion：React 版代码出片 —— 成熟，但许可分档
captured: 2026-11-08T14:31+08:00
source: 链接
phase: P2
status: distilled
related: ["docs/inbox/2026-11-08-018-hyperframes-html-to-video-contract.md", "docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/inbox/2026-11-08-017-openmontage-production-governance.md"]
---

## 原始材料

> https://github.com/remotion-dev/remotion
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Make videos programmatically with React.

## 我看到的是什么

- **规模**：71,559 star / 5,934 fork；2020-06-23 建仓，最后 push 2026-11-07；891 MB、14,678 个文件；TypeScript / Rust；**Remotion License（Other）**。
- **形态**：React 组件 → 视频；Composition / Sequence / useCurrentFrame；无头 Chrome + FFmpeg；Lambda / Vercel / 客户端渲染；Player/Studio；agent skills；1200+ 页文档。
- **许可**：个人、≤3 名员工的公司、非营利组织可免费使用（含商用）；超过规模需要 **Company License**；不是 OSI 开源；不能卖/再许可衍生品。

## 机制假设

### 观察

1. **React 组件时间线**：帧为基础；确定性。
2. **渲染**：无头 Chrome + FFmpeg；多种部署（Lambda/Vercel/客户端）。
3. **Player/Studio**：预览与交互编辑。
4. **Agent skills**：agent 驱动视频。
5. **两档许可**：免费档与公司许可。

### 推测（标「推测」）

- Remotion 是成熟的 React 代码出片框架；HyperFrames（018）是纯 HTML/Apache-2.0 的替代。
- 对 TUI 正片：不能用在角色上；第二条渲染路径。
- 对宣传片：HyperFrames 许可更干净；Remotion 生态更成熟。
- 如果项目是发起人 + 少数人，免费档够；做成 >3 人公司要买许可。
- 帧为基础的模型已被 003/018 覆盖，没有新机制。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **帧为基础的 React 时间线** | 概念参考；不是我们的栈 | 低 |
| 2 | **Composition/Sequence** | 声明式时间线思路 | 低 |
| 3 | **Player/Studio** | 预览/编辑参考 | 低 |
| 4 | **Agent skills** | agent 驱动视频 | 低 |

**明确不吸纳**：

- **用 React/HTML 画角色**：第二条渲染路径。
- **把 Remotion 当 TUI 正片渲染核心**：不匹配。
- **忽略许可**：公司规模要买许可。

### 与 018 的对比

| | Remotion（025） | HyperFrames（018） |
| --- | --- | --- |
| 许可 | 两档，非 OSI | **Apache-2.0** |
| 写法 | React 组件 | **纯 HTML + data 属性** |
| 构建 | 需要 bundler | **无构建** |
| 生态 | 成熟，1200+ 页 | 450 blocks、9 skills |
| 对我们 | 宣传片备选 | **宣传片默认** |

### 与宪章 / ADR 的关系

- **§3/§4**：web 渲染器；不是 TUI 核心。
- **阶段**：P2 宣传片；P1 不用。

### 怎么验证

- 如果做宣传片：用 Remotion 和 HyperFrames 各做一个 10 秒标题卡，比工作量/观感/许可。
- 不要把它加进 TUI 正片。

## 影响面

- **阶段**：P2 宣传片。
- **模块**：分发；不是核心渲染。
- **冲突**：许可（公司规模）；介质不匹配。

## 待确认

- [ ] 我们到底要不要宣传片？要的话默认 HyperFrames。
- [ ] 项目会做成 >3 人的公司吗？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 §3/§4 有介质冲突；Q2 不是决定；Q3 能成句；Q4 P2；Q5 产物是「宣传片」→ 候选 parked。暂不建票。
