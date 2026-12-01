# Shot 4 窗口审阅包（v0.0.4，2026-11-21）

> 目的：把 shot4 的 **3 段 / 12 个状态 / 29 个内容区域（26 块拼图按族算 3 个区域）
> + 5 个过渡**逐个过一遍——不是再看一遍 14.77 s 整片，而是「一个区域一张时间条 +
> 一张原尺寸 hero + 关键区域一段 GIF」。
> 基线是定稿 base
> `work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4`
> （1920×1080 / **14.766667 s / 443 帧 / 30 fps** / BGM-only / 20,447,948 bytes /
> sha256 `725224bd…754600`）。
>
> 生成物在 `work/shot4/review/`（本地，不进 git）；生成器
> `tools/shot4/make_window_review.py` 可复跑。**套件里的图是 v0.0.4 base
> 的 1080p 代理，不含 23:50 之后的源码改动**；2K base 出来后再跑一套。
>
> **2026-11-21 23:30 首轮审阅包；23:55 内容审（§7.5）；23:50–24:00 已按 §0.6 执行
> C1–C9 + P1/P2 默认项**（源码改动见 [2K-BUILD](2K-BUILD-2026-11-21.md) §8）。结论填 §7；
> P0/P1/P2 在 §5，都标了「确定要改 / 需要你定 / 知道就好」。
>
> **重点**：§2.5 专门处理 **shot3 → shot4 的 warning handoff 时钟**。
> 方案在 [docs/film/shots/shot-03/2K-RERECORD-2026-11-21.md](../shot-03/2K-RERECORD-2026-11-21.md) §6；
> 当前 v0.0.4 **没有按那个方案做**（它用的是 film v1 的 18 帧循环），这是本包唯一的 P0。
>
> **边界**：shot4 目前**只有 1080p**；2K 由发起人另做。按
> [2K-RERECORD §10](../shot-03/2K-RERECORD-2026-11-21.md) 的决定 #3，
> 已定范围是**不补 1080p v0.0.5、只做 2K 母版**；§2.5 / §7 第一问是把这条
> 再确认一次（A 是例外选项）。本包用 1080p 成片裁切，2K 不能把 1080p
> 坐标直接放大用。

---

## 0.5 已定前提（这轮不重开）

| # | 项 | 已定值 | 出处 |
| --- | --- | --- | --- |
| D-A | 段轴 / 时长 | seg1 overload 5.20（4.20 sync + 1.0 clean 尾）+ seg2 v3.3 7.59 + friendship B2 1.98 = 14.767 | [DECISIONS 2026-11-20](DECISIONS-2026-11-20.md) |
| D-B | seg2 | clean pose 壁纸 → v2 glass 四 pane；满屏 154 行日志；pose 01/04/05 轮换；real-form picker；5.70 切 Elyms1；最后 0.5 s 铺开 | [SEG2-NOTES](SEG2-NOTES-2026-11-20.md) |
| D-C | friendship B2 | 30 窗；`我们做朋友吧！！！` / `一起玩吧！！` / `你愿意吗？` / `好呀` ×2；pose-06-talk；整屏抖动/RGB split/淡闪；窗口自身不晃 | [DECISIONS E11/E12](DECISIONS-2026-11-20.md) |
| D-D | 转场 | **只做 seg1→seg2**：f145–f155 全局像素/颗粒 glitch + 1–3 px shake；seg2→B2 硬切；无 CRT | [docs/film/shots/shot-04/README.md](README.md) |
| D-E | warning handoff | shot3 尾与 shot4 头**共用同一 warning 渲染器 / 全局时钟**；shot4 从 `t=5.2+i/30` 继续；切点仍 41.61；2K 由发起人另做 | [2K-RERECORD §6 / §10](../shot-03/2K-RERECORD-2026-11-21.md) |

> 这些已经拍过板；§5 不再把它们当开放问题，只查「有没有真的做到」。

---

## 0.6 决策记录（2026-11-21 23:37–23:55，发起人）

> 「是的不做 1080P 的，只做 2K 版本的；现在都是做 2K 素材。」

| # | 项 | 结论 |
| --- | --- | --- |
| **D-P0** | 1080p 接缝 | **B：只做 2K，不补 1080p v0.0.5**。1080p cut 保持现状（13.32 不修）；2K 开场用 `handoff-2k/` 29 帧 |
| D-P1 | 光标 | 补入场（P1-1） |
| D-P2 | sync 时点 | 保留 4.20（音乐点）；不提前到 4.02 |
| D-P3 | B2 背景 | 减到约 −15%：**1.0 亮度 / 0.02 wash / vignette 0.16**（1080p 实测 **−14.4%**） |
| D-P4 | `好呀` | **`dialog_play` z 150→130**，让 ok1/ok2 画在它上面；帧内没有 400×230 的空位可完全挪开，所以用 z-order |
| D-P5 | 2K warning 源 | `t=5.2+i/30` + S=4/3；seg1 红底用 handoff `f028`（t=6.133，离点击 0.033 s） |
| D-P6 | 确定要改 | P1-2 palette 从 hex 取色；P1-3 pose 标签右对齐；P2-2 数字按 §7.5 的 2K 字符串清单 |
| D-P7 | 默认保留 | P1-5 SYNC 正文保持纹理；P1-7 scrim 205→190；P1-8 保留 8 echo；P2-1 nvim 循环到 7.59；P2-9 壁纸硬切记档。**P2-12 不在此列**，见 O2 |

**2K 前提**（同 shot3 的 4/3 重排）：

| 项 | 值 |
| --- | --- |
| 画布 | 2560×1440 / 30 fps / 4/3 |
| bar | 无（inside mode，同 shot3；1080p cut 也没有） |
| 坐标/字号 | 1080p 坐标 ×4/3；字号原生 2K，不放大 |
| 开场 | `warning_frame(5.2+i/30)`，29 帧，2560×1440 |
| seg1 红底 | handoff `f028`（t=6.133）的 2K 帧（不用 shot3b-05.00.png 放大） |
| 切点 | 41.61 不动；验收 41.567→41.600 MAE ≤2 |
| B2 | 30 窗 ×4/3；背景用 2K seg2 tail |
| 素材 | Elyms1 2208×1404 → 1.16×；clean pose 160×180 → 16×（NEAREST） |

**O1 / O2 已定（2026-11-21 23:37）**：

- **O1 = 接受放大裁剪**：Elyms1 2208×1404 → 2560×1440，1.16× 放大 +
  上下各裁 ~94 px（`ImageOps.fit` 居中）。不找更大的源。
- **O2 = 保持竖构图**：2K 仍是「她 1280 px + 左右各 640 px mirror」，
  不重排 26 块、不放大裁头脚。

其余按上表默认；如果有相反意见，现在说。

**2026-11-21 23:50 已执行**：C1–C9、P1-2 / P1-3 / P1-4 / P1-6 / P1-7、
P2-1 / P2-2 已在源码落地；P1-1 由 `tools/shot4/make_opening_2k.py`
补 29 帧 opening 的光标。2K 的 seg2 / B2 重排与整条渲染还没做，施工单见
[2K-BUILD-2026-11-21.md](2K-BUILD-2026-11-21.md)。

---

## 0. 一分钟结论

- shot4 不是「一个画面」，是 **3 段 / 12 个状态 / 29 个内容区域 + 5 个过渡**（§2 / §3）。
  29 个区域里：warning 与 Nanally 桌面是 **shot3 继承**；seg1 是 **26 块拼图
  （face + 13 身体块 + 12 镜像条）+ 8 个边缘 echo + ACCESS DENIED + SYNC 100%**；
  seg2 是 **4 个 glass pane + picker + 壁纸 + 闪/铺开**；B2 是 **30 个窗口 + impact**。
- 一张 14.77 s 的 contact sheet 只覆盖整片的十几格，**看不到**：0.967 的 warning→seg1
  缝、光标从哪来、26 块里哪块在 3.20 还压着她的身体、picker 的选中顺序、
  4.02–4.20 已经修完却等到 4.20 才闪、B2 的 `好呀` 被 `一起玩吧！！` 压住。
  这套包补的就是这些。
- 首轮扫出 **1 个 P0（warning handoff / 2K 基线）**、**8 个 P1（自洽/可读）**、
  **12 个 P2（布局/口味）**（§5）。
- 首轮最值得看的 5 件事：
  1. **warning 的时钟（P0-1）**：v0.0.4 开场是 film v1 的 18 帧循环
     （shot3 local 4.62–5.22）拉到 29 帧，再叠一条 `linescan`；而 shot3 v0.0.2
     的 handoff 是 `t=5.2+i/30` 的共享渲染器（36 px 正文 + 第二行）。
     **当前 1080p cut 的 41.61 帧差 13.32**；2K 若直接接，内容差 11.74。
  2. **光标（P1-1）**：0.90/0.933 画面上没有光标，0.967 一帧带着点击涟漪
     出现在 (1640,545)——v0.0.4 换掉 0–0.933 后，seg1 里 0.50–0.92 的
     光标入场被吃掉了。
  3. **Palette（P1-2）**：中列 8 个色块在 5.70 前用的是 Catppuccin 角色色，
     标签写的却是 elyms 的 hex；7/8 对不上。
  4. **B2 的 `好呀`（P1-4）**：ok1/ok2 被 `一起玩吧！！` 压住左半，
     只露出右边的心形；最后两句话读不到。
  5. **pose header（P1-3）**：右上 `talking` 从 x=536 起画，被 576 宽的面板
     裁成 `talkin`。

- 建议的过法：先看 `00-scene-map.png` 认状态，再看 `01-window-board.png`
  认窗口，然后按 §6 一个状态一个状态过。

---

## 1. 怎么用这套东西

