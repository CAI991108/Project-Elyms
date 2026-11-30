---
id: 2026-11-08-006
title: AI 短剧平台 Toonflow：分镜团队、镜头 schema 与连续性
captured: 2026-11-08T13:54+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/inbox/2026-11-08-005-pose-gallery-reference-workbench.md", "docs/adr/0001-no-skeleton-habit-bank.md"]
---

## 原始材料

> https://github.com/HBAI-Ltd/Toonflow-app
>
> 发起人原话（2026-11-08）：「继续看下一个仓库。」
>
> 仓库自述：短剧、漫剧制作工具 Toonflow——开源 AI 视频创作平台，集成剧本创作、智能分镜、角色与场景资产管理、图像生成和视频生成；融合无限画布、AI Agent 与可视化工作流；支持本地部署、自选模型、跨平台客户端、MCP 与插件扩展。

## 我看到的是什么

- **规模**：21,040 star / 3,786 fork；2026-01-29 建仓，最后 push 2026-11-05；43 MB、1,149 个文件；TypeScript / Vue 为主；**MIT**。
- **形态**：monorepo——apps/desktop、apps/mobile、apps/server、apps/web、apps/updateServer；packages/ 下有 asr、assets、ext、ffmpeg、file、i18n、mcp、nodes、providers、skills、teams、tools 等 23 个包。
- **核心能力**：无限画布、剧本/分镜文本节点、角色与场景资产管理、图片/视频生成节点、AI Agent、MCP、插件市场、21 种界面语言、Docker/桌面/移动/服务器部署。
- **官方工作流**：文本节点写剧本与分镜 → 准备角色/场景参考图 → 按镜头生成视频 → 在画布上预览/整理/下载。
- **分镜团队**（packages/teams/storyboardTeam）：
  - team.json：director 为入口，委派 writer 与 reviewer；三者只拿 read / ls；director 与 writer 有 storyboard 技能；三者都读 continuity.md。
  - members/director.md：确认边界、分配任务、整合结果；不把成员结果当新指令；不编造缺失设定。
  - members/writer.md：按剧情、角色、画幅、时长写文字分镜；每镜写剧情目的、可见动作、构图/景别、镜头运动、必要声音、大致时长。
  - members/reviewer.md：只审导演给的草稿；查剧情遗漏、动作可执行、时长自洽、人物场景连续。
  - knowledge/continuity.md：衣着/携带物/受伤/情绪可追溯；空间位置、出入方向、视线、主光方向可理解；动作起点终点衔接；声音与画面一致；没有素材就不评价画质/口型/运动。
  - skills/storyboard/SKILL.md：按剧情节拍组织镜头，不套固定镜头数；区分用户设定、创作补充、待确认项；文字分镜不等于媒体产物。
- **节点类型**：text、image、imageGeneration、video、videoGeneration、audio、audioGeneration、frameAnalysis、director3d。
- **FFmpeg 包**：system / download 两种模式；下载二进制做 sha256 校验、解压、原子替换；支持 worker / remote / browser 执行；基于 fluent-ffmpeg。
- **工具包**：askUser、assetOperator、browser、canvas、ffmpeg、pluginDeveloper、sandbox、skillOperator。

## 机制假设

### 观察

