# docs/shot1 —— Shot 1 的决定与交接

Shot 1（0.00–19.45 s）于 **2026-11-19 定稿 v0.0.1**；**2026-11-21 又出了 2560×1440 的 v0.0.2**（eDP-2 实机重录，silent base + BGM preview，见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md)）。
v0.0.1 保留：seg1 是 2026-11-17 的 Wide Prism base，seg2 是 **Aether Voice** base。
这里的每份文件都是「当前该怎么做」的单一入口；被取代的迭代在 git 历史 / tag（`work/shot1/archive/` 已于 2026-11-30 删除），成品索引在 `assets/shot1/`；
tag `shot1-v0.0.1` / `shot1-v0.0.2`。

| 文件 | 是什么 |
| --- | --- |
| [BRIEF.md](BRIEF.md) | 发起人的原始构思 + 逐版落地记录（awake v0 → glass v3 → seg1/seg2 → 合成） |
| [seg1.md](seg1.md) | **seg1 内容决定**：v0.0.2 用手机 A/U3 800×1350 替换角色 pane + 三个终端；v0.0.1 的 Wide Prism 规格保留 |
| [seg2.md](seg2.md) | **seg2 内容决定**：Aether Voice，角色回左 + VOICE 中列 + AUDIO/RENDER 右列；v0.0.2 用 1.25× profile（436 f / silent），时间线不变 |
| [seg2-fx-notes.md](seg2-fx-notes.md) | 换 pose / 卡面纹理 / fastfetch `NO_COLOR` 的配方 |
| [WINDOW-REVIEW-2026-11-21.md](WINDOW-REVIEW-2026-11-21.md) | **逐窗审阅包**（v0.0.1）：13 个窗口的内容地图 + 首轮问题 + 审核表；生成器 `tools/shot1/make_window_review.py` |
| [SOUND-SEAM-REVIEW-2026-11-21.md](SOUND-SEAM-REVIEW-2026-11-21.md) | **声音/接缝专项**：base vs 成片 loudness、4.94 帧账、shot1→shot2 20 ms 音频洞 |
| [PHONE-DIAL-2026-11-21.md](PHONE-DIAL-2026-11-21.md) | **01-char-seg1 手机拨号定稿**：A / PIXEL + U3；640×1080 审阅件 + 800×1350 2K 版（已进 v0.0.2） |
| [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) | **2K 重录确认单 + 结果**：7 项决定、1.25× 布局、mpv 手机窗、1.25× 真实 bar、silent base；**v0.0.2 已录完** |

**一段一个文件，`seg<N>.md` 就是那一段的当前决定** —— 文件本身承载「当前」，不用 `-CURRENT` 后缀做版本。
被取代的版本进 `tools/shot1/legacy/` 或 `archive/`，不在这里留同名副本。

## 现状速览

- **v0.0.1**：两段录完并合成 `shot1-full-1080p-bgm.mp4`，1920×1080 / 19.45 s / 583 帧；定稿于 2026-11-19。
- **2026-11-21：01-char-seg1 手机拨号定稿 A / 像素 + U3 留边**；主片 `work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-bgm.mp4`。P1/P2/P3 三个更大胆的后处理版被判**用力过猛**，连同 A/B/C tilted、U1/U2/U3 选型稿一起归档到 `assets/shot1/phone-dial/archive/2026-11-21/`（**2026-11-30 已删；归档只在 git 历史 / tag**）。2K v0.0.2 已用它替换角色 pane（800×1350）；P3 的 modem 头已改 `ATDT 316651`。
- **2026-11-21：P1/P2 文本修正已进代码**（p2/p3 的本机真机参数、p2 probe/`clearng`/COMPOSITE/
  `ecc n/a`、p1 `src 198f → 148 ticks`、p3 q4_k_m/8k、AUDIO `13/42 nodes`、
  voice/render 的 `segment 14.51 s` / `3.37x` / batch 10.44、voice bus `linked`）。
- **2026-11-21 15:42 / 16:05：v0.0.2 2K 已录完**——2560×1440 / 30 fps / 584 f / 19.4667 s，
  **#40 no-BGM base = silent**；BGM preview 已归档（review only）；seg1 148 f、seg2 436 f；
  手机 A/U3 800×1350 + mpv/Hyprland 玻璃；P3 `ATDT 316651`；
  顶栏 = **1.25× 真实 Omarchy bar（2560×33）后期 overlay**，正文从 y=33 开始。
  主片 `work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4`（15.6 MB，sha256 `2114ded0…bc96`）；
  审阅件 `assets/shot1/v0.0.2-1440p/`（silent 720p + contact + stills + MANIFEST）；
  v0.0.1 完全不动。详见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) §8–§9。
  前后对照与审阅表见 [WINDOW-REVIEW-2026-11-21.md](WINDOW-REVIEW-2026-11-21.md)。