| 文件 | 用途 |
| --- | --- |
| `work/shot4/review/00-scene-map.png` | 12 个状态 × 4 个时刻 = 48 格全帧：先认「什么时候屏幕上有什么」 |
| `work/shot4/review/01-window-board.png` | 29 个区域 + 5 个过渡各一张 hero 的 contact board |
| `work/shot4/review/02-seg1-tile-map-clean.png` | 26 块拼图的**终局网格**（4.60 s，clean），每块一条 tag/rect/标题 |
| `work/shot4/review/03-seg1-tile-map-wrong.png` | 同 26 块在 **3.20 s** 的错片段/错位状态（一条条对） |
| `work/shot4/review/04-echo-map.png` | 8 个边缘 echo 的 rect / 出生时间 / 可见比例 |
| `work/shot4/review/05-b2-window-map.png` | B2 的 30 个窗口（7 pastel + 6 big + 13 inner + 4 edge） |
| `work/shot4/review/windows/NN-*.png` | **主审阅面**：同一区域 4–8 个时刻的时间条，标签是成片秒 |
| `work/shot4/review/windows/hero-*.png` | 每个区域的 hero 原尺寸裁切，读小字用（时间条是缩过的） |
| `work/shot4/review/gifs/*.gif` | 关键动效（点掉 warning、脸块、遮挡、晚到盖脸、deny、sync、glitch、nvim/lazygit/日志、切主题、picker、铺开、B2 对话框/impact） |
| `work/shot4/review/manifest.json` | 产物清单 + 源片 sha256 + 每个区域的 times |

**建议的审阅动作**：每个区域只回答三件事——

1. **内容**：这些字/数/时间/版本可信吗？和别处对得上吗？
2. **可读**：在 1080p 成片里，观众真的读得到吗？读不到是「纹理」还是「信息」？
3. **去留**：保留 / 改文案 / 改数值 / 改布局 / 删掉。

回答直接写在 §7 的表里（✅ / ✏️ / ❓），或者按编号回我。

**一个时钟**：本文所有标签是**成片 t，0.00–14.7667 s**。段内时间换算：

```text
seg1   本地 t = 成片 t                 (0.000–5.200)
seg2   本地 t = 成片 t − 5.200         (0.000–7.590 设计；见下)
B2     本地 t = 成片 t − 12.800        (0.000–1.9667)
```

**帧边界**（按 443 帧实际取样，和设计秒差半帧以内）：

| 段 | 帧 | 设计时长 | 最后取样 | 说明 |
| --- | --- | --- | --- | --- |
| seg1 | f000–f155（156） | 5.200 | 5.167 | f156 = 5.200 是 seg2 第一帧 |
| seg2 | f156–f383（228） | 7.590 | 7.567 | 7.600 帧长；设计的最后 0.023 s 没有帧 |
| B2 | f384–f442（59） | 1.980 | 1.933 | 12.800–14.767；最后 0.033 s 是尾 hold |

所以「12.80 交给 B2」在帧上是 f383（12.767）→ f384（12.800）；铺开的最后
0.023 s 没被渲染，但 7.567 时铺开已经 99.4%，看不出来。

**warning 的 handoff 时钟是例外**：它用的是 shot3 B 段本地时间
`5.2 + i/30`，见 §2.5。段内时间在括号里写本地值。

**几何**：所有 rect 用 1080p 成片屏幕 px。源片是 1920×1080 直接合成，
没有 shot2 那种 layer 缩放。

---

## 2. 时钟与十二个状态

| 状态 | 成片 t | 画面 | 窗口 |
| --- | --- | --- | --- |
| **S0** 接缝 / warning | 0.000–0.967 | shot3 尾状态循环：Nanally + 红 warning + 一条移动红线 | WARNING · WALLPAPER |
| **S1** 点击 / 第一块 | 0.967–1.40 | 光标点击、闪、脸块从 warning 矩形弹到她的脸 | WARNING · CURSOR · FACE · COVER · WALLPAPER |
| **S2** 乱飞 / 遮挡 | 1.40–2.40 | 6 块遮挡压身、7 块先堆中间、其余画外飞入 | TILE GRID · COVER · LATE · ECHOES · DENY |
| **S3** 错片段 | 2.40–3.45 | 头发槽显示整个人 / 胸口槽显示头发 / 袖子槽显示脸；2 块晚到盖脸 | TILE GRID · COVER · LATE · DENY · ECHOES |
| **S4** 修落位 | 3.45–4.20 | 遮挡块 3.42–3.52 让开；逐块修 3.21–4.02；deny 3.90–4.05 淡出 | TILE GRID · COVER · LATE · DENY · SYNC |
| **S5** 同步 / clean 尾 | 4.20–5.20 | 4.20 闪 + RGB；4.22 出 `RENDER // SYNC 100%`；全部 clean、继续 talk | TILE GRID · SYNC BLOCK · WALLPAPER |
| **S6** glitch | 4.833–5.200 | f145–f155 碎屏；5.200 硬切 seg2 | TILE GRID · SYNC BLOCK · GLITCH |
| **S7** seg2 桌面 | 5.200–9.150 | clean pose 壁纸 + 四块 v2 glass pane 依次 pop in | NVIM · LAZYGIT · LOG · PALETTE · POSE · WALLPAPER |
| **S8** picker | 9.150–10.820 | Omarchy image-picker：Catppuccin → Nanally → Stellarblade → Elyms | PICKER · 四 pane 被压暗 |
| **S9** 切主题 / hold | 10.820–12.290 | 10.90 闪 + accent 竖扫；壁纸硬切 Elyms1；pose 回 04；hold | POSE · NVIM · LAZYGIT · LOG · PALETTE · WALLPAPER · SWITCH |
| **S10** 铺开 | 12.290–12.790 | 四块 pane 向四周移动/放大/淡出，露出 Elyms1 | SPREAD · WALLPAPER |
| **S11** B2 | 12.800–14.7667 | 窗口雨 30 窗；`我们做朋友吧！！！` 起；`你愿意吗？`/`好呀` 收 | B2 × 7 + 23 终端 + IMPACT |

**状态里最容易漏的**：

- **0.967 是 v0.0.4 的缝**：0–0.933 是 film v1 的 warning 循环（shot3 local
  4.62–5.22），0.967 一帧进 seg1。光标在 0.90/0.933 都没有，0.967 直接带
  点击涟漪出现在 (1640,545)。
- **1.00 脸块盖住她**（450×475 @ (850,70)），1.95 停，**2.21 回终局槽**
  (720,160,480,500)。
- **6 块遮挡块压到 3.42–3.52 才让开**；2 块晚到 `hair-a1` 3.00 落 / 3.80 让，
  `hair-a3` 3.20 落 / 3.95 让。
- **全部错位在 4.02 修完，4.20 才 sync**——4.02–4.20 已经全 clean，
  4.20 的闪是对已经修好的画面拍的（P2-4）。
- **4.22 出 `RENDER // SYNC 100%`**；5.200 硬切；seg2 的 f156/f157 两帧
  完全相同（0.005），是 pane 还没出生时的 66 ms 静止。
- **picker 的四个选中**：9.15 Catppuccin（开）→ **9.55 Nanally** →
  **10.00 Stellarblade** → **10.25 Elyms** → 10.82 关。
- **10.90–11.07** 是闪 + accent 竖扫；壁纸在 10.90 一帧硬切。
- **12.29–12.79** 铺开；f382/f383 两帧几乎相同（0.004），干净桌面只保持约 0.1 s。
- **B2 12.800 起**：`friend_dialog` 13.35、`dialog_play` 13.57、
  `你愿意吗？` 14.38、`好呀` 14.50/14.56；14.767 收尾。
- **warning 的正文是「等等，你桌面上别的女人是谁？」**——和 shot3 的 B 消息
  同一句；它是 clue，不是新文案。

---

## 2.5 warning 的 handoff 时钟（本包重点）

### 2.5.1 方案原文

[docs/film/shots/shot-03/2K-RERECORD-2026-11-21.md](../shot-03/2K-RERECORD-2026-11-21.md)
§6.3（2026-11-21 定，决定 #3「只做 2K 母版」）：

1. 把 `scene_b.draw_strip` + `post_b` 的 warning 部分抽成
   `warning.py`（或 `scene_b.warning_frame(t)`）：**纯函数、只吃全局 t**，
   不改状态；profile-aware，S=1 是 1080p，S=4/3 是 2K。
2. shot3 的 13.35–15.233 继续用它；shot4 的开场 0–0.967 s 用
   `t = 5.2 + i/30` 生成 29 帧，替换掉现在的 18 帧循环。
3. shot4 的点击仍在 0.967 s；点击闪白盖住交接，后面的 seg1/seg2/friendship 不动。
4. 1080p 先验证 → `shot4-v0.0.5-1080p-bgm.mp4`（只换开头 29 帧，BGM 原样），
   量 41.567→41.600 的帧差；目标 ≤2。
5. 2K 复用：shot3 v0.0.2 用同一个模块出 2K warning；shot4 未来 2K 化时用
   `t=5.2+i/30` + S=4/3 直接接，不再猜相位。
6. 音频一起修：shot3 BGM 到 41.583，shot4 BGM 从 41.610 起，27 ms 空隙；
   按 #40 在成片铺连续 BGM。

已经落地的部分：`tools/shot3/scene_b.py` 的 warning 已经是 2K/1080p
profile-aware；`work/shot3/handoff-2k/` 有 29 帧
（`t=5.2+i/30`，2560×1440，`manifest.json` 记 `start_global: 41.61`）。
**shot4 这边没有接**。

### 2.5.2 当前 v0.0.4 实际做了什么

`tools/shot4/build_v0_0_4.py`：

- 从 `work/film/renders/elyms-shot1-4-1080p-voice-bgm.mp4` 的 **41.0–41.6**
  抽 **18 帧**（shot3 local 4.62–5.22，还是 shot3 **v0.0.1** 的 warning）；
- 循环拉到 **29 帧**（0.967 s，约 1.6 次）；
- 每帧再叠一条 `linescan()`：`arr*0.90 + [255,30,80]*0.10`、
  `arr[::4]*0.90`、一条 6 px 亮线；
- 从第 29 帧起直接用 v0.0.3 的 seg1/seg2/B2。

也就是说：**相位从 shot3 local 5.166 退回到 4.62**（-0.55 s），
**多了一层 linescan**（film v1 的 41.450–41.750 本来带一层），
**warning 内容还是 v0.0.1 的 24 px 无第二行**。

注意：4.62–5.22 这段 warning 已经基本静止（逐字 14.15 就结束），所以
**相位倒退本身的帧差不大**（3.53）；真正把当前接缝推大的是 linescan 的
全局调色（11.44）。2K 那边更重的是字号/第二行的内容差（11.74）。

