---
id: 2026-11-08-018
title: HyperFrames：HTML → 确定性视频的渲染契约
captured: 2026-11-08T14:22+08:00
source: 链接
phase: P2
status: distilled
related: ["docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/inbox/2026-11-08-010-video-use-readable-timeline.md", "docs/inbox/2026-11-08-017-openmontage-production-governance.md"]
---

## 原始材料

> https://github.com/heygen-com/hyperframes
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Write HTML. Render video. Built for agents.

## 我看到的是什么

- **规模**：80,676 star / 7,446 fork；2026-03-10 建仓，最后 push 2026-11-08；406 MB、9,879 个文件；TypeScript；**Apache-2.0**。
- **形态**：HTML + CSS + 可寻址动画 → 确定性 MP4；无头 Chrome 逐帧 seek，FFmpeg 编码。
- **时间线**：HTML 上的 data 属性（start / duration / track-index / width / height）；GSAP、CSS、Lottie、Three.js、WAAPI 或自定义适配器做 seekable 动画。
- **确定性**：同一输入 → 同一帧 → 同一视频；为 CI、回归测试、自动渲染设计。
- **无构建步骤**：index.html 直接能播；agent 友好；CLI（preview / lint / inspect / render）；AWS Lambda 分布式渲染。
- **生态**：9 个 agent skills；450 个 blocks（转场、overlay、标题、动态字、字幕、图表、地图、3D、相机运动）；Studio；Pro 模型。
- **Frame.md**：把 web 设计系统倒过来写成镜头可用的 DESIGN.md 超集。
- **许可**：Apache-2.0，无按次渲染费；Studio/Pro 是另一层。

## 机制假设

### 观察

1. **composition 就是 HTML**：时间线用 data 属性声明，不引入私有 timeline 格式。
2. **可寻址动画**：动画不是 wall-clock，而是可以 seek 到任意 t；这是确定性的前提。
3. **逐帧 seek + FFmpeg**：无头 Chrome 负责渲染，FFmpeg 负责编码。
4. **无构建步骤**：index.html 直接播放，agent 写 HTML 就能出片。
5. **skills 教生产循环**：计划 → 写 HTML → 接动画 → 加媒体 → lint → preview → render。
6. **Frame.md 是镜头版设计系统**：同样的 token，按画幅/镜头/时间重写。

### 推测（标「推测」）

- HyperFrames 是 003 参考实现的通用化产品：同一套「HTML + 浏览器 + FFmpeg」，但更确定、更适合 agent。
- 对 TUI 正片，它不能渲染角色——HTML/CSS 是另一种介质，硬接就是第二条渲染路径，违反 §3/§4。
- 对项目宣传片/预告，它是最顺的工具：独立产品面，不碰 TUI 的帧缓冲。
- 对标题/overlay，它可以预渲染成透明帧再合成；但那仍是浏览器渲染路径，要不要接受这个「素材层」边界要单独定。
- Frame.md 的思路可以直接搬到我们的 DESIGN.md：把 web 设计系统倒成「字符格 + 镜头」的规则。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **声明式时间线 + 可寻址动画** | #9/#11：镜头表 → 可 seek 的动画 | 低 |
| 2 | **确定性逐帧 seek** | 回归测试：同一 t 同一帧 | 低 |
| 3 | **Frame.md（镜头版设计系统）** | 我们的 DESIGN.md：调色板、字符格、动效、安全区 | 低 |
| 4 | **agent skill 的生产循环** | 片子 skills：计划 → 写 → 接动画 → lint → preview → render | 低 |
| 5 | **blocks 目录** | 标题/转场/动态字的灵感；不是直接素材 | 低 |
| 6 | **宣传片/预告** | P2 的独立产品面：项目 trailer、发布页视频 | 中 |
| 7 | **preview/lint/inspect** | 片子的快速预览与检查 | 中 |

**明确不吸纳**：

- **用 HTML/CSS/Three.js 渲染角色**：第二条渲染路径，违反 §3/§4。
- **替换帧缓冲核心**：正片仍走 (state,t) → 帧缓冲。
- **Remotion/React 主栈**：不需要。
- **Pro/Studio 模型层**：不是我们的工具。

### 与宪章 / ADR 的关系

- **§3**：HyperFrames 是浏览器渲染器；只能作为另一个产品面，或预渲染的素材层，不能成为角色核心。
- **§4**：TUI 底线是真彩 + 半块；HTML 是另一种介质。
- **ADR-0001**：Three.js/3D 不用于角色。
- **阶段**：正片 P1 不采用；宣传片/Frame.md 是 P2/P1 的边角。

### 怎么验证

- 如果要做宣传片：用 HyperFrames 渲一个 10 秒标题卡，和 PIL/ffmpeg 方案比工作量与观感。
- 如果要做聊天窗：预渲染一段固定脚本成帧，合成进片子，检查 §3 边界是否可接受。
- 如果只借契约：把 10 秒样片的镜头表写成声明式时间线，看是否比 add(start,end,fn) 更清楚。

## 影响面

- **阶段**：P2（宣传片/网页）；P1（渲染契约/Frame.md）。
- **模块**：分发、设计系统、时间线；不是角色渲染器。
- **冲突**：若用 HTML 画角色，违反 §3/§4/ADR-0001；只用宣传片则不冲突。

## 待确认

- [ ] 片子是 TUI 正片，还是也要一支 web 风格宣传片/预告？
- [ ] 聊天窗要不要预渲染成素材层？这触及 §3 的边界。
- [ ] 要不要写一份 Frame.md 风格的 DESIGN.md？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 §3/§4 有冲突（若用于角色）；Q2 不是决定；Q3 能成句；Q4 P2 宣传片 / P1 契约；Q5 产物是「视频 / 设计系统」→ 候选 prototype。暂不建票。
