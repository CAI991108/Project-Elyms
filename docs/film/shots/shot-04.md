# Shot 4 · 段 4

> **2026-11-30 clean start**：旧 commit/tag 已删；`assets/shot4` 只留 MANIFEST + contact，preview/stills 外置（[ASSETS-EXTERNAL](../../ASSETS-EXTERNAL.md)）。


> **v0.0.5 2K 已出（2026-11-22），用于 2026-11-23 发布**：2560×1440 / 30 fps /
> 443 f / 14.766667 s；base
> `work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4`；opening 用
> shot3 `handoff-2k/` 29 帧；seg2 / B2 4/3 重排 + 原生 2K 字号；
> 结果 [2K-RENDER-2026-11-22.md](../../shot4/2K-RENDER-2026-11-22.md)；
> `shot4-v0.0.5`（2026-11-30 发布即验收）；1080p v0.0.4 冻结。
>
> **v0.0.4 定稿（2026-11-20）**：1920×1080 / 30 fps / 14.767 s / BGM；
> base `work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4`；开头 v4c
> live warning + 红线，0.967 s 第一块终端；索引
> [assets/shot4/README.md](../../../assets/shot4/README.md)；tag
> **`shot4-v0.0.4`**。v0.0.3 上一版；完整清单见
> [docs/shot4/README.md](../../shot4/README.md)。

> 段表事实来自 [010-film.md](../../spec/010-film.md)（2026-11-16 定稿）。段轴与场景画布由发起人定。

| 事实 | 值 |
| --- | --- |
| index | 4 |
| t0 → t1 | 0:41.61 → 0:56.38 |
| dur | 14.77 s |
| 电平 | 0.97 |
| onset 密度 | 0.12 |
| 低频比 | 0.17 |
| 质心 | 2388 Hz |

## 段轴（v0.0.3，2026-11-20 定稿）

> seg1 overload 5.20 + seg2 v3.3 7.59 + friendship B2 1.98；30 fps 单条
> 时间线 443 帧。seg1 以
> [SEG1-NOTES-2026-11-20.md](../../shot4/SEG1-NOTES-2026-11-20.md) 为准；
> seg2 以 [SEG2-NOTES-2026-11-20.md](../../shot4/SEG2-NOTES-2026-11-20.md)
> 为准；全量决定见
> [DECISIONS-2026-11-20.md](../../shot4/DECISIONS-2026-11-20.md)。

| 字段 | 值 |
| --- | --- |
| section | seg1 `verse`；seg2 `chorus`；friendship `chorus` 尾 |
| unit | seg1 `pose-01-talk`；seg2 `pose-01-talk` → `pose-04-talk` → `pose-05-boil` → `pose-04-talk`；friendship B2 `pose-06-talk`（160×180 / 30 fps） |
| hold / loop | seg1 overload 4.20 s 同步，4.20–5.20 clean 保持；seg2 7.59；seg2 最后 0.5 s 铺开；friendship 最后 0.3 s hold |
| hyprland | seg1 26 块拼图 + 8 个边缘 echo；seg2 glass 三列（nvim/lazygit + 满屏日志 + pose 列）；friendship B2 30 窗 |
| deliver | base 14.767 s：seg1 0–5.20；seg2 5.20–12.80；friendship B2 12.80–14.767；`shot4-v0.0.3-1080p-bgm.mp4` |

## 场景画布（**草稿 2026-11-20 14:20**）

> 一句话：红色 diagnosis 被点掉，她乱飞乱堆地把自己拼回来；拼完 hold 约 1 s，
> 然后 glass 桌面里打印/取色/换 Elyms1；最后 1.98 s 从干净壁纸爆出
> friendship B2 的开心终端雨。

- **seg1 41.61–46.81（5.20 s = 4.20 s 主体 + 1.0 s clean 尾）**：接 shot3 尾帧；
  光标点掉 warning；第一块终端从 warning 里展开她的脸；26 块拼图乱飞、乱堆、
  先显示错的部位，再 glitch 还原；6 块遮挡块压到 3.42 s，错片段/错位延到
  **4.20 s 同步**，4.20–5.20 clean 保持并继续 talk；`RENDER // SYNC 100%` 可读。
  旧 seg2 的拼图整段并到这里。
