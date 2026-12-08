# 投稿结算 · 2026-12-08（阶段一收口后）

> 增量结算，接在 [SETTLEMENT-2026-11-09.md](SETTLEMENT-2026-11-09.md) 之后。
> 判据：[ROUTING.md](ROUTING.md) 五问 + 阶段一（2026-12-01 收口）与片子发布（2026-11-23）的实际交付事实。
> **本表由 agent 初判**；`decided` 类在 PR review 时由发起人一次点头确认（对应 ROUTING「发起人确认后写入」）。
> 逐条原话与证据仍在各投稿文件里，本表只记去向。

## 为什么现在结算

- 阶段一已收口：PR #50–#53 合入、片子已发布（`BV157yHzjE1h`）、#17 等规格票关闭。
- INDEX 里 12 条 P1 投稿仍停在 `distilled / 待结算`，但它们的「现在不做」窗口已经关闭——
  要么已被阶段一实践吸收（`decided`），要么明确属于后续阶段（`parked`）。
- 不结算的代价：下次开工要重新读 38 条才能判断哪些已过时，等于把同一份工作重复付一遍。

## 判定口径

- **decided**：阶段一已在代码 / 片子 / 文档里落地，投稿的结论就是现状。
- **parked**：方向仍成立但依赖后续阶段（P2 桌面壳 / 合成器，P3 声音 / 感知 / 多模态），阶段一不入库。
- **rejected**：已判断不做，写一行理由。
- 阶段字段随判到更新。

## 批量分流

| ID | 标题（简） | 原状态 | 判到 | 落点 / 依据 |
| --- | --- | --- | --- | --- |
| 037 | 渲染阶梯不止终端 | ticketed | decided | [ADR-0003](../adr/0003-engine-and-instance-split.md) 已接受 + [handoff](../handoff/2026-11-09-engine-repo.md) |
| 036 | 终端是面还是产品 | ticketed | decided | ADR-0002 Superseded → ADR-0003 分仓 |
| 035 | 终端里的多元渲染三条轴 | ticketed | decided | P1 适配器；§4 L0 提案已撤销 |
| 033 | ELYTerminal / ElyOffice 先例 | ticketed | decided | #23 已结；研究结论已落 `research/`，借管线不借 GPUI / Bone rig |
| 032 | 录屏 → 分层 → 资产 | ticketed | decided | #20 原型：取结构不取像素，已在 shot 资产流程实践 |
| 034 | 双机分工 | distilled | decided | `tools/contract.py` 契约 v2.0 + `tools/sync_check.py` 双仓检查（2026-12-08 加固） |
| 002 | 不做绑骨，用动作习惯库 | ticketed | decided | ADR-0001 + 地图票 #5 |
| 001 | 曳尔沐三句原话 | decided | decided | persona/L0-1、L1-3、L1-5（不变） |
| 031 | NTE 客户端解包 | decided | decided | #19 已结（不变） |
| 010 | video-use 可读时间线 | distilled | decided | 逐帧 MAE 验收已用（[RELEASE](../film/RELEASE-2026-11-23.md)） |
| 006 | Toonflow 分镜团队 | distilled | decided | 分镜段卡结构已实践（`docs/film/shots/`） |
| 005 | 姿势 / 服装参考库 | distilled | decided | c02 pose 全套已用于 shot 渲染 |
| 003 | 代码逐帧渲染的 TUI PV | distilled | decided | Shot 1–6 已交付（[010 §分镜表](../spec/010-film.md)） |
| 008 | REA 逆向边界 | distilled | decided | 结论即「不做资源提取」，保持 |
| 024 | Voicebox 本地 voice studio | distilled | parked P2 | 阶段一音色已定；voice studio 留后续 |
| 021 | VoxCPM2 自建音色上游 | distilled | parked P2 | 同上 |
| 013 | VoiceStudio 本地 TTS | distilled | parked P2 | 同上 |
| 017 | OpenMontage 生产治理 | distilled | parked P2 | 阶段一未采用框架；P2 自动化时再议 |
| 011 | Hindsight 记忆 | distilled | parked P2 | 记忆层未开工 |
| 007 | Impeccable 设计词汇 | distilled | parked P2 | 依赖 web / UI |
| 004 | See-through 单图分层 | distilled | parked P2 | 片子是代码渲染，未用到分层 |
| 026 | UI UX Pro Max | distilled | parked P2 | 不变 |
| 025 | Remotion | distilled | parked P2 | 宣传片备选，TUI 不用 |
| 018 | HyperFrames | distilled | parked P2 | 宣传片 / Frame.md 候选 |
| 016 | img2threejs 质量门 | distilled | parked P2 | 工作流模式已实践，候选留 P2 |
| 012 | Dioxus 壳 | distilled | parked P2 | 不变 |
| 009 | WebGPU 特效组件 | distilled | parked P2 | 不变 |
| 030 | AIRI 角色架构 | distilled | parked P3 | 不变 |
| 029 | Cua computer-use | distilled | parked P3 | 不变 |
| 027 | Cognee 知识图谱 | distilled | parked P3 | 不变 |
| 023 | Page Agent | distilled | parked P3 | 不变 |
| 022 | MemPalace | distilled | parked P3 | 不变 |
| 019 | EverOS 记忆 | distilled | parked P3 | 不变 |
| 015 | Cactus 端侧多模态 | distilled | parked P3 | 不变 |
| 014 | God's Eye 地理可视化 | distilled | parked P2 | 视觉参考，非管线 |
| 020 | Pixelle-Video | distilled | rejected | 与介质（代码逐帧 TUI）不匹配 |
| 028 | PlayCanvas 3D | distilled | rejected | 同上；阶段一已验证不需要 3D 引擎 |
| 038 | 二创视频里的视觉母题 | raw | parked P2 | 11 张截图；`public: false`；阶段二开工时先蒸馏再转票 |

## 统计

- decided：14 · parked：22 · rejected：2 · raw / ticketed / distilled：0
- 需要发起人点头：上表 14 条 `decided`（本 PR approve 即确认）。

## 后续

- 阶段二 / 引擎轨道开工时：捞 `parked P2`（含 038）批量转票；#47 已列出 8 条引擎未决。
- P3 条目等阶段三开工再处理，不在本表动作。
