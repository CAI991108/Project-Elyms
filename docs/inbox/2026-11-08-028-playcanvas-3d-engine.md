---
id: 2026-11-08-028
title: PlayCanvas：WebGL/WebGPU 3D 引擎 —— 与我们的介质不匹配
captured: 2026-11-08T14:36+08:00
source: 链接
phase: undecided
status: distilled
related: ["docs/inbox/2026-11-08-018-hyperframes-html-to-video-contract.md", "docs/inbox/2026-11-08-014-gods-eye-view-geospatial-osint.md", "docs/adr/0001-no-skeleton-habit-bank.md"]
---

## 原始材料

> https://github.com/playcanvas/engine
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Powerful web graphics runtime built on WebGL, WebGPU, WebXR and glTF.

## 我看到的是什么

- **规模**：17,238 star / 2,051 fork；2014-05-12 建仓，最后 push 2026-11-08；1,021 MB、3,680 个文件；JavaScript；**MIT**。
- **形态**：浏览器 3D 游戏引擎；WebGL2 / WebGPU / WebXR / glTF。
- **能力**：2D/3D 图形、3D Gaussian Splatting、XR、ammo.js 物理、状态动画、输入、3D 音效、glTF/Draco/Basis 资源流、TS/JS 脚本。
- **生态**：React renderer、web components、create-playcanvas CLI。

## 机制假设

### 观察

1. **Entity/Component 架构**：Entity + render/camera/light 等组件。
2. **资源流**：glTF/Draco/Basis 异步加载。
3. **完整游戏引擎**：物理、动画、输入、音效、XR。
4. **浏览器运行时**：WebGL2/WebGPU。

### 推测（标「推测」）

- 这是浏览器 3D 引擎；我们的片子是终端字符格，介质不匹配。
- 对 TUI 正片，它不能做角色；硬接就是第二条渲染路径，违反 §3/§4。
- 对 P2/P3 的**3D web demo/宣传页**，它是成熟选项；但目前没有这个计划。
- 唯一可借的是 **ECS/场景组织**；但我们的片子已经是「五层 + 镜头表」，不需要再引入一套 ECS。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **ECS / 场景组织** | 只作结构参考；我们已有层序 | 低 |
| 2 | **资源流 / glTF** | 如果做 3D web demo | 中 |
| 3 | **WebXR** | 不相关 | — |

**明确不吸纳**：

- **用 3D 引擎渲染角色**：第二条渲染路径，违反 §3/§4。
- **绑骨/物理/状态动画**：ADR-0001 不做。
- **把引擎当依赖**：1 GB、与介质不匹配。
- **为片子引入 3D**：成本与宪章冲突。

### 与宪章 / ADR 的关系

- **§3**：WebGL/WebGPU 是独立渲染器，不是帧缓冲核心。
- **§4**：终端底线是真彩 + 半块；3D 不是终端介质。
- **ADR-0001**：不绑骨；3D 角色动画不做。
- **阶段**：undecided；P1/P2 都不需要。

### 怎么验证

- 如果以后要做 3D web demo，再用 create-playcanvas 起一个原型；现在不需要。
- 不要为片子引入 3D。

## 影响面

- **阶段**：undecided；不进 P1/P2。
- **模块**：3D web demo；不是我们的渲染/片子管线。
- **冲突**：介质不匹配。

## 待确认

- [ ] 你发这个，是想做 3D web demo，还是在考虑片子的 3D 化？
- [ ] 如果是后者：宪章目前是 TUI/字符格，不建议。

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 §3/§4 有介质冲突；Q2 不是决定；Q3 能成句；Q4 undecided；Q5 产物是「3D 引擎」→ 候选 rejected（不进 P1/P2）。暂不建票。