seg1 自己的红底也不是 live warning：`prototype_seg1.py:459` 用的是
`work/shot3/stills/shot3b-05.00.png`（**1080p still**，v0.0.1 的 warning），
点击后这张 still 随 `redp` 交叉到 clean Nanally。

### 2.5.3 量出来的差

| 对比 | MAE | 说明 |
| --- | --- | --- |
| shot3 v0.0.1 尾帧 f456 → shot4 f0 | **13.32** | 当前 1080p cut 的 41.61 接缝；正常步进 0.005–1.8 |
| shot3 f456 → film v1 41.0（未加 linescan） | **3.53** | 相位倒退本身的差：warning 已静止，只差编码/一帧 |
| film v1 41.0 → film v1 41.6 | **31.21** | film cut 自己的 41.450–41.750 wipe；不是当前接缝的相位差 |
| shot4 内部 f17→f18（18 帧循环重接） | **1.64** | 循环本身不炸——warning 动得慢，相位倒退主要被 cut 吃掉 |
| shot4 f28→f29（warning → seg1） | **25.73** | 点击 + 脸块 + 红底 still，闪白盖住 |
| film v1 41.0 → shot4 f0 | **11.44** | 同一源帧 + linescan 的调色差（红 +10%、其余 −10%） |
| shot3 v0.0.2 handoff f0（降到 1080p）→ shot4 f0 | **11.74** | 2K 新 warning（36 px + `SUBJECT: NANALLY · STATUS: UNRESOLVED`）vs 当前 24 px |
| handoff f0→f28 | **1.88** | 新 warning 在 0.93 s 内是连续的，没有 wipe |
| shot4 f155→f156（seg1→seg2） | **39.87** | 碎屏硬切 clean seg2，设计如此 |
| shot4 f383→f384（seg2→B2） | **53.99** | 硬切 + B2 背景 0.90 亮度/0.08 wash |

> 13.32 ≈ **3.53（相位/编码）+ 11.44（linescan 调色）**。共享渲染器把两者
> 一起解决：同一函数、同一 t、没有额外调色、没有循环。

### 2.5.4 三条后果

1. **当前 1080p cut（shot3 v0.0.1 + shot4 v0.0.4）**：41.61 有 13.32 的跳。
   因为两边都是 v0.0.1 的 warning 文字，**内容是对的**；差主要是 linescan 的
   红色调（11.44）+ 一点相位/编码（3.53）+ 光标入场被吃掉。
   要不要补 v0.0.5，是 §7 的第一问。
2. **2K 母版（shot3 v0.0.2 + shot4 2K）**：不能直接接。shot4 2K 的开场必须用
   `work/shot3/handoff-2k/` 的 29 帧（`t=5.2+i/30`，S=4/3），否则 24 px
   对 36 px、无第二行对第二行，差 11.74。
3. **seg1 的 `bg_red`**：2K 重做时不能把 `shot3b-05.00.png` 放大，要用
   `handoff-2k/f028.png`（t=6.133；或 `render_tail(5.2+0.967)`）做 2K 红底；
   否则 2K 的 seg1 一旦开始交叉就会露出台阶/旧字号。

### 2.5.5 选项（§7 第一问）

| 选项 | 做法 | 代价 | 结果 |
| --- | --- | --- | --- |
| A. 补 1080p v0.0.5 | 按 §6.3 步骤 4：只换开头 29 帧 + 光标；BGM 原样；量 41.567→41.600 | 小：29 帧重出 + 拼一次 | **不采用（2026-11-21 定）**：不做 1080p，只做 2K |
| **B. 只做 2K** | 2K 开场用 handoff-2k 29 帧；seg1 red 底用 handoff `f028`；切点仍 41.61 | 中：2K 重排 + 29 帧 | **已定（2026-11-21）**：2K 母版正确；1080p cut 保留 13.32 |
| C. 保持现状 | 什么都不做 | 零 | **不采用**：2K 永远不能直接接 |

**已定（2026-11-21）**：**B**。不做 1080p v0.0.5；2K 开场用 `handoff-2k/` 的
29 帧，seg1 红底用 handoff `f028`（t=6.133）；切点仍 41.61。

**验收**（照 §6.4）：41.567→41.600 帧差 ≤2；warning 的正文/光标/扫描线/红 tint
没有相位重置；没有双层 linescan；音频 41.60 没有 gap/click；shot3 15.233 s、
shot4 14.767 s 不变。

---

## 3. 窗口清单（29 个内容区域 + 5 个过渡）

几何用 **1920×1080 屏幕 px**；「首次出现」是第一次可见，不是可读。
「实现」列给代码入口（行号是 2026-11-21 的 v0.0.4 代码）。

| # | 区域 | 屏上标题 / 内容 | 实际几何 | 实现 | 首次出现 | 可读性 |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | WARNING / 红色诊断条 | `⚠ ELYMS DIAGNOSTIC` / `WARNING // UNRESOLVED` / `等等，你桌面上别的女人是谁？` | 条 1480×130 @ (220,455)；正文 24 px；crop 含 glow 1520×170 @ (200,435) | `build_v0_0_4.py:28`（film 18 帧循环）+ `linescan()` | 0.000 | 中（24 px；右半空） |
| 02 | WALLPAPER / Nanally 桌面 | 全屏；红底 still → clean Nanally | 1920×1080；`bg_red` = shot3b-05.00.png，`bg_clean` @0.84 | `prototype_seg1.py:459` / `prototype_stack.py:30` | 0.000 | 高（主体） |
| 03 | CURSOR / 光标 | 箭头 + 0.96 点击涟漪 | (1150,780)→(1640,545)；0.50–1.45 | `prototype_stack.py:1116` | 0.500 | 高（动效） |
| 04 | FACE TILE | `RENDER // elyms.face` | 终局 480×500 @ (720,160)；盖脸 480×475 @ (850,70) | `prototype_seg1.py:163` | 0.960 | 高（主体） |
| 05 | COVER CLUSTER | 6 块身体遮挡：hair-l1/r1、chest-c、arm-r、chest-l、hair-r2 | 各自 rect 见 02/03 tile map；z=99 | `prototype_seg1.py:256` | 0.960 | 中（纹理） |
| 06 | SEG1 TILE GRID | 26 块：face + 13 身体 + 12 镜像条；标题 `RENDER // …` / 2 块 `你不许看她！` | 0–1920 × 0–1080 平铺 | `prototype_mosaic.py:64` | 0.960 | 中（8–13 px 标题是纹理） |
| 07 | LATE FACE-SLAM | hair-a1 / hair-a3 晚到盖脸 | 360×250 @ (900,150) / (930,210) | `prototype_seg1.py:276` | 2.820 | 高（动效） |
| 08 | ACCESS DENIED | `ACCESS DENIED // 你不许看她！` + 5 行红日志 | 430×320 @ (1440,660) | `prototype_seg1.py:369` | 1.680 | 中（红底红字） |
| 09 | EDGE ECHOES | 8 个边缘终端：elyms.exe / gaze.log / 你不许看她！/ RENDER STOPPED / ps aux / deny.log / wc -l | 4 个完整 + 4 个只剩边 | `prototype_mosaic.py:164` | 1.100 | 低（3 个 90% 在画外） |
| 10 | SYNC BLOCK | `RENDER // SYNC 100%` + 12 行 8 px 日志 | 640×176 @ (640,36) | `prototype_seg1.py:396` | 4.220 | 高（标题）/ 低（正文） |
| 11 | SEG1 TAIL GLITCH | 11 帧碎屏 | 全屏 | `assemble_shot4_v3.py:59` | 4.833 | 高（动效） |
| 12 | NVIM | tabline 4 文件 / 文件树 10 项 / 状态栏 | 540×600 @ (12,12) | `prototype_seg2.py:437` | 5.260 | 中（11–12 px） |
| 13 | LAZYGIT | Status / Files / Commits、stage、commit 小窗 | 540×444 @ (12,624) | `prototype_seg2.py:559` | 5.360 | 中（9–11 px） |
| 14 | PIPELINE / LOG | 40 行可见 / 154 行 scrollback，15 行/s | 478×820 @ (572,188) | `prototype_seg2.py:661` | 5.460 | 中（12 px） |
| 15 | PIPELINE / PALETTE+CROP | 8 色 swatch + hex、Elyms1 缩略图 + crop、3 文件、进度 | 280×950 @ (1040,60) | `prototype_seg2.py:875` | 5.460 | 中（8–10 px） |
| 16 | POSE PANE | `elyms // pose-0x-talk`、`160x180 · 30 fps · loop`、frame n/180 | 576×1056 @ (1332,12)；图 576×648 @ (0,190) | `prototype_seg2.py:940` | 5.560 | 高（主体） |
| 17 | PICKER | 768×432 预览 + 108×432 斜切片、`Catppuccin` 等、`← → ⏎ esc` | 768×432 @ (520,250) | `prototype_seg2.py:107` | 9.150 | 高（主体） |
| 18 | WALLPAPER / clean→Elyms1 | clean pose 5.20–10.90；Elyms1 10.90–12.80 | 1920×1080 | `prototype_seg2.py:982` | 5.200 | 高（主体） |
| 19 | THEME SWITCH | 闪 + accent 竖扫 + RGB split | 全屏；0.17 s | `prototype_seg2.py:994` | 10.900 | 高（动效） |
| 20 | SPREAD | 四块 pane 向四周移动/放大/淡出 | 全屏；0.50 s | `prototype_seg2.py:420` | 12.290 | 高（动效） |
| 21 | B2 PORTRAIT | `elyms.exe` / 一起玩 / pose-06 逐帧 | 400×580 @ (40,60) | `prototype_friendship_b2.py:465` | 12.800 | 高（主体） |
| 22 | B2 BIG FRIEND | `朋友` / `FRIEND` | 540×590 @ (1380,30) | `prototype_friendship_b2.py:463` | 12.800 | 高（大字） |
| 23 | B2 CENTER DIALOG | `我们做朋友吧！！！` / `一起玩，好不好？` / 3 心 / `[ 好 ！]` `[ 好呀 ]` | 840×500 @ (540,300) | `prototype_friendship_b2.py:460` | 13.350 | 高（主体） |
| 24 | B2 DIALOG_PLAY | `一起玩吧！！` | 500×260 @ (1120,780) | `prototype_friendship_b2.py:468` | 13.570 | 高（大字） |
| 25 | B2 DIALOG_YOU | `你愿意吗？` | 420×250 @ (680,820) | `prototype_friendship_b2.py:470` | 14.380 | 高（大字） |
| 26 | B2 OK | `好呀` ×2 | 400×230 @ (1450,840) / (1430,820) | `prototype_friendship_b2.py:472–474` | 14.500 | 低（被 24 压住） |
| 27 | B2 TERMINAL RAIN | 23 个 Catppuccin 终端；8 组文案循环 | 6 big + 13 inner + 4 edge | `prototype_friendship_b2.py:477` | 12.800 | 中（窗口内 10–12 px） |
| 28 | B2 BACKGROUND | seg2 尾帧 Elyms1 @ 0.90 / 1.04 / 0.08 wash | 1920×1080；vignette 0.32 | `prototype_friendship_b2.py:694` | 12.800 | 高（主体） |
| 29 | B2 IMPACT | 9 个 onset：shake / RGB / flash | 全屏 | `prototype_friendship_b2.py:719` | 13.001 | 高（动效） |
| T1 | WARNING → TERMINAL | 0.933 → 0.967 → 1.05 | 全屏 | `prototype_seg1.py:163` / `prototype_stack.py:1152` | 0.933 | 中（过渡） |
| T2 | SYNC 闪 | 4.20–4.36 | 全屏 | `prototype_seg1.py:590` | 4.200 | 高（动效） |
| T3 | SEG1 → SEG2 | f155→f156（5.166→5.200） | 全屏 | `assemble_shot4_v3.py:142` | 5.166 | 高（硬切） |
| T4 | SEG2 → B2 | f383→f384（12.767→12.800） | 全屏 | `prototype_friendship_b2.py:694` | 12.767 | 高（硬切） |
| T5 | B2 尾 hold | 14.70–14.767 | 全屏 | `prototype_friendship_b2.py:732` | 14.700 | 知道就好 |

