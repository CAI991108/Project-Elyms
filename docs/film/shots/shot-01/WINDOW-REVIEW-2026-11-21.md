# Shot 1 窗口审阅包（v0.0.1，2026-11-21）

> 目的：把 shot1 的 **13 个窗口**逐个过一遍——不是再过一遍 6 格 contact，而是
> 「一个窗口一张时间条 + 一张原尺寸 hero + 关键窗口一段 GIF」。
> 基线是 `shot1-v0.0.1` 的成片 `work/shot1/renders/shot1-full-1080p-bgm.mp4`
> （1920×1080 / 19.45 s / 583 帧）。所有裁切都从这支成片出，不从 dry run 出。
>
> 生成物在 `work/shot1/review/`（本地，不进 git）；生成器
> `tools/shot1/make_window_review.py` 可复跑。
>
> **2026-11-21 更新：P0/P1 已定，P1 的代码改动已进 `tools/shot1/`；
> 成片仍是 v0.0.1。** P1 的 TUI 前后对照在
> `work/shot1/preview/p1-before-after.png`（本地）。整片重录要等 DP-1
> 3440×1440 接回来；当前只有 eDP-2 2560×1600，不重录同一构图。
>
> **2026-11-21 15:20 改向，15:42 已录完**：不再等 DP-1；v0.0.2 在 eDP-2 上录了
> 2560×1440，见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) §8。
> 本文件的窗口坐标/裁切仍是 1080p 版；2K 逐窗 review kit 还没重出，当前先用
> `assets/shot1/v0.0.2-1440p/contact` + stills。

---

## 0. 一分钟结论

- Shot 1 不是「两个场景」，是 **两段 / 七个画面状态**（S0–S6，见 §2）；窗口
  真正在变的只有 13 个。
- 现有 `shot1-full-contact.jpg` 的 6 格只覆盖了整片的 6 个瞬间，**漏掉了**
  p1 的 filmstrip/遥测、p2/p3 的完整内容、菜单、fetch/btop、aether、voice/audio/render
  的细节。这套审阅包补的就是这些。
- 首轮扫出来的问题分三档（§5）：**1 个 P0（真实用户名/主机名/路径进了成片）**、
  **7 个 P1（可读性/自洽）**、**若干 P2（口味/布局确认）**。
- **2026-11-21 决定**：P0 保留（发起人把真实机器信息当个人水印）；P1-1 保留
  （菜单模糊是 Omarchy 真机效果）；P1-2/2b/2c/3/4/5 已改代码，参数按本机真实数据。
- 建议的过法：先看 `00-scene-map.png` 认布局，再看 `01-window-board.png` 认窗口，
  然后按 §6 的顺序一个窗口一张 `windows/NN-*.png` 过；动效看 `gifs/`。

---

## 1. 怎么用这套东西

| 文件 | 用途 |
| --- | --- |
| `work/shot1/review/00-scene-map.png` | 4×4 全帧：七个状态 × 关键时刻，先认「什么时候屏幕上有什么」 |
| `work/shot1/review/01-window-board.png` | 13 个窗口各一张 hero 的 contact board，先认「有哪些窗口」 |
| `work/shot1/review/windows/NN-*.png` | **主审阅面**：同一窗口 4–8 个时刻的时间条，标签是成片秒 |
| `work/shot1/review/windows/hero-*.png` | 每个窗口的 hero 原尺寸裁切，读小字用（时间条是缩过的） |
| `work/shot1/review/gifs/*.gif` | 12 段短循环：组装、右移、换卡、p1 走带、btop、菜单、aether、voice、audio、render |
| `work/shot1/review/manifest.json` | 产物清单 + 源片 sha256 |

**建议的审阅动作**：每个窗口只回答三件事——

1. **内容**：这些字/数/名字可信吗？和别处对得上吗？
2. **可读**：在 1080p 成片里，观众真的读得到吗？读不到是「纹理」还是「信息」？
3. **去留**：保留 / 改文案 / 改数值 / 改布局 / 删掉。

回答直接写在 §7 的表里（✅ / ✏️ / ❓），或者按窗口编号回我。

---

## 2. 时钟口径与七个画面状态

**两个时钟**：

- **成片 t**：0.00–19.45 s，审阅包所有标签都用这个。
- **seg2 t**：0.00–14.51 s，`seg2.py` 和 `docs/film/shots/shot-01/seg2.md` 的时间线用这个。
  换算：`seg2 t = 成片 t − 4.94`。

**七个状态**（不是严格的互斥区间；S5 与 S4/S6 有重叠）：

| 状态 | 成片 t | seg2 t | 画面 | 窗口 |
| --- | --- | --- | --- | --- |
| **S0** seg1 awake | 0.00–4.94 | — | 角色左 / p1 上 + p2 p3 下 + status 底 | CHAR(seg1) · P1 · P2 · P3 · STATUS · FX |
| **S1** 退场 + 右移 | 4.94–5.61 | 0.00–0.67 | 旧块右滑出；角色左→右；pose-04→06 | 旧 P1/P2/P3/STATUS 退出 · CHAR(seg2) |
| **S2** 菜单 + 双终端 | 5.61–7.54 | 0.67–2.60 | 角色右；fetch 上 + btop 下全宽；菜单居中；**全场景被模糊/压暗** | FETCH(宽) · BTOP(宽) · MENU · CHAR |
| **S3** 插入 Aether 列 | 7.54–7.76 | 2.60–2.82 | 菜单关；fetch/btop 收到 80 列；aether 列出现 | FETCH · BTOP · AETHER · CHAR |
| **S4** Aether 运行 | 7.76–12.89 | 2.82–7.95 | 角色右 / aether 中 / fetch+btop 左；12.34 APPLY + 卡面重写 | FETCH · BTOP · AETHER · CHAR |
| **S5** 回左 + 换场 | 12.84–13.49 | 7.90–8.55 | 角色右→左；旧三窗左滑出；VOICE→AUDIO→RENDER 依次 popin | CHAR · 旧 FETCH/BTOP/AETHER 退出 · VOICE/AUDIO/RENDER |
| **S6** 终局三列 | 13.49–19.45 | 8.55–14.51 | 角色左 / VOICE 中 / AUDIO+RENDER 右 | CHAR · VOICE · AUDIO · RENDER |

