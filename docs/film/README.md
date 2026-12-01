# docs/film —— Shot 1–6 完整版 + 3:44 EP（A1，v0.0.2 / 2K）

**状态（2026-11-22）**：shot1–6 全部 2K 素材已合成 **79.000 s / 2560×1440 / 30 fps /
2370 帧** 的 v0.0.2 成片。**BGM 是一条连续轨**（按 #40，从源曲 0.010 s 起整片铺一次），
各 shot 的 SFX/voice 按时间轴叠上去；不再使用每段自带 BGM 的 base。
同日已出 **3:44 全长 A1 版**（21 张壁纸屏保尾段）：见
[EP-A1-3M44-2026-11-22.md](EP-A1-3M44-2026-11-22.md)。
旧的 18 格制作板版**已否**，只作对照。

> 段卡：[shots/shot-01.md](shots/shot-01.md) … [shot-06.md](shots/shot-06.md)。
> shot6 2K 施工/验收：[shot-06/2K-RENDER-2026-11-22.md](shots/shot-06/2K-RENDER-2026-11-22.md)。
> v0.0.1 的 1080p cut（2369 f / 78.997 s）保留在 `work/film/renders/`，作为历史与对照。
>
> **2026-11-30 tag 回填**：`shot4-v0.0.5` / `shot5-v0.0.2` / `shot6-v0.0.2` /
> `film-v0.0.2` / `ep-a1-v0.0.1`；发布状态点 `release-2026-11-23`（发布前最后一次提交）。
> 发布件 = A1 母版前 101 s；**3:44 不再单独发布**。

## 发布备料（2026-11-22）

- **实际发布（2026-11-23）**：`BV157yHzjE1h` / 101 s / 2560×1440；发布件 = 本页 A1 3:44 母版的**前 101 s** 手动裁剪。记录见 [RELEASE-2026-11-23.md](RELEASE-2026-11-23.md)。
- [PUBLISH-PACK-2026-11-22.md](PUBLISH-PACK-2026-11-22.md)：B 站简介、credit、置顶评论、标签、封面三方案、截图清理表（备料稿，非发布口径）。
- 封面草图：[C 推荐](cover/cover-C-hybrid-2026-11-22.jpg) · [A 系统 UI](cover/cover-A-system-ui-2026-11-22.jpg) · [B 海报](cover/cover-B-poster-2026-11-22.jpg)。
- 竖屏 3:4：[A](cover/cover-A-vertical-1440x1920.jpg) · [B](cover/cover-B-vertical-1440x1920.jpg) · [C](cover/cover-C-vertical-1440x1920.jpg)。

## 全长 EP 3:44（A1 SCREENSAVER，2026-11-22）

**状态**：**2K 母版已出，并作为 2026-11-23 发布件的源**（发布件 = 前 101 s 手动裁剪；见 [RELEASE-2026-11-23.md](RELEASE-2026-11-23.md)）；前 79 s 是 2026-11-22 短版母版的 stream copy（短版 11-30 重编后字节不同、内容一致，SSIM 0.993），
79–224 s 为 A1 尾段：21 张壁纸、6.90 s/张、T1/T2/T3 每张轮换；最后 12.1 s 继续轮播。

| 文件 | 规格 |
| --- | --- |
| `work/film/renders/elyms-ep-a1-1440p-voice-bgm.mp4` | **A1 2K 母版**：224.000 s / 6720 f / 2560×1440 / 30 fps / H.264 High L5.1 / BT.709 / AAC 48 kHz 320 kbps / 359,539,235 B / sha256 `bc73e70c…09368e` |
| `work/film/renders/elyms-ep-a1-720p-preview.mp4` | 224.000 s / 1280×720 / 70,539,296 B / sha256 `9179a0f4…11a8e0b` |
| `work/film/stills/ep-a1/ep-a1-contact.jpg` | 19 格 contact（5×4，含 79 硬切） |
| `work/film/renders/verify-ep-a1-2k.json` | probe / 响度 / 接缝 / 前 79 s 校验 |