> 注：26 块拼图按族分成 05 COVER（6）/ 06 TILE GRID（26）/ 07 LATE（2）
> 三个区域；逐块 tag/rect/标题在 `02` / `03` tile map 里，§4 也列了全表。
> B2 的 30 窗按 21–27 七个区域拆；逐窗表在 `05-b2-window-map.png` 和 §4.11。

---

## 4. 逐窗内容地图

> 只列「画面上有什么」和「哪些是活的」。完整逐行文案在
> `prototype_seg1.py` / `prototype_seg2.py` / `prototype_friendship_b2.py`；
> 这一节是为了审阅时知道该盯哪几行。**加粗**是首轮觉得要确认的点。

### S0 · 接缝 / warning（0.000–0.967）

#### 01 · WARNING / 红色诊断条

- **块**：整个条 1480×130 @ (220,455)；header 28 px `⚠ ELYMS DIAGNOSTIC`；
  右上 `WARNING // UNRESOLVED` 10 px；正文 24 px
  `等等，你桌面上别的女人是谁？`；红框、glow、扫描线、抖动。
- **活的**：film v1 的 warning 自己的相位；v0.0.4 又叠一条
  `linescan`（0→1 走 29 帧）。
- **审阅点**：**这是 P0-1**。24 px 是 v0.0.1 的；shot3 v0.0.2 已经是 36 px +
  第二行 `SUBJECT: NANALLY · STATUS: UNRESOLVED`。2K 不能直接接。
- **正文语义**：和 shot3 的 B 消息同一句；观众如果记得 shot3，这是
  「她还在生气」的重复；不记得也能读成 clue。

#### 02 · WALLPAPER / Nanally 桌面

- **块**：全屏；`bg_red` = `work/shot3/stills/shot3b-05.00.png`（1080p still，
  红 tint + warning 已经烘进去）；`bg_clean` = wallpaper-nanally.jpeg @0.84 亮度。
- **活的**：`redp` 从 0 到 1 的交叉（0.95 起，4.20 退完）；她盖得越多红色越少。
- **审阅点**：**0.967 后 warning 变成 still**——条还在，但扫描线/抖动停了；
  点击闪白盖住。要不要让 seg1 的红底也用 live warning？这就是 §2.5 的方案。
- 2K 重做时这张 still 是 1080p，必须重出。

#### 03 · CURSOR / 光标

- **路径**：(1150,780) → (1640,545)，0.50 起 0.42 s smoothstep；
  0.96 点击涟漪；1.45 消失。
- **审阅点**：**0.50–0.92 的入场不在成片里**（v0.0.4 用 film 循环替换了
  0–0.933）；0.967 光标直接带涟漪出现在终点（P1-1）。
- 点击点在 warning 条内右半（1640,545）；条是 220–1700，命中。

### S1 · 点击 / 第一块（0.967–1.40）

#### 04 · FACE TILE

- **动线**：0.96 在 WARN_RECT（220,455,1480,130）出生，0.96–1.00
  `ease_out_back` 弹到 (850,70,1330,545)（480×475），1.00–1.10 稳定
  （1.06→1.00 scale），1.95 开始回终局槽 (720,160,1200,660)，2.21 到位。
- **内容**：`RENDER // elyms.face`；脸是 pose-01-talk 的逐帧。
- **审阅点**：**它是「第一块终端里是她」的唯一一次**；1.0–1.95 有 0.95 s
  盖脸，够不够让观众认出是 Elyms（不是 Nanally）？1.00 的 scale 1.06 → 1.00
  只在 0.10 s 内，肉眼看是「砰」一下。

#### 05 · COVER CLUSTER（6 块）

| tag | 落位 rect | 盖住 | 出生 | 落 | 让开 |
| --- | --- | --- | --- | --- | --- |
| hair-l1 | (500,170,950,610) | 左发 | 0.96 | 1.00 | 3.42 |
| hair-r1 | (1120,70,1560,510) | 右发 | 1.00 | 1.04 | 3.44 |
| chest-c | (740,370,1250,700) | 胸口 | 1.04 | 1.08 | 3.46 |
| arm-r | (940,540,1500,930) | 右臂 | 1.08 | 1.12 | 3.48 |
| chest-l | (680,390,1100,720) | 左胸 | 1.12 | 1.16 | 3.50 |
| hair-r2 | (1130,330,1530,730) | 右发下 | 1.16 | 1.20 | 3.52 |

- **内容**：每块都是她自己的部位（不是错片段）；z=99，低于脸块 100。
- **审阅点**：6 块压到 3.42–3.52 才让开——观众有约 2.2 s 看
  「头发槽显示整个人 / 胸口槽显示头发」的错片段。够不够？会不会太久？

#### 06 · SEG1 TILE GRID（26 块）

- **终局网格**：中间 480–1440 是 960×1080 的她（face + 13 身体块），
  左右各 480 px 是镜像条（L1–L6 / R1–R6，各 240×360）。
- **内容**：每块一个终端标题（`RENDER // hair.l1` / `RENDER // mirror.L3` …），
  2 块标题是 `你不许看她！`（L12 / R32）。
- **活的**：出生 0.96–3.13；错片段到 4.02；4.20 后所有块用同一帧
  `(t-4.20)*30` 继续 talk。
- **审阅点**：**26 块的标题是纹理还是信息？** 8–13 px，1080p 里基本读不到；
  如果只是纹理，`RENDER //` 的重复会不会太机械？
- **主体只占中间 960 px**：左右各 480 px 的 12 条 mirror 条是 pose 外沿 2×
  镜像；4.02 echo 淡出后，clean 尾看起来是「中间 960 px 的她 + 两条空带 +
  13 条标题栏」（见 `02-seg1-tile-map-clean.png` 的 L/R 条）。这是 C10
  「拼满全屏」的观感缺口，还是你要的竖构图？（P2-12）
- 逐块表见 `02-seg1-tile-map-clean.png` / `03-seg1-tile-map-wrong.png`。

#### T1 · WARNING → TERMINAL

- 0.933 循环最后一帧 → 0.967 点击 → 1.00 盖脸 → 1.05 闪/切片。
- **审阅点**：这是 v0.0.4 补出来的缝，光标和 warning 都在这里换源（P0-1 / P1-1）。

### S2 · 乱飞 / 遮挡（1.40–2.40）

#### 07 · LATE FACE-SLAM（2 块）

| tag | 落位 rect | 出生 | 落 | 让开 |
| --- | --- | --- | --- | --- |
| hair-a1 | (900,150,1260,400) | 2.82 | 3.00 | 3.80 |
| hair-a3 | (930,210,1290,455) | 3.02 | 3.20 | 3.95 |

- **审阅点**：两块都落在她脸上，但她的脸已经被 face 块占着；晚到块是
  **盖在 face 块上面**（z=101）还是被挡住？渲染里 z=101 > face 100，
  所以会盖住 face 的脸——观众看到「她的脸又被一块脸盖住」，
  这是「她急着遮住那个人」的强化，还是重复？

#### 08 · ACCESS DENIED

- **块**：430×320 @ (1440,660)，标题 `ACCESS DENIED // 你不许看她！`，
  正文 5 行红日志 `nanally ... 你不许看她！` / `echo 你不许看她！ | clone` /
  `!!!` 等；1.68 出生 1.82 落位，3.90–4.05 淡出。
- **审阅点**：**红底红字**，在 3.2 的错片段里是最显眼的一块；
  `!!!` 行是纯装饰。它压在她胸口下方，和 6 块遮挡一起看会不会太挤？

#### 09 · EDGE ECHOES（8 个）

| tag | 原始 rect | 可见部分 | 出生 | 内容 |
| --- | --- | --- | --- | --- |
| echo-tl | (-180,-160,640,300) | 640×300 | 1.93 | elyms.exe |
| echo-tr | (1340,-170,2100,320) | 580×320 | 1.40 | gaze.log |
| echo-bl | (-160,720,620,1200) | 620×360 | 1.44 | 你不许看她！ |
| echo-br | (1320,720,2080,1200) | 600×360 | 1.84 | RENDER STOPPED |
| echo-tc | (700,-160,1100,80) | 400×80 | 1.49 | 你不许看她！ |
| echo-lm | (-320,330,120,700) | 120×370 | 1.99 | ps aux |
| echo-rm | (1840,330,2260,700) | 80×370 | 1.10 | deny.log |
| echo-bc | (740,1040,1200,1320) | 460×40 | 1.66 | wc -l |

