# seg1 —— 当前决定（v0.0.2 2K / 手机窗）

> **2026-11-21：当前交付是 v0.0.2 2560×1440。** seg1 的 01-char-seg1 角色 pane
> 已被 **A / PIXEL + U3 手机拨号动画**替换（800×1350，mpv + Hyprland 0.65 玻璃，
> 148 f / 4.933 s / silent）；右侧 p1/p2/p3/status 的内容不变，只按 1.25× 重排。
> 代码 `tools/shot1/seg1.py`（`SHOT1_PROFILE=1440p`）+ `profile.py`；
> 手机片 `tools/shot1/seg1-phone-u3.py --size 800x1350`。
> 结果/规格见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) §8。
>
> 下面「当前成品 / Catppuccin / 布局 / 运行」是 **v0.0.1（1080p Wide Prism）** 的规格，
> 保留作 v0.0.1 的历史与右侧终端内容的依据；2K 版不再用角色 bundle + FX 叠层。

**v0.0.1：B — Wide Prism，Catppuccin Mocha 配色，镜像并对齐（角色左 / 三个终端右）**（2026-11-17）。

## 当前成品（canonical）

- `renders/seg1-wide-prism-1080p-bgm.mp4` — 1920×1080，4.94s 容器，BGM 0–4.94
- `renders/seg1-wide-prism-1080p-silent.mp4` — 无音轨，148 帧 = 4.933s
- `renders/seg1-wide-prism-720p-preview.mp4` — 1280×720，带 BGM
- `renders/seg1-wide-prism-still-00.5/02.0/03.0/04.5/04.9.png` — 1920×1080

这 8 个文件是 Catppuccin B 快照。下一轮用新的 `SEG1_TAG` 出 `seg1-<TAG>-*`，不要覆盖它们。

## Catppuccin Mocha

- 终端 / TUI 真彩：base `1E1E2E`、text `CDD6F4`、subtext0 `A6ADC8`、overlay0 `6C7086`、surface2 `585B70`、blue `89B4FA`、sapphire `74C7EC`、teal `94E2D5`、green `A6E3A1`、yellow `F9E2AF`、peach `FAB387`、mauve `CBA6F7`、pink `F5C2E7`、red `F38BA8`、lavender `B4BEFE`。
- TUI 语法高亮：pipeline 阶段按 blue/sapphire/teal/green/yellow/peach/mauve 着色；文件名/模型名 sapphire/pink；key/phase mauve；成功 green；进行中 yellow；数值 peach/teal；注释/次要 overlay/subtext。
- `seg1.py` 的 foot：background `1E1E2E`、foreground `CDD6F4`，并写入 Catppuccin 的 regular/bright ANSI palette。
- `seg1-char-fx.py` 的 glitch/moiré 使用 Catppuccin accents（sapphire/mauve/pink/teal/yellow/lavender）。
- 角色像素、contact 缩略图、framebuffer 预览是内容素材，**不改色**；玻璃 tint 仍是 Mocha base。

## 布局（B，镜像 + 对齐）

- 场景 2000×1126，crop 2000×1126 at (720,158)，缩放到 1920×1080。
- 角色：640×1080 @ (20,12)，在左；左外边距 20。
- 右块：宽 p1 162×22（1296×528）@ (682,12)；p2 80×22（640×528）@ (682,552)；p3 80×22（640×528）@ (1338,552)。
- status：162×1（1296×24）@ (682,1092)，在右侧三个终端下面。
- 对齐：p1/status/p3 的右边缘都在 1978；p1/p2 左边缘都在 682；p3 左 1338；p2/p3 gap **16px**。
- 间距：角色→右块 **22px**；右外边距 **22px**；左外边距 20；纵向 gap 12；角色底边对齐 status 顶边（1092）。
- p1/status 用 162 格而不是 160：多出的 2 格（16px）在 p1 盒/status 右侧内部，让盒子的右边缘和 p3 对齐；TUI 内容仍是 160 格。
- 校准 gutter 仍在角色 pane 左侧 12 格；overlay 不画这块。

## 当前代码

