<div align="center">

<h1>PROJECT 曳尔沐</h1>

<p><code>PROJECT ELYMS</code> · An Omarchy Fiction Feature · 2026</p>

<p>
  <a href="docs/NEXT.md"><img src="https://img.shields.io/badge/PHASE_01-SHIPPED-2F5BFF?style=flat-square&labelColor=070B14" alt="阶段一：已交付"></a>
  <a href="https://www.bilibili.com/video/BV157yHzjE1h/"><img src="https://img.shields.io/badge/FILM-101s_%C2%B7_2K-C84B86?style=flat-square&labelColor=070B14" alt="短片：101 秒 · 2K"></a>
  <a href="https://github.com/CAI991108/ElymsPrism"><img src="https://img.shields.io/badge/ENGINE-v0.1.1-5B7BFF?style=flat-square&labelColor=070B14" alt="引擎：ElymsPrism v0.1.1（私有仓）"></a>
  <img src="https://img.shields.io/badge/LICENSE-ALL_RIGHTS_RESERVED-5A6785?style=flat-square&labelColor=070B14" alt="许可：保留所有权利">
  <a href="docs/inbox/README.md"><img src="https://img.shields.io/badge/OPEN_REFINE-WELCOME-0E7C66?style=flat-square&labelColor=070B14" alt="开放共创：欢迎提意见、一起 refine 方向"></a>
</p>

<p>
  <a href="docs/CHARTER.md">宪章</a> ·
  <a href="docs/NEXT.md">现阶段灵感</a> ·
  <a href="docs/film/RELEASE-2026-11-23.md">发布记录</a> ·
  <a href="docs/INDEX.md">文档索引</a> ·
  <a href="persona/README.md">人格语料</a> ·
  <a href="CONTRIBUTING.md">贡献与建议</a>
</p>

</div>

