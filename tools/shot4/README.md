# tools/shot4 —— Shot 4 概念原型

这几支是**验收用原型**，不是 Shot 4 的最终渲染器。发起人确认画布后再决定是
在 `prototype_mosaic.py` 上长成正式 `render.py`，还是另起离线管线。

用 `work/shot2/.venv/bin/python`（Pillow + numpy + ffmpeg）：

```bash
work/shot2/.venv/bin/python tools/shot4/prototype_seg1.py --stills --contact
work/shot2/.venv/bin/python tools/shot4/prototype_seg1.py --gif --video
# 旧三段版，保留作历史：
work/shot2/.venv/bin/python tools/shot4/prototype_mosaic.py --stills --contact
work/shot2/.venv/bin/python tools/shot4/prototype_wallpaper.py
work/shot2/.venv/bin/python tools/shot4/prototype_friendship.py --variant b --stills --contact --gif
```

| 文件 | 作用 |
| --- | --- |
| `prototype_stack.py` | v0：乱叠终端 / 不同主题 / ASCII / 飞行落位；提供 `Stage`、`Term`、chrome、内容与 spawn 机制 |
| `prototype_seg1.py` | **当前 seg1**：3.692 s 内红 warning → 第一块脸 → 26 块乱飞/错片段/glitch → 3.45 s 同步 + 约 1 s 拖尾 |
| `prototype_mosaic.py` | 旧三段版（历史）：26 拼图 + 8 echo，9.23 s 同步；新结构下拼图并进 seg1 |
| `prototype_wallpaper.py` | 旧 seg3 三张 mock：搜壁纸 / picker / 换壁纸；新结构下归 seg2，时间待重排 |
| `prototype_friendship.py` | 最后 1.98 s 开心终端雨：按 54.60–55.98 s 音频点弹窗，"我们做朋友吧"；已选 B，`pose-06-talk`，pastel + Catppuccin 混排、整屏抖动/RGB split/淡闪 |

产物在 `work/shot4/`（已被 `.gitignore` 忽略）：

- `seg1/seg1-preview.gif`、`seg1-preview-720p.mp4`、`stills/`、`contact-sheet.jpg`
- `mosaic/mosaic-preview.gif` 等（旧三段版，历史）
- `wallpaper/seg3-search.png`、`seg3-picker.png`、`seg3-happy.png`
- `friendship/b/`（选定版）与 `friendship/archive/2026-11-20-variants-a-c/`（A/C 归档）
- `reference/screenrec/`：发起人 2026-11-20 的参考录屏（仅本地，不复制素材）

概念、拍点、Omarchy 事实与待确认项：
[docs/film/shots/shot-04/CONCEPT-2026-11-20.md](../../docs/film/shots/shot-04/CONCEPT-2026-11-20.md)。
