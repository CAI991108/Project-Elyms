# preview —— 在终端里直接播一个契约单元

不是渲染器，是**回读**：把 `frames/*.ppm` 逐像素写成半块字符（`▀` + 前景/背景真彩），
按单元的 `fps` 播。用来在单元进 ElymsPrism 之前，用肉眼确认「它在 L1 下长什么样」。

```
python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13
python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13 --unit c02-pose-04-real
python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13 --unit pose-01-talk --loop 3
python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13 --zoom 2 --fps 12
python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13 --dump work/preview/anim.ansi
```

## 参数

| 参数 | 含义 |
| --- | --- |
| `bundle` | bundle 目录（含 `bundle.json`） |
| `--unit` | 单元 slug；省略取 `bundle.json` 里的第一个 |
| `--fps` | 覆盖单元的 fps（默认按单元自己的） |
| `--loop` | 循环次数；`0` = 短单元（≤8 帧）永远循环，长单元播一遍 |
| `--zoom` | 整数降采样；终端装不下时自动挑一个能装下的倍数并提示 |
| `--key` / `--no-key` | 洋红 `#FF00FF` 是否当透明；默认自动检测 |
| `--dump` | 不播，写成一个 ANSI 回放文件（`cat` 一次性刷完，不是按帧播） |
| `--force` | 不管终端大小，硬播 |

## 生成 GIF / MP4 / 姿态表（可选，make_preview.py）

给 Arch / 另一台机器**复现预览**用，不是渲染器，也不是终端播放的替代。只读 bundle 里的
`bundle.json` / `meta.json` / `frames/*.ppm`，**不需要 `assets/raw`**。

```bash
python tools/preview/make_preview.py assets/bundles/shot0-2026-11-13 \
  --unit c02-pose-04-real
python tools/preview/make_preview.py assets/bundles/shot0-2026-11-13 --all
python tools/preview/make_preview.py assets/bundles/shot0-2026-11-13 \
  --unit pose-01-talk --ansi
```

默认输出 `work/preview/<bundle>/`（不进 git）：

- 不透明单元：`<slug>-anim.gif` / `-anim.mp4` / `-sheet.png`；
- 洋红键单元：`<slug>-key.gif` / `-checker.gif` / `-checker.mp4` / `-dark.mp4` / `-sheet.png`（棋盘格合成）；
- `--ansi` 额外调 `play_bundle.py --dump`（大单元会很大，按需用）。

要求 `ffmpeg` 在 PATH；`--scale` / `--fps` / `--sheet-cols` / `--out` 可调。
这只是**备用参考**，不是强制入口；L1 终端回读仍以 `play_bundle.py` 为准。

## L1 视角

一个像素字符 = 1 px 宽 × 2 px 高，所以 **160×90 cell 的单元要 160 列 × 90 行的终端**。
装不下时脚本会自动按整数倍降采样（2 / 4 …），并在 stderr 提示；降采样是最近邻，不是重采样，
边缘会跳——要看真实效果就放大终端或换 `--zoom 1`。

## 洋红键

`--key` 时，键色像素用 `\x1b[49m`（终端默认背景）画，等于**透出终端自己的底色**；
一个字符格上半是键、下半是角色时画 `▄`，反之画 `▀`。所以透明版叠在你终端的背景上，
而不是叠在某个写死的深色上。

## 已知限制

- 不是引擎：没有 pane 布局、没有焦点/输入、没有时间线（v3 的逐帧时长它不认，只认 `fps`）。
- 真彩 + 半块是 L1 底线；不支持真彩的终端会退化成近似色。
- `--dump` 出来的文件是「所有帧按顺序刷完」的静态 ANSI，不是按帧定时的播放器。
- 大单元（160×90 / 550×672）每帧 ANSI 文本约 100 KB–1 MB，慢终端会掉帧。