**状态里最容易漏的**：S2 的菜单把 fetch/btop 的宽版糊掉了（见 §5 P1-1）；
S4 的 APPLY（12.34）和卡面全彩（12.81）不是同一时刻；S5 的新窗口是
13.29 / 13.39 / 13.49 三个时刻，不是一个整体 popin。

---

## 3. 窗口清单（13 个）

几何用**场景 px**（2000×1126）。成片是 crop 2000×1126 → 1920×1080：
横向 ×0.96，纵向 ×0.9592。所以 640×1080 的窗口在成片里约 614×1036 px。

| # | 窗口 / class | 屏上标题 | 几何（场景 px） | 玻璃 | 实现 | 首次出现 | 在成片里的可读性 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | CHAR / `elyms-awake-char` | `ELYMS // AWAKE` | 640×1080 @ (20,12) | 0.65 | 引擎 `shot_play`，束 `shot1-char-v2` | 0.00 | 高（主体） |
| 02 | P1 / `elyms-awake-p1` | `ELYMS // PRISM` | 1296×528 @ (682,12) | 0.65 | `seg1-tui-wide.py` | 0.00 | 高（12 px 字） |
| 03 | P2 / `elyms-awake-p2` | `SELF-CHECK` | 640×528 @ (682,552) | 0.65 | 同上 | 0.00 | 高 |
| 04 | P3 / `elyms-awake-p3` | `WEIGHTS / RUNTIME` | 640×528 @ (1338,552) | 0.65 | 同上 | 0.00 | 高 |
| 05 | STATUS / `elyms-awake-status` | `ELYMS // PRISM` | 1296×24 @ (682,1092) | 0.70 | 同上 | 0.00 | 中（1 行 / 23 px） |
| 06 | CHAR / `seg2-char` | `ELYMS // CHAR` | 640×1080 @ (20,12) ↔ (1338,12) | 0.65 | 引擎 `shot_play`，束 `seg2-fx-base` | 4.94 | 高（主体） |
| 07 | FETCH / `seg2-fetch` | `ELYMS // FASTFETCH` | 1296×480 → 640×480 @ (20,12) | 0.72 | **真 fastfetch** | 5.61 | 宽版不可读（菜单模糊）；80 列版高 |
| 08 | BTOP / `seg2-top` | `ELYMS // TOP` | 1296×576 → 640×576 @ (20,504) | 0.72 | **真 btop** | 5.61 | 宽版不可读（菜单模糊）；80 列版高 |
| 09 | MENU / compositor popup | — | 约 300×590，画面中偏左 | — | **真 omarchy-menu** | 5.61 | 高（前景），但把背景全糊了 |
| 10 | AETHER / `seg2-aether` | `AETHER // RUNTIME` | 640×1080 @ (676,12) | 0.72 | `seg2-aether-tui.py` | 7.76 | 高 |
| 11 | VOICE / `seg2-voice` | `VOICESTUDIO // elyms-01` | 640×1080 @ (676,12) | 0.72 | `seg2-voice-tui.py` | 13.29 | 高 |
| 12 | AUDIO / `seg2-audio` | `AUDIO // PIPEWIRE 1.6.10` | 640×528 @ (1338,12) | 0.72 | `seg2-audio-tui.py` | 13.39 | 高 |
| 13 | RENDER / `seg2-render` | `RENDER // QUEUE` | 640×528 @ (1338,552) | 0.72 | `seg2-render-tui.py` | 13.49 | 高 |

**第 14 个「窗口」**：`elyms-awake-fx`（160×90 @ 角色位置，`alpha=0.0`，只画墨）。
它是 seg1 的 moiré / 扫描带 / glitch 叠加层，没有可读内容，不算审阅单元；
但它的 moiré 会一直留在角色 pane 上，是「角色卡面永远不干净」的观感来源。

**不是 foot 窗口**：Omarchy 菜单是 compositor popup，不归 `hyprctl clients` 管；
几何是从成片量的，不是从 `hyprctl` 量的。它的模糊/压暗也不是 foot 的 alpha。

---

## 4. 逐窗内容地图

> 只列「画面上有什么」和「哪些是活的」。完整逐行文案在对应 TUI 脚本里；
> 这一节是为了审阅时知道该盯哪几行。**加粗**是首轮觉得要确认的点。

### 01 · CHAR / seg1（0.00–4.94）

- **束**：`shot1-char-v2`，`awake-loading` 198f + `pose-04-idle` 90f；160×90 cells
  → 640×1080 px；`key #FF00FF`；148 ticks @ 30 fps，`fill: hold`。
- **画面**：8×8 像素块 + 扫描带 + 色阶把角色「组装」出来；4.75 打 `[ AWAKE ]`，
  4.80 进度 100%，最后 0.6 s glitch + 白闪，落在 4.94 鼓点。
- **活的值**：组装进度、扫描带、glitch 块、moiré；不是逐帧手绘。
- **审阅点**：组装可读性；白闪强度；4.94→5.00 接 seg2 的 pose-04-talk 是否跳；
  角色卡面的紫边/扫描线是不是要这么重。
