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
> persona 语料与镜头、一支 101 秒的发布件、一套帧缓冲的引擎管线、窗口与桌面感知的 harness...
>
> 阶段一于 2026-12-01 收工。片子已经发布；引擎仓是 [ElymsPrism](https://github.com/CAI991108/ElymsPrism)。

| 曳尔沐 · persona | 片子 · film | 引擎 · engine |
| :--- | :--- | :--- |
| 人格语料分 L0–L3；动作是一串离散习惯，不绑骨、不插值。 | 101 s / 2560×1440 / 30 fps；2026-11-23 发布于 B 站。 | [ElymsPrism](https://github.com/CAI991108/ElymsPrism) v0.1.1：像素 → 表面的帧缓冲运行时。 |
| [persona/](persona/README.md) · [L1 设定](persona/L1-character.md) | [发布记录](docs/film/RELEASE-2026-11-23.md) · [B 站](https://www.bilibili.com/video/BV157yHzjE1h/) | [引擎仓](https://github.com/CAI991108/ElymsPrism) · [docs/ENGINE.md](docs/ENGINE.md) |

## An Omarchy Fiction Film

<a href="https://www.bilibili.com/video/BV157yHzjE1h/"><img src="docs/film/cover/cover-C-16x9-safe-2026-11-22.jpg" alt="《根本就没有这样的电脑！！》短片封面：曳尔沐站在蓝色终端桌面前，下方是标题与「HERE WE ARE AGAIN」" width="100%"></a>

<p align="center"><sub>《根本就没有这样的电脑！！》 · 2026-11-23 · <a href="https://www.bilibili.com/video/BV157yHzjE1h/">B 站 · BV157yHzjE1h</a></sub></p>

> 「镜头对面的人，你好呀。」

## 仓库目录

| 路径 | 内容 |
| :--- | :--- |
| `docs/` | 宪章、规格、ADR 与流程记录 |
| `tools/` | 渲染、拼接、混音、检查 |
| `assets/` | 段索引、接触表与小图；原图外置 |
| `persona/` | L0–L3 人格语料 |
| `work/` | 本地中间物与母版（不进 git） |

- `work/` 与 `assets/raw/` 分机器：Windows 内容 / Arch 引擎（[docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)）。
- 母版、bundles、BGM 外置（[docs/ASSETS-EXTERNAL.md](docs/ASSETS-EXTERNAL.md)）。

## 快速开始

环境：Python 3.10+、`ffmpeg` / `ffprobe`；渲染与检查另需 `numpy` / `Pillow`。依赖见 [tools/README.md](tools/README.md)。

```bash
python3 tools/sync_check.py                                   # 两仓同步
python3 tools/preview/play_bundle.py assets/bundles/<bundle>  # 先取回 bundle
python3 tools/film/assemble_shot1_6_2k.py                     # 覆盖 work/ 母版
```

> `assemble_shot1_6_2k.py` 会覆盖 `work/film/` 母版与 720p 预览；运行前确认 `work/` 保留集。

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
