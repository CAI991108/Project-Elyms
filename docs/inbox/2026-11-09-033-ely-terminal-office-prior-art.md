---
id: 2026-11-09-033
title: ELYTerminal / ElyOffice：借片子管线与验收，不借 GPUI 与 Bone rig
captured: 2026-11-09T01:15+08:00
source: 链接
phase: P1
status: ticketed
related: ["docs/research/2026-11-09-ely-terminal-office-prior-art.md", "docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/inbox/2026-11-08-010-video-use-readable-timeline.md", "docs/inbox/2026-11-08-018-hyperframes-html-to-video-contract.md", "docs/inbox/2026-11-08-032-video-to-habit-assets.md", "docs/adr/0001-no-skeleton-habit-bank.md"]
---

## 原始材料

> https://github.com/ELY-Open-Source/ELYTerminal
> https://github.com/ELY-Open-Source/ElyOffice
>
> 发起人原话（2026-11-09 01:01）：「按照项目的投稿和调研的约定，看看……有没有管线或者流程或者技术栈上值得本仓库借鉴的。」
>
> 固定快照：ELYTerminal `fdca49a`（0.2.3，2026-11-06 push）；ElyOffice `dc32744`（0.1.15，2026-11-07 push）。只读公开仓库，没有运行它们的构建或测试。

## 我看到的是什么

| 事实 | 说明 |
| --- | --- |
| 两者都是 Rust + GPUI 桌面应用 | ELYTerminal 是跨平台终端模拟器；ElyOffice 是八个离线 Office 应用。都不是 TUI 框架，也都不是片子工具。 |
| ElyOffice 有一条独立的发布片管线 | `site/video/`：`STORYBOARD.md`（112 BPM、42 小节、90 秒、切点全在拍上）、`edit/plan.json`（拍点 ↔ 源片秒数的机器 EDL）、`record/`（脚本化真录屏 + 关键时刻打点）、`edit/check.sh`（按切点帧抽帧 + contact sheet）、`scenes/verify.mjs`（转场语义断言）。 |
| 15 秒竖版用 HyperFrames | `site/video/bilibili-15s/` 是独立 HyperFrames 工程，钉 `hyperframes@0.8.186`；与 90 秒主片不是同一条渲染路径。 |
| ELYTerminal 的渲染分了四层 | `frame.rs`（`Frame{rows, cursor}`）→ `ink.rs`（调色板解析）→ `paint.rs`（绘制）→ `boxes.rs`（U+2500–259F / 块元素当几何画，重叠切掉）。 |
| `src/pet/` 是一个「活角色」实现 | `Bone` 枚举 + SVG mask 图层 + 每层矩阵 + `look/curves.rs` 连续缓动；`Mood → Act` 是离散映射。 |
| 两家的验收都很硬 | ELYTerminal `tasks/acceptance.md` 逐行对照 PRD，状态只有 Pass/Partial/Open；ElyOffice 再加 `docs/acceptance.md`、生成式 `docs/test-map.md`、PR CI 校验。 |

## 机制假设

### 观察一：真正能借的「片子管线」只有 ElyOffice 的 `site/video/`

- **人读分镜 + 机器 EDL** 是同一套时间网格的两份表示：`STORYBOARD.md` 负责人读，`plan.json` 负责机器执行；`anchors` 的第一个数是**拍偏移**，不是帧号。
- **切点验收**不是随机抽帧，而是按切点边界帧号表抽帧、每 12 张拼 contact sheet；`scenes/verify.mjs` 再断言「转场帧上六块屏不跳、每屏只放自己那条录屏、淡出后才消失」。
- **录屏脚本**（新 `HOME` + 预写确定性 settings + `wait_log` + AX 取名求坐标 + `mark` 记片内秒数 + start/middle/end 三帧）是 macOS 专属，不能直接搬；但「录屏 + 打点 + 抽帧」的形状可搬到 #20。

**判断**：借「分镜/EDL/切点抽检」三件套，不借 HyperFrames 渲染器。HyperFrames 是浏览器渲染，拿它画正片会形成第二渲染路径，违反 §3；只适合 P2 的独立宣传片/社交切片。

### 观察二：验收矩阵可借形，不可借体

ELYTerminal 的 `tasks/acceptance.md` 把 PRD 每一行映射到任务号、证据、`Pass/Partial/Open`；ElyOffice 的 `docs/acceptance.md` 是同一形状的审计表，`docs/test-map.md` 则由脚本生成并在 PR CI 里 `git diff --exit-code` 防漂移。

**判断**：#14/#15 只缺一张「哪条还没证据」的表。做 10–20 行的一镜一表，不要抄 109 KB 的总表。每行的「证据」必须指向具体命令、文件或帧号；没有证据就写 `Open`。

### 观察三：Frame / Ink / Paint 分层与半块几何化

