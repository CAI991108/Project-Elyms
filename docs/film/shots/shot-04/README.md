# Shot 4 — 最终清单 / 资产（v0.0.5 2K + v0.0.4 1080p）

**状态：Shot 4 v0.0.5 2K master 已出（2026-11-22），待发起人过目；
1080p v0.0.4 定稿并冻结，不被替换。**
v0.0.1 无转场；v0.0.2 CRT 已弃用；v0.0.3 是 seg1 尾帧 glitch 版；
v0.0.4 重做开头：v4c live warning + 单条红线 + 0.967 s 第一块终端；
**v0.0.5 = 2K（2560×1440）4/3 重排，opening 用 shot3 2K handoff。**

## 0. 当前 2K 交付（v0.0.5）

| 项 | 值 |
| --- | --- |
| 2K base（本机） | `work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4` |
| 规格 | **2560×1440 / 30 fps / 443 f / 14.766667 s** |
| 画面 / 音频 | H.264 High level 5.1 / CRF 16；AAC 48k stereo 320k |
| size / sha256 | 31,269,450 B / `09ce7e16…a156db` |
| 720p preview | `assets/shot4/v0.0.5-1440p/preview/shot4-v0.0.5-720p-preview.mp4` |
| 接触表 / stills | `assets/shot4/v0.0.5-1440p/contact/` / `stills/`（5 张） |
| 索引 | `assets/shot4/v0.0.5-1440p/MANIFEST.json` |
| 验收 | `work/shot2/.venv/bin/python tools/shot4/check_shot4_2k.py`（全通过；1080p 全量回归 0 帧不同） |
| 逐窗审阅 2K | `work/shot4/review-2k/` |
| 结果文档 | [2K-RENDER-2026-11-22.md](2K-RENDER-2026-11-22.md) |

**tag：无**（等发起人过目后再决定 `shot4-v0.0.5`）。

## 1. 1080p 交付（v0.0.4，冻结）

| 项 | 路径 / 值 |
| --- | --- |
| 1080p base | `work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4` |
| 时长 / 帧 | **14.767 s / 443 帧 @ 30 fps** |
| 画面 | H.264 High / 1920×1080 / CRF 16 / yuv420p |
| 音频 | AAC 48 kHz stereo / 320 kbps / BGM 41.610–56.380 |
| size / sha256 | 20,447,948 bytes / `725224bd…754600` |
| 720p preview | 旧 v0.0.4 preview 已于 2026-11-30 删除；当前见 `assets/shot4/v0.0.5-1440p/preview/` |
| 接触表 | 旧 v0.0.4 接触表已删；当前见 `assets/shot4/v0.0.5-1440p/contact/` |
| glitch 条带 | 旧 `shot4-glitch-strip.jpg` 已删（seg1 f145–f155；见 tag） |
| 弃用 CRT | 已于 2026-11-30 删除（v0.0.2；见 tag） |
| 索引 | `assets/shot4/v0.0.5-1440p/MANIFEST.json` / `assets/shot4/README.md` |
| tag | **`shot4-v0.0.4`**（v0.0.3 上一版） |

## 2. 分段

| 段 | 时间 | 帧 | 内容 |
| --- | --- | --- | --- |
| seg1 overload | 0.000–5.200 | 156 | warning → 终端脸 → 错位/堆叠 → 4.20 sync → 1.0 clean 尾 |
| seg2 v3.3 | 5.200–12.800 | 228 | clean pose 壁纸 + v2 glass 三列 + 满屏 150 行日志 + pose 01/04/05 轮换 + real-form picker + 5.70 切 Elyms1 + 最后 0.5 s 铺开露壁纸 |
| friendship B2 | 12.800–14.767 | 59 | 从 seg2 尾帧 Elyms1 起，B 版窗口雨；`我们做朋友吧！！！` / `你愿意吗？` / `好呀` |

**转场（v0.0.3）**：
- 只做 **seg1→seg2**；作用在 seg1 **f145–f155（4.833–5.166 s）**：
  全局像素/颗粒块 + RGB split/横向切片 + 1–3 px shake。
- seg1 最后一帧碎成像素块，5.200 硬切到干净的 seg2；
  **seg2 初始帧和窗口平铺动画完全未改。**
- **seg2→friendship 硬切，无动画。**
- 无 CRT；v0.0.2 的 CRT 已弃用，条带已于 2026-11-30 删除（见 tag）。

## 3. BGM

- 源曲：`assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3`
- 使用区间：**41.610–56.380 s**（shot3 的 BGM 到 41.583，尾差 0.027 s）。
- 工作文件：`work/shot4/base/v0.0.3/shot4-bgm.wav`；音量 -18.3 dB mean（与 shot3 对齐），结尾 0.10 s 淡出。
- 无 voice；F2 = BGM + SFX，当前 base 只放 BGM；无 CRT click。

## 4. 代码

| 文件 | 作用 |
| --- | --- |
| `tools/shot4/prototype_seg1.py` | seg1（overload 5.20；2K 同步闪 8 px） |
| `tools/shot4/prototype_seg2.py` | seg2 v3.3（glass / 日志 / pose / spread；`Seg2Stage(width)` 4/3 重排） |
| `tools/shot4/prototype_friendship_b2.py` | friendship B2（尾帧背景；`Stage(width)` 4/3 重排） |
| `tools/shot4/render_scale.py` | 2K 原生字号的 1080p 设计坐标绘制层（`ScaledDraw`） |
| `tools/shot4/assemble_shot4_2k.py` | **v0.0.5 2K 拼接 + 2K glitch + preview/contact/stills/MANIFEST** |
| `tools/shot4/check_shot4_2k.py` | 2K 验收（帧数/编码/接缝/opening 逐帧） |
| `tools/shot4/make_window_review.py` | 逐窗审阅套件；`--scale` / `--label` 支持 2K |
| `tools/shot4/assemble_shot4_v3.py` | v0.0.3 拼接 + seg1 尾帧 glitch + preview/contact/glitch 条带（1080p 冻结） |
| `tools/shot4/assemble_shot4_v2.py` | v0.0.2 CRT（弃用，保留复现） |
| `tools/shot4/preview_crt.py` | 旧 CRT 小样（弃用，保留复现） |
| `tools/shot4/assemble_shot4.py` | v0.0.1 拼接（保留复现） |
| `tools/shot4/prototype_friendship.py` | 旧 B（保留历史） |