- 尾段生成：`tools/film/a1_coda.py`；全片拼接与混音：`tools/film/assemble_ep_a1_2k.py`。
- 设计/文案/验收：见 [EP-A1-3M44-2026-11-22.md](EP-A1-3M44-2026-11-22.md)。

## 历史：制作板版（已否，2026-11-22）

**状态（2026-11-22 22:42）**：**制作板版已被否**（中间态），保留为对照。
A1 版本已另出，见上方 [EP-A1-3M44-2026-11-22.md](EP-A1-3M44-2026-11-22.md)。

| 文件 | 规格 |
| --- | --- |
| `work/film/renders/elyms-ep-1440p-voice-bgm.mp4` | **已否** 制作板版 2K：224.000 s / 6720 f / 2560×1440 / 30 fps / H.264 High L5.1 / BT.709 / AAC 48 kHz 320 kbps / 207,145,762 B / sha256 `780fc475…306239` |
| `work/film/renders/elyms-ep-720p-preview.mp4` | 224.000 s / 1280×720 / 40,405,659 B / sha256 `fa4e7361…e25524` |
| `work/film/stills/ep-3m44/ep-contact.jpg` | 16 格 contact（4×4） |
| `work/film/renders/verify-ep-2k.json` | probe / 响度 / 接缝 / 前 79 s 校验 |

- 尾段生成：`tools/film/coda_ep.py`（旧制作板版）；全片拼接与混音：`tools/film/assemble_ep_2k.py`。
- 旧版设计、文案、时间轴、替换 shot 的步骤：见 [EP-3M44-2026-11-22.md](EP-3M44-2026-11-22.md)（历史）。
- 新方向 6 稿 contact：`work/film/design/contact-A1…B3.jpg`（**2026-11-30 已删**；旧对照不再保留）。

## 输出（本机）

| 文件 | 规格 |
| --- | --- |
| `work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4` | **v0.0.2 母版**：79.000 s / 2370 f / 2560×1440 / 30 fps / H.264 High **L5.1** / AAC 48 kHz stereo 320 kbps / 124,536,192 B / sha256 `18559e2f…58fa24`（2026-11-30 重编；见下注） |
| `work/film/renders/elyms-shot1-6-720p-preview.mp4` | 79.000 s / 1280×720 / 26,216,252 B / sha256 `0919b82b…f5073d`（2026-11-30 重编） |
| `work/film/stills/` | contact + 16 张 2K 关键帧（**2026-11-30 已删**；重跑 assembly 会重建） |
| `work/film/renders/verify-2k.json` | 验收：probe / 响度 / 接缝 MAE / 时间轴 |
| `work/film/renders/_shot1-6-2k-mix.wav` | 成片干声混音（48 kHz / 16-bit，**中间件，2026-11-30 已删**） |

合成代码：`tools/film/assemble_shot1_6_2k.py`。

> **2026-11-30 重编说明**：79 s 母版被重跑了一次（输入未变；`verify-2k.json` 已重生成）。
> 与 EP 母版前 79 s 对比：SSIM 均值 **0.993**、响度 **−14.50 LUFS / TP −1.79 / LRA 5.0**，内容一致；
> 但字节不再与 11-22 的旧母版相同，旧 sha `64760aac…` 只在 git 历史 / 本页旧版本里。

## 来源（全部原生 2K）

| 段 | 文件 | 帧 | 段长 | 切点（成片） |
| --- | --- | --- | --- | --- |
| shot1 | `work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4` | 584 | 19.4667 | 0.0000 |
| shot2 | `work/shot2/renders/shot2-first-contact-1440p-silent.mp4` | 208 | 6.9333 | 19.4667 |
| shot3 | `work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4` | 457 | 15.2333 | 26.4000 |
| shot4 | `work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4` | 443 | 14.7667 | 41.6333 |
| shot5 | `work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4` | **456**（trim） | 15.2000 | 56.4000 |
| shot6 | `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4` | 222 | 7.4000 | 71.6000 |

- shot5 只取 **f0–f455**：shot6 f0 就是 shot5 2K master 的 **f456**（同一个桌面、
  3 帧扫描擦除），这样这一帧只出现一次，接法和 1080 版一致。总帧数因此是
  **2370**（1080 版是 2369；shot1 2K 母版比旧 1080 base 多 1 帧）。