- **审阅点**：**tc/bc 只剩 80/40 px 高，lm/rm 只剩 80–120 px 宽**；
  「8 个 echo」在画面上读起来是 4 个完整的 + 4 条边。要不要收窄到 4 个，
  或把 4 个边的位置往画内挪（P1-8）？

### S3 · 错片段（2.40–3.45）

#### 06 / 05 / 07 · 错片段本体

- **错 src**：`WRONG_SRC`：full（整个人）/ face（脸）/ hair（头发）/
  chest（胸口）/ arm（手臂）；每块只做一条 glitch 撕裂，不套 ascii。
- 具体映射：hair-l1→整个人、hair-r1→胸口、chest-c→头发、arm-r→脸、
  chest-l→手臂、hair-r2→整个人；其余块 80% 概率随机错。
- **审阅点**：**3.20 那一刻**在 `03-seg1-tile-map-wrong.png` 里一块块看：
  哪些错得读得懂、哪些只是噪声？错片段给到 2.2 s（1.0–3.2），
  观众能不能在 2.2 s 里看出「先显示错的部位」？
- 她的脸（face 块）在这个阶段是干净的——锚点不参与错片段。

### S4 · 修落位（3.45–4.20）

#### 05 / 07 / 08 · 修

- 让开：cover 3.42/3.44/3.46/3.48/3.50/3.52；late 3.80/3.95；
  其余 resolve 3.21–4.02（最晚 hair-l2 4.02）。
- deny 3.90–4.05 淡出；echoes 4.02–4.18 淡出。
- **审阅点**：**4.02 已经全 clean，4.20 才 sync**（P2-4）；
  4.02–4.20 的 0.18 s 是给「看清修好」的，还是应该把 sync 提前到 4.02？

### S5 · 同步 / clean 尾（4.20–5.20）

#### T2 · SYNC 闪

- 4.20–4.36：0.16 s 淡闪（amp 0.15）+ RGB 6 px；所有块在 4.20 后统一 clean。
- **审阅点**：闪是对已经 clean 的画面拍的（P2-4）；闪的强度在 1080p 里够不够
  「锁住」的感觉？

#### 10 · SYNC BLOCK

- 640×176 @ (640,36)；title `RENDER // SYNC 100%` 10 px；
  正文 16 行 6 px 日志（`[INFO] elyms count=measure: nanally` /
  `unwatched_target: nanally` / `day1:"你不许看她！"` / `count=measure:ssam()` …）。
- **审阅点**：**正文 6 px、16 行，最后 1 行贴底/被裁**（P1-5）；
  标题可读，正文只是纹理。要不要把块加高/把日志减到 8 行？

### S6 · glitch（4.833–5.200）

#### 11 · SEG1 TAIL GLITCH

- f145–f155（4.833–5.166）：块大小 1–16 px 逐帧增大；48×27 cell 散；
  横向切片 2–9 行；RGB split 1–6 px；粒子 220p；1–3 px 整屏 shake。
- **审阅点**：11 帧 = 0.37 s；够不够「碎」？5.200 硬切 clean seg2，
  观众会不会觉得「碎到一半被掐断」？这是设计（seg2 初始帧不动）。

### S7 · seg2 桌面（5.200–9.150）

#### 18 · WALLPAPER / clean pose

- **块**：clean pose（`hyprland-pose.png`）当桌面；左右是模糊延展；
  5.70 硬切 Elyms1。
- **审阅点**：clean pose 是 160×180 源帧放大到 1920×1080（约 12×，
  NEAREST），1080p 里是**块状像素**；这是风格还是低清？（P2-7）
  Elyms1 自带 UI/logo/水印（P2-8）。

#### 12 · NVIM

- **块**：tabline `colors.toml` / `theme.lua` / `backgrounds.lua` / `preview.md`；
  文件树 `elyms` / `backgrounds/` / `Elyms1.jpg` / `Elyms2.jpg` / `Elyms7.jpg` /
  `colors.toml` / `theme.lua` / `backgrounds.lua` / `preview.md` / `preview.jpg` /
  `icons.theme`；buffer 21 行（colors.toml）等；statusline
  `NORMAL colors.toml toml 21,1 elyms`；`:e ...` 0.18 s。
- **活的**：0.72 s 换一次文件，0→3.60 共 6 次；之后停在 theme.lua。
  光标行 `2 + int((t*20)%(len-2))` 一直动。
- **审阅点**：**3.60 后不再换文件**（P2-1）；4 s 的静态 nvim 在 seg2 里
  是否太死？`Elyms7.jpg` 是真实文件（本机就有），不是 typo。

#### 13 · LAZYGIT

- **块**：Status（main / ✓ up to date / origin/main）、Files（10 项，
  `M colors.toml staged`、`?? backgrounds/Elyms1.jpg`、…、`M theme.lua`、
  `?? backgrounds.lua`）、Commits（16 条 + 插入 `wip: stage colors.toml`）；
  keycap `space`/`c`/`↑↓`；footer `c commit P push q quit`。
- **活的**：焦点 0–0.35 status / 0.35–1.0 files / 1.0–1.75 commits /
  1.75–2.4 files / 2.4+ commits；1.90–2.40 弹 commit message
  `wip: glass + pose column`；`staged` 0.60 起。
- **审阅点**：**焦点切得太快**（0.35 s 一段），1080p 里观众只能看到
  高亮在三个面板间跳；commit 小窗只 0.5 s。够不够读？
- 右下 keycap 在 1080p 是 58×20 px，`space` 5 字符 10 px，勉强。

#### 14 · PIPELINE / LOG

- **块**：header `matugen // wallpaper build` / 右 `elyms RUNNING/OK`；
  左上 summary（source / target / theme / output）；中间 40 行日志；
  右侧子列（见 15）；底部 `waiting for picker ...`。
- **活的**：154 行 scrollback；0.26 s 起 15 行/s；40 行可见；
  滚动条 thumb。日志从 omarchy-theme-list → matugen → swww → picker rows →
  theme set → hold。
- **审阅点**：**154 行里最后 5 行在片尾也滚不到**（off 109 / max 114）；
  **`output DP-2: 3440x1440`** 和 1920×1080 的片子对不上（P2-2）；
  `hyprctl clients ... 'length'` → 7，但画面上是 4 个 pane。
- 文案密度：12 px、40 行，1080p 里是「看得出在滚，读不到每一行」——这是纹理。

#### 15 · PIPELINE / PALETTE+CROP

- **块**：8 个色块 + hex：`#6488f0` `#00f9e7` `#afff96` `#a1e574`
  `#ed91fb` `#b879e1` `#FAF6F8` `#1e1e2e`；`wallpaper / crop` 缩略图 +
  `crop 1920x1080` 框；文件表 `Elyms1.jpg 3.3M 2208x1404` /
  `Elyms2.jpg 8.1M 4495x2860` / `Elyms7.jpg 7.9M 4568x2560`；
  `pipeline 92%`（8.0 s）；`waiting for picker ...` → `theme set: elyms · desktop updated`。
- **审阅点**：**色块的填充色来自当前主题角色色**（MOCHA），不是 hex 标签；
  5.70 前 7/8 对不上（P1-2）。缩略图的 crop 框只盖住中间 126/143，
  和 16:9 目标对得上；`Elyms7.jpg` 是真实文件。

#### 16 · POSE PANE

- **块**：header `elyms // pose-04-talk`；右 `talking`；
  `160x180 · 30 fps · loop`；576×648 图（NEAREST 3.6×）；
  `frame 023 / 180`；时间轴；12 根波形；`voice: silent / render only`。
- **活的**：0–2 pose-01；2–3.95 pose-04；3.95–5.70 pose-05-boil；
  5.70–7.09 pose-04（1.95 s 续播）；7.09 铺开。
- **审阅点**：**`talking` 被右边缘裁成 `talkin`**（P1-3）；
  pose-05-boil 在 picker 下被压到几乎看不见（P1-7）；图是 3.6× NEAREST，
  像素块明显（风格选择）。

#### 17 · PICKER

- **块**：scrim alpha 205；768×432 预览 @ (520,250)；两侧 108×432 斜切片
  （每 78 px 叠一张）；下方 label `Catppuccin` / `Nanally` / `Stellarblade` /
  `Elyms`；`← → ⏎ esc` @ (960,1010)。
- **活的**：开 9.15；Catppuccin 9.15–9.55 → Nanally 9.55–10.00 →
  Stellarblade 10.00–10.25 → Elyms 10.25–10.82；关 10.82。
- **审阅点**：**选中停留时间不均**：Catppuccin 0.40 s、Nanally 0.45 s、
  Stellarblade 0.25 s、Elyms 0.57 s；Stellarblade 只有 0.25 s，够不够看清？
- label 是 sans 38 px，1080p 里很清楚。

### S8 · picker（9.150–10.820）

#### 17 · PICKER（同上）

- **审阅点**：scrim 205 把四 pane 压到近黑；pose-05-boil 的切换在
  picker 后面，几乎看不见——如果 pose 切换是情绪点，要不要把 scrim 降到
  180–190，或让 pose pane 不被压？（P1-7）

### S9 · 切主题 / hold（10.820–12.290）

#### 19 · THEME SWITCH

- **块**：10.90–11.07；闪 alpha 0.18→0；5 px accent 竖线从 0 扫到全屏；
  RGB split 4→2 px；所有 pane 的 `th` 从 MOCHA 切 ELYMS_PAL；
  壁纸硬切 Elyms1。
- **审阅点**：**一帧硬切壁纸**（5.70 本地），没有 crossfade；闪盖住。
  这是 D9 的「0.3 s 交叉 + 主题色 snap」吗？实际代码是硬切——**和 D9 不一致**
  （P2-9）。观众看到的是「闪一下，桌面全换」，不是交叉。

#### 12–18 · 周边

- nvim/lazygit 换 elyms accent/border/语法高亮；log 继续滚；
  palette swatch 才变成 elyms 色（P1-2 的另一面：5.70 后才对）；
  pose 回 pose-04；壁纸 Elyms1。

#### 20 · SPREAD

