---
id: 2026-11-08-003
title: 代码逐帧渲染的 TUI PV：纯时间函数 + 分段镜头 + 占位资产
captured: 2026-11-08T13:09+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/CHARTER.md", "docs/adr/0001-no-skeleton-habit-bank.md", "docs/inbox/2026-11-07-002-no-rigging-habit-momentum.md"]
---

## 原始材料

> https://github.com/MisakaZentai/world-execute-me-dsh-pv
>
> 发起人原话（2026-11-08）：「接下来我会投稿一些想法或者代码仓库，让你去调研分析看看有没有对应的技术栈、或者工作流可以吸纳学习到我们这个项目中的，无论是当前的做视频阶段、还是后续更长远的阶段。」
>
> 仓库自述：Code-rendered TUI fan PV for Mili world.execute(me); with a DeepSeek Harness-style chat window. MIT code; CC BY-NC-SA 4.0 artwork.

## 我看到的是什么

只写仓库里确凿存在的东西（采样时间 2026-11-08 13:09，star 数会变）：

- **规模**：702 star / 64 fork；2026-09-29 建仓，最后 push 2026-10-06；Python 为主，约 3 万行（不含 vendor）；浅克隆 20 MB、1587 个文件。
- **成片**：211.9 秒，24 fps，1280×720，5086 帧；B 站 [BV1xCai6aE9g](https://www.bilibili.com/video/BV1xCai6aE9g/)。作者明确写了「重建版与原片的差异」和「验证范围」。
- **两侧画面**：右边是 PIL 逐字符画的 TUI 引擎（`tuikit.py` + `full/` + `continuity_full_v2/`）；左边是 DeepSeek Harness 网页前端，按帧生成静态 HTML，Playwright 无头 Chromium 截成 354×537 的 PNG，再合成。
- **管线**：`build.py` 五步 `check → lyrics → dancer → pages → render`；每步可单跑。
- **时间**：每帧是歌曲时间 t 的纯函数；逐词对齐来自 LRCLIB + Demucs / MMS_FA / Whisper；130 BPM 网格做过时钟校正。
- **渲染**：`ProcessPoolExecutor` 按 workers×2 分块，ffmpeg 管道吃 rawvideo；无损 `libx264rgb -qp 0` 母版，再按 BT.709 转交付版；4K 用 `flags=neighbor` 放大。
- **素材**：歌曲、歌词、原舞者帧、Windows 字体都不入库；替身工具生成同名同帧数的帧；`_standin.json` 记录哪些是替身，已有帧绝不覆盖。
- **许可**：代码 MIT；美术 CC BY-NC-SA 4.0；dsh 前端 MIT；字体 OFL；音乐/歌词不入库；NOTICE、ASSET_SOURCES、LICENSES 三件套齐全；AI 使用单独一节；Mili 指引要求 AI 内容标注。
- **验证口径**：4968 张截图 + 母版数值比对，人工抽看 8 个时刻；明确写「不等于逐帧视觉或音画验收」。
- **文档**：HOW_IT_WORKS、FONTS、60FPS_EXPORT、ASSET_SOURCES。60FPS 文档给出实测大小、编码参数、混淆因素和可复现命令。

## 机制假设

### 观察（代码里实际怎么做的）

1. **纯时间函数 + 分块**：`dsh_her.render` 把区间切成 `workers×2` 段，每段进程内从 t0 跑到 t1，`v2.frame(n)` 画帧，ffmpeg 从 stdin 收 rawvideo；`stills` 只出指定时刻的 PNG。
2. **固定五层**：`kit.py` 文档写明 scene → carriers → her → chrome/lyric → CRT post，每层职责和顺序固定。
3. **镜头注册**：`engine.py` 的 `add(start, end, fn, chapter=...)` 把镜头挂到时间轴；`v2.py` 用 section 模块协议（STUB / REPLACE / SPLIT / CUTS / HIDE_HER / OVERLAY / OWN）拼整片。
4. **切点系统**：`cuts.py` 的 `Cut` 拥有 T 附近窗口；载体（carriers）以 ink + alpha 跨切，不用截图；切换用 per-cell glyph switch，而不是整条 band wipe。
5. **素材替身**：`tools/placeholder_h3.py` 写同名、同帧数、同文件格式的替身帧；已有帧就跳过；`_standin.json` 只记录自己写的那些，`--force` 也不覆盖别人。
6. **许可分层**：代码 / 美术 / 前端 / 字体 / 音乐各自保留许可；ASSET_SOURCES 记录一手来源和核实范围；AI 使用单独一张表。
7. **出片口径**：无损母版 → BT.709 交付 → 4K 最近邻放大；60 fps 是母版之后的 `minterpolate` 后处理，不是重新渲染。
8. **字体策略**：Windows 系统字体不入库，用环境变量指路径；OFL 字体随仓库走。

### 推测（标「推测」）

- 把「镜头」当代码资产、按时间区间切模块，是为了让人和 agent 都能并行改一段而不碰整片；代价是全局可变状态和 monkey-patch 债。
- 用 HTML + Playwright 而不是重写聊天 UI，是为了复用 dsh 的真实 CSS；代价是浏览器依赖、字体/换行漂移，以及「第二套渲染路径」。
- `grok_rig.py` 名字里的 rig 是追踪器（feet / matte / trace），不是骨骼绑定；与 ADR-0001 不冲突。

### 对我们的启发：可吸纳清单

| # | 可吸纳 | 具体做法 | 用在哪 | 成本 |
| --- | --- | --- | --- | --- |
| 1 | 纯时间函数 + 帧哈希 | `frame(t)` 不读时钟、不掷骰；同一 t 两次渲染哈希一致 | P1 片子 | 低 |
| 2 | 固定层序 | scene → carriers → her → chrome → post，写进帧缓冲契约 | P1 片子；P2 合成器 | 中 |
| 3 | 分段镜头注册 | 每段一个模块，`add(start, end, fn)`；按时间区间并行 | P1 片子 | 中 |
| 4 | cuts / carriers | 切点窗口、载体跨切、per-cell glyph switch | P1 片子的 glitch 转场 | 中高 |
| 5 | 静帧 / 区间 / 占位预览 | `--stills`、`--range`、单图 PLACEHOLDER 跑编排 | P1 工作流 | 低 |
| 6 | 分块并行 + master/delivery | 无损母版、BT.709 交付、4K 最近邻 | P1 出片 | 低 |
| 7 | 60 fps 插帧 | `minterpolate` 后处理，保留 24 fps 源 | P1 可选 | 低 |
| 8 | 歌曲指纹 + 逐词/逐拍 | sha256 校验音源；beat grid 校正；word timing | P1 若有音乐/配音 | 中 |
| 9 | 占位资产同名同帧数 | `_standin.json`；已有则跳过；绝不覆盖 | P1 资产；宪章 §6 | 低中 |
| 10 | 许可分层 + NOTICE + ASSET_SOURCES + AI 表 | 代码/美术/字体/音乐分开；一手来源；AI 标注 | P1 治理 | 低 |
| 11 | 半块亮度 + 网格 + 字形描边 | `halfblock_lum`、`grid_mask`、`glyph_grid` 的边缘笔画 | P1 渲染 | 中 |
| 12 | 语义调色板 + 变体 | UI/ME/ERR/ANOM；`TUI_PALETTE` 三套 | P1 渲染 | 低 |
| 13 | CRT 后处理 | trail / bloom / scanlines / vignette；字幕带避让 | P1 片子 | 低 |
| 14 | HTML + Playwright UI 层 | 复用真实 CSS 截帧，当素材层用 | P1 可选 | 高 |

**明确不吸纳**：

- **monkey-patch 补丁层**：`dsh_patch_*` 靠运行时替换函数做审片修正，短期快、长期难读。我们应当用显式的 layer / composition 配置，而不是运行时改函数。
- **全局可变状态**：`UI_GAIN`、`BOXES`、`CUR`、`LYRIC_LIFT` 这类全局量让「纯函数」名不副实；我们用 frame context 传。
- **Windows 字体默认值**：他们把系统字体写死在默认路径；我们应打包 OFL 字体。
- **CC BY-NC-SA 直接套用**：这是他们的美术许可选择，不是我们的；我们连 LICENSE 都还没定。
- **把 60 fps 插帧当动画**：它只是交付层的时间采样，不改变 24 fps 的原始信息。

### 怎么验证

- **10 秒样片**：3 个镜头、纯时间函数、固定层序、分块渲染、master/delivery 各跑一遍；记录渲染耗时与两次渲染的哈希。
- **画布对照**：同一组锚点在 16×24 与 40×24 上各出一版，halfblock 与 glyph 两种画法，盲看哪版更像她。
- **占位替换**：换掉一个素材文件，不改任何代码，确认成片仍能渲染。

## 影响面

- **阶段**：P1 为主（片子 + 渲染）；P2 的合成器壳可复用层序与 GPU 后处理；P3 的音频对齐可复用逐词/逐拍方法。
- **模块**：渲染、影片管线、资产、分发（许可与 AI 标注）。
- **冲突**：
  - 与宪章 §3「帧缓冲是唯一中间表示」有张力：他们的左侧是 HTML 截图层，不是帧缓冲渲染路径。若借用，只能作为**素材层**，不能成为第二条渲染路径；否则违反 §3。
  - 与 §6：他们的美术许可是 CC BY-NC-SA，且原舞者 AI 参考权限未决；我们不能照搬许可，只能照搬**记录方式**。
  - 与 ADR-0001：他们的舞者是视频帧追踪成字符，不是绑骨；不冲突。

## 待确认

- [ ] 阶段一的片子有没有音乐 / 节拍 / 配音？如果有，是否需要逐词或逐拍对齐？
- [ ] 左侧聊天窗要不要出现在片子里？如果要，HTML + Playwright 这条路的浏览器依赖能不能接受？
- [ ] 我们的许可方向：MIT / 其它开源 / 保留所有权利？代码与美术是否分开？
- [ ] 是否采用「无损母版 + BT.709 交付 + 4K 最近邻」这套出片口径？
- [ ] 60 fps 插帧对 glitch 美学是加分还是减分？（需要看片）

## 分流记录

- 2026-11-08：`raw` → `distilled`（同一次操作完成落盘与蒸馏）。判定树初判：Q1 与宪章 §3 有张力，但可解释为「素材层」，不是硬冲突；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「看 / 试 / 比较」→ 候选 prototype。暂不建票，等本轮投稿批量结算。