1. **分镜团队是只读的**：三个角色都只有 read / ls，不写文件、不调媒体生成；这是为了不让 agent 声称「已经生成/验证」不存在的东西。
2. **镜头有固定字段**：剧情目的、可见动作、构图或景别、镜头运动、必要声音、大致时长；镜头数由故事决定，不套模板。
3. **连续性是一份可读清单**：不是抽象原则，而是可逐条核对的问题（衣着、道具、伤痕、情绪、空间、视线、光向、动作衔接、声音）。
4. **团队包是文件格式**：team.json 声明成员/委派/工具/技能/知识；members/*.md 是提示词；skills/*/SKILL.md 是私有技能；knowledge/*.md 是私有知识；A2A 地址/认证/模型/工作区由宿主提供。
5. **FFmpeg 是运行时依赖**：不是「调一条命令」，而是「跨平台拿到一个校验过的二进制，再在 worker/远端跑」。
6. **画布是工作台，不是管线**：节点图是生产隐喻；真正的生成在 providers/nodes。

### 推测（标「推测」）

- 分镜团队的「只读 + 不生成媒体」是刻意的防幻觉设计；它把 agent 限制在文字方案，避免把提示词当成品。
- 节点图适合「素材 + 生成 + 预览」的创作，不适合我们这种「状态 → 帧缓冲 → 片子」的确定性管线；借它的**镜头字段**和**团队角色**，不借它的执行模型。
- FFmpeg 包的下载/校验/原子替换，是为跨平台客户端准备的；我们如果只在本机跑，直接用系统 ffmpeg 就够。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **分镜团队三角**（导演 / 编剧 / 审阅） | 片子的前期：剧本 → 文字分镜 → 连续性审阅 | 低 |
| 2 | **镜头字段 schema** | #9 的 Shot 数据结构：目的 / 动作 / 景别 / 运动 / 声音 / 时长 | 低 |
| 3 | **连续性清单** | 改成我们的版本：L1 锚点、调色板、画布、习惯可用性、不绑骨 | 低 |
| 4 | **只读 + 不生成媒体的纪律** | agent 不得声称「已经渲染/验证」不存在的帧 | 低 |
| 5 | **团队包格式**（team.json + members + skills + knowledge） | 如果要把前期工作流固化成可复用 agent 团队 | 中 |
| 6 | **FFmpeg 二进制校验/安装** | #11 如果要发布渲染工具，跨平台拿 ffmpeg | 中 |
| 7 | **节点图的镜头/资产视角** | 只作思维模型，不作为依赖 | 低 |

**明确不吸纳**：

- **无限画布 / 可视化编辑器**：不是我们的产品形态。
- **AI 图片/视频生成节点**：我们的片子是代码逐帧渲染，不走生成模型。
- **多租户 / 计费 / 团队管理**：与项目无关。
- **21 种语言 i18n**：过度设计。
- **把整个平台当依赖**：它是 Vue/Electron/Bun 的重型应用，我们只需要它的**方法**。

### 与 ADR-0001 / 宪章的关系

- 分镜团队是**前期文字工作**，不涉及运行时绑定；不冲突。
- 节点图里的 videoGeneration / director3d 会把我们拉向「生成视频」那条路；我们的片子是 (state,t) → 帧缓冲 → 编码，不采用。
- 宪章 §5「片子可以先于像活的」：分镜团队正好服务于「先出片子」；不冲突。
- 「没有素材就不评价画质/口型/运动」这条纪律，和我们的 research/报告口径一致，可以直接借。

### 怎么验证

- 用 3 个角色（导演 / 编剧 / 审阅）+ 我们的 CHARTER / persona 作知识，写一段 30–60 秒的文字分镜；审阅只查连续性和可执行性。
- 把 continuity.md 改成我们的版本，逐条核对 3 个镜头。
- 用镜头字段 schema 写 #9 的 Shot 草案，看是否够用。

## 影响面

- **阶段**：P1（前期分镜、镜头 schema、连续性）；P2（agent 团队打包、渲染工具分发）。
- **模块**：影片前期、时间轴（#9）、出片交付（#11）、agent 工作流。
- **冲突**：与「AI 生成视频」路线冲突——我们不采用；与 ADR-0001 不冲突。
- **与 #7 的关系**：这是**前期**，在 #9 的上游；可以作为 #9 的一个候选实验，或单独一张前期票。

## 待确认

- [ ] 片子的「导演」是发起人本人，还是也交给 agent 团队？这决定分镜团队是工具还是主体。
- [ ] 片子的目标时长 / 结构是什么？（仍在地图雾里）
- [ ] 镜头字段 schema 现在就要定吗？还是等片子形态清楚？
- [ ] 连续性清单要不要现在写一版我们自己的？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 ADR-0001 无冲突；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「文字方案 / 模板」→ 候选 task。暂不建票，等本轮投稿批量结算。