- **块**：7.09–7.59 本地 / 12.29–12.80 成片；四块 pane 按
  `SPREAD_DIR` 移动（nvim 左上、lazygit 左下、pipeline 下、pose 右上），
  0.06 放大 + `1−p` 淡出。
- **审阅点**：0.5 s 铺开是否够；`p` 用 smooth，最后 0.1 s 几乎看不见；
  f382/f383 两帧相同（0.004），干净桌面只 0.1 s（P2-11）。

### S11 · friendship B2（12.800–14.7667）

#### 21–26 · 7 个 pastel 窗口

| 窗 | rect | 出生（本地/成片） | 内容 | 首轮 |
| --- | --- | --- | --- | --- |
| portrait_left | (40,60,420,620) | −0.05 / 12.80 | `elyms.exe` / 一起玩 / pose-06 逐帧 | ✅ |
| big_friend | (1380,30,1900,600) | −0.10 / 12.80 | `朋友` / `FRIEND` | ✅ |
| friend_dialog | (540,300,1380,800) | 0.55 / 13.35 | `我们做朋友吧！！！` / `一起玩，好不好？` / 3 心 / 按钮 | ✅ |
| dialog_play | (1120,780,1620,1040) | 0.77 / 13.57 | `一起玩吧！！` | ✅ |
| dialog_you | (680,820,1100,1070) | 1.58 / 14.38 | `你愿意吗？` | ✅ |
| ok1 | (1450,840,1850,1070) | 1.70 / 14.50 | `好呀` | ✏️ 被压住 |
| ok2 | (1430,820,1830,1050) | 1.76 / 14.56 | `好呀` | ✏️ 被压住 |

- **审阅点**：
  - **ok1/ok2 被 dialog_play 压住左半**（P1-4）；`好呀` 文字在 (1445,875)
    附近，正好在 dialog_play（1120–1620, 780–1040）里；观众只看到右边
    心形。最后两句话读不到。
  - dialog_you 14.38 才出生，离结束 0.39 s；`你愿意吗？` 刚读完就切。
  - `friend_dialog` 的按钮 `[ 好 ！]` / `[ 好呀 ]` 和 ok1/ok2 的 `好呀` 重复，
    但按钮是对话框的一部分（不是可点的窗口）。

#### 27 · B2 TERMINAL RAIN（23 个）

- 6 big：`big0–big5`（mocha/macchiato/frappe），rect 0–520 × 0–1040、
  1450–1920 × 0–1080 等；13 inner：`i0–i12`（420,60 → 1380,860）；
  4 edge：`e0–e3`（大部分在画外）。
- **文案**：8 组循环（`$ friends --add you` / `added: you` / `$ echo "<3"` /
  `<3`；`$ echo $FRIENDSHIP` / `∞`；`$ rm -rf 嫉妒` / `嫉妒: removed`；
  `$ open heart.png`；`$ elyms --friendship` / `opening…` / `friends: 1`；
  `$ friends --list` / `你` / `$ echo "好呀"`；`$ cat friend.txt` /
  `我们做朋友吧`；`$ ./play --together` / `loading…` / `ready.`）。
- **审阅点**：窗口标题统一 `elyms@nanally: ~`；`你` / `好呀` / `∞` 这些字
  在 10–12 px 里是点状可读；`嫉妒: removed` 这种梗要读得懂需要中文字体
  （本机有）。逐窗表见 `05-b2-window-map.png`。

#### 28 · B2 BACKGROUND

- **块**：`seg2-tail.png` @ 0.90 亮度 / 1.04 饱和 / 0.08 wash (24,20,42)；
  vignette 0.32；1.98 s 缓推 1.028；scanlines。
- **审阅点**：**实测干净区从 12.767 的 mean RGB (131,134,157) 掉到
  12.800 的 (84,86,104)，约 −35%**；比文档写的「0.90 + 0.08 wash」更暗
  （vignette 0.32 是 seg2 的 2 倍）。这是为了让 pastel 窗更亮，还是有意的
  亮度断点？（P1-6）

#### 29 · B2 IMPACT

- **9 个 onset**（本地）：0.201 / 0.549 / 0.665 / 0.770 / 0.898 / 1.025 /
  1.130 / 1.362 / 1.583 → 成片 13.001 / 13.349 / 13.465 / 13.570 /
  13.698 / 13.825 / 13.930 / 14.162 / 14.383；RGB split 4 个
  （13.001 / 13.465 / 13.930 / 14.383）；淡闪 2 个（13.465 / 14.383）。
- **审阅点**：**窗口自身不晃**（D-E12）已经做到；整屏 shake 幅度 7/6 px，
  在 1080p 里够不够「冲击」？onset 和窗口出生是否对得上（窗口出生
  12.80–14.56，onset 13.00–14.38）。

---

## 5. 首轮发现（按优先级）

> **2026-11-21 23:50 收口**：§5 的 P0/P1/P2 已按 §0.6 的建议执行/记档；
> 行内「类型」列保留首轮分类，执行结果见 §0.6、§7.5 和
> [2K-BUILD](2K-BUILD-2026-11-21.md) §8。**没有做 1080p 返工，只做 2K。**
>
> 「确定要改」是代码级自洽问题；「需要你定」是口味/世界观/发布口径；
> 「知道就好」是记录事实。**没有把素材许可写成闸门**——按宪章 §6，公开口径
> 由发起人定，这里只记录事实。

### P0 · 接缝 / 版本

| # | 事实 | 在哪 | 决定 |
| --- | --- | --- | --- |
| **P0-1** | **warning handoff 没按方案做**：v0.0.4 用 film v1 41.0–41.6 的 18 帧循环拉到 29 帧，再叠一层 linescan；shot3 v0.0.2 handoff 是 `t=5.2+i/30` 的共享渲染器（36 px + 第二行）。当前 1080p cut 的 41.61 帧差 **13.32**；handoff f0 降到 1080p 与 shot4 f0 差 **11.74**；seg1 的 `bg_red` 还是 1080p still。 | `build_v0_0_4.py:28–41` / `prototype_seg1.py:459` / `work/shot3/handoff-2k/` | **已定 B（2026-11-21）**：只做 2K；1080p cut 保持 13.32 不修；2K 开场用 `handoff-2k/` 29 帧；seg1 红底用 handoff `f028`（t=6.133）。详见 §0.6 / §2.5。 |
| **P0-2** | **2K 基线缺口**：本包是 1080p；shot3 已经是 2K v0.0.2。2K 是重排（rect/字号/裁切/玻璃都要按 S=4/3 重做），不是把 1080p 放大。 | 全局 | 知道就好：2K 由发起人另做；本包的坐标只对 1080p 有效。 |

### P1 · 自洽 / 可读（8 项）

| # | 问题 | 位置 | 类型 | 怎么改 |
| --- | --- | --- | --- | --- |
| **P1-1** | **光标没有入场**：0.90/0.933 无光标，0.967 一帧带点击涟漪出现在 (1640,545)；seg1 的 0.50–0.92 路径被 v0.0.4 的开场替换吃掉 | `prototype_stack.py:1116` / `build_v0_0_4.py:47` | 确定要改 | 开场 29 帧里补光标路径（或从 0.5 起用 seg1 的 cursor）；点击仍 0.967 |
| **P1-2** | **palette 色块与 hex 标签不符**：5.70 前 swatch 填充用 `th["blue"]` 等 Catppuccin 角色色，标签写 elyms hex；7/8 对不上（`#1e1e2e` 除外），其中 4 个一眼能看出：`#a1e574` 标签配奶油黄、`#b879e1` 配粉红、`#FAF6F8` 配淡紫、`#00f9e7` 配淡青 | `prototype_seg2.py:875–881` | 确定要改 | swatch 直接从 hex 取色（`ps.rgb(hexv)`），不跟主题角色走 |
| **P1-3** | **pose header 右标签被裁**：`talking` 从 x=536 左对齐画，超出 576 宽 → 成片读 `talkin` | `prototype_seg2.py:958` | 确定要改 | 改成右对齐（anchor="ra"）或 x=w-90 |
| **P1-4** | **B2 的 `好呀` 读不到**：ok1/ok2 在 (1450,840)/(1430,820)，左半被 `dialog_play`（1120–1620）压住；文字在左半，只剩右边心形 | `prototype_friendship_b2.py:468` | **已改**：`dialog_play` z 150→130，ok 画在它上面；ok1 仍被 ok2 叠住（只露一个 `好呀`） |
| **P1-5** | **SYNC BLOCK 正文不可读**：16 行 6 px 日志，最后 1 行贴底；1080p 里只有 title 可读 | `prototype_seg1.py:396` | 需要你定 | 正文是纹理就保持；要让正文成立，字号改 10–12 px 并减到 8 行 |
| **P1-6** | **seg2→B2 背景掉约三成亮度**：0.90 亮度 + 0.08 wash + vignette 0.32（seg2 是 0.16）；12.767→12.800 干净区 mean RGB 131/134/157 → 84/86/104 | `prototype_friendship_b2.py:694` | **已改**：1.0 亮度 / 0.02 wash / vignette 0.16；1080p 实测比 tail 暗 **−14.4%** |
| **P1-7** | **picker 把 pose-05 压到看不见**：scrim alpha 205；3.95–5.70 的 pose-05-boil 是情绪点，但 picker 开着时几乎全黑 | `prototype_seg2.py:147` | 需要你定 | scrim 降到 180–190，或给 pose pane 一个不被压的例外 |
| **P1-8** | **8 个 echo 只有 4 个完整**：tc/bc 只剩 80/40 px 高，lm/rm 只剩 80–120 px 宽 | `prototype_mosaic.py:164` | 需要你定 | 留 4 个完整的；或把 4 个边往画内挪到能读出标题 |

### P2 · 布局 / 口味（11 项）