- **2026-11-21 候选（进行中）**：发起人要求把 0–4.94 s 改成手机按 BGM 拨 **316651**
  的动画；A 像素 / B 棱镜 / C 终端三版已出，**发起人选 A**，但要求手机/屏幕正过来。
  已定 **A / U3 留边**；完整 640×1080 / 148 f render **定稿**（主片 `work/shot1/phone-dial/u3/renders/`，审阅件 `assets/shot1/phone-dial/u3/`）。P1/P2/P3 判用力过猛，连同 A/B/C、U1/U2/U3 归档到 `archive/2026-11-21/`。
  先看 [PHONE-DIAL-2026-11-21.md](PHONE-DIAL-2026-11-21.md)；本审阅包的 01
  hero/strip 仍是 v0.0.1 的角色组装，没被替换。

### 02 · P1 / PRISM（0.00–4.94）

- **块**：标题行 → 19 格 filmstrip（`▶` 走带）→ framebuffer 40×24 预览 →
  左侧 stats（`14,400 cells` / `dirty 1,024` / `runs 96` / `prev 13,376`）→
  右侧 pipeline 五段 + 资产名 + composite 进度 → 底部 `contact → key → half-block → ansi`
  / `[ AWAKE ] terminal online` → `bundle v3 · 198f · 160×90 · 30fps · 4.94s`。
- **活的值**：`frame %03d/148`、`tick`、`phase`（pose-03 loading → scanline 18f →
  pose-04 clear）、`stage`、filmstrip 的 `▶`、framebuffer、composite 百分比。
- **固定的**：`14,400 cells`、`dirty 1,024`、`runs 96`、`prev 13,376`、`23.8 KB/frame`；
  `dirty/runs/prev` 是示意值（`prev = 14,400 − 1,024` 是自洽的）。
- **已改（P2-1）**：底部改成 `bundle v3 · src 198f → 148 ticks · 160×90 · 30fps · 4.94s`，
  把「源束 198 帧」和「段轴 148 tick」分开；header 的 `awake-loading 198f` 保留，底部负责解释。
- **审阅点**：`23.8 KB/frame` 与 14,400 cells 的关系（半块 + ANSI 后是可能的），
  如果被问到要能解释。

### 03 · P2 / SELF-CHECK（0.00–4.94）

- **块**：POST 进度条 + 8 行自检 + `POST complete` + `[ AWAKE ]`（4.75）+
  `contact-sheet-loading.png 148f` + 引擎链路 + frame/phase + 底部进度条。
- **8 行（2026-11-21 已按真机改）**：power `2x GPU online` / pcie `x8` / nvlink `n/a` /
  memtest `32768 MiB` / ecc `n/a` / sandbox `seccomp/netns/policy` / probe `gpu0..1 2/2` /
  POST complete。
- **活的**：COMPOSITE 百分比、逐行出现（0.2 + 0.12/行）、probe 在 1.75 变 `[ OK ]`、
  `[ AWAKE ]` 4.75。
- **已改**：顶部 label `POST` → `COMPOSITE`（bar 是整段进度，不是 POST 步骤）；
  probe 行 1.75 s 后 `[ .. ]` → `[ OK ]`；`phase(t).ljust(15)` 清掉 `clearng` 尾部。
- **已改（P2-13）**：`ecc clean` → `ecc n/a`（消费级笔记本没有 ECC；runtime 自检报 n/a）。

### 04 · P3 / WEIGHTS（0.00–4.94）

- **块（2026-11-21 已按真机改）**：modem 头（`ATDT 555-0117` / `carrier locked` /
  `CONNECT 56000` / `dial-tone`）→ `mmap model.safetensors 3.8 GiB` → `shard 01/08` →
  `params loaded 7.2B / 7.2B` → `active 3.2B decode · 0.8B prefill` →
  `KV 0.5 MiB/token · ctx 8192 · q4_k_m` → `gpu0 sm_89 · nvlink n/a · batch 8` →
  decode/prefill/kv/runtime 四条 bar → `state active` / `prefill queued` → 资产名 →
  `[ AWAKE ]` 4.75。
- **活的**：shard 1.6–2.6、params 2.2–3.0、四条 bar、`[ AWAKE ]`。
- **已改（P1-3）**：`sm_120` → `sm_89`（RTX 4060 Laptop / compute 8.9）；
  `nvlink 8/8` → `n/a`。
- **已改（P2-12）**：为了让 p3 和 fastfetch 的实时 `MEM 8.29 GiB / 30.95` 自洽，模型改成
  7.2B **q4_k_m**（`mmap 3.8 GiB`）+ KV `0.5 MiB/token × 8192`（4 GiB），合计 ≈7.8 GiB；
  如果更想要 32k/bf16 的「大模型」观感，可以回退，但要把 p3 说成另一台/虚拟 runtime。

### 05 · STATUS（0.00–4.94）

- **一行**：`ELYMS // PRISM` · `00:04.94 / 00:04.94` · 30 格进度 · `frame 148/148` ·
  `[ OK ]`（4.80）· `composite 100%` · `pose-04 clear`。
- **活的**：时间、进度、frame、`[ OK ]`、composite、phase。
- **审阅点**：只有 23 px 高；在 1080p 里 12 px 字。它是「氛围条」还是「要读的信息」？
  如果是后者，1 行可能不够；如果是前者，现在没问题。
- **审阅点**：4.90 时它还显示 `00:04.88`（seg2-old 从 4.88 起，12.5 Hz 重绘），
  4.94 才跳到 4.94。这个 0.06 s 的滞后在成片里几乎看不到，但知道一下。