- **v0.0.1**：seg1 4.94 s（148 帧），seg2 14.51 s（436 帧），两段 silent 之和 584 帧；旧 `stitch.py` 的 `trim=end_frame=583` 丢的是 seg2 最后一帧 f435（2026-11-21 复核）。v0.0.2 改成 584 f，不再丢帧。
- 合成有脚本：`SHOT1_PROFILE=1440p python3 tools/shot1/stitch.py`；`--verify` 重出一遍比 PSNR（v0.0.1 48.26 dB；v0.0.2 **inf**，逐字节一致）。
- **声音/接缝专项（2026-11-21）**：[SOUND-SEAM-REVIEW-2026-11-21.md](SOUND-SEAM-REVIEW-2026-11-21.md)——
  base BGM 实测 -17.5 LUFS / LRA 10.7 / TP -6.0，成片 shot1 段 -14.2 / 2.9 / -1.0；
  4.94 接缝丢的是 seg2 最后一帧（不是接缝帧）；成片 shot1→shot2 视频切点 19.4667，
  A mix 在 19.455–19.475 有 ~20 ms 静音。
- ⚠️ **v0.0.1 的 `seg2-aether-voice-1080p-bgm.mp4` 比 silent 版少 1 帧**（435 vs 436）：
  导出时 `-shortest` 按 BGM 的 14.51 s 截，而画面是 14.5333 s。v0.0.2 已改成
  584 f / 无 BGM base，不再有这个坑。
- **v0.0.2 的 2K 逐窗 review kit 还没重出**：`make_window_review.py` 仍是 1080p 坐标，
  先用 `assets/shot1/v0.0.2-1440p/contact` + stills 过目。
- 角色 pane 由 ElymsPrism 的 `shot_play` 在 foot 里渲染；这是引擎第一次进正式成片。
- 代码 `tools/shot1/`、成品索引 `assets/shot1/`、原始渲染 `work/shot1/renders/`（本地）；旧版在 git 历史 / tag（work archive 已删）。

## 引擎在这支成片里画了什么（ElymsPrism #17 验收记录，2026-11-17）

**画的：只有角色 pane，两段。**

| 段 | 束 | 单元 | 帧 | 格 → 像素 | 透明 | 段轴 |
| --- | --- | --- | --- | --- | --- | --- |
| seg1 | `shot1-char-v2` | `awake-loading` 198 + `pose-04-idle` 90 | 288 | 160×90 → 160×180 | `key` `#FF00FF` | `seg1-axis.json`，148 ticks @ 30 |
| seg2 | `seg2-fx-base` | `char` | 436 | 160×90 → 160×180 | `key` `#FF00FF` | `seg2-axis.json`，436 ticks @ 30 |

两束都是契约 3.0、`public: true`、`license: unlicensed`（契约字段如实记录，不是本仓的许可判断）。

**没画的：其余所有 pane。** fastfetch / btop / aether TUI 是真实程序在 foot 里的输出；
窗口编排、录制、编码也不归引擎。见 [ADR-0005](../../../adr/0005-film-and-engine-tracks.md)。

**验收四条全过**

| # | 判据 | 结果 |
| --- | --- | --- |
| 1 | 生产形状可重放、两次一致 | `cargo test --test shot_play_production` → 4 passed（从合成夹具，不需内容） |
| 2 | 同一 t 两次渲染哈希相同 | seg1 `cc210f4e…e36d1` · seg2 `7ff20340…a2e0a`，各跑两遍逐字节一致 |
| 3 | `--at <t>` 落在与顺序播放相同的帧 | 14 个探针点全部命中 `tick=floor(t×30)` 并正确钳位；同一 tick 的不同时刻哈希相同 |
| 4 | 束能过检查器，CLI 与 checker 逐行一致 | 两束均 `OK … contract 3.0`，`diff` 为空 |

复跑命令（在 ElymsPrism 仓）：

```sh
export PATH="$HOME/.cargo/bin:$PATH"
cargo test --test shot_play_production
target/release/examples/shot_play --bundle <束> --timeline <段轴> --track char --hash
python3 tools/check_bundle.py <束>
```

## 还开着的口

- ~~整片合成是一次性 ffmpeg 命令，没有脚本~~ → **已固化**（2026-11-17）：
  `python3 tools/shot1/stitch.py` 出 master + 720p 预览 + 9 张 stills；
  `--verify` 重出一遍并与现有 master 比 PSNR（实测 48.26 dB，阈值 40）。
  583 帧 vs 两段和 584 帧：`trim=end_frame=583` 丢的是 **seg2 最后一帧 f435**，不是接缝帧（2026-11-21 复核）。
- 旧整片的 seg-audio control 曾随 `work/shot1/archive/renders-shot1-2026-11-19-pre-0.0.1.tar.gz` 归档；
  **该 tar 已于 2026-11-27 按 archive 可删决定删除**；需要时用 `--audio seg` 重出（stream copy，PSNR ∞），它只用来听 AAC 接缝，**不交付**。
- Shot 2（19.45 s 起）已 **v0.0.1 定稿**：见 [docs/film/shots/shot-02/](../shot-02/README.md)、
  [assets/shot2/](../../../../assets/shot2/README.md)、tag `shot2-v0.0.1`。
- Shot 2 的第二次取样结论：不改 `seg2.py`，不抽 `pipeline.py`；shot1 实拍 host 与
  shot2 离线管线各自保留。
