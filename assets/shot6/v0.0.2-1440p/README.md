# assets/shot6/v0.0.2-1440p —— Shot 6 2K 交付索引

Shot 6 **v0.0.2 / 2K** 的 base 不进 git（本地 8.15 MB）。仓内保留 720p 预览、
16 格 2K contact、6 张 2K still 和本目录的 MANIFEST。

| 文件 | 是什么 |
| --- | --- |
| `MANIFEST.json` | base 路径/大小/sha256、spec、bar、声音口径、验收摘要 |
| `preview/shot6-v0.0.2-720p-preview.mp4` | 7.400 s / 720p，BGM + SFX（film 同增益） |
| `contact/shot6-v0.0.2-contact.jpg` | 4×4、16 格 2K contact（0–7.00 s） |
| `stills/*.png` | 6 张 2560×1440 关键帧（0.00 / 1.17 / 2.53 / 4.33 / 5.80 / 6.20 s） |

## base（本机）

- `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4`
  - 2560×1440 / 30 fps / **222 f / 7.400 s** / H.264 High L5.1
  - 8,060,830 B / `8d1426ee…a40bfc`
- SFX stem：`work/shot6/sfx/shot6-sfx.wav`（7.400 s）
- 原 `…-1440p-sfx.mp4` 合版已于 2026-11-30 删除；manifest 里留历史字段。
- 同目录：`…-silent.mp4`、720p、contact、stills
- 验收：`work/shot6/base/v0.0.2-2k/verify.json`

## 口径

- 布局：1080p 设计坐标 ×4/3（`SD` / `F()` / `TWd()`），字形与 bar 原生 2K；
  不是把 1080 位图整体放大。
- 顶栏：`assets/bar/omarchy-shell-bar-2k-1.25x.png`（2560×33），只 patch 烘焙字框。
- 第 0 帧：shot5 2K master f456 原生 PNG（`work/shot6/assets/shot5-2k-last.png`）。
- 成片：`work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4`（BGM 整片一次）。
- **tag 待过目**；v0.0.1 1080p 冻结、不覆盖。
- 代码：`tools/shot6/prototype_shot6.py --pass1 --2k` + `tools/shot6/assemble_shot6_2k.py`；
  文档：`docs/film/shots/shot-06/2K-RENDER-2026-11-22.md`。
