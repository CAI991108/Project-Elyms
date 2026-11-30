---
id: 2026-11-08-026
title: UI UX Pro Max：设计系统生成器与反模式清单
captured: 2026-11-08T14:31+08:00
source: 链接
phase: P2
status: distilled
related: ["docs/inbox/2026-11-08-007-impeccable-design-vocabulary.md", "docs/inbox/2026-11-08-018-hyperframes-html-to-video-contract.md", "docs/inbox/2026-11-08-025-remotion-react-video.md"]
---

## 原始材料

> https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：An AI skill that provides design intelligence for building professional UI/UX across multiple platforms.

## 我看到的是什么

- **规模**：146,616 star / 15,514 fork；2025-11-30 建仓，最后 push 2026-11-07；30 MB、711 个文件；Python / TypeScript；**MIT**。
- **形态**：设计智能 skill；Design System Generator。
- **规模**：192 条行业规则、80 种 UI 风格、192 套配色、34 种落地页模式、74 组字体配对。
- **流程**：需求 → 多域检索（产品/风格/配色/落地页/字体，BM25）→ 推理 → 设计系统输出。
- **清单**：反模式 + 交付前清单（对比度、焦点、reduced motion、不用 emoji 当图标、文本不裁切、响应式断点）。
- **分发**：CSV 知识库 + Python 脚本 + 模板；CLI / skill / 插件；gallery/examples；Premium 另售。

## 机制假设

### 观察

1. **设计系统生成**：需求 → 多域检索 → 推理 → 完整方案。
2. **知识库规模**：192 规则 / 80 风格 / 192 配色 / 34 模式 / 74 字体配对。
3. **反模式 + 交付前清单**。
4. **CSV + BM25** 的知识组织。
5. **CLI/skill/插件** 分发。

### 推测（标「推测」）

- 它是设计系统生成器/知识库；Impeccable（007）是评审/检测器；两者互补。
- 对 TUI/片子，大部分 web 模式不适用；清单与知识组织可借。
- 清单里的对比度、焦点、reduced motion、文本不裁切可以翻译成 TUI 版。
- 192 条行业规则/配色不是我们的介质。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **交付前清单** | TUI/片子版评审清单 | 低 |
| 2 | **设计系统生成结构** | 起草 TUI/片子版 DESIGN.md | 中 |
| 3 | **CSV + BM25 知识库** | 设计/资产知识的组织与检索 | 中 |
| 4 | **反模式清单** | 通用 AI slop 项 | 低 |

**明确不吸纳**：

- **192 条 web 行业规则 / 192 套配色**：不是我们的介质。
- **web/mobile 模式**：TUI/片子不适用。
- **Premium**：不需要。
- **整套 skill 安装**：栈不同。

### 与 007 的分工

| | Impeccable（007） | UI UX Pro Max（026） |
| --- | --- | --- |
| 强项 | 评审 + 确定性检测 | 设计系统生成 + 知识库 |
| 输入 | 已有界面 | 需求/产品类型 |
| 输出 | P0–P3 问题、评分 | 风格/配色/字体/清单 |
| 对我们 | 片子/TUI 评审 | 起步模板 + 清单 |

### 与宪章 / ADR 的关系

- 不冲突；设计方法。
- TUI/片子需要自己的规则，web 模式不能直接搬。

### 怎么验证

- 把交付前清单翻译成 TUI 版：对比度、焦点/选择、reduced motion、不用 emoji 图标、字符格文本不裁切、安全区。
- 用「需求 → 模式/风格/配色/字体/清单」的结构起草一页 TUI/片子 DESIGN.md。
- 不要直接套 192 条行业规则。

## 影响面

- **阶段**：P2（web 设计工具）；P1（清单）。
- **模块**：设计系统、评审；不是渲染。
- **冲突**：web 专用模式。

## 待确认

- [ ] 要不要翻译一份 TUI/片子版交付前清单？
- [ ] 要不要做 TUI/片子版 DESIGN.md 生成？
- [ ] 有没有 web 面要用它？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章无冲突；Q2 不是决定；Q3 能成句；Q4 P2 / P1 清单；Q5 产物是「设计系统 / 清单」→ 候选 task。暂不建票。