## 5. 文档

- 本清单：`docs/film/shots/shot-04/README.md`
- 段卡：`docs/film/shots/shot-04.md`
- seg1：`docs/film/shots/shot-04/SEG1-NOTES-2026-11-20.md`
- seg2：`docs/film/shots/shot-04/SEG2-NOTES-2026-11-20.md`
- 决策：`docs/film/shots/shot-04/DECISIONS-2026-11-20.md`
- 逐窗审阅（v0.0.4 首轮）：`docs/film/shots/shot-04/WINDOW-REVIEW-2026-11-21.md`
- 2K 施工单 / handoff：`docs/film/shots/shot-04/2K-BUILD-2026-11-21.md`
- **2K 重出结果**：`docs/film/shots/shot-04/2K-RENDER-2026-11-22.md`
- 概念：`docs/film/shots/shot-04/CONCEPT-2026-11-20.md`
- B 变体：`docs/film/shots/shot-04/BURST-VARIANTS-2026-11-20.md`
- 灵感：`docs/film/inspiration/2026-11-20-001-*` / `002-*`

## 6. 工作目录（本机）

```
work/shot4/
  base/v0.0.1/          上一版 base（无转场）
  base/v0.0.2/          CRT 版（弃用，保留）
  base/v0.0.3/          1080p base + BGM + manifest + README
  base/v0.0.5-2k/       2K base + manifest + verify.json（本机）
  review-2k/            2K 逐窗审阅套件
  seg1/overload/        最终 seg1 预览/接触表/stills
  seg2/                 最终 seg2 预览/接触表/stills/hyprland-pose
  friendship/b2/        最终 B2（1080p mp4 / contact / stills / seg2-tail）
  archive/crt-v0.0.2/  弃用的 CRT 小样 + 条带
  reference/screenrec/  发起人录屏参考（非交付）
  archive/              被否/被取代版本（见 archive/README.md）
  storyboard.jpg        15 格 storyboard
  inspiration-*.md
```

- `work/` 不进 git；base 只在本机，preview/contact/索引/tag 在仓内。

## 7. Archive

`work/shot4/archive/README.md` 有完整表；归档：seg1 cover/patch/4.70/probe/old-v0、seg2 mock v0/v1、旧 B、A/C 变体、mosaic 14.77、wallpaper mock、旧 stack 原型。
v0.0.1 base **不归档**，留在 `base/v0.0.1/` 作为上一版发布。

## 8. 资产内容

| 资产 | 位置 | 用途 |
| --- | --- | --- |
| pose-01-talk | `assets/bundles/shot0-2026-11-13/units/pose-01-talk/`（180 帧） | seg1、seg2 0–2 s |
| pose-04-talk | 同 bundle（180 帧） | seg2 2 s 后 / 切完主题 |
| pose-05-boil | 同 bundle（88 帧） | seg2 picker 段 |
| pose-06-talk | 同 bundle（180 帧） | friendship B2 |
| Elyms1 壁纸 | `~/.config/omarchy/themes/elyms/backgrounds/Elyms1.jpg` | seg2 最终壁纸 / B2 背景 |
| elyms 主题 | `~/.config/omarchy/themes/elyms/`（colors.toml / preview.jpg） | 终端色 / picker |
| picker 预览 | stock catppuccin / everforest / tokyo-night + nanally / stellarblade / elyms | seg2 picker |
| 源曲 | `assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3` | BGM 41.610–56.380 |
| 交付索引 | `assets/shot4/` | preview / contact / CRT strips / MANIFEST |

> 素材许可、书面许可与公开风险由发起人负责；此处只记 source / path / public 事实。

## 9. 版本

| 版本 | 变化 | tag |
| --- | --- | --- |
| v0.0.1 | seg1 overload + seg2 v3.3 + B2；硬切；BGM | `shot4-v0.0.1` |
| v0.0.2 | 两个切点 5 帧 CRT；**已弃用** | `shot4-v0.0.2` |
| v0.0.3 | v0.0.1 rebase；只在 seg1 尾帧做全局 glitch；seg2/B 硬切 | **`shot4-v0.0.3`** |
| v0.0.4 | v4c live warning + 单条红线 + 0.967 第一块终端（1080p 冻结） | `shot4-v0.0.4` |
| **v0.0.5** | **2560×1440 4/3 重排；opening 用 shot3 2K handoff；seg2/B2 原生 2K 字号** | 无（待过目） |

## 10. 下一步：2K 母版 / Shot 5

- Shot 4 2K 出片后等发起人过目；通过再考虑 tag / 2K 母版（#11）。
- Shot 5 从 **56.38 s** 接。
- 现有素材：B2 尾帧（B 的窗口雨）→ 可硬切 Shot 5；`work/shot4/base/v0.0.2` 是上一段。
- Shot 5 的场景/票面按 `docs/NEXT.md` 和 `docs/film/shots/` 新卡推进；本清单不再改动 Shot 4。
