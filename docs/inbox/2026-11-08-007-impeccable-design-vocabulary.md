---
id: 2026-11-08-007
title: Agent 设计词汇表 Impeccable：PRODUCT/DESIGN + 确定性检测
captured: 2026-11-08T13:59+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/inbox/2026-11-08-006-toonflow-storyboard-team.md", "docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/CHARTER.md"]
---

## 原始材料

> https://github.com/pbakaus/impeccable
>
> 发起人原话（2026-11-08）：「继续下一个仓库。」
>
> 仓库自述：The design vocabulary for your coding agent. Steer with polish and bolder, review with critique and audit, catch AI slop before it ships.

## 我看到的是什么

- **规模**：105,689 star / 6,280 fork；2025-11-16 建仓，最后 push 2026-11-08（今天）；104 MB、4,469 个文件；Rust 引擎 + JS/TS；**Apache-2.0**。
- **形态**：一个 agent skill + 一个自包含检测引擎 + 浏览器扩展 + CLI；支持 20 多个 harness，**明确包含 DeepSeek Harness**（仓库里有 .dsh/skills/impeccable）。
- **24 个命令**：bolder、quieter、distill、colorize、typeset、layout、animate、delight、overdrive；critique、audit；polish、harden、clarify、adapt、optimize、onboard；live、generate；shape、init、document、extract。
- **两种上下文文件**：PRODUCT.md（产品事实：平台、用户、目的、定位、运行语境、能力与约束、品牌承诺、证据、原则、无障碍）与 DESIGN.md（视觉系统：tokens、颜色、字体、层级、组件、Do/Do Not）。
- **四种模式**：Persuade（说服）、Operate（完成任务）、Read（理解）、Experience（沉浸）。设计野心按模式缩放。
- **critique 协议**：A 设计评审 + B 确定性检测，两者必须隔离（优先两个子 agent），再综合；十项 Nielsen 启发式 0–4 打分；认知负荷、情绪旅程；问题按 P0–P3 排序；如果降级为单上下文，报告第一行必须写 DEGRADED。
- **craft floor**：对比度、深度、间距、字号、动效、状态、浏览器表面、文案、覆盖度；另有一张「拒绝」清单（同尺寸卡片网格、hero 大数字、渐变文字、玻璃拟态、发光、emoji 当图标……）。
- **确定性检测**：62 条规则，不需要 LLM、不需要 API key；规则有 id、severity、忽略配置；支持 JSON 输出、GitHub Actions 注解。
- **「你没画的那部分」**：文本选择、光标、滚动条、焦点环、下划线偏移、表格数字——这些浏览器默认值不属于任何设计系统，要按调色板主题化；这是「页面是被建造的而不是拼装的」最便宜信号。
- **过程纪律**：不要在设计任务里顺手修 drift；DEGRADED 必须显式报；brief 优先于个人口味。

## 机制假设

### 观察

1. **上下文先行**：每个命令都读 PRODUCT.md 与 DESIGN.md；没有产品事实就不做设计判断。
2. **模式决定尺度**：Operate 与 Read 要克制，Persuade 与 Experience 才全力表达；同一产品不同页面可以不同模式。
3. **词汇代替形容词**：「make it pop」不如「bolder the pricing cards」；每个动词有独立 playbook。
4. **评审要隔离**：设计判断与确定性检测不能互相锚定；先各自完成，再综合。
5. **地板与方向分离**：craft floor 只管机械质量，不替你选方向；方向由 brief 与 committed world 决定。
6. **检测器是规则包**：规则 id、severity、忽略、JSON、CI；可移植到别的介质。
7. **表面即设计**：你没画的光标/选择/滚动条，也在传达你的设计系统。

### 推测（标「推测」）