| # | 问题 | 位置 | 类型 | 怎么改 |
| --- | --- | --- | --- | --- |
| P2-1 | nvim 0–3.60 换 6 次文件后停在 theme.lua；之后 4 s 静态，但 log 6.76 还写 `nvim cycle running` | `prototype_seg2.py:446` | 需要你定 | 让 schedule 循环到 7.59；或把 log 改掉 |
| P2-2 | pipeline log 的 `output DP-2: 3440x1440`、`hyprctl clients ... 'length'` → 7 与 1920×1080 / 4 pane 不一致 | `prototype_seg2.py:716,733` | 确定要改（低） | 改成 1920×1080 / 4；或把这几行删掉 |
| P2-3 | `pipeline 100%` 到 3.60 才到；SEG2-NOTES 写 2.10–3.60 就 100% | `prototype_seg2.py:931` | 知道就好 | 文案口径：2.10–3.60 是「接近完成」，3.60 才 100% |
| P2-4 | 4.02 已经全 clean，4.20 才 sync；闪是对已修好的画面拍的 | `prototype_seg1.py:336,583` | 需要你定 | 要么把 sync 提前到 4.02，要么让最后一块修到 4.20 |
| P2-5 | 0.967 后 warning 变成 bg_red still，扫描线/抖动/逐字都停了 | `prototype_seg1.py:459` | 需要你定 | 若 P0-1 选 A/B，用 live warning 帧重出红底，这条自动消失 |
| P2-6 | clean pose 壁纸是 160×180 → 1920×1080（12× NEAREST），块状明显 | `work/shot4/seg2/hyprland-pose.png` | **已定：保持 NEAREST** | 2K 是 16×，同样是像素风；不换 LANCZOS |
| P2-7 | Elyms1 壁纸自带 UI/logo/水印（`ERROR OF ANOMALY!` / `Welcome` / `yes yes` / `loading` / `NEVERNESS TO EVERNESS` / `@鑑匙君_`） | `~/.config/omarchy/themes/elyms/backgrounds/Elyms1.jpg` | 知道就好 | 按宪章 §6，公开口径由发起人定；片子里它读起来像额外窗口 |
| P2-8 | B2 背景实际比文档更暗：0.90 + 0.08 wash + vignette 0.32（不是只有 0.90/0.08） | `prototype_friendship_b2.py:694–700` | 知道就好 | 文档口径对齐；是否调见 P1-6 |
| P2-9 | 5.70 壁纸是**一帧硬切**，不是 D9 写的「0.3 s 交叉 + 主题色 snap」 | `prototype_seg2.py:982–984` | 需要你定 | 要么承认硬切（闪盖住），要么补 0.3 s crossfade |
| P2-10 | seg2 开头 f156/f157 两帧完全相同（pane 还没出生）；结尾 f382/f383 也几乎相同 | `prototype_seg2.py:310` | 知道就好 | 66 ms / 67 ms 静止，不算 bug；若嫌顿，把 pane 出生提前 1 帧 |
| P2-11 | B2 最后 0.3 s hold 的窗口还在动（portrait 逐帧、shake 已停）；ok/you 的出生贴到 14.56 | `prototype_friendship_b2.py:732` | 知道就好 | 收尾留 0.3 s 静止；把 `你愿意吗？` 提前到 14.20 |
| P2-12 | **26 块拼图的主体只占中间 960 px**：左右各 480 px 的 mirror 条是 pose 外沿 2× 镜像，4.02 echo 淡出后大部分是天空/衣边；clean 尾是「960 px 的她 + 两条空带 + 13 条标题栏」 | `prototype_mosaic.py:105–147` | **已定：保持**（O2） | 2K 她 1280 + 两侧 640 mirror；不重排 |

---

## 6. 建议的逐窗过法（一起过一遍）

> 这一节是「一个区域一个区域」的顺序；每一组只回答「保留 / 改 / 删」，
> 不在这里展开新问题。

1. **先认布局**：`00-scene-map.png` → `01-window-board.png`。这一步只确认
   「哪个区域在哪个状态出现」，不评内容。
2. **S0 接缝（0.000–0.967）两个区域**：01 WARNING → 02 WALLPAPER。
   先定 **P0-1 的 A/B/C**；再看 24 px 正文和右半空白（P2-5 相关）。
3. **S1 点击（0.967–1.40）三个区域**：03 CURSOR → 04 FACE → 05 COVER。
   先定 **P1-1 光标**；再看脸块 1.0–1.95 的盖脸时长。
4. **S2 乱飞（1.40–2.40）四个区域**：06 TILE GRID → 09 ECHOES → 08 DENY →
   07 LATE。先看 `03-seg1-tile-map-wrong.png` 的错片段，再定 P1-8（echo 只 4 个）
   和 P2-12（主体只 960 px）。
5. **S3 错片段（2.40–3.45）三个区域**：06 TILE GRID → 05 COVER → 07 LATE。
   只看 3.20 那一刻：哪块错得读得懂。
6. **S4 修落位（3.45–4.20）四个区域**：05 COVER → 07 LATE → 08 DENY →
   06 TILE GRID。先定 **P2-4（4.02 vs 4.20）**。
7. **S5 同步（4.20–5.20）两个区域**：10 SYNC BLOCK → 06 TILE GRID。
   先定 **P1-5（正文要不要读）**。
8. **S6 glitch（4.833–5.200）一个区域**：11 GLITCH。只看 11 帧够不够碎。
9. **S7 seg2（5.200–9.150）六个区域**：12 NVIM → 13 LAZYGIT → 14 LOG →
   15 PALETTE → 16 POSE → 18 WALLPAPER。
   先定 **P1-2（palette）**、**P1-3（pose 裁字）**、P2-1（nvim 停）。
10. **S8 picker（9.150–10.820）一个区域**：17 PICKER。先定 **P1-7（scrim）**；
    再看 4 个选中的停留时间。
11. **S9 切主题（10.820–12.290）两个区域**：19 SWITCH → 18 WALLPAPER。
    先定 **P2-9（硬切 vs 交叉）**。
12. **S10 铺开（12.290–12.790）一个区域**：20 SPREAD。看 0.5 s 和最后 0.1 s。
13. **S11 B2（12.800–14.7667）七个区域**：21 PORTRAIT → 22 BIG FRIEND →
    23 DIALOG → 24 PLAY → 25 YOU → 26 OK → 27 RAIN。
    先定 **P1-4（好呀被压）**、**P1-6（背景亮度）**；
    再看 29 IMPACT 的 onset。
14. **收口**：把 §7 和 P0/P1/P2 填完；2K 重出由发起人另做。
    改代码后重出 443 帧，再跑
    `python3 tools/shot4/make_window_review.py --out work/shot4/review-v2`，
    两套同名文件并排看。

**为什么不是一张大 contact**：14.77 秒的 contact 只能看「整片走完是什么样」，
看不到「这个区域从 0 到 14.7667 怎么变」。窗口审阅的最小单位是**区域 × 时间**，
不是**整帧 × 时间**。

**为什么 GIF 只给 19 段**：GIF 是看动效的（警告、点掉、脸块、遮挡、晚到、
deny、sync、glitch、nvim、lazygit、日志、picker、切主题、铺开、B2 对话框、
impact）；静态文案还是看 PNG hero/strip，GIF 的 128 色会吃掉细节。

---

## 7. 逐窗审核表（填这个）

> 结论填 ✅ 保留 / ✏️ 要改 / ❓ 要讨论；「要改什么」写一句就够。
>
> **2026-11-21 23:45：D-P0 = B，其余按首轮建议默认**（见 §0.6）。
> 本表保留作核对清单，不再逐行等填；仍开着的 O1/O2 见 §0.6。

| # | 区域 | 先看什么 | 首轮建议 | 结论 | 要改什么 / 备注 |
| --- | --- | --- | --- | --- | --- |
| 01 | WARNING | 24 px、右半空、linescan | ✏️ |  | P0-1 / P2-5 |
| 02 | WALLPAPER / Nanally | 红底 still、0.967 后停 | ✅ |  | P2-5 |
| 03 | CURSOR | 0.967 才出现 | ✏️ |  | P1-1 |
| 04 | FACE TILE | 1.0–1.95 盖脸 | ✅ |  |  |
| 05 | COVER ×6 | 3.42–3.52 让开 | ✅ |  |  |
| 06 | TILE GRID ×26 | 3.20 错片段、标题纹理、主体只 960 px | ❓ |  | P2-12 |
| 07 | LATE ×2 | 盖脸再让开 | ✅ |  |  |
| 08 | ACCESS DENIED | 红底红字、`!!!` | ❓ |  |  |
| 09 | ECHO ×8 | 只 4 个完整 | ✏️ |  | P1-8 |
| 10 | SYNC BLOCK | 6 px 正文贴底 | ❓ |  | P1-5 |
| 11 | TAIL GLITCH | 11 帧够不够碎 | ✅ |  |  |
| 12 | NVIM | 3.60 后停 | ✏️ |  | P2-1 |
| 13 | LAZYGIT | 焦点 0.35 s 一次 | ❓ |  |  |
| 14 | LOG | 154 行 / 40 行可见 | ✅ |  | P2-2 |
| 15 | PALETTE | 色块 vs hex | ✏️ |  | P1-2 |
| 16 | POSE | `talkin` 裁字、pose-05 被压 | ✏️ |  | P1-3 / P1-7 |
| 17 | PICKER | 4 个选中停留 | ❓ |  | P1-7 |
| 18 | WALLPAPER / Elyms1 | 5.70 硬切 | ❓ |  | P2-9 |
| 19 | SWITCH | 闪 + 竖扫 | ✅ |  |  |
| 20 | SPREAD | 0.5 s / 最后 0.1 s | ✅ |  | P2-10 |
| 21 | B2 PORTRAIT | 逐帧、caption | ✅ |  |  |
| 22 | B2 BIG FRIEND | 朋友 / FRIEND | ✅ |  |  |
| 23 | B2 CENTER DIALOG | 大字、按钮 | ✅ |  |  |
| 24 | B2 PLAY | 压住 ok | ✏️ |  | P1-4 |
| 25 | B2 YOU | 14.38 才出 | ❓ |  | P2-11 |
| 26 | B2 OK ×2 | `好呀` 被压 | ✏️ |  | P1-4 |
| 27 | B2 RAIN ×23 | 文案 8 组 | ✅ |  |  |
| 28 | B2 BACKGROUND | 亮度掉 30% | ❓ |  | P1-6 |
| 29 | B2 IMPACT | 9 onset | ✅ |  |  |
| T1 | WARNING → TERMINAL | 光标/缝 | ❓ |  | P0-1 / P1-1 |
| T2 | SYNC | 已 clean 才闪 | ❓ |  | P2-4 |
| T3 | SEG1 → SEG2 | 硬切 39.87 | ✅ |  |  |
| T4 | SEG2 → B2 | 硬切 53.99 / 变暗 | ❓ |  | P1-6 |
| T5 | B2 尾 hold | 0.3 s | ✅ |  | P2-11 |