`frame.rs` 把终端状态收成 `Frame{rows, cursor}`，`paint.rs` 只负责画，`ink.rs` 只负责解析颜色；`boxes.rs` 把制表符、块元素、powerline 当矩形/多边形画，并把重叠切掉，保证每个像素只上一次色。

**判断**：Project 不需要终端模拟器，但可以把 `(state, t) → Frame(cells, styles)` 与 `Frame → 半块/成片像素` 分成两层；成片渲染器可先把 U+2580/2584/2588 当精确矩形画，避免字体接缝。TUI 运行时做不到（终端字体不受控），只用在成片适配器。

### 观察四：`src/pet/` 是边界案例，不是方案

`rig.rs` 用 `Bone`（Body/Head/Lid/Iris/…）+ 每层矩阵 + pivot；`look/curves.rs` 用正弦呼吸、`smooth`/`overshoot`/`wiggle` 做连续缓动。它确实「活」，但走的是**绑定 + 逐帧求解**，与 §2「不引入骨骼、绑定、混合树、物理或任何逐帧动画求解」正面冲突。

**当前口径**：#22 已关闭，采措辞 1（只澄清 §2 不约束**素材来源**）；ADR-0001 同日放宽「手写」为「可手写，也可由外部渲染提炼」，但第 1/3/4 条未动——不绑骨、不插值、运行时只采样播放；自动产出只是候选，进库要人确认 + 映射闸门。

**判断**：P1 不借 `Bone`/矩阵/连续缓动；最多把它当「外部渲染 → 候选姿态」的素材来源，而且现在不建议走这条路。可借的只有 `Mood → Act` 的离散映射与「不抢输入/不抢 alternate screen」的窗口纪律。

### 观察五：严格数据文件协议

`settings/store.rs`：缺文件→默认值；解析失败→报错并带字段路径；读失败→报错；保存前 `validate`；临时文件 + rename；唯一写者；读坏的文件永不覆盖。

**判断**：#20 的 `shots.json` 与习惯 manifest 直接借这条纪律，并补上 schema `version` 与显式迁移/拒绝。它和 #20 已有的「幂等跳过、绝不覆盖」是同一条。

### 可吸纳清单

| # | 机制 | 采纳 / 改造 / 不采纳 | 落到 |
| --- | --- | --- | --- |
| 1 | BPM 分镜 + 机器 EDL | 改造采纳 | #9 |
| 2 | 切点帧抽检 + contact sheet | 直接采纳 | #14 / #11 |
| 3 | 验收矩阵（Pass/Partial/Open） | 改造采纳 | #14 / #15 |
| 4 | Frame / Ink / Paint 分层 | 改造采纳 | #8 |
| 5 | 半块/块字符几何化 | 试点 | #8 |
| 6 | 严格解析 + 原子写 | 直接采纳 | #20 / #5 |
| 7 | 脚本化录屏 + 打点 | 改造后可选 | #20 |
| 8 | GPUI 桌面壳 / 终端引擎 | 不采纳（P2 参考） | P2 |
| 9 | `pet` 的 Bone/矩阵/缓动 | 不采纳 | —（#22 已澄清，仍撞 §2 运行时） |
| 10 | HyperFrames 正片渲染 | 不采纳（P2 宣传片另议） | — |

## 影响面

- **阶段**：P1（#8/#9/#14/#15/#20 的具体做法）；GPUI 壳、终端模拟器、HyperFrames 宣传片属 P2，**不建票**。
- **模块**：渲染 / 时间轴 / 交付验收 / 资产入库；不是人格、声音、分发。
- **冲突**：`pet` 的运行时 rig 撞 §2；HyperFrames 正片撞 §3；两者都已标为不借。其余建议不撞宪章。

## 待确认

- [ ] #17 的片子形态是否采用 BPM 网格；若采用，拍号/曲速由谁定？
- [ ] `-16 LUFS` 是 ElyOffice 的 B 站目标，Project 的发布平台是否同口径？需要实测。
- [ ] #20 的 `shots.json` 是否要 `schema version` + 迁移；如果只是原型，先拒绝未知字段即可。
- [ ] Windows 上的录屏自动化成本；先做「手动录 + 打点 + 抽帧」是否够用？
- [ ] `plan.json` 的字段不是公开 schema；我们只借「双表示」形状，不抄字段。

## 分流记录

- 2026-11-09：`raw` → `distilled`。Q1 不冲突（不借 pet/HyperFrames 正片）；Q2 不是决定；Q3 能成句；Q4 P1（管线/验收/渲染），P2 壳与宣传片 parked；Q5 需要外部事实 → `wayfinder:research` #23。
- 研究产物：`docs/research/2026-11-09-ely-terminal-office-prior-art.md`。调研已结，建议由 #8/#9/#14/#15/#20 各自吸收，不另开实现票。