> **这是一份长期的项目企划。**
>
> persona 语料与镜头、一支 101 秒的发布件、一套帧缓冲的引擎管线、窗口与桌面感知的 harness……
>
> 阶段一于 2026-12-01 收工。片子已经发布；引擎仓 [ElymsPrism](https://github.com/CAI991108/ElymsPrism) 仍是私有，公开后即可访问。

| 她 · persona | 片子 · film | 引擎 · engine |
| :--- | :--- | :--- |
| 人格语料分 L0–L3；动作是一串离散习惯，不绑骨、不插值。 | 101 s / 2560×1440 / 30 fps；2026-11-23 发布于 B 站。 | [ElymsPrism](https://github.com/CAI991108/ElymsPrism) v0.1.1：格 → 像素 → 表面的帧缓冲运行时。 |
| [persona/](persona/README.md) · [L1 设定](persona/L1-character.md) | [发布记录](docs/film/RELEASE-2026-11-23.md) · [B 站](https://www.bilibili.com/video/BV157yHzjE1h/) | [引擎仓](https://github.com/CAI991108/ElymsPrism)（私有） · [docs/ENGINE.md](docs/ENGINE.md) |

## 01 / 一支片子

<a href="https://www.bilibili.com/video/BV157yHzjE1h/"><img src="docs/film/cover/cover-C-16x9-safe-2026-11-22.jpg" alt="《根本就没有这样的电脑！！》短片封面：曳尔沐站在蓝色终端桌面前，下方是标题与「HERE WE ARE AGAIN」" width="100%"></a>

<p align="center"><sub>《根本就没有这样的电脑！！》 · 2026-11-23 · <a href="https://www.bilibili.com/video/BV157yHzjE1h/">B 站 · BV157yHzjE1h</a></sub></p>

发布件是 **A1 3:44 母版的前 101 秒**，手动裁剪。母版长 224 秒：前 79 秒是 6 个镜头，后面是 21 张壁纸轮播的尾段；3:44 母版不再单独发布。没有 AI 生成视频，也没有 3D；画面来自逐帧渲染的 TUI、实机录屏与壁纸轮播。

| 发布件 | 画面 | 节奏 | 响度 |
| :---: | :---: | :---: | :---: |
| **101 s** | **2560 × 1440** | **130 BPM** | **−14.5 LUFS** |
| 单 P · 30 fps | H.264 · 2K | 17 刀 / 18 段 | TP −1.79 dBTP |

> 「镜头对面的人，你好呀。」
>
> <sub>—— Elyms，first contact</sub>

## 02 / 六条不变式

这不是愿景，是约束。每一条都可以被引用、被检查、被推翻。全文见 [docs/CHARTER.md](docs/CHARTER.md)。

| # | 不变式 | 一句话 |
| :---: | :--- | :--- |
| §1 | 不为她定义唯一正典 | L0 / L1 / L2 / L3 分层；改 L0 要一次正式决定。 |
| §2 | 不做绑骨 | 动作 = 离散习惯；运行时只采样与播放，割裂与 glitch 是特性。 |
| §3 | 帧缓冲是唯一中间表示 | TUI、视频导出、未来的桌面壳，都只是适配器。 |
| §4 | 真彩 + 半块字符 | 14 个终端的唯一交集；图像协议只加清晰度，不加能力。 |
| §5 | 片子可以先于「像活的」 | 影片是手工挑选的一串习惯，不必等采样器跑起来。 |
| §6 | 素材、声纹与授权 | 官方素材只作 L3；本仓没有 LICENSE，默认保留所有权利。 |

> 割裂与 glitch 是特性，不是缺陷。

## 03 / 从语料到帧

不绑骨，不做逐帧动画求解。她的动作是一串**离散习惯**：眨眼、侧头、抬手、故障条。运行时只做采样与播放。

所有表面——TUI、视频导出、未来的桌面壳——都只是同一个帧缓冲的适配器。可移植底线是 **24-bit 真彩 + 半块字符 + 传统键鼠**；这是 14 个终端的唯一交集。

```text
persona/  L0–L3 ──┐
                  ├──→  内容束  ──→  ElymsPrism  ──→  帧缓冲  ──→  TUI / 影片
assets/  ─────────┘      contract 3.0        v0.1.1          24-bit + 半块
                         19 units / 1,783 帧
```

| units | frames | cell width | skeletons |
| :---: | :---: | :---: | :---: |
| **19** | **1,783** | **160** | **0** |

<p align="center"><sub>shot0-2026-11-13 · content contract 3.0</sub></p>

引擎已经进过成片：Shot 1 的角色窗不是录屏，是 `shot_play` 逐帧吐出的 ANSI 半块。引擎仓 [ElymsPrism](https://github.com/CAI991108/ElymsPrism) 与本仓之间只有一扇门，见 [docs/ENGINE.md](docs/ENGINE.md)。

<img src="docs/readme/mosaic.webp" alt="Shot 04 的终端马赛克：同一张脸被反复切开，带扫描线和故障条" width="100%">

<p align="center"><sub>Shot 04 · 同一张脸被反复切开；每一格都是独立的帧缓冲，接缝不修。</sub></p>

## 04 / 仓库里有什么

| 目录 / 文件 | 放什么 | 进 git |
| :--- | :--- | :--- |
| `docs/` | 宪章、规格、ADR、各段过程、投稿箱、journal | 是 |
| `tools/` | 渲染、拼接、混音、检查、预览 | 是 |
| `assets/` | 段索引、接触表、参考图、bar 条 | 只进索引与小图 |
| `work/` | 中间物、第三方二进制、最终片与定稿 base | 否（只跟踪 `README.md`） |
| `persona/` | L0–L3 语料与蒸馏管线 | 是 |
| `docs/readme/` | README 说明图与重建源 | 是 |
| `.github/` | CODEOWNERS、Issue / PR 模板 | 是 |

`work/` 与 `assets/raw/` 是**分机器**的：Windows 做内容，Arch 做引擎与渲染。描述「本机有什么」时先看 [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)。

大文件（母版、bundles、BGM、previews）不进 git，取回方式见 [docs/ASSETS-EXTERNAL.md](docs/ASSETS-EXTERNAL.md)。

## 05 / 跑起来

环境：Python 3.10+、`ffmpeg` / `ffprobe`；渲染与检查另需 `numpy`、`Pillow`。仓内没有 `requirements.txt`，按 [tools/README.md](tools/README.md) 的「前置」一列逐项安装。

```bash
# 1. 两仓同步检查（收工必跑）
python3 tools/sync_check.py

# 2. 终端预览一个契约束（bundle 需先从外置包取回）
python3 tools/preview/play_bundle.py assets/bundles/<bundle>

# 3. 重拼 79 s 成片（会覆盖 work/film/ 下的母版）
python3 tools/film/assemble_shot1_6_2k.py
```

> `assemble_shot1_6_2k.py` 没有 `--help`，直接运行会重编并覆盖 79 s 母版与 720p 预览；它只吃 `work/` 保留集，不要当只读命令。

## 06 / 现阶段

| 日期 | 发生了什么 |
| :--- | :--- |
| 2026-11-23 | 发布 101 s / 2560×1440；B 站 `BV157yHzjE1h` |
| 2026-11-30 | clean start（orphan 重写）：tracked 17.1 MB / `.git` 约 14 MB；母版与 bundles 外置 |
| 2026-12-01 | 阶段一收工：地图 [#1](https://github.com/CAI991108/Project-Elyms/issues/1) 关闭，24/24 child 票关闭 |
| 下一步 | 阶段二 / 引擎轨道 [#47](https://github.com/CAI991108/Project-Elyms/issues/47) parking；8 条未决 |

现阶段的灵感与下一步见 [docs/NEXT.md](docs/NEXT.md)；开源与公开面暂停。

## 贡献与建议

欢迎提意见、一起 refine 方向：灵感与零散设想先落 [投稿箱](docs/inbox/README.md)，蒸馏分流后再进地图；改文档 / 脚本走下面的 PR 流程。

任何改动（文档、脚本、资产清单都算）都必须走 PR，并由发起人以 Code Owner 身份 review 后合并；禁止自开自合。分支命名、收工检查与 PR 清单见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## Credits & License

**片子**

- 原作：《异环》 / Hotta Studio / 完美世界；角色：曳尔沐（Elyms）。
- 素材：官方 B 站账号发布的视频；官方 App「塔吉多」内「同人二创」频道公开的壁纸；音乐《Here we are again》。
- 桌面：Omarchy / Arch Linux / Hyprland / Quickshell。
- 联合创作：@青枫已、@暮海渔夫。
- 本片为非官方、非商业同人创作，与《异环》官方、Hotta Studio、完美世界及 Omarchy 项目均无隶属关系；Omarchy 是片中的桌面环境与视觉母题，不是出品方。角色、音乐、壁纸与相关素材版权归原权利方；如涉侵权，请联系删除。

**仓库**

- 本仓**没有 LICENSE**，默认保留所有权利（宪章 §6）。在做出正式开源决定之前，不追认任何许可。
- 大文件外置；素材来源与「可否公开」按资产台账记录。
- README 的说明图与裁切来自已经发布的片子；来源与重建方式见 [docs/readme/README.md](docs/readme/README.md)。

<div align="center">

<img src="docs/readme/mark.svg" width="16" height="16" alt="">

<sub>PROJECT ELYMS · AN OMARCHY FICTION FEATURE · 2026</sub>

<sub>让她活在终端里。</sub>

</div>