### 06 · CHAR / seg2（4.94–19.45）

- **束**：`seg2-fx-base` 436f；pose-04-talk →（5.407）pose-06-talk →
  （15.81）pose-05-boil 一轮 88f →（18.74）pose-04-talk。
- **动线**：5.24–5.59 左→右；12.34–12.81 卡面 linescan + 块状 materialise；
  12.84–13.24 右→左；卡面之后常驻扫描线 + 摩尔纹 + 偶发 1 px 残行/脏块。
- **审阅点**：右移/回左的 0.35/0.40 s 速度；pose-06 的亮线/块 corrupt 强度；
  卡面重写 0.47 s 的节奏；**永久扫描线/摩尔纹**要不要这么重（16.00 的 hero 最明显）；
  pose-05-boil 的一轮 88f 是否要循环更久（现在 2.93 s 正好一轮）。
- **审阅点**：5.61 之后 char 在右列，但 5.61–7.54 整屏被菜单糊掉；char 也被糊。
  这是菜单的全局效果，不是 char 的问题。

### 07 · FETCH（5.61–12.89）

- **真 fastfetch**：`env -u NO_COLOR fastfetch --pipe false -l Omarchy --logo-padding 0
  --logo-padding-right 1 --config seg2-fastfetch80.jsonc`；Catppuccin 色；
  先 162×20（1296×480），7.54 收到 80×20（640×480）。
- **内容**：`zcai@Rog-Zephyrus-M16` / OS / KERNEL / WM / SHELL / TERM / CPU / GPU ×2 /
  MEM / DISK / UPTIME / PACKAGES / SWAP / PROCS / LOAD / 色块。
- **P0（2026-11-21 已定）**：**真实用户名、主机名、`/home/zcai` 路径保留**——
  发起人把真实机器信息当个人水印，不遮、不改。
- **可读性（2026-11-21 已定）**：宽版 5.61–7.54 被菜单糊掉，**保留**——这是
  Omarchy 真机效果；宽版只作纹理，80 列版才是可读信息。
- **真实 vs 虚构（2026-11-21 已定）**：p2/p3 已按本机真实数据改（2 GPU / x8 / n/a /
  sm_89 / 13.4 GiB / 0.5 MiB/token），和 fastfetch/btop 的硬件口径一致；剩下的
  「runtime 内存 vs fastfetch 实时内存」是 P2-12。

### 08 · BTOP（5.61–12.89）

- **真 btop**：`btop --config seg2-btop.conf --themes-dir tools/shot1`；
  `theme_background=false`，Catppuccin 主题；`update_ms=1000`；先 162×24，7.54 收到 80×24。
- **内容**：CPU 13th Gen i9-13900H / GPU0 RTX 4060 / GPU1 Iris Xe / mem / disks / net /
  proc（`User: zcai`、`/home/zcai/...`、`Hyprland`、`chromium`、`shot_play`、`grim`…）。
- **P0（2026-11-21 已定）**：和 07 同一类，**保留**；btop 的进程表（`shot_play`、`grim`、
  `gpu-screen-recorder`、`ElymsPrism` 路径）也保留，作为真实桌面的一部分。
- **可读性（2026-11-21 已定）**：宽版在菜单模糊期不可读，**保留**；80 列版可读，
  但 btop 的 80 列布局把 proc 表压到下半屏，读者的视线会被 `net` / `proc` 抢（P2-5）。
- **审阅点**：`BAT 100%` / `13:36` / `up 22:34` 是录制时的真实值；重录会变。
  如果要复用这条 base，时钟/uptime 不能当「设定」。

### 09 · MENU（5.61–7.54）

- **真 omarchy-menu**：root 菜单（前往… / 应用 / 学习 / 外观 / 触发 / 设置 / 安装 / 移除 /
  更新 / 关于 / 系统 / Voxtype）→ 输入 `aether` → `Aether 应用`；不回车。
- **效果**：打开时整屏被模糊/压暗，只有菜单是清晰的。这是 Omarchy/合成器的层效果，
  不是 foot 的 alpha。
- **审阅点**：**这是全片唯一一段中文 UI**。如果片子的 UI 语言是英文，菜单是「真实桌面」
  的例外；如果片子允许中文，没问题。需要定。
- **审阅点**：模糊强度。现在背景基本不可读；如果菜单只是「搜索 aether」的过场，
  这个强度是好的（焦点在菜单）；如果背景的 fetch/btop 要参与叙事，就太强了。
- **审阅点**：菜单位置在中偏左，和 aether 列（676–1316）有重叠；打开时它压住
  aether 列的位置，但 aether 列还没出现（7.76 才有），所以实际是压在 wallpaper 上。
  这一点没问题。

### 10 · AETHER（7.76–12.89）

- **块**：header（blueprint / mode / engine / source / target）→ PIPELINE 5 段 →
  TEMPLATE RENDER（queue / code / diff / checksums）→ PALETTE 8 色 → RUNTIME LOG 26 行 →
  APPLY footer。
- **活的值**：5 段进度、build 百分比、elapsed、queue 逐行 ok、code 滚动、
  palette reveal（2.85–4.55）、log（2.55 起每 0.13 s 一行）、APPLY 倒计时/`applied`。
- **关键文案**：`blueprint elyms-01 / night`、`engine 4.32`、
  `source wallpaper/elyms-01.png key #FF00FF alpha 0.65`、
  `target foot 1.22 / alpha-mode=default / pose-04-talk->06`、
  `contrast 4.51:1 anchors 16 dither off delta-e 2.1`、
  `wallpaper elyms-01.png 3440x1440 quantised to 16`。
