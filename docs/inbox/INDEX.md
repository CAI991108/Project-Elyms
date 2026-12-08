# 投稿索引

> 2026-11-08 结算：[SETTLEMENT-2026-11-08.md](SETTLEMENT-2026-11-08.md) · 2026-11-09 增量：[SETTLEMENT-2026-11-09.md](SETTLEMENT-2026-11-09.md) · 2026-11-13 增量：[SETTLEMENT-2026-11-13.md](SETTLEMENT-2026-11-13.md) · 次日入口：[docs/NEXT.md](../NEXT.md) · [2026-12-08 结算](SETTLEMENT-2026-12-08.md)

| ID | 标题 | 日期 | 来源 | 阶段 | 状态 | 落点 |
| --- | --- | --- | --- | --- | --- | --- |
| [2026-11-21-038](2026-11-21-038-elyms-fan-video-screenshots.md) | 二创视频里的 Elyms 视觉母题（11 张） | 2026-11-21 | 截图 | P2 | parked | 11 张截图；`public: false`；阶段二开工时先蒸馏再转票 |
| [2026-11-09-037](2026-11-09-037-render-ladder-not-terminal.md) | 渲染阶梯不止终端：产品才是目的 | 2026-11-09 | 对话 | P1 | decided | [ADR-0003](../adr/0003-engine-and-instance-split.md)（已接受）+ [handoff](../handoff/2026-11-09-engine-repo.md) |
| [2026-11-09-036](2026-11-09-036-terminal-product-or-surface.md) | 终端是 Elyms 的一个「面」，还是一个产品 | 2026-11-09 | 对话 | P1 | decided | **改判**：ADR-0002 Superseded → ADR-0003 分仓 |
| [2026-11-09-035](2026-11-09-035-terminal-multi-render.md) | 终端里的「多元渲染」其实是三条轴 | 2026-11-09 | 对话 | P1 | decided | P1 适配器；**§4 L0 提案已撤销**；终端选品见 037 |
| [2026-11-09-034](2026-11-09-034-two-machine-boundary.md) | 双机分工：Windows 出资产，Arch 出帧 | 2026-11-09 | 对话 | P1 | decided | `tools/contract.py` v2.0 + `tools/sync_check.py` 双仓检查（2026-12-08 加固） |
| [2026-11-09-033](2026-11-09-033-ely-terminal-office-prior-art.md) | ELYTerminal / ElyOffice：借片子管线与验收，不借 GPUI 与 Bone rig | 2026-11-09 | 链接 | P1 | decided | #23 已结；研究结论落 `research/`，借管线不借 GPUI / Bone rig |
| [2026-11-08-032](2026-11-08-032-video-to-habit-assets.md) | 录屏 → 分层 → 待制作动画资产：能做到哪一步，哪一步不该做 | 2026-11-08 | 对话 | P1 | decided | #20 原型：取结构不取像素，已在 shot 资产流程实践 |
| [2026-11-08-031](2026-11-08-031-nte-client-unpack-feasibility.md) | 解包本机《异环》客户端 —— 能做，但值得取的只有清单与文本 | 2026-11-08 | 对话 | P1 | decided | #19 已结：产出 A 交付（`research/2026-11-09-elyms-asset-inventory.md`）；B 改道 #21；A 不做；C 自己录屏 |
| [2026-11-08-030](2026-11-08-030-airi-living-character-architecture.md) | AIRI：活着的角色的架构 —— core / stage / memory / audio | 2026-11-08 | 链接 | P3 | parked | 角色架构候选 |
| [2026-11-08-029](2026-11-08-029-cua-computer-use-sandbox.md) | Cua：computer-use 沙箱与驱动 —— 动作层参考 | 2026-11-08 | 链接 | P3 | parked | 动作层 / 安全参考 |
| [2026-11-08-028](2026-11-08-028-playcanvas-3d-engine.md) | PlayCanvas：WebGL/WebGPU 3D 引擎 —— 与我们的介质不匹配 | 2026-11-08 | 链接 | undecided | rejected | 同上；阶段一已验证不需要 3D 引擎 |
| [2026-11-08-027](2026-11-08-027-cognee-knowledge-graph-memory.md) | Cognee：知识图谱记忆 —— 关系层，不是遗忘层 | 2026-11-08 | 链接 | P3 | parked | 关系层候选 |
| [2026-11-08-026](2026-11-08-026-ui-ux-pro-max-design-system.md) | UI UX Pro Max：设计系统生成器与反模式清单 | 2026-11-08 | 链接 | P2 | parked | P1 清单 / P2 web 设计工具 |
| [2026-11-08-025](2026-11-08-025-remotion-react-video.md) | Remotion：React 版代码出片 —— 成熟，但许可分档 | 2026-11-08 | 链接 | P2 | parked | 宣传片备选，TUI 不用 |
| [2026-11-08-024](2026-11-08-024-voicebox-local-voice-studio.md) | Voicebox：MIT 的本地 voice studio，Qwen VoiceDesign 可做自建音色 | 2026-11-08 | 链接 | P2 | parked | 阶段一音色已定，voice studio 留后续 |
| [2026-11-08-023](2026-11-08-023-page-agent-textual-dom.md) | Page Agent：文本化 DOM 的页内 GUI agent | 2026-11-08 | 链接 | P3 | parked | 动作层 / 状态表示候选 |
| [2026-11-08-022](2026-11-08-022-mempalace-verbatim-memory.md) | MemPalace：逐字存储 + 范围化检索的记忆宫殿 | 2026-11-08 | 链接 | P3 | parked | L1-5 召回层候选 |
| [2026-11-08-021](2026-11-08-021-voxcpm2-upstream-voice-design.md) | VoxCPM2：自建音色的上游 —— voice design + Apache-2.0 | 2026-11-08 | 链接 | P2 | parked | 自建音色上游候选，留后续 |
| [2026-11-08-020](2026-11-08-020-pixelle-video-short-video-engine.md) | Pixelle-Video：AI 短视频引擎 —— 与我们的介质不匹配 | 2026-11-08 | 链接 | undecided | rejected | 与介质（代码逐帧 TUI）不匹配 |
| [2026-11-08-019](2026-11-08-019-everos-markdown-memory.md) | EverOS：Markdown 原生的可移植记忆层 | 2026-11-08 | 链接 | P3 | parked | L1-5 机制候选 / DSH 可试 |
| [2026-11-08-018](2026-11-08-018-hyperframes-html-to-video-contract.md) | HyperFrames：HTML → 确定性视频的渲染契约 | 2026-11-08 | 链接 | P2 | parked | 宣传片 / Frame.md 候选 |
| [2026-11-08-017](2026-11-08-017-openmontage-production-governance.md) | OpenMontage：生产治理 —— 质量门、决策审计、预算控制 | 2026-11-08 | 链接 | P2 | parked | 阶段一未采用框架，自动化时再议 |
| [2026-11-08-016](2026-11-08-016-img2threejs-quality-gates.md) | img2threejs：参考图 → 代码模型的质量门工作流 | 2026-11-08 | 链接 | P2 | parked | 工作流模式已实践，候选留 P2 |
| [2026-11-08-015](2026-11-08-015-cactus-on-device-multimodal.md) | Cactus：端侧 agentic / voice / vision 运行时 | 2026-11-08 | 链接 | P3 | parked | 感官层候选 |
| [2026-11-08-014](2026-11-08-014-gods-eye-view-geospatial-osint.md) | God's Eye View：地理空间 OSINT 可视化 —— 视觉参考，不是管线 | 2026-11-08 | 链接 | P2 | parked | 视觉参考，非管线 |
| [2026-11-08-013](2026-11-08-013-voicestudio-local-tts.md) | VoiceStudio：本地 TTS 与 voice design —— 自建音色的可行路径 | 2026-11-08 | 链接 | P2 | parked | voice design 可行路径，留后续 |
| [2026-11-08-012](2026-11-08-012-dioxus-cross-platform-shell.md) | Dioxus：跨平台壳候选，不是 TUI 框架 | 2026-11-08 | 链接 | P2 | parked | 壳候选 |
| [2026-11-08-011](2026-11-08-011-hindsight-agent-memory.md) | Hindsight：agent 记忆 —— 遗忘是降权，不是删除 | 2026-11-08 | 链接 | P2 | parked | 记忆层未开工 |
| [2026-11-08-010](2026-11-08-010-video-use-readable-timeline.md) | video-use：让 agent 读时间线，而不是看视频 | 2026-11-08 | 链接 | P1 | decided | 逐帧 MAE 验收已用（[RELEASE](../film/RELEASE-2026-11-23.md)） |
| [2026-11-08-009](2026-11-08-009-shaders-webgpu-components.md) | WebGPU 特效组件库 Shaders：图层模型与特效词表 | 2026-11-08 | 链接 | P2 | parked | 网页面候选 |
| [2026-11-08-008](2026-11-08-008-rea-reverse-engineering-boundary.md) | REA 逆向工程 MCP：证据契约与使用边界 | 2026-11-08 | 链接 | undecided | decided | 结论即「不做资源提取」，保持 |
| [2026-11-08-007](2026-11-08-007-impeccable-design-vocabulary.md) | Agent 设计词汇表 Impeccable：PRODUCT/DESIGN + 确定性检测 | 2026-11-08 | 链接 | P2 | parked | 依赖 web / UI |
| [2026-11-08-006](2026-11-08-006-toonflow-storyboard-team.md) | AI 短剧平台 Toonflow：分镜团队、镜头 schema 与连续性 | 2026-11-08 | 链接 | P1 | decided | 分镜段卡结构已实践：`docs/film/shots/` |
| [2026-11-08-005](2026-11-08-005-pose-gallery-reference-workbench.md) | 姿势/服装/人像参考库 + 合成工作台（ai-pose-gallery-zh） | 2026-11-08 | 链接 | P1 | decided | c02 pose 全套已用于 shot 渲染 |
| [2026-11-08-004](2026-11-08-004-see-through-layer-decomposition.md) | 单图分层：一张插画拆成 23 层（See-through） | 2026-11-08 | 链接 | P2 | parked | 片子是代码渲染，未用到分层 |
| [2026-11-08-003](2026-11-08-003-code-rendered-tui-pv.md) | 代码逐帧渲染的 TUI PV：纯时间函数 + 分段镜头 + 占位资产 | 2026-11-08 | 链接 | P1 | decided | Shot 1–6 已交付（[010 §分镜表](../spec/010-film.md)） |
| [2026-11-07-002](2026-11-07-002-no-rigging-habit-momentum.md) | 不做绑骨，用动作习惯库 + 动量采样 | 2026-11-07 | 对话 | P1 | decided | `ADR-0001` + 地图票 #5 |
| [2026-11-07-001](2026-11-07-001-elyms-original-quotes.md) | 曳尔沐的三句原话 | 2026-11-07 | 对话 | P1 | decided | `persona/L0-1`、`persona/L1-3`、`persona/L1-5` |

> 状态：`raw`（刚收）→ `distilled`（拆过）→ `ticketed` / `foggy` / `decided` / `parked` / `rejected`（已分流）。
> 2026-12-08 阶段一收口后已批量结算，表内「状态 / 落点」为最终去向；依据见 [SETTLEMENT-2026-12-08.md](SETTLEMENT-2026-12-08.md)。
> 新条目加在表格最上面，保持倒序。