- `seg1.py` — host；默认 `SEG1_VARIANT=b`；B 镜像对齐布局（`CHAR_X=20`、`BLOCK_X=682`、p1/status 162、p2/p3 gap 16）；2000×1126 → 1920×1080；glass/gaps/圆角；BGM；tick-1 校准；foot 配色。
- `seg1-tui-wide.py` — B 的 TUI：p1/status 162 列（内容 160），p2/p3 80 列；宽顶部（filmstrip + framebuffer + pipeline stats），下面 self-check + weights/runtime，status。
- `seg1-tui-prism.py` — wide TUI 的共享库 + Catppuccin palette；A/C main 是历史，不再默认跑。
- `seg1-char-fx.py` — 角色 pane 的透明 glitch/moiré overlay。
- `seg1-make-thumbs.py` — `cache/seg1-thumbs.bin`。
- `seg1-axis.json`、`bundles/shot1-char-v2`、`bundles/shot1-char-v1`（thumbnail 源）。

## 目录约定

- `renders/` — 只放最终交付；现在只有 8 个 Catppuccin B 文件。
- `takes/` — raw + `.ts`；`logs/` — 日志；`dry/` — 干跑截图；`cache/` — thumbs cache。
- `archive/renders-2026-11-17.tar.gz` — **2026-11-27 已删**（archive 可删决定）；原内容：旧 shot/seg/TUI A/C/v0/v1/v2，210 files，~471 MiB；含 MANIFEST，sha256 同目录。
- `archive/renders-2026-11-17-b-pre-catppuccin.tar.gz` — **2026-11-27 已删**；原内容：换配色前的 B 8 个 canonical 文件，~21 MiB；含 MANIFEST + sha256。
- `archive/renders-2026-11-17-b-pre-swap.tar.gz` — **2026-11-27 已删**；原内容：镜像前的 Catppuccin B（角色右 / 终端左），8 files，~22 MiB；含 MANIFEST + sha256。
- `archive/renders-2026-11-17-b-pre-align.tar.gz` — **2026-11-27 已删**；原内容：镜像后、对齐前的 Catppuccin B（宽 top/status 160、p2/p3 gap 20；右边缘 1960/1980），8 files，~22 MiB；含 MANIFEST + sha256。
- `archive/scripts/seg1-tui-phase1.py` — 旧 phase-1 TUI。

## 视觉不变量

- glass：foot `alpha=0.65`（status 0.70）+ `blur=yes`；Hyprland `rounding=18`（status 10）、`border_size=1`；gap 角色 22 / p2-p3 16 / 纵向 12，外边距左 20 / 右 22。
- 角色：`shot1-char-v2` 透明 key + overlay；左侧 12 格干净 gutter 用于 tick-1 同步。
- 4.94s 第一条鼓点；BGM 0–4.94；进度 4.80 → 100%，`[ AWAKE ]` 4.75。
- 录屏 crop 2000×1126 at (720,158)，缩放到 1920×1080；场景 at (983,158)。
- B wide TUI 的 filmstrip 19f、framebuffer 40×12 宽幅预览、下方 self-check + weights 结构保持不变；位置为“角色左 / 三个终端右”，p1/status 162 让右边缘对齐。

## B 的内容

- frame / tick / phase 真实；contact 缩略图来自 148 帧真实帧；framebuffer 预览是当前真实帧；pipeline 阶段名是真实引擎阶段。
- p2/p3 的硬件参数按本机实测（RTX 4060 Laptop / sm_89 / PCIe 4.0 x8 / 无 NVLink / 32 GiB；
  p3 是 7.2B q4_k_m + 8k ctx 的 mock runtime，3.8 GiB 权重 + 4 GiB KV）；
  p1 的 `dirty / runs / bytes` 仍是示意值；Catppuccin 只改配色，不改内容/节奏/布局。

## 运行

代码在 `tools/shot1/`（进 git），产物在 `work/shot1/`（不进 git）。脚本从
`tools/shot1/paths.py` 解析两处路径，不写死绝对路径。

```sh
cd tools/shot1
AWAKE_NO_RECORD=1 ./seg1.py      # 默认 B 干跑，截图进 work/shot1/dry/
SEG1_TAG=wide2 ./seg1.py         # 新 take，成品进 work/shot1/renders/seg1-wide2-*
```

依赖：workspace 9、foot、gpu-screen-recorder、ffmpeg、grim；workspace 9 的壁纸就是玻璃后面的颜色。
2K 重录会把 eDP-2 临时切到 scale 1.0，见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md)。
引擎二进制默认取兄弟仓 `../ElymsPrism/target/release/examples/shot_play`；
两仓不同级时用 `ELYMSPRISM_SHOT_PLAY=/path/to/shot_play` 覆盖。

索引与校验：`python3 tools/shot1/make_index.py`（重建 `assets/shot1/`）、
`python3 tools/shot1/make_index.py --check`（逐文件 sha256 核对渲染）。