- **审阅点**：`alpha 0.65` 是**角色窗**的 alpha，不是新三窗的 0.72；但同一屏的
  aether 自己也是 0.72。观众会不会以为「aether 在说自己」？可以把 `target` 写清楚
  （`character target`），或者接受这个双关。
- **审阅点**：`pose-04-talk->06` 只覆盖第一次换 pose；后面还有 pose-05/04。
  aether 是「这次 APPLY」的日志，不是全片姿势表；如果是这个意思，没问题。
- **审阅点**：`APPLY` 在 12.34，卡面全彩在 12.81；0.47 s 的差是「apply 触发重渲染」
  的节奏。是故意的吗？如果是，很好；如果不是，两个时间要对齐。
- **审阅点**：`templates 42` / `batch 42` / `phoneme 42` 三个 42 是同一 motif 还是巧合？
  现在看起来是刻意的「42」；如果观众数出来，会形成一个彩蛋，也可能显得偷懒。

### 11 · VOICE（13.29–19.45）

- **块**：header（voice-01 / elyms-01 / 48 kHz / 24 bit / stereo / take 03）→
  摘要（segment 14.51 s / 220 Hz / formant 16 / phoneme 42 / viseme 18）→ TRANSPORT →
  FORMANT SPECTRUM 8×76 + playhead → TRACKS（VOICE/FORMANT/PHONEME/ROOM）→
  PHONEME STREAM 10 行 → RENDER（bar / batch / formant / take / bus）→ LOG 8 行 → footer。
- **活的值**：transport 时间、playhead、当前 phoneme/formant/viseme、phoneme stream
  窗口、render 百分比、batch、elapsed、log。
- **已改**：header `14.51 s` → `segment 14.51 s`（transport 是段内时钟，不是 clip 长度）；
  `3.2x` → `3.37x`（14.51/4.30）；render elapsed 卡在 `RENDER_END`，不再从 4.3 s 涨到 5.3 s。
- **已改（P2-11）**：`render batch 18/42` 的日志从 9.20 移到 10.44；10.44 时 bar 正好
  是 `18/42`（(10.44−8.60)/4.30×42≈18）。
- **已改（P2-14）**：voice log 8.60 改成 `voice bus linked`；配合 voice 行 8.90 `linked`、
  audio 9.20 `locked`，形成 linked → locked 的顺序。`batch 42/42` 和 `phoneme 42` 的撞号
  仍保留（只是撞号，不是错误）。

### 12 · AUDIO（13.39–19.45）

- **块**：header（AUDIO // PIPEWIRE 1.6.10 / graph 42 · 48 kHz）→ server 行 →
  DEVICES 4 / SOURCES 4 / SINKS 3 / CLIENTS 2 / PROBE 1。
- **活的值**：逐段 reveal（devices 13.39–13.59 / sources 13.59–13.76 / sinks 13.76–13.92 /
  clients 13.92–14.09 / probe 14.24）；`locked` 14.14 起把 voice-bus 行高亮；
  clients 的百分比跟 render 进度。
- **已改（P2-6）**：server 行改成 `48 kHz · 13/42 nodes`，header 的 `graph 42` 保留；
  42 是总数、13 是当前列出的 node，读起来自洽。
- **已改（P2-14）**：voice log 13.54 改成 `voice bus linked`；audio 14.14 才 `bus locked`，
  形成 linked → locked 的顺序。
- **真实设备名（2026-11-21 已定）**：`AD107 HDMI Audio` / `USB Composite` /
  `Built-in Audio` 和 p2/p3 的本机真实口径一致；保留。

### 13 · RENDER（13.49–19.45）

- **块**：header（RENDER // QUEUE / EBU R128 · 48 kHz）→ TAKES 01–04 →
  LOUDNESS（I / LRA / TP / range + 4 条频谱）→ RENDER bar / batch / formant →
  LOG 6 行 → footer。
- **内容**：01 wakeup ok −14.2/−1.1；02 theme ok −13.8/−1.0；03 voice-01 run/ok
  −14.0/−1.0；04 voice-02 wait --/--；I −14.0 / LRA 4.2 / TP −1.0 / range 12.8 dB。
- **审阅点**：`04 voice-02` 是下一段的伏笔还是误留？shot1 只有一条 voice；
  如果 04 是为 shot2 埋的，可以在 log 里写清楚；如果不是，建议删掉/改成
  `04 (next)`。
- **已改**：`3.2x` → `3.37x`（和 voice 同源）；`batch 18/42` 日志从 9.20 移到 10.44
  （P2-11），和 bar 对齐。
- **审阅点**：01/02 的 `wakeup` / `theme` 和 seg1/shot0 的 take 对得上，很好；
  03 的 `-14.0 LUFS` 与 voice 一致，很好。

---

## 5. 首轮发现（按优先级）

> 「确定要改」是代码级自洽问题；「需要你定」是口味/世界观/发布口径；
> 「可以不改」是知道就好。**没有把素材许可写成闸门**——按宪章 §6，公开口径由发起人定，
> 这里只记录事实。

### P0 · 隐私 / 发布事实

| # | 事实 | 在哪 | 决定（2026-11-21） |
| --- | --- | --- | --- |
| P0-1 | 真实 `zcai@Rog-Zephyrus-M16`、`User: zcai`、`/home/zcai/...`、`ElymsPrism` 路径进成片 | FETCH 7.76–12.89；BTOP 同段 | **保留**：发起人接受真实机器信息作为个人水印；不遮、不改 hostname/user。 |

### P1 · 可读性 / 自洽（2026-11-21 已处理）

