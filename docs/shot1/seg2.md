# seg2 —— 当前决定（Aether Voice，base）

> **2026-11-21：v0.0.2 2K 版沿用本页的 Aether Voice 内容与时间线**，只把窗口
> 按 1.25× 重排（char/VOICE 800×1350，AUDIO/RENDER 800×660，status 1620×30），
> 输出 2560×1440 / 436 f / silent；BGM 按 #40 不进 base。
> 代码 `tools/shot1/seg2.py`（`SHOT1_PROFILE=1440p`）+ `profile.py`。
> 结果见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) §8。
> 下面 1080p 的几何数字是 v0.0.1 的原始规格；1.25× 映射表在 2K 文档 §3.2。

**Aether Voice，Catppuccin Mocha 玻璃终端，角色回左 + VOICE 中列 + AUDIO/RENDER 右列**（2026-11-19）。
后续任何 shot1-seg2 的制作都从这版继续；被取代的 `aether-tiling` 和 A/B/C 入场实验在
`work/shot1/archive/`，不要再用。shot1-seg1 的基线仍是 `seg1.md`（v0.0.2 手机窗）。

## 当前成品（canonical）

`renders/seg2-aether-voice-*`，10 个：

- `1080p-bgm.mp4` — 1920×1080 / 14.51 s / BGM 4.94–19.45（435 帧，`-shortest` 截 1 帧）
- `1080p-silent.mp4` — 436 帧
- `720p-preview.mp4` / `first.png` / `contact.png`
- `still-05.0 / 08.0 / 12.0 / 16.0 / 19.0.png`

下一轮用新的 `SEG2_TAG` 出 `seg2-<TAG>-*`，不要覆盖这 10 个文件。合成走 silent 版；
`-bgm` 版少 1 帧，别当剪辑源。

## 最终布局（7.88 s 之后）

场景 2000×1126，crop 2000×1126 @ (720,158)，缩放到 1920×1080。

```
[ CHAR 160×90 → 640×1080 @20,12 ] [ VOICE 80×45 → 640×1080 @676,12 ] [ AUDIO 80×22 → 640×528 @1338,12 ]
                                                                    [ RENDER 80×22 → 640×528 @1338,552 ]
```

- 角色 0.65 / `#1E1E2E`，卡面在 7.87 s 全彩；
- 新三窗 0.72 / `#11111B`、blur；VOICE 是 80×45 的 voiceStudio，AUDIO 和 RENDER 各 80×22；
- 左外边距 20，列间 16 / 22，右外边距 22，顶 12；角色/中列底 1092，右列底 1080。

## 入场（7.88–8.60，8.0 之前的动画不变）

1. 7.88 角色窗口 focus/raise，7.90–8.30 从 `1338 → 20` 滑回左列（0.40 s）；
2. 7.95–8.25 旧 fetch / top / aether 从角色下面左滑出屏（0.30 s）；旧窗不 close，留到收尾统一清；
3. 8.35 VOICE @676 → 8.45 AUDIO @1338 → 8.55 RENDER @1338,552，效果 A：各就各位、原生 popin；
4. 8.60 voiceStudio render 起；AUDIO 设备扫描 8.45–9.30；
5. 10.87 p05、13.80 p04、14.51 结束 —— 时间线不变。

## 姿势序列

1. `pose-04-talk`：t=0，玻璃态，接 seg1 尾帧；
2. `pose-06-talk`：0.467 s 随右移切换，整屏亮线 + 块状 corrupt + 轻微红蓝描边；
3. 7.40 背景重写、7.87 全彩卡；`pose-06-talk` 继续 3 s；
4. 7.9 角色回左（同一张卡，不换窗）；
5. `pose-05-boil`：10.87 s 切，播完一轮 88 帧到 13.80；
6. `pose-04-talk`：13.80 s 切回，播到 14.51。

每次换 pose 都是亮线扫过 + 块 corrupt + 轻 fringe；配方见 `seg2-fx-notes.md`，参数在
`seg2-make-fx.py` 的 `VARIANTS["base"]`。

## 角色背景重写

单窗 foot `alpha=0.65` + `alpha-mode=default`：key 像素 SGR 49 透明，显式背景 SGR 48 不进 alpha。
436 帧角色 bundle 从 #FF00FF 透明，在 7.40–7.87 s 用自上而下 linescan + 块 materialise 换成
shot0 原始浅青/薰衣草卡面。卡面之后仍有常驻扫描线（每 5 行 ×0.948）+ 摩尔纹（±0.032）+
偶发 1 px 残留行 / 脏块，不会变干净。