- **seg2 46.81–54.40（7.59 s，mock v3.3，glass v2 + pose 轮换 + 结尾铺开）**：clean pose
  当桌面壁纸；三列四窗——左 nvim（4 文件快速换/光标）+ lazygit（Focus/
  选择/stage/commit 小窗）、中一窗合并 matugen + wallpaper crop
  （**打开即满屏的 150 行 scrollback，40 行可见、15 行/s 上滚** +
  palette + 预览/crop）、右一窗 pose 列 576×648（0–2 pose-01-talk；
  2 s 起 pose-04-talk；picker 时 pose-05-boil（与其余窗口一起被 picker 压暗）；切完回 pose-04-talk）；
  最后 0.5 s 四块 pane 向四周铺开/淡出，露出 **Elyms1** 壁纸；玻璃保留
  v2（alpha 232 / blur 140 / 深色 backplate）。picker 真实形态（768×432 + 108×432 斜切片，Catppuccin→
  Nanally→Stellarblade→Elyms）；5.70 闪 + accent 扫过，全终端换 elyms
  语法高亮，wallpaper 硬切 clean pose→Elyms1；无台词 hold。
  真录屏和 friendship 的重新接法后做。
- **friendship B 54.40–56.38（1.980 s）**：B 定稿；窗口按 54.60–55.98 s 音频点弹开，
  中央 `我们做朋友吧！！！`，右下 `你愿意吗？`；`pose-06-talk`，左侧大肖像逐帧；
  整屏抖动/RGB split/淡闪，窗口自身不晃。

原型（work 内，不进 git）：

- `work/shot4/seg1/overload/seg1-overload.gif`（5.20 s 定稿）+
  `contact-sheet.jpg`；`work/shot4/seg1/archive/overload-4.70/` 是旧 4.70 s 版；
  `work/shot4/seg1/cover|patch/` 是 4.70 s 对照版；
  `work/shot4/seg1/compare-overload-4.70-vs-5.20.jpg` 是旧/新对照；
  `work/shot4/seg1/seg1-preview*` / `contact-sheet.jpg` 是 v0 对照
- `work/shot4/seg2/seg2-preview.gif` / `seg2-preview-720p.mp4` /
  `contact-sheet.jpg`（7.59 s mock v3.3）；`work/shot4/seg2/hyprland-pose.png`
  是起点的 clean pose 壁纸；`work/shot4/seg2/archive/mock-v0/` 是被否掉的 v0；
  代码 `tools/shot4/prototype_seg2.py`
- `work/shot4/mosaic/*`（旧 14.77 s 三段版，保留作历史）
- `work/shot4/wallpaper/seg3-search.png` / `seg3-picker.png` / `seg3-happy.png`（旧时间，待重排）
- `work/shot4/friendship/b/friendship-b.gif` / `stills/friends-01.98.png`（旧 B，保留）
- `work/shot4/friendship/b2/friendship-b2-1080p.mp4` / `contact-sheet.jpg` /
  `seg2-tail.png`（v0.0.1/v0.0.3 采用的 B2，背景 = seg2 尾帧）
- `work/shot4/friendship/b/avatar-check.png`；A/C 归档在
  `work/shot4/friendship/archive/2026-11-20-variants-a-c/`
- `work/shot4/storyboard.jpg`（15 格，含 pose-04 / pose-05 / 铺开 / B2；seg2 用 v3.3 帧）
- seg2 mock v3.3 的时间/资产/待拍板：[SEG2-NOTES-2026-11-20.md](../../shot4/SEG2-NOTES-2026-11-20.md)

## v0.0.3 定稿

| 项 | 值 |
| --- | --- |
| base | `work/shot4/base/v0.0.3/shot4-v0.0.3-1080p-bgm.mp4`（20,711,969 bytes，sha256 `c383d5e4…96dc490`） |
| 规格 | 1920×1080 / 30 fps / H.264 High CRF 16 / AAC 48 kHz stereo 320 kbps |
| BGM | 源曲 41.610–56.380 s；shot3 BGM 到 41.583，尾差 0.027 s |
| preview | 旧 720p 已于 2026-11-30 删除；当前 v0.0.5 preview 见 `assets/shot4/v0.0.5-1440p/preview/` |
| contact | `assets/shot4/contact/shot4-contact.jpg`（15 格）+ `shot4-glitch-strip.jpg` |
| index | `assets/shot4/MANIFEST.json` / `assets/shot4/README.md` |
| tag | **`shot4-v0.0.3`**（v0.0.1 上一版；v0.0.2 CRT 弃用） |
| 代码 | `tools/shot4/assemble_shot4.py` + seg1/seg2/friendship_b2 渲染器 |