| # | 问题 | 位置 | 状态 / 怎么改的 |
| --- | --- | --- | --- |
| P1-1 | 菜单打开时整屏模糊，fetch/btop 宽版 5.61–7.54 不可读 | MENU / FETCH / BTOP | **保留**：Omarchy 真机效果；接受宽版只作纹理，80 列版才是可读信息。 |
| P1-2 | p2 的 `[ .. ] probe gpu0..7` 变绿后仍是 `[ .. ]` | P2 1.75 s 起 | **已改**：1.75 s 后变 `[ OK ]`，值 `2/2`。 |
| P1-2b | p2 的 `pose-04 clear` 尾部留着 `ng`/`ing`，成片里是 `pose-04 clearng` | P2 3.5667 s 起 | **已改**：`phase(t).ljust(15)`（`pose-03 loading` 是 15 字符，14 会剩最后一个 `g`）。 |
| P1-2c | p2 顶部 `POST` bar 4.80 才 100%，但 `POST complete` 2.0 就出现 | P2 | **已改**：label `POST` → `COMPOSITE`；bar 仍是整段进度。 |
| P1-3 | p3 的 `gpu0 sm_120` 与 RTX 4060（sm_89）不符；`32768 MiB` / `1.5 MiB/token` 与本机内存打架 | P3 | **已改**：`sm_89`；`mmap 13.4 GiB`；`KV 0.5 MiB/token`（P2-12 再降到 `3.8 GiB` / `ctx 8192` / `q4_k_m`）。 |
| P1-4 | VOICE header `14.51 s` / `3.2x` 与 transport 8.60–14.51、render 4.30 s 对不上 | VOICE | **已改**：header `segment 14.51 s`；`3.37x`；render elapsed 卡在 4.3 s（不再随 t 涨到 5.3 s）。 |
| P1-5 | p2/p3 的 `8x GPU / nvlink 8/8 / gpu0..7` 与 fastfetch/btop 的真实 1 dGPU + 1 iGPU 冲突 | P2/P3 vs FETCH/BTOP | **已改**：`2x GPU` / `pcie x8` / `nvlink n/a` / `probe gpu0..1 2/2`；p3 `gpu0 sm_89 · nvlink n/a`。 |

**P1 改动记录**

| 文件 | 改动 | 旧 → 新 |
| --- | --- | --- |
| `tools/shot1/seg1-tui-prism.py` | p2 顶部 bar label | `POST` → `COMPOSITE` |
| 同上 | p2 自检行 | `8x GPU` / `x16` / `8/8` / `gpu0..7` → `2x GPU` / `x8` / `n/a` / `gpu0..1` |
| 同上 | p2 probe | 固定 `[ .. ]` → 1.75 s 后 `[ OK ]` |
| 同上 | p2 phase 尾部 | `phase(t)` → `phase(t).ljust(15)` |
| 同上 | p3 权重 | `32768 MiB` → `13.4 GiB`；`1.5` → `0.5 MiB/token`；`sm_120` → `sm_89`；`nvlink 8/8` → `n/a`（P2-12 再改 `3.8 GiB` / `8192` / `q4_k_m`） |
| 同上 | legacy A/C + merged pane | 同步成 2 GPU / x8 / n/a / 13.4 GiB / 0.5 MiB/token |
| `tools/shot1/seg2-voice-tui.py` | 段长 label | `14.51 s` → `segment 14.51 s` |
| 同上 | 实时倍率（3 处） | `3.2x` → `3.37x` |
| 同上 | render elapsed | `min(t, TAKE_END)` → `min(t, RENDER_END)`，卡在 4.3 s |
| `tools/shot1/seg2-render-tui.py` | 实时倍率（3 处） | `3.2x` → `3.37x` |

**参数来源（本机实测，2026-11-21）**

| 事实 | 值 |
| --- | --- |
| GPU | RTX 4060 Laptop GPU / 8188 MiB / compute 8.9（sm_89）/ PCIe 4.0 x8；外加 Iris Xe |
| NVLink | 无（`n/a`） |
| RAM | `MemTotal` 32453888 kB ≈ 30.95 GiB；安装 32 GiB |
| Model | 7.2B bf16 ≈ 13.4 GiB；KV 0.5 MiB/token × 32768 ≈ 16 GiB；合计 ≈29.4 GiB |
| Voice render | 8.60→12.90 = 4.30 s；14.51 / 4.30 = 3.37x |

**前后对照**：`work/shot1/preview/p1-before-after.png`（P2/P3/VOICE/RENDER 的
旧/新 TUI 截屏，时间点 p2/p3=4.55 s，voice/render≈13.9 s）。这是 PTY 截屏 +
ANSI 重绘，不是 foot 成片；v0.0.1 成片当时要等 DP-1，**2026-11-21 15:42 已在 eDP-2 录完 2K**（见 2K-RERECORD §8）。

### P2 · 布局 / 文案 / 口味（2026-11-21 已处理）