- 这个产品真正的护城河是**词汇 + 评审协议**，62 条 web 规则只是入口；规则会过时，方法不会。
- 「你没画的那部分」这条对 TUI 比对 web 更成立：终端字体、光标、选择、回滚、缩放、响铃，全是用户会看到但你没画的东西。
- 它的「拒绝」清单里，有些是通用 AI slop（渐变文字、发光、emoji 图标），有些是 web 专属（卡片网格）；对我们的胶片审美，前者可借，后者不适用。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **PRODUCT.md / DESIGN.md 两件套** | 给项目补一份视觉系统文档：调色板、字符格、字体、动效、Do/Do Not | 低 |
| 2 | **四种模式透镜** | TUI = Operate + Experience；片子 = Experience / Persuade；文档 = Read | 低 |
| 3 | **方向词汇**（bolder / quieter / distill / typeset / layout / animate / delight） | 发起人用词直接指向一种画面动作；agent 有对应 playbook | 低 |
| 4 | **critique 协议**（A 设计评审 + B 确定性检测，隔离后综合，P0–P3） | 片子和 TUI 的评审流程 | 中 |
| 5 | **craft floor 的 TUI 版** | 对比度、字符格节奏、字号、动效、状态、文案、覆盖度 | 中 |
| 6 | **「你没画的那部分」** | 终端字体、光标、选择、回滚、缩放、响铃的显式设计 | 低 |
| 7 | **确定性检测器的架构**（规则 id / severity / 忽略 / JSON） | 做一个 TUI / 片子的 linter：可读性、安全区、调色板、动效时长 | 中 |
| 8 | **过程纪律**（DEGRADED 必报、不顺手修 drift、brief 优先） | 写进我们的 agent 工作流 | 低 |

**明确不吸纳**：

- **62 条 web 规则**：overused font、紫色渐变、卡片网格、玻璃拟态——不是我们的介质。
- **live 模式 / Chrome 扩展 / web hook**：我们不做网页。
- **把整个 skill 装进仓库**：104 MB、web 导向；最多装在全局，等有网页产物时再用。
- **它的具体审美**（Neo Kinpaku 金漆）：不是我们的调色板。
- **Rust 引擎当依赖**：我们只需要规则包的思想。

### 与 ADR-0001 / 宪章的关系

- 不冲突：这是设计方法，不是动画管线。
- 它的「拒绝」清单（渐变文字、发光、玻璃拟态）和我们的反 generic 立场一致；但 glitch 美学可能合法地使用一些效果——brief 优先。
- 宪章 §4（真彩 + 半块）与 §3（帧缓冲）其实就是我们的 craft floor；这个 skill 提供了把它们编码成检查项的方法。

### 怎么验证

- 写一页 TUI 版 DESIGN.md（调色板、字符格、字体、动效、Do/Do Not），拿一个静帧跑一次 critique。
- 把 critique 协议套到一场戏：A 叙事/视觉评审、B 技术检测，隔离后综合出 P0–P3。
- 写 5 条确定性规则（对比度、最小细节尺寸、安全区、动效时长、调色板数量），在一张样帧上跑。
- 如果以后做网页产物，再装它的 skill 跑一次真实 critique。

## 影响面

- **阶段**：P1（设计系统文档、评审协议、TUI/片子 linter）；P2（网页产物、skill 打包）。
- **模块**：渲染（#8）、时间轴（#9）、视觉评审、agent 工作流。
- **冲突**：与 ADR-0001 无冲突；与具体审美取向可能有差异，按 brief 处理。

## 待确认

- [ ] 现在要不要写一版 DESIGN.md？它是 P1 的视觉契约，但也是决定。
- [ ] 要不要做 TUI/片子的确定性 linter？它可能比评审更早落地。
- [ ] 片子的模式是 Experience 还是 Persuade？这决定画面野心。
- [ ] 要不要把 skill 装在全局，等有网页产物时用？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 ADR-0001 无冲突；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「文档 / 评审流程 / linter」→ 候选 task + prototype。暂不建票，等本轮投稿批量结算。
