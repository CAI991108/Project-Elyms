# assets/bar —— 真实 Omarchy shell bar 条

2026-11-21 起，2K 镜头不再把 scale 1.0 的 26 px 顶栏直接录进画面（太小、效果不好），
而是单独抓一条**真实 bar**，在后期贴到画面顶端。这样 bar 的大小和场景的 1.25× UI
解耦，也能给后面的 shot 复用。

## 当前资产

| 文件 | 规格 | 用途 |
| --- | --- | --- |
| `omarchy-shell-bar-2k-1.25x.png` | 2560×33 / sRGB / 77 KB | shot1 v0.0.2 及后续 2K 镜头的顶栏 |

- 采集时把 eDP-2 临时切到 **scale 1.25**（bar 26×1.25≈32.5 px），在 workspace 9
  用 `grim -o eDP-2` 抓整屏，再 `crop=2560:33:0:0`。
- 条里烘死了采集时的 **workspace / 日期 / 时钟 / 右侧图标**（当前 16:01）；
  bar 背景是采集时的 Elyms 壁纸，所以它**不是透明 PNG**，而是「bar + 壁纸」的
  一条不透明贴片。合成时直接 `overlay=0:0` 覆盖画面最顶端 33 px。
- 如果要换时间/壁纸/图标，重新跑 `capture_bar.py` 覆盖这一张，所有复用它的镜头
  一起换。

## 复跑

```sh
cd tools/shot1
python3 capture_bar.py --scale 1.25 --height 33 \
  --out ../../assets/bar/omarchy-shell-bar-2k-1.25x.png
```

## 合成

`tools/shot1/stitch.py` 默认读这张条，把两段 silent 拼成 584 f 后
`overlay=0:0:shortest=1` 再编码；画面正文从 y=33 开始（`profile.1440p` 的
`offset_y=18`，即 12×1.25+18=33）。

后续 shot 复用：把同一张 PNG 贴到该 shot 的 2K master 顶端即可；如果该 shot 的
壁纸/色调不同，重抓一张（或只 patch 右半图标区）再贴。

## 已知边界

- 时钟是**静态**的（16:01）；全片复用会出现时钟不走。要「走动」的 bar 得逐帧渲染，
  不在当前范围。
- bar 背景带采集壁纸；换壁纸的 shot 直接贴会有 1 px 级别的接缝，bar 底边线通常能盖住。
- 1.0 的 bar 仍会出现在 raw/segment 录制里（在裁切线内），但合成时被 33 px 的贴片完全覆盖；
  交付 master 里只有 1.25 的 bar。