| # | 问题 | 位置 | 状态 / 怎么改的 |
| --- | --- | --- | --- |
| P2-1 | p1 同屏 `148` 与 `198`（timeline vs source） | P1 | **已改**：底部 `bundle v3 · src 198f → 148 ticks · …`；单张 `work/shot1/preview/frames/p1-p2.png` |
| P2-2 | 右列 AUDIO/RENDER 底边 1080，角色/VOICE 底边 1092，差 12 px | S6 | **保留**：右列是 528+528+12 的两窗网格；要补到 1092 就得改 22 行或中间 gap，破坏 cell 对齐 |
| P2-3 | p1/status 是 162 格（1296 px），内容 160 格，右侧 16 px 空白 | S0 | **保留**：162 格让 p1/status 右边缘和 p3 对齐；内容仍是 160 格 |
| P2-4 | 菜单是中文，其余 UI 是英文 | MENU | **保留**：真机 Omarchy 菜单；换英文要改 locale/重录 |
| P2-5 | btop 进程表暴露 `shot_play` / `grim` / `gpu-screen-recorder` / `chromium` | BTOP | **保留**：真实桌面的一部分，和 P0 的个人水印一致 |
| P2-6 | AUDIO `graph 42` / `42 nodes` 只列 13 个 | AUDIO | **已改**：server 行 `48 kHz · 13/42 nodes` |
| P2-7 | RENDER `04 voice-02 wait` 在 shot1 没有对应 take | RENDER | **保留**：take 04 是 p04/下一段的伏笔；VOICE log 13.80 `take 04 queued` 和它一致 |
| P2-8 | CHAR 卡面永久扫描线/摩尔纹；16.00 最明显 | CHAR | **保留**：这是角色卡面的观感；强度如果你要减，下一轮说 |
| P2-9 | aether `alpha 0.65` vs 新三窗 0.72；`APPLY` 12.34 vs 卡面全彩 12.81 | AETHER | **保留**：0.65 是 `character target`；APPLY 12.34 触发 0.47 s 重渲染，节奏是有意的 |
| P2-10 | STATUS 只有 23 px / 12 px 字 | STATUS | **保留**：1 行氛围条；要变成信息条得改布局 |
| P2-11 | VOICE/RENDER 的 `batch 18/42` 日志在 9.20，但 bar 在 9.20 只有 6/42 | VOICE/RENDER | **已改**：日志移到 10.44（此时 bar 正好 18/42） |
| P2-12 | fastfetch 实时 `MEM 8.29 GiB / 30.95`，p3 却声明 13.4 GiB 模型 + 16 GiB KV | FETCH vs P3 | **已改**：7.2B **q4_k_m** `mmap 3.8 GiB` + KV `0.5 MiB/token × 8192`（4 GiB）≈7.8 GiB，落在 8.29 里 |
| P2-13 | p2 `ecc clean` 在消费级笔记本上可能没有 ECC | P2 | **已改**：`ecc n/a` |
| P2-14 | VOICE `voice bus linked`（8.90）/ AUDIO `bus locked`（9.20）/ voice log `voice bus locked`（8.60） | VOICE/AUDIO | **已改**：voice log 8.60 改成 `linked`；audio 9.20 才 `locked`，形成 linked → locked |

**P2 改动记录**

| 文件 | 改动 | 旧 → 新 |
| --- | --- | --- |
| `tools/shot1/seg1-tui-wide.py` | p1 底部 | `198f` → `src 198f → 148 ticks` |
| `tools/shot1/seg1-tui-prism.py` | p2 ecc | `clean` → `n/a` |
| 同上 | p3 模型 | `mmap 13.4 GiB` → `3.8 GiB`；`ctx 32768 · bf16` → `ctx 8192 · q4_k_m` |
| `tools/shot1/seg2-audio-tui.py` | node 计数 | `42 nodes` → `13/42 nodes` |
| `tools/shot1/seg2-voice-tui.py` | log 8.60 / 10.44 | `voice bus locked` → `linked`；batch log 9.20 → 10.44 |
| `tools/shot1/seg2-render-tui.py` | log | batch 9.20 → 10.44 |

**P2 保留项的理由**：P2-2/P2-3 是 22 行 cell 网格的取舍；P2-4/P2-5 是「真机 Omarchy +
真实桌面」；P2-7 是 take 04 的伏笔；P2-8 是角色卡面观感；P2-9 是 character target 和
APPLY 的重渲染节奏；P2-10 是 1 行氛围条。要改哪条，下一轮点名即可。

## 6. 建议的逐窗过法（一起过一遍）

> 这一节是最初的过法；2026-11-21 已完成 P0/P1/P2 的代码处理，下面保留作为
> 「DP-1 重录后复核」的顺序。

1. **先认布局**：`00-scene-map.png` → `01-window-board.png`。这一步只确认
   「哪个窗口在哪个状态出现」，不评内容。
2. **S0（0–4.94）五个窗口**：P1 → P2 → P3 → STATUS → CHAR(seg1)。
   这一组是「一台机器在 awake」的完整叙事；先过 P1 的 148/198，再过 P2 的 probe，
   再过 P3 的已改参数/内存口径（P2-12），再到 STATUS/CHAR 的观感。
3. **中段（5.61–12.89）四个窗口**：MENU → FETCH → BTOP → AETHER。
   先定「菜单模糊要不要」，因为它决定 fetch/btop 是信息还是纹理；再定 P0 隐私；
   最后过 AETHER 的 APPLY/卡面节奏。
4. **S6（13.29–19.45）四个窗口**：CHAR(seg2) → VOICE → AUDIO → RENDER。
   先过 CHAR 的永久扫描线和 pose-05，再过 VOICE 的 segment/3.37x（P2-11/P2-14），最后 AUDIO/RENDER
   的节点数/04 伏笔。
5. **收口**：把 §7 填完；确定要改的进一张 shot1 v0.0.2 的票（或直接改代码重录），
   重录后 `python3 tools/shot1/make_window_review.py --out work/shot1/review-v2`，
   两套同名文件并排看。

**2026-11-21 进度**：P0/P1/P2 已定。P1 改了 p2/p3/voice/render 的文本一致性；
P2 又改了 p1 的 `src 198f → 148 ticks`、p2 `ecc n/a`、p3 q4/8k、AUDIO `13/42`、
VOICE/RENDER 的 batch 日志 10.44、voice bus `linked`。前后对照：
`work/shot1/preview/p1-before-after.png` / `p2-before-after.png`。
**v0.0.1 的整片重录当时要等 DP-1 3440×1440**；**2026-11-21 15:42 已改在 eDP-2 录完 v0.0.2 2K**。