## 终端 / Catppuccin

- fetch / btop / aether（旧阶段）与新 AUDIO / RENDER / VOICE 一律 0.72 / `#11111B` 玻璃；
  角色 0.65 对齐 seg1 尾帧。
- foot 调色板 Catppuccin Mocha；fastfetch 用
  `env -u NO_COLOR fastfetch --pipe false -l Omarchy --logo-padding 0 ...`；btop 用
  `seg2-btop-catppuccin.theme`（`theme_background=false`）。
- 新三块 TUI 的语法色：section 标题 mauve、键/ID blue、单位 teal、数值 peach、ok green、
  run yellow、wait overlay、voice-bus/选中 pink、phoneme teal/sapphire、viseme pink。

## 时间线

| t | 动作 |
| --- | --- |
| 0.00 | seg1 尾帧，pose-04-talk，玻璃 |
| 0.15–0.45 | 旧 p3/p2/p1/status 滑出 |
| 0.30–0.65 | 角色左→右；0.467 换 pose-06-talk |
| 0.67 | fetch 162×20 + btop 162×24 + Omarchy menu 并行打开 |
| 1.15 | 关 IME，输入 aether；只选中不回车 |
| 2.60 | 关菜单；fetch/top 收紧 80 列；aether 列插入 |
| 2.82 | aether TUI 80×45 |
| 7.40 | APPLY；角色背景重写 |
| 7.87 | 卡面全彩；pose-06 继续 3 s |
| 7.90–8.30 | 角色回左（focus/raise + 0.40 s move） |
| 7.95–8.25 | 旧 fetch/top/aether 左滑出 |
| 8.35 / 8.45 / 8.55 | VOICE / AUDIO / RENDER 依次出现 |
| 8.60–12.90 | voice render；audio 设备扫描 8.45–9.30 |
| 10.87 | 切 pose-05-boil（一轮 88 帧） |
| 13.80 | 切回 pose-04-talk |
| 14.51 | 结束 |

VOICE/RENDER 的 `3.37x` 是 14.51 / 4.30；`batch 18/42` 日志在 10.44（此时 bar 18/42）。
voice bus 的顺序是 voice log 8.60 `linked` → voice 行 8.90 `linked` → AUDIO 9.20 `locked`。

## 当前代码 / 束

- `seg2.py` — host；`SEG2_TAG=aether-voice`；角色回插、旧窗滑出、VOICE/AUDIO/RENDER 布局。
- `seg2-make-fx.py` — `VARIANTS["base"]`；三 pose 索引、扫线、卡片纹理。
- `seg2-aether-tui.py` — 旧阶段 80×45 玻璃 aether runtime TUI。
- `seg2-audio-tui.py` / `seg2-render-tui.py` / `seg2-voice-tui.py` / `seg2_tui_base.py` — 新三块 80×22 / 80×22 / 80×45 TUI。
- `seg2-old-tui.py`、`seg2-fastfetch80.jsonc`、`seg2-btop.conf`、`seg2-btop-catppuccin.theme`。
- `seg2-axis.json` — 436 ticks，unit `char`，hold。
- 束：`work/shot1/bundles/seg2-fx-base`；轴 436 帧；引擎 `shot_play`。

## 归档（2026-11-19，0.0.1 定稿前）

- `archive/renders-shot1-2026-11-19-pre-0.0.1.tar.gz` — **2026-11-27 已删**（archive 可删决定）；原内容：旧 seg2 `aether-tiling` 10 + A/B/C 入场 30 + 旧整片 12（含 seg-audio control）+ 入场对比 1，共 56 个，附 MANIFEST + sha256；
- `archive/docs-seg2-aether-tiling.md` — 旧 seg2 决定；
- `archive/takes-shot1-pre-0.0.1/`、`archive/dry-shot1-pre-0.0.1/`、`archive/assets-pre-0.0.1/` — 旧 take / 干跑 / 旧 contact+preview。

## 0.0.1（2026-11-19）

- `shot1-full-1080p-bgm.mp4` — 19.45 s 规格 / 583 帧（silent 两段拼接丢 1 帧）；
- `shot1-full-720p-preview.mp4` + 9 张 still（0.5/2/4.5/4.9/5/8/12/16/19）；
- `assets/shot1/MANIFEST.json` — 29 个文件；seg1 8 + seg2 10 + full 11；
- tag `shot1-v0.0.1`；
- 旧版全进 `work/shot1/archive/`，`renders/` 只留 seg1 8 + seg2 10 + full 11。