### 决策表（已收口，2026-11-21 23:45）

| # | 决定 | 选项 | 结论 |
| --- | --- | --- | --- |
| **D-P0** | warning 接缝 | A 补 1080p v0.0.5 / B 只做 2K / C 保持 | **B（已定）**：不做 1080p；2K 开场用 handoff-2k 29 帧 |
| **D-P1** | 光标 | 补入场 / 接受 0.967 弹出 | **补入场** |
| **D-P2** | sync 时点 | 4.02 / 4.20 / 最后一块修到 4.20 | **4.20 保留**（音乐点），不提前 |
| **D-P3** | B2 背景亮度 | 保留 −35% / 减到 −15% / crossfade | **减到 −15%**：1.0 / 0.02 / vignette 0.16（实测 −14.4%） |
| **D-P4** | `好呀` | 挪 ok 窗 / 缩 dialog_play / 改居中 | **`dialog_play` z→130**（没有空位可挪） |
| **D-P5** | 2K 开场源 | film v1 18 帧循环 / handoff-2k 29 帧 | **handoff-2k `t=5.2+i/30` + S=4/3** |
| **D-P6** | 素材 | Elyms1 2208×1404 放大 / 等更大的源 | **接受 1.16× 放大 + 上下各裁 ~94 px**（O1 已定） |
| **D-P7** | 拼图 2K 构图 | 竖构图 / 放大填满 | **保持竖构图**（O2 已定） |

---

## 7.5 内容审（S2–S11，2026-11-21 23:55）

> 只审字/数/时间/语义，不审几何；几何和动效见 §4。✅ 保留；✏️ 2K 施工时改；
> ❓ 口味。**C1–C9 已在 2026-11-21 23:50 执行**（下表结论保留首轮判断；
> 执行记录见 [2K-BUILD](2K-BUILD-2026-11-21.md) §8）。

| # | 位置 | 现状 | 结论 |
| --- | --- | --- | --- |
| C1 | nvim `theme.lua` | `syntax.comment = palette.muted`，但 `palette` 里没有 `muted` | ✏️ 加 `muted = "#69656b"`（现在这行是 nil） |
| C2 | nvim `colors.toml` | 到 `blue = "#6488f0"` 就结束，没有 `magenta` / `brown` / `bright_*` | ✏️ 至少补 `magenta = "#ed91fb"`，和 `theme.lua` 对得上；要更像真文件可补 `brown` / `bright_*` |
| C3 | nvim `preview.md` / `backgrounds.lua` | `crop: 1920x1080` / `crop = { width = 1920, height = 1080 }` | ✏️ 2K 改 2560×1440 |
| C4 | lazygit commits | `feat: thought pane` 指的是 final 里没有的 thought pane（v1 旧概念） | ✏️ 改 `feat: matugen pane` 或 `feat: log pane` |
| C5 | pipeline summary/log | `target 1920x1080`；`crop 1920x1080+0+81`；`-resize 1920x1080^`；`-extent 1920x1080`；`identify ... 1920x1080`；缩略图标签 `crop 1920x1080` | ✏️ 2K 全改 2560×1440；crop 偏移按 `ImageOps.fit` 重算（2208×1404 → 2560×1440，约 `+0+94`） |
| C6 | pipeline DP-2 | `output DP-2: 3440x1440` / `3440` 两处 | ✏️ 2K 改 2560×1440 / 2560（画面就是整块桌面，不该比画布大） |
| C7 | pipeline clients | `hyprctl clients -j \| jq 'length'` → `7`，画面上 4 个 pane | ✏️ 改 4（或保留 7 当隐藏客户端，但观众会数） |
| C8 | pipeline frame | `[OK] idle frame 090/090` / `[INFO] frame 090/090`，pose pane 是 `frame n/180` | ✏️ 改 `180/180` |
| C9 | pipeline 玻璃口径 | `[INFO] foot alpha=0.65 blur=yes` 与 `glass: v2 / alpha 232` 同屏 | ✏️ 统一到 v2：`glass: v2 / alpha 232 / blur 140`；0.65 是 v3 的旧值 |
| C10 | pipeline 文件表 | `Elyms7.jpg 7.9M 4568x2560` / `Elyms2.jpg 8.1M 4495x2860` | ✅ 实测 Elyms7 4568×2560（7.67 MiB）、Elyms2 4495×2860（7.94 MiB）；`Elyms7` 是真文件，不是 typo |
| C11 | SYNC 正文 | 6 行循环（`[41.610] WARN gaze ...` … `[41.620] INFO elyms deny(...)`），时间戳是**片子全局时间**（41.610 = shot4 起点） | ✅ 作为诊断日志成立；16 行里重复 2.7 次，当纹理看。要 unique 就写 16 行（❓ 口味，默认保留） |
| C12 | deny | `检测到未授权注视。` / `目标：桌面壁纸 / nanally.png` / `处置：` / `[ 否 ]` `[ 绝对否 ]` / `ESC 不是选项` | ✅ 黑色幽默成立；`nanally.png` 是处理后的输出名（和 `elyms.png` 一致），不改 |
| C13 | 26 块标题 | `RENDER // hair.a1` … / `RENDER // mirror.L1` … / `你不许看她！` ×2 | ✅ 纹理；不再加字 |
| C14 | echo 标题 | `elyms.exe` / `gaze.log` / `你不许看她！` / `RENDER STOPPED` / `ps aux` / `deny.log` / `wc -l` | ✅；`RENDER STOPPED` 接 shot3 B 的状态，好 |
| C15 | picker | 6 个名字（Catppuccin / Everforest / Tokyo Night / Nanally / Stellarblade / Elyms），选中 4 个；`← → ⏎ esc` | ✅ |
| C16 | B2 台词 | `我们做朋友吧！！！` / `一起玩，好不好？` / `一起玩吧！！` / `你愿意吗？` / `好呀` ×2 | ✅；两次「问」+「好呀」重复是窗口雨的一部分（E4 保持） |
| C17 | B2 终端 | 8 组文案：`$ friends --add you` / `$ echo $FRIENDSHIP → ∞` / `$ rm -rf 嫉妒` / `$ open heart.png` / `$ elyms --friendship` / `$ friends --list → 你` / `$ cat friend.txt` / `$ ./play --together` | ✅ |
| C18 | nvim/lazygit 的 `theme.lua` / `backgrounds.lua` / `preview.md` | 本机真实 `~/.config/omarchy/themes/elyms/` 里只有 `colors.toml` / `icons.theme` / `preview.jpg` / `backgrounds/` / `.aether-managed`，没有这三个文件 | 知道就好：是 mock 文件；要「真的能跑」就在主题目录里建这三个（D3 没要求），否则保持 |

**2K 内容字符串清单（施工时一次改，别漏）**：

```text
1920x1080  → 2560x1440      # nvim preview.md / backgrounds.lua / pipeline 全部
3440x1440  → 2560x1440      # pipeline DP-2 两处
3440       → 2560           # pipeline jq width 一处
090/090    → 180/180        # pipeline 两处
crop +0+81 → +0+94          # pipeline crop 偏移（2208x1404 → 2560x1440）
```

**内容审的唯一口味项**：SYNC 正文的 6 行循环要不要写成 16 行 unique
（默认保留）；B2 的「问两次」要不要合并（默认保留，E4）。

---

## 8. 复跑

```sh
# 全套（scene map + board + 4 张 map + 34 条 strip + 34 张 hero + 19 段 GIF）
python3 tools/shot4/make_window_review.py

# 只出某几个区域（迭代时用）
python3 tools/shot4/make_window_review.py --only warning,cursor,face --skip-gifs

# 换一版 base（2K / 重出后）
python3 tools/shot4/make_window_review.py \
  --video work/shot4/base/v0.0.3/shot4-v0.0.3-1080p-bgm.mp4 \
  --out work/shot4/review-v3
```

- 依赖：`ffmpeg` / `ffprobe`、ImageMagick 7（`magick` + `montage`）、
  Noto Sans CJK、JetBrainsMono Nerd Font（本机已有）；系统 `python3` 即可。
- 生成物默认在 `work/shot4/review/`；`work/*` 不进 git，只有脚本和本文件进 git。
- 脚本里的 `WINDOWS` / `TILES` / `ECHOES` / `B2_WINDOWS` / `SCENE_MAP` 是
  v0.0.4 的几何/时刻；改布局/时间要同步改这几张表。
- 裁切来自 1080p 成片；要像素级核对，用 `work/shot4/base/v0.0.4/` 或直接
  `render`，不要用 720p preview。
- **2K 版不能直接复用这套坐标**：所有 rect 是 1080p 屏幕坐标；2K 要按 S=4/3
  重排（见 [2K-RERECORD](../shot-03/2K-RERECORD-2026-11-21.md) §3）。
- GIF 是 12–14 fps / 128 色，只用于动效；颜色/细节以 PNG 为准。

---

## 9. 这套东西不覆盖什么

- **声音**：shot4 只有 BGM（41.610–56.380）；SFX 只在原型里，base 没铺。
  shot3 BGM 到 41.583、shot4 从 41.610，27 ms 空隙不在本包。见 #40。
- **2K / 母版**：P0-1 的接缝；shot4 1080p → 2K 的整段重排；全片 2K 母版等 #11。
- **shot3 / shot5 的接法**：shot3 尾帧是 2K warning；shot5 从 56.38 接 B2。
  这两端不在本包。
- **素材许可 / 公开风险**：按宪章 §6 由发起人定；本文件只记录成片里出现了
  什么（Nanally / Elyms1 / `@鑑匙君_` 水印 / Omarchy 主题）。
- **观感调色**：这套 PNG 是成片直出，没有另做 LUT/对比；颜色以成片为准。
- **真实执行**：seg2 的 nvim/lazygit/matugen 日志是脚本内容，picker 是合成，
  切主题是模拟；不是真录屏。
- **这一轮的边界**：**没有改任何渲染代码**；`work/shot4/review/` 是 v0.0.4
  的首轮画面；P0/P1 的结论出来后，下一版重出再跑一次 `review-v2`。