**为什么不是一张大 contact**：6 格 contact 只能看「整片走完是什么样」，看不到
「这个窗口从 0 到 4.94 怎么变」。窗口审阅的最小单位是**窗口 × 时间**，不是
**整帧 × 时间**。

**为什么 GIF 只给 12 段**：GIF 是看动效的（p1 走带、btop 刷新、aether 滚动、
voice 谱、render 频谱）；静态文案还是看 PNG hero/strip，GIF 的 128 色会吃掉细节。

---

## 7. 逐窗审核表（填这个）

> 结论填 ✅ 保留 / ✏️ 要改 / ❓ 要讨论；「要改什么」写一句就够。
> **2026-11-21：P0 保留，P1/P2 代码已改；下表只剩「DP-1 重录后复核」和保留项的最终确认。**

| # | 窗口 | 先看什么 | 结论 | 要改什么 / 备注 |
| --- | --- | --- | --- | --- |
| 01 | CHAR / seg1 | 组装、白闪、4.94 接缝、卡面 |  |  |
| 02 | P1 / PRISM | P2-1 已改 `src 198f → 148 ticks`；重录后复核 |  |  |
| 03 | P2 / SELF-CHECK | 已改 probe/`clearng`/COMPOSITE/2 GPU/`ecc n/a`；重录后复核 |  |  |
| 04 | P3 / WEIGHTS | 已改 sm_89/3.8 GiB/8k/q4_k_m；重录后复核 |  |  |
| 05 | STATUS | P2-10 保留（1 行氛围条）；4.88 滞后保留 |  |  |
| 06a | CHAR / 退场+右移 | 旧块右滑、角色右移、5.80 菜单 |  |  |
| 06b | CHAR / 换卡+回左 | 12.34–12.81 重写、12.84–13.24 回左、pose-05 |  |  |
| 07 | FETCH | P0 保留（个人水印）；宽版模糊保留 |  |  |
| 08 | BTOP | P0/P2-5 保留（真实桌面/水印） |  |  |
| 09 | MENU | P1-1/P2-4 保留（真机 Omarchy） |  |  |
| 10 | AETHER | P2-9 保留（character target / APPLY 节奏） |  |  |
| 11 | VOICE | 已改 segment/3.37x + batch 10.44 + bus linked；重录后复核 |  |  |
| 12 | AUDIO | 已改 `13/42 nodes`；bus locked 9.20 保留 |  |  |
| 13 | RENDER | 已改 3.37x + batch 10.44；P2-7 保留（take 04 伏笔）；P2-2 12 px 保留 |  |  |

---

## 8. 复跑

```sh
# 全套（scene map + board + 14 张 strip + 14 张 hero + 12 段 GIF）
python3 tools/shot1/make_window_review.py

# 只出某几个窗口（迭代时用）
python3 tools/shot1/make_window_review.py --only p2,p3,voice --skip-gifs

# 换一版 base（v0.0.2 重录后）
python3 tools/shot1/make_window_review.py \
  --video work/shot1/renders/shot1-full-1080p-bgm-v2.mp4 \
  --out work/shot1/review-v2
```

- 依赖：`ffmpeg` / `ffprobe`、ImageMagick 7（`magick` + `montage`）、
  Noto Sans CJK、JetBrainsMono Nerd Font（本机已有）。
- P1/P2 的 TUI 前后对照：`work/shot1/preview/p1-before-after.png`、
  `work/shot1/preview/p2-before-after.png`（本地；PTY 截屏 + ANSI 重绘，不是 foot 成片）。
  整片重录前先确认 DP-1 / 3440×1440。
- 生成物默认在 `work/shot1/review/`；`work/*` 不进 git，只有脚本和本文件进 git。
- 脚本里的 `WINDOWS` 是 v0.0.1 的几何/时刻；如果 v0.0.2 改了布局，改这份表。
- `char_x()` 仍保留 seg2.py 的两段 slide 常量；06a 已经改成全帧，不靠它跟窗口。
  如果 v0.0.2 改了移动时间，改 `CHAR_MOVE_RIGHT` / `CHAR_MOVE_BACK`。
- 裁切来自 1920×1080 成片（已经由 2000×1126 缩过 4%）；要像素级核对，
  用 raw take 或 `work/shot1/dry/` 的场景截图，不要用这套缩略图。
- GIF 是 6–15 fps / 128 色，只用于动效；颜色/细节以 PNG 为准。

---

## 9. 这套东西不覆盖什么

- **声音**：BGM / SFX / voice 的同步、响度、接缝；见 #40 和 `docs/film/`。
- **拼接**：seg1/seg2 的 1 帧接缝（583 vs 584）；见 `docs/film/shots/shot-01/README.md`。
- **素材许可 / 公开风险**：按宪章 §6 由发起人定；本文件只记录成片里出现了什么。
- **引擎侧**：`shot_play` 的契约、束、哈希；见 `docs/film/shots/shot-01/README.md` 的引擎验收。
- **观感调色**：这套 PNG 是成片直出，没有另做 LUT/对比；颜色以成片为准。
- **这一轮的边界**：P1/P2 的代码改动**还没进成片**；`work/shot1/review/` 仍是 v0.0.1
  的旧画面，`work/shot1/preview/p1-before-after.png` / `p2-before-after.png` 才是
  P1/P2 的 TUI 前后对照。
