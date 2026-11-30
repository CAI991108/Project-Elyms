---
id: 2026-11-08-009
title: WebGPU 特效组件库 Shaders：图层模型与特效词表
captured: 2026-11-08T14:04+08:00
source: 链接
phase: P2
status: distilled
related: ["docs/inbox/2026-11-08-007-impeccable-design-vocabulary.md", "docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/CHARTER.md"]
---

## 原始材料

> https://github.com/shader-effects-inc/shaders
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：WebGPU components for React, Vue, Svelte, Solid, JS & Framer。200+ effects you drop in as components：gradients、noise、glass、metal、light、distortions、transitions、blurs、cursor effects。

## 我看到的是什么

- **规模**：5,867 star / 272 fork；2026-09-29 建仓，最后 push 2026-11-07；26 MB、1,224 个文件；TypeScript / Svelte / Vue；**MIT**。
- **形态**：WebGPU 特效组件库；一个包，React / Vue / Svelte / Solid / JS 五个入口；200+ 组件。
- **图层模型**：Shader 渲染一个 canvas；子组件是图层，按顺序从下往上叠；效果作用于它之前的图层（generator 自己画，effect 需要输入）。
- **通用属性**：blendMode（18 种）、opacity、visible、maskSource + maskType、boundingBox、absolute；Group 像 flexbox 一样堆子层。
- **动态属性**：auto-animate、mouse-position、mouse、map（读另一个图层的亮度）；不需要写动画代码。
- **工具链**：CLI（connect / install / search / preview / update）、设计编辑器、MCP server、agent skill、llms.txt 索引。
- **许可**：引擎、组件、框架绑定 **MIT**；设计编辑器、预设、sections 等平台功能另有条款；Pro 预设付费。

## 机制假设

### 观察

1. **一切皆组件**：特效不是函数，是可以嵌套、混合、遮罩的图层。
2. **generator 与 effect 分开**：generator 自己出画面；effect 作用于之前的图层，平铺栈是默认写法。
3. **通用属性统一**：混合模式、透明度、遮罩、包围盒对所有组件一致。
4. **动态属性是声明式的**：auto-animate、鼠标、图层映射，不需要手写时间轴。
5. **面向 agent 分发**：CLI + MCP + skill + llms.txt，agent 能搜索、预览、安装、改 props。

### 推测（标「推测」）

- 这个库真正的价值是**图层/效果模型**和**agent 分发方式**，不是某个具体特效；特效会过时，模型不会。
- 对我们的片子和 TUI，WebGPU 是另一种介质：终端是字符格，不是像素着色器；硬接进来就是第二条渲染路径，违反 §3/§4。
- 对 P2 的网页/落地页，它是一个成熟可用的库；但那是另一个产品面，不是片子本身。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **generator / effect 分层** | #8 帧缓冲合成器：谁出画面、谁处理已有画面 | 低 |
| 2 | **flat stack + 效果作用于前层** | #9 片子的图层顺序：场景 → 载体 → 她 → chrome → post | 低 |
| 3 | **通用属性纪律**（blendMode / opacity / mask / boundingBox） | 我们的合成器接口设计 | 低 |
| 4 | **特效词表** | 片子的 post 清单：noise、scanline、bloom、chromatic aberration、vignette、glitch、CRT | 低 |
| 5 | **agent 分发**（skill + MCP + llms.txt + CLI + lock） | 如果以后要发布我们自己的组件/技能 | 中 |
| 6 | **P2 网页/落地页** | 项目网站、片子发布页、web demo | 中 |

**明确不吸纳**：

- **WebGPU 运行时进 TUI/片子**：与宪章 §3（帧缓冲唯一）、§4（真彩 + 半块）冲突；会变成第二条渲染路径。
- **设计编辑器 / Pro 预设**：平台功能，不是我们的管线。
- **为片子引入 GPU 渲染**：当前 PIL/字符格够用；要 GPU post 是另一个决定。
- **把它的具体审美当方向**：渐变、玻璃、金属是 web 的默认语汇，不是我们的。

### 与宪章 / ADR 的关系

- **§3**：WebGPU 组件是独立渲染路径；只能用于**另一个产品面**（网站），不能进片子的帧缓冲核心。
- **§4**：终端底线是真彩 + 半块；WebGPU 不是终端介质。
- **ADR-0001**：无关。
- 如果将来要给片子加 GPU 后期，那是一次新的适配器决定，不是直接引这个库。

### 怎么验证

- 如果 P2 要做网页/落地页：用免费组件做一个 1 页原型，看是否值得。
- 如果只是想要片子的 post 效果：从它的词表里挑 2–3 个（noise、scanline、chromatic aberration），用 PIL 实现并对比。
- 不要为了「看起来高级」把 WebGPU 塞进渲染核心。

## 影响面

- **阶段**：P2（网页/发布面）；P1 不需要。
- **模块**：分发/网站、后期词表；不是核心渲染。
- **冲突**：§3/§4（若进片子）；无冲突（若只做网站）。

## 待确认

- [ ] 我们是否要做项目网站 / 片子发布页？如果做，这是候选。
- [ ] 片子的 post 清单要不要现在定？如果要，借词表，不借运行时。
- [ ] 有没有具体想 port 的效果（CRT / noise / glitch）？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章 §3/§4 有冲突（若进片子）；Q2 不是决定；Q3 能成句；Q4 P2（网页面）；Q5 产物是「组件/网站」→ 候选 parked（P2 网页），特效词表可进 #9。暂不建票。
