# docs/readme —— README 视觉资产

本目录只放根 README 的说明图与重建源；正文文档在 [docs/](../)。

| 文件 | 尺寸 / 体积 | 来源 | 说明 |
| --- | --- | --- | --- |
| `mosaic.webp` | 1600×420 / 159 KB | 《根本就没有这样的电脑！！》Shot 04，`t=45.0 s`，2560×1440 母版 | 裁 `y=330..1003`，缩到 1600×420 |
| `mark.svg` | 40×40 | 手绘 5×5 像素花 | 粉 + 白 + 钴蓝；无外部字体 |

## 头图

头图暂缺。第一版（`hero.webp` / `hero.html`）已被发起人否决，移出本目录；重做见 [#55](https://github.com/CAI991108/Project-Elyms/issues/55)。在票关闭前，README 顶部不带头图。

## 重建

`mosaic.webp` 由 ffmpeg 或 ImageMagick 从 `t=45.0 s` 的帧裁出：

```bash
ffmpeg -ss 45.0 -i work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4 \
  -frames:v 1 /tmp/shot4.png
magick /tmp/shot4.png -crop 2560x673+0+330 +repage \
  -resize 1600x420^ -gravity center -extent 1600x420 \
  -quality 90 docs/readme/mosaic.webp
```

`mark.svg` 是手绘 SVG，直接编辑即可。

## 口径

- 画面来自 2026-11-23 已发布的片子（`BV157yHzjE1h`）；角色、音乐、壁纸版权归原权利方，credit 见根 README 与 [发布记录](../film/RELEASE-2026-11-23.md)。
- 本目录是**私有母仓**的 README 资产。公开 clean-room 只带方法与合成夹具，不带任何素材（[050-assets](../spec/050-assets.md)），不要把本目录复制过去。
- 单文件均 < 2 MB，符合宪章附则 A。
