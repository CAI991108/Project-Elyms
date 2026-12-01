# assets/shot4/v0.0.5-1440p —— Shot 4 2K 交付索引

Shot 4 v0.0.5 的 31 MB base **不在 git**；仓内保留索引、720p 预览、
15 格接触表、5 张 2K still。1080p v0.0.4 冻结，另见
[../../../docs/film/shots/shot-04/README.md](../../../docs/film/shots/shot-04/README.md)。

| 文件 | 是什么 |
| --- | --- |
| MANIFEST.json | base 路径/大小/sha256、preview/contact/stills、四段、2K 口径 |
| preview/shot4-v0.0.5-720p-preview.mp4 | 14.767 s / 720p 预览，带 BGM |
| contact/shot4-contact.jpg | 15 格接触表（5×3） |
| stills/shot4-*.png | 5 张 2K still（0.00 / 4.60 / 9.90 / 12.87 / 14.70） |

- base 本地路径：`work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4`
- base sha256：`09ce7e161a6579f4735d5c54985e6e3a9f04d5fb1a6bf46cca8891966fa156db`
- 规格：2560×1440 / 30 fps / 443 f / 14.766667 s / H.264 High level 5.1 /
  CRF 16 / AAC 48 kHz stereo 320 kbps
- BGM：源曲 41.610–56.380 s；单段，`-shortest`
- 代码：`tools/shot4/assemble_shot4_2k.py` + `render_scale.py`；
  验收 `check_shot4_2k.py`；文档
  [docs/film/shots/shot-04/2K-RENDER-2026-11-22.md](../../../docs/film/shots/shot-04/2K-RENDER-2026-11-22.md)
- **tag：无**（等发起人过目）

## 分段

| 段 | 时长 | 内容 |
| --- | --- | --- |
| opening | 0.967 s | shot3 v0.0.2 `handoff-2k/` 29 帧 + 光标接近；点击在 0.967 |
| seg1 | 4.203 s | overload 2K；4.20 sync + clean 尾；f145–f155 2K glitch |
| seg2 | 7.59 s | 4/3 重排：pane ×4/3 + 原生 2K 字号；picker / glass / Elyms1 |
| B2 | 1.98 s | 30 窗 ×4/3 + 原生字号；2K seg2 tail 背景；`好呀` |

## 转场

- **只做 seg1→seg2**：seg1 f145–f155 全局像素/颗粒 glitch，2K 参数
  （64×36 cell、block ×4/3、scanline 5、2–4 px shake）。
- **seg2→friendship**：硬切，无动画。
- **无 bar**（inside mode，同 shot3）。
