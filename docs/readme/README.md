# docs/readme —— README 视觉资产

本目录只放根 README 的头图、说明图与重建源；正文文档在 [docs/](../)。

| 文件 | 尺寸 / 体积 | 来源 | 说明 |
| --- | --- | --- | --- |
| `hero.webp` | 1600×820 / 93 KB | 《根本就没有这样的电脑！！》Shot 02，`t=30.0 s`，2560×1440 母版 | 抽帧、裁切、压暗、排字为自制 |
| `mosaic.webp` | 1600×420 / 159 KB | 同片 Shot 04，`t=45.0 s` | 裁 `y=330..1003`，缩到 1600×420 |
| `hero.html` | 5 KB | `hero.webp` 的排版源 | 背景 `bg.png` 不入库 |
| `mark.svg` | 40×40 | 手绘 5×5 像素花 | 粉 + 白 + 钴蓝；无外部字体 |

## 重建

`hero.html` 引用同目录的 `bg.png`。`bg.png` 是从母版抽的帧，不入库；重建时先抽帧，再截图，再转 WebP。

```bash
# 1. 抽背景帧（母版路径见 docs/film/README.md；换成本机实际路径）
ffmpeg -ss 30.0 -i work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4 \
  -frames:v 1 docs/readme/bg.png

# 2. 按源文件渲染（2× 设备像素）
chromium --headless --no-sandbox --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=2 --window-size=1600,820 \
  --screenshot=/tmp/hero@2x.png "file://$PWD/docs/readme/hero.html"

# 3. 缩到 README 用尺寸
magick /tmp/hero@2x.png -resize 1600x820 -quality 90 docs/readme/hero.webp
```

字体：Noto Sans / Noto Sans CJK SC / Noto Serif CJK SC / JetBrainsMono NF。
`mosaic.webp` 由 ffmpeg 或 ImageMagick 从 `t=45.0 s` 的帧裁出：

```bash
ffmpeg -ss 45.0 -i work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4 \
  -frames:v 1 /tmp/shot4.png
magick /tmp/shot4.png -crop 2560x673+0+330 +repage \
  -resize 1600x420^ -gravity center -extent 1600x420 \
  -quality 90 docs/readme/mosaic.webp
```

## 口径

- 画面来自 2026-11-23 已发布的片子（`BV157yHzjE1h`）；角色、音乐、壁纸版权归原权利方，credit 见根 README 与 [发布记录](../film/RELEASE-2026-11-23.md)。
- 本目录是**私有母仓**的 README 资产。公开 clean-room 只带方法与合成夹具，不带任何素材（[050-assets](../spec/050-assets.md)），不要把本目录复制过去。
- 单文件均 < 2 MB，符合宪章附则 A。