- seg1：overload 5.20；4.20 sync + 1.0 clean 尾。
- seg2：v3.3；v2 glass；满屏 150 行 scrollback；pose 01/04/05 轮换；
  real-form picker；5.70 切 Elyms1；最后 0.5 s 四块 pane 向四周铺开。
- friendship B2：从 seg2 尾帧 Elyms1 起；B 版窗口雨；B2 只对背景做
  0.90 亮度 + 0.08 wash；`我们做朋友吧！！！` / `你愿意吗？` / `好呀`。
- 旧 friendship B / seg1 cover/patch / seg2 v0-v1 / CRT v0.0.2 等已进
  `work/shot4/archive/`（`archive/README.md`）；v0.0.1 base 留在
  `work/shot4/base/v0.0.1/`；v0.0.2 CRT base 留在 `base/v0.0.2/`（弃用）。
- **转场**：只做 seg1→seg2；f145–f155（4.833–5.166 s）全局像素/颗粒 glitch + 1–3 px shake；seg2 初始帧/平铺动画未改；seg2→B2 硬切。
- 443 帧 = 156（seg1）+ 228（seg2）+ 59（B2）；14.767 s，BGM 14.770 s，
  `-shortest` 收尾。

## v0.0.5 2K（2026-11-22）

| 项 | 值 |
| --- | --- |
| base | `work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4`（31,269,450 B / sha256 `09ce7e16…a156db`） |
| 规格 | 2560×1440 / 30 fps / 443 f / 14.766667 s / H.264 High level 5.1 / AAC 48k stereo 320k |
| 段轴 | opening 29 + seg1 127 + seg2 228 + B2 59；切点 41.61；无 bar |
| 拼接 | `tools/shot4/assemble_shot4_2k.py`；seg1 f145–f155 2K glitch（64×36 / 2–4 px shake） |
| 重排 | seg2/B2 rect ×4/3；`render_scale.ScaledDraw` 原生 2K 字号；1080p 回放逐像素不变 |
| 验收 | `tools/shot4/check_shot4_2k.py` 全通过；shot3 编码尾帧→f000 MAE 2.7345 |
| 审阅件 | `assets/shot4/v0.0.5-1440p/`；2K 套件 `work/shot4/review-2k/` |
| tag | 无（待发起人过目） |

## 灵感索引

- [2026-11-20-001-shot-04-terminal-mosaic · 第四段：终端先拼成她，再换成她的壁纸](../inspiration/2026-11-20-001-shot-04-terminal-mosaic.md) — seg2–seg3 · distilled
- [2026-11-20-002-shot-04-friendship-burst · 第四段结尾：开心终端雨 / 我们做朋友吧](../inspiration/2026-11-20-002-shot-04-friendship-burst.md) — seg3 / 54.4–56.38 · distilled

## 执行

- 执行票：等 #38 之后的镜头表（上游 #9 时间轴与转场）在开票；场景画布先在本卡长。
- **逐窗审阅（v0.0.4 首轮，2026-11-21）**：
  [WINDOW-REVIEW-2026-11-21.md](../../shot4/WINDOW-REVIEW-2026-11-21.md)；
  生成器 `tools/shot4/make_window_review.py`；套件
  `work/shot4/review/`（本地，不进 git）。**P0 = warning handoff 时钟**，
  见该文件 §2.5。**2K 施工单**：[2K-BUILD-2026-11-21.md](../../shot4/2K-BUILD-2026-11-21.md)。
  **2K 结果**：[2K-RENDER-2026-11-22.md](../../shot4/2K-RENDER-2026-11-22.md)；
  2K 逐窗套件 `work/shot4/review-2k/`（`make_window_review.py --scale 4/3`）。
- 资产：`assets/bundles/shot0-2026-11-13`（契约 v3，19 单元）