- shot6 前的 71.600 s 与 1080 版相同；shot3/4/5 的切点各后移 1 帧
  （26.400 / 41.633 / 56.400，1080 版是 26.367 / 41.600 / 56.367）。

## 声音（#40）

| 层 | 处理 |
| --- | --- |
| BGM | 源曲 `assets/audio/BV1NWxT6cEEe…mp3`；从 **0.010 s** 起整片铺一次（保留 1080 版 shot6 的 source 71.610 ↔ film 71.600 对位）；增益 **0.832（−1.6 dB）**，即各 base 的 −16 LUFS 口径；shot2 人声下潜 **−6 dB**（20 ms attack / 300 ms release） |
| shot2 voice | `shot2-first-contact-1440p-voice.mp4` 的 voice 轨，放在 19.4667，**+2 dB** |
| shot3 SFX | `shot3-v0.0.2-1440p-sfx.wav`，放在 26.400，增益补偿 0.918（保持 base 里 BGM:SFX 比例） |
| shot5 SFX | `shot5-sfx.wav`，放在 56.400，增益补偿 0.966 |
| shot6 SFX | `shot6-sfx.wav`，放在 71.600，增益补偿 0.832 |
| 缺 | shot1 / shot4 目前没有独立 SFX/voice stem（#40 待办）；shot2 无 SFX stem |

- **最终响度**：−14.50 LUFS / TP −1.79 dBTP / LRA 5.0（整片一次增益；
  **不再**对每段做 loudnorm）。
- 成片没有音乐断点：5 个切点前后 50 ms 窗的 RMS 最小值 −20.9…−26.8 dB；
  BGM 与画面实测偏移 = +0.010 s（≤1 帧，符合 #40）。
- 人声在 shot2 的残差相关 0.967（把 BGM 减掉后）；shot3/5/6 的 SFX 残差相关
  0.995 / 0.875 / 0.471（shot6 的 SFX 稀疏，残差里还有编码噪声，但事件在）。
- 尾部 250 ms 淡出（成片到 79.000 s 收，不接 shot7 的重低音）。

## 接缝（解码帧 MAE）

| 接缝 | MAE | max | >8 像素 | 说明 |
| --- | --- | --- | --- | --- |
| shot1→2 | 1.58 | 53 | 0.9% | 硬切（聊天框出现） |
| shot2→3 | 1.64 | 40 | 0.3% | 设计承接，几乎同一张底 |
| shot3→4 | 2.74 | 202 | 3.0% | shot4 opening 的 handoff 光标 |
| shot4→5 | 3.73 | 216 | 14.9% | 交接光标走廊（shot5 opening 设计如此） |
| shot5→6 | 3.15 | 234 | 9.2% | shot5 f455 → shot6 f0(=f456)，相邻帧 + 扫描擦除 |

> MAE 里含 H.264 量化差；shot5→6 的 f0 与 shot5 f456 的 PNG 逐像素为 0
> （见 shot6 `verify.json`）。

## 复跑

```bash
work/shot2/.venv/bin/python tools/film/assemble_shot1_6_2k.py
```

- 视频：6 路 2K 输入 → concat filter → 一次 H.264 CRF 16 / L5.1 编码
  （不 stream copy：shot1 的 level 是 5.0，其余 5.1）。
- 音频：numpy 逐层对齐 + 侧链 + 整片一次增益；参数在脚本顶部。
- shot6 的 2K base 若重出，先跑
  `tools/shot6/prototype_shot6.py --pass1 --2k --master` 与
  `tools/shot6/assemble_shot6_2k.py`。

## 历史（1080p v0.0.1）

- `work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4`：2369 f / 78.997 s /
  1920×1080 / sha256 `251412538e…e0b9b864`。
- 旧接法：每段 base 自带 BGM 切片，接缝靠 trim + 5 ms crossfade；shot5 音乐比画面
  早 68 ms、shot6 早 38 ms（见 #40 背景）。v0.0.2 不再沿用。
- 更早的 shot1–3 / 1–4 / 1–5 review cut 仍在 `work/film/renders/`。
