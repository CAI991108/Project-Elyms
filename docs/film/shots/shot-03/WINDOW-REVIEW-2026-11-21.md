# Shot 3 窗口审阅包（v0.0.1，2026-11-21）

> 目的：把 shot3 的 **8 个状态 / 17 个内容区域（15 个窗口 + 2 个背景/浮层）+ 3 个过渡**逐个过一遍——不是再看一遍
> 15 s 整片，而是「一个窗口一张时间条 + 一张原尺寸 hero + 关键窗口一段 GIF」。
> 基线是定稿 base
> `work/shot3/base/v0.0.1/shot3-v0.0.1-1080p-bgm.mp4`
> （1920×1080 / **15.233 s / 457 帧 / 30 fps** / BGM-only / 22,030,845 bytes /
> sha256 `5188573c…eef0212`）。
>
> 生成物在 `work/shot3/review/`（本地，不进 git）；生成器
> `tools/shot3/make_window_review.py` 可复跑。
>
> **2026-11-21：首轮审阅包。没有改 `scene.py` / `scene_b.py`。** 结论填 §7；
> P0/P1/P2 在 §5，都标了「确定要改 / 需要你定 / 知道就好」。
>
> **边界**：shot3 目前**只有 1080p**；2K 未做。按
> [BAR-CONTRACT](../../BAR-CONTRACT-2026-11-21.md) shot3 是 **inside mode：不加
> shell bar**。本包用 1080p 成片裁切，2K 版需要重排，不能把 1080p 的坐标表直接
> 放大用。
>
> **2026-11-21 22:45 执行完成**：shot3 v0.0.2 / 2560×1440 已重出；
> 2K 逐窗包在 `work/shot3/review-2k/`。本包保留为 1080p 首轮审阅。
>
> **2026-11-21 全部按推荐收口**：**D1 = a：整段 shot3 2K 重出，起幅用 shot2
> v0.0.2 2K 尾帧**；**P1-1 = 保留现状**（桌面视觉锚点在 shot1，ghost 不视为
> 问题；B 的壁纸 12.85 才露出）。A1–B11 全部选 a，低风险默认全部采纳；
> 逐项见 [DECISIONS-2026-11-21.md](DECISIONS-2026-11-21.md) §1。
> **本对话不重做视频；2K 重出在新对话做。**

---

## 0.5 决策记录（2026-11-21）

| # | 决策 | 结论 | 影响 |
| --- | --- | --- | --- |
| **D1** | 2K / 起幅 | **a：整段 shot3 2K 重出；起幅用 shot2 v0.0.2 2K 尾帧** | 26.383 接缝按 2K 重做；1080p v0.0.1 留作旧 cut / 归档，不覆盖 |
| **D2 / P1-1** | 桌面底图 / ghost | **保留现状**：桌面视觉锚点在 shot1；`SHOT2_LAST` 模糊后的 ghost 不视为问题；B 的壁纸保持 12.85 才露出 | 不改 `desktop` 生成；P1-1 关闭；吃醋句的触发物保持「后置 reveal」 |
| **D7 / A1** | 2K 版式 / bar | **a：2560×1440 / 16:9 / 4/3 铺满 / inside mode 无 bar** | 1080p 坐标 ×4/3；`WINDOWS` 表不能直接复用 |
| **A2** | 音频交付面 | **a：base = silent（无 voice）；BGM + SFX 出 preview** | 按 #40；`-silent` + `-bgm-preview` |
| **B1–B11** | 剩余问答卡 | **全部 a / 默认收口** | 逐项见 [DECISIONS](DECISIONS-2026-11-21.md) §1 |

> 已定项不再在 §5 / §7 里重复问；§5 保留首轮事实，状态以本节和
> [DECISIONS](DECISIONS-2026-11-21.md) 为准。

---

## 0. 一分钟结论

- shot3 不是「一个画面」，是 **8 个状态 / 17 个内容区域（15 个窗口 + 2 个背景/浮层）
  + 3 个过渡**（§2 / §3）。15 个窗口是 CHAR / TITLE / SIDEBAR / THREAD HEAD /
  HELLO / GREETING / NAME / X GROUP / Q / STICKER / Y / COMPOSER / VIEW /
  STATUS / B MESSAGE；2 个不是窗口：WALLPAPER（桌面）和 WARNING（浮层）。
  过渡是 CURSOR / PANEL TEAR / WINDOW COLLAPSE。
- 一张 15 s 的 contact sheet 只覆盖整片的十几格，**看不到** thread 的滚动
  （0→426→686→842→982）、桌面底图在玻璃后的 ghost、`♥ first` 在 0/1.9/3.4
  的三次出现/消失、B 的 `not implemented` 与 `KILLED` 的矛盾、warning 的
  24 px 红字在亮壁纸上的实际可读性。这套包补的就是这些。
- 首轮扫出 **1 个 P0（接缝/版本）**、**10 个 P1（自洽/可读）**、
  **12 个 P2（布局/口味）**（§5）。
- 首轮最值得看的 5 件事（**全部已定**：P0-1 / P1-1 已定，其余按推荐收口）：
  1. **接缝（P0-1，已定 a）**：shot3 起幅是 shot2 **v0.0.1 1080p** 尾帧；
     shot2 当前 base 是 **v0.0.2 2K**（2560×1440）。2K 尾帧降到 1080p 和
     shot3 plate 的 PSNR 只有 **21.4 dB**；而且不只是分辨率：hello 元数据、
     问候 chip、sidebar badge、`♥ first` 位置、状态栏时钟都不同。**已定整段
     2K 重出，起幅用 v0.0.2 2K 尾帧。**
  2. **桌面底图（P1-1，已定保留）**：shot3 的桌面底图取的是 `SHOT2_LAST`
     （一张聊天框截图）再做模糊；玻璃后面因此透出 **`hello hello` 的 ghost**，
     Nanally 壁纸在 12.85 之前不可见。**发起人：桌面视觉锚点在 shot1，ghost
     不视为问题；B 的壁纸保持后置 reveal。**
  3. **时钟（P1-2）**：状态栏 0.60 是 `19:46:12`（shot2 v0.0.2 尾帧是
     `19:46:03`），3.95 一帧跳到 `19:47:02`（+50 s）；标题/侧栏也在 3.95
     从 `19:46` 跳 `19:47`。10 s 的镜头里没有时间跳切的提示。
  4. **B 的离线语义（P1-5）**：11.85–12.85，VIEW 已经 `OFFLINE / RENDER
     STOPPED`，TITLE 还是 `● LIVE 42 ms`、STATUS 还是 `CONNECTED · 42 ms ·
     TLS 1.3`。同屏三套状态打架。
  5. **warning 的力度（P1-9）**：1480×130 的条，正文只有 24 px，右半空着，
     整屏 red tint 很弱；壁纸仍然很亮、很可爱，最后这个「clue」看起来像一条
     普通横幅，而不是「整个桌面被她的怒气影响」。这是 shot4 的入口，值得
     单独定。

- 建议的过法：先看 `00-scene-map.png` 认状态，再看 `01-window-board.png`
  认窗口，然后按 §6 一个状态一个状态过。

---

## 1. 怎么用这套东西

| 文件 | 用途 |
| --- | --- |
| `work/shot3/review/00-scene-map.png` | 8 个状态 × 4 个时刻 = 32 格全帧：先认「什么时候屏幕上有什么」 |
| `work/shot3/review/01-window-board.png` | 17 个内容区域各一张 hero 的 contact board（含 WALLPAPER / WARNING） |
| `work/shot3/review/windows/NN-*.png` | **主审阅面**：同一窗口 4–11 个时刻的时间条，标签是成片秒 |
| `work/shot3/review/windows/hero-*.png` | 每个内容区域的 hero 原尺寸裁切，读小字用（时间条是缩过的） |
| `work/shot3/review/gifs/*.gif` | 11 段短循环：拖入、假关闭、X、Q 锁、表情包、Y、吃醋句、撕卡、坍塌、warning、glitch |
| `work/shot3/review/manifest.json` | 产物清单 + 源片 sha256 + 每个窗口的 times |

**建议的审阅动作**：每个窗口只回答三件事——

1. **内容**：这些字/数/时间/版本可信吗？和别处对得上吗？
2. **可读**：在 1080p 成片里，观众真的读得到吗？读不到是「纹理」还是「信息」？
3. **去留**：保留 / 改文案 / 改数值 / 改布局 / 删掉。

回答直接写在 §7 的表里（✅ / ✏️ / ❓），或者按窗口编号回我。

**一个几何前提**：shot2 的 chatbox 是「1920 layer 里画 BOX，再缩到 rect」，
所以有双重内缩；shot3 **直接在 1920×1080 屏幕坐标里画**，没有 layer 缩放：

```text
BOX = (8, 8, 1912, 1072)     # 1904×1064
THREAD_VIEW = (340, 172, 1252, 900)
VIEW = (1272, 64, 1884, 1044) # 612×980
```

所有窗口几何用**成片实际屏幕 px**；角色卡在 VIEW 里被 clip。thread 里的消息
会滚动：`SCROLL_KEYS` 0 → 426（3.98）→ 686（5.90）→ 722（7.24）→ 842
（7.54）；B 另有 842 → 982（0.60–0.80）。所以 §3 里 thread 子窗口标的是
「内容 y」，时间条是**跟着消息走**的裁切，不是固定屏幕框。

---

## 2. 时钟口径与八个画面状态

**一个时钟**：成片 t，0.00–15.233 s。审阅包所有标签用这个。B 段的代码常量是
本地 0–5.2 s，本文换算成成片 t：**B 本地 t = 成片 t − 10.0**；必要处括号里
写本地值。

| 状态 | 成片 t | 画面 | 窗口 |
| --- | --- | --- | --- |
| **S0** 接缝 / 拖入 | 0.00–1.55 | shot2 尾帧 → 0.18 溶进 live → 0.35 光标出现，拖到红点 → 1.55 悬停 | CHAR · TITLE · SIDEBAR · THREAD HEAD · HELLO · GREETING · NAME · COMPOSER · VIEW · STATUS |
| **S1** 六次 X / 假关闭 | 1.55–3.95 | 六次点击 + 六个 X；2.45–2.77 假关闭（灰度/抖动）；2.80 回色；3.90 X6 + 全屏 glitch | CHAR · TITLE · SIDEBAR · THREAD HEAD · X GROUP · COMPOSER · VIEW · STATUS |
| **S2** Q / 名字陷阱 | 3.95–5.30 | Q 在 glitch 里出现；4.62 glitch 结束；4.85 Q 锁；5.30 笑 | CHAR · TITLE · SIDEBAR · X GROUP · Q · COMPOSER · VIEW · STATUS |
| **S3** 笑 / 表情包 | 5.30–7.20 | pose-05 笑；5.90 占位；6.05–6.35 像素重组；6.35 锁 | CHAR · SIDEBAR · Q · STICKER · COMPOSER · VIEW · STATUS |
| **S4** Y 句 | 7.20–10.00 | 7.20 typing；7.50 Y 逐字；8.30 锁；保持 1.7 s | CHAR · TITLE · SIDEBAR · STICKER · Y · COMPOSER · VIEW · STATUS |
| **S5** 吃醋 / 撕卡 | 10.00–12.60 | 10.40 typing；10.45 pose-01；10.60–11.60 吃醋句；11.85 撕卡；view 报 RENDER STOPPED | CHAR · TITLE · SIDEBAR · THREAD HEAD · B MESSAGE · COMPOSER · VIEW · STATUS · CURSOR · PANEL TEAR |
| **S6** KILLED / 坍塌 | 12.60–13.40 | 12.60 卡空；12.85 点击 + 壁纸切换；12.90 光标消失；12.95 KILLED；13.40 坍塌完 | TITLE · STATUS · WALLPAPER · CURSOR · WINDOW COLLAPSE |
| **S7** warning | 13.35–15.233 | 13.35 warning 起；13.50–14.15 逐字；14.15 后保持；15.233 尾帧 | WALLPAPER · WARNING |

**状态里最容易漏的**：

- **0.00 是 shot2 v0.0.1 尾帧的逐像素复制**；0.18 前是 plate/live 的 exact blend；
  **0.35 光标才出现**，1.55 才到红点。
- **2.45 假关闭开始，2.77 结束，2.80 才回色**；tooltip 在 **2.72** 从
  `close` 变 `not implemented`，不是点击时立刻变。
- **3.90–4.62 是全屏 glitch**（色差/横撕/3.91–3.935 反色/白扫），Q 在
  **3.95** 就出现，也就是说 Q 的前 0.67 s 是在 glitch 里；**4.85** 才锁。
- **5.30 笑**；**5.90** 表情包占位；**6.05–6.35** 像素重组；6.35 锁。
- **7.20 typing / 7.50 Y / 8.30 锁** 是三个时刻；8.30 的 view 还显示
  `● typing`（边界值），之后才 idle。
- **10.00 的 B 第 0 帧是 A 尾帧的复制**（见 P2-7）；10.40 才 typing，
  10.45 才 pose-01，10.60 才起吃醋句。
- **12.85 点击同时做三件事**：标题 `closing…`、壁纸硬切、坍塌开始；12.95 才
  `KILLED`；12.90 光标消失；13.40 坍塌完。
- **13.35 warning 起，13.50 才开始逐字，14.15 锁**；`WARNING // UNRESOLVED`
  从 13.35 就在，但正文要 14.15 才可读。
- **15.233 是 B 最后一帧的 0.033 s hold**；`shot4` 从 41.61 接。

---

## 3. 窗口清单（17 个内容区域 + 3 个过渡）

几何用 **1920×1080 屏幕 px**；thread 子窗口的「实际几何」是**内容 y**（屏幕 y =
内容 y − scroll）。「实现」列给代码入口；「首次出现」是第一次可见，不是可读。

| # | 窗口 / 区域 | 屏上标题 / 内容 | 实际几何 | 实现 | 首次出现 | 可读性 |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | CHAR / 角色卡 | 卡 + 扫描线/摩尔纹/glitch；A 五套 pose；B 撕卡 | VIEW 612×980 @ (1272,64)；卡 510×860 @ (1323,120)，zoom 1.03 → 525×886 @ (1315,107) | `characters.draw_card` / `scene.py:828`；`scene_b.py:157` | 0.00 | 高（主体） |
| 02 | TITLE / 标题栏 | `◆ aether://chat/#first-contact` · `● LIVE 42 ms 19:46/19:47` · `~` · 红绿黄 · tooltip | 1904×40 @ (8,8)；按钮 1816/1834/1852 @ y28；tooltip 136×24 @ (1672,44) | `draw_title` / `scene.py:291`；`draw_title_b` / `scene_b.py:198` | 0.00 | 中（11–12 px） |
| 03 | RAIL + SIDEBAR | `ELYMS PRISM v0.0.1` / 4 频道 / badge 2 / 3 DM / 3 文件 / `connected` / `aether 4.32` | rail 68 + sidebar 264 @ (8,48) = 332×1024 | `draw_rail` / `draw_sidebar` / `scene.py:336,366` | 0.00 | 中（8–12 px；`online` 被裁） |
| 04 | THREAD HEAD | `# first-contact` 20 px / `the first hello · 2 members · 1 online` / pinned v0.1 / created 19:44:12 | 912×124 @ (340,48)；pinned 120–144；created 152；滚动条 x1238 | `draw_thread` / `scene.py:477` | 0.00 | 中（9–20 px） |
| 05 | HELLO / 第一条消息 | `hello_hello.wav` / `terminal-native · 2.1 s` / 大字 104 px / `▶ play 00:00 / 00:02` / transcript / `✓✓ read` / `♥1 ◆2` | 泡 778×344 @ (412,216)；大字 104 px @ (801,288) | `draw_hello_message` / `scene.py:522` | 0.00 | 高（大字）/ 低（元数据 9 px） |
| 06 | GREETING / 问候 | `镜头对面的人，你好呀。` 16 px / `▸ 00:04` / `seen` | 泡 678×80 @ (412,620)；chip (1032,644)；seen 712 | `draw_greeting` / `scene.py:550` | 0.00 | 高（16 px） |
| 07 | NAME / 你叫什么名字 | `你叫什么名字？` 16 px / `ELYMS is waiting for you...` / `♥ first` | 泡 588×76 @ (412,772)；typing 826；`♥ first` 66×24 @ (1102,688) | `draw_greeting` 第二段 / `scene.py:565` | 0.00 | 高（16 px） |
| 08 | X GROUP / 六次 X | `you 19:46` + 6 个 `X` 气泡 | 6 × 44×38 @ (1132,888+i*44)；user 头 1192×40 @ (1192,840) | `draw_x_group` / `scene.py:575` | 1.89 | 高（18 px X） |
| 09 | Q / 名字陷阱 | `你是想说你叫 X 吗？` 16 px，X 蓝色 | 泡 372×80 @ (412,1206) | `draw_question` / `scene.py:592` | 3.95 | 高（16 px），但前 0.67 s 在 glitch 里 |
| 10 | STICKER / 表情包 | 216×216 泡 + 200×200 图 + 扫描线 | 泡 @ (412,1346)；图 @ (420,1354) | `draw_sticker` / `scene.py:620` | 5.90 | 中（图内文字小） |
| 11 | Y / 那你可以叫我 Y！ | `那你可以叫我 Y！` 16 px，Y 紫色 | 泡 352×80 @ (412,1622) | `draw_answer` / `scene.py:606` | 7.50 | 高（16 px） |
| 12 | COMPOSER / 输入框 | `>` / typed `X` / `waiting for you…` / caret / `SEND` / `@ :) +` / `ENTER to send` | 880×108 @ (356,916)；SEND 80×44 @ (1140,932) | `draw_composer` / `scene.py:665` | 0.00 | 高（15 px） |
| 13 | VIEW / foot 面板 | `ELYMS ● ONLINE` / `FOOT // 160×90` / `● LIVE` / 下：ELYMS / first contact / `● typing/idle/offline` / `elyms-01 …` / 波形 / MIC CAM ● | 612×980 @ (1272,64)；上 chrome y70；下 nameplate y982–1032 | `draw_view_chrome` / `scene.py:432`；`scene_b.py:222` | 0.00 | 高（22 px 名条）/ 中（9 px 状态） |
| 14 | STATUS / 状态栏 | `CONNECTED · 42 ms · TLS 1.3` … `19:46:12 / 19:47:02` `aether 4.32` | 960×20 @ (356,1058)；8 px；时钟 x1140 | `draw_status` / `scene.py:465`；`scene_b.py:273` | 0.00 | 低（8 px） |
| 15 | B MESSAGE / 吃醋句 | `等等，你桌面上别的女人是谁？` 16 px / `19:47` | 泡 400×80 @ (412,1762)；header 1722；B scroll 842→982 | `draw_new_message` / `scene_b.py:135` | 10.60 | 高（16 px），但 10.60–10.80 还在 fold 下 |
| 16 | WALLPAPER / Nanally 桌面 | 全屏壁纸；12.85 起露出；尾段 1.7 s | 1920×1080 | `scene_b.py:85,427` | 12.85 | 高（主体） |
| 17 | WARNING / 红色诊断条 | `⚠ ELYMS DIAGNOSTIC` / `WARNING // UNRESOLVED` / 警告句 24 px / 红框 + glow + 扫描线 | 1480×130 @ (220,455)；header 条 28（字 12）；正文 24 px @ (302,509) | `draw_strip` / `scene_b.py:308` | 13.35 | 中（24 px；右半空） |
| T1 | CURSOR / 光标 | 箭头 + 拖影 + 点击涟漪；12.90 消失 | 约 45×57 × scale 0.88–1.66；A 0.35–12.90 | `draw_cursor` / `scene.py:693`；`scene_b.py:347` | 0.35 | 高（动效） |
| T2 | PANEL TEAR / 角色卡横撕 | 18 条横带 + 位移/透明 | 只在 VIEW 内；0.75 s（11.85–12.60） | `scene_b.py:165` | 11.85 | 中（过渡） |
| T3 | WINDOW COLLAPSE / 整窗坍塌 | 36 条横带向 y=540 收拢 | 全屏；0.55 s | `scene_b.py:432` | 12.85 | 高（主体动效） |

> 注：HELLO/GREETING/NAME 是 **shot2 继承段**；它们的内容在 shot2 v0.0.2 里已经
> 改过（见 P1-3）。thread 子窗口的「首次出现」是第一次可见；它们的可读时间受
> 滚动影响，§4 逐窗写。

---

## 4. 逐窗内容地图

> 只列「画面上有什么」和「哪些是活的」。完整逐行文案在 `scene.py` /
> `scene_b.py`；这一节是为了审阅时知道该盯哪几行。**加粗**是首轮觉得要确认的点。

### S0 · 接缝 / 拖入（0.00–1.55）

#### 01 · CHAR / 角色卡

- **姿态**：0–1.75 pose-06；卡 525×886，在 VIEW 内不越界。A 段没有 shot2 那种
  3% push-in，只有 5.30 笑时 `card_zoom` +0.015。
- **动线**：卡固定在 (1578,550) 中心；B 才左移 80 px / 下 12 px 撕出。
- **glitch**：每次点击 +0.2–0.5；pose 切换 +0.5–1.1；2.45–2.77 关闭 +0.55；
  3.90–4.62 全屏 glitch +0.5。
- **审阅点**：pose 切换（1.75 / 2.80 / 3.95 / 5.30 / 7.50）是否都有必要；
  **3.95 切 pose-04 时正被全屏 glitch 盖住**，观众可能看不到换姿势；卡面
  永久扫描线/摩尔纹的强度。

#### 02 · TITLE / 标题栏

- **左**：`◆ aether` / `://` / `chat` / `/` / `#first-contact`。
- **右**：`● LIVE` / `42 ms` / `19:46`（3.95 起 `19:47`）/ `~`；红绿黄在
  (1816/1834/1852,28)。
- **tooltip**：1.55–2.72 `× close`；2.72–4.40 `× not implemented`。
- **审阅点**：`~` 是什么控件；**tooltip 在 2.72 才变 `not implemented`**，但
  2.45 已经 fake close 过一次；3.95 时钟跳到 19:47；**B 的 KILLED 被坍塌吃掉**
  （见 P1-6）。

#### 03 · RAIL + SIDEBAR / 导航

- **rail**：`E`（selected）/ `#` / `◆` / `~` / `+`；底部 `you` 头像。
- **sidebar**：`ELYMS PRISM v0.0.1` / `/ search` / `CHANNELS`（first-contact 2 /
  general / voice-lab / renders）/ `DIRECT MESSAGES`（you online / aether host /
  mika idle）/ `FILES`（hello.txt / chatbox.ans / first-contact.log）/
  `● connected` / `aether 4.32` / `19:46`（3.95 起 `19:47`）。
- **审阅点**：**`online` 在右边缘被裁成 `onlin`**（x=314，sidebar 右边 340）；
  badge `2` 从 1.70 到 6.80 不变；`mika` 是谁；sidebar 下半 500–986 空着；
  `you` 头像（omarchy）读起来像双框，不像人。

#### 04 · THREAD HEAD / 频道头

- **块**：`# first-contact` 20 px / `the first hello · 2 members · 1 online` /
  右上 `/` `≡` `⋯` / pinned `first contact protocol v0.1` /
  `— channel created by aether · 19:44:12 —` / 滚动条。
- **审阅点**：`2 members · 1 online` 和 sidebar 的 3 个 DM 不是一回事，但观众
  数人头会疑惑；pinned 的时间线和 hello 的 19:45 是否对得上；滚动条 thumb 固定
  200 px，不随内容高度变。

#### 05 · HELLO / 第一条消息（继承 shot2）

- **块**：`ELYMS` + `HOST` + `19:45` + `first message` → 泡
  `hello_hello.wav` / `terminal-native · 2.1 s` / `0x01` → 大字 104 px →
  `▶ play` / `00:00 / 00:02` / 波形 → `transcript hello hello` / `✓✓ read` →
  `♥ 1` `◆ 2` / `19:45`。
- **活的值**：lock 曲线、glitch、色差、白闪；player 时间和 `read` 是静态的。
- **审阅点**：**这张泡是 shot2 v0.0.1 的旧值**：`2.1 s`、`00:00 / 00:02`、
  `play`；shot2 v0.0.2 已经改成 `0.8 s`、`00:00.7 / 00:00.8`、`replay`。
  如果接 v0.0.2 尾帧，这里必须跟着改，否则 0.18 后的 live 会和 plate 打架。

#### 06 · GREETING / 第一条问候（继承 shot2）

- **块**：`ELYMS` + `19:46` → 泡 `镜头对面的人，你好呀。` 16 px →
  `▸ 00:04` / `seen`。
- **审阅点**：**`00:04` 和实际 2.31 s 对不上**；shot2 v0.0.2 已改 `00:03`；
  `seen` 从出现就一直在。

#### 07 · NAME / 你叫什么名字（继承 shot2）

- **块**：`ELYMS` + `19:46` → 泡 `你叫什么名字？` 16 px → `✓✓`；
  `ELYMS is waiting for you...`（t<1.9）；`♥ first` 在 1.9–3.4。
- **审阅点**：**`♥ first` 在 0.00 的 plate 上有（shot2 尾帧），0.2–1.9 消失，
  1.9–3.4 又出现，3.4 后再消失**——三次跳变；位置在泡外右上，不是泡内。
  `ELYMS is waiting for you...` 和 composer 的 `waiting for you…` 重复。

#### 12 · COMPOSER / 输入框

- **块**：`>` / placeholder `waiting for you…` / caret / `SEND` / `@ : ) +` /
  `ENTER to send · SHIFT+ENTER newline`。
- **审阅点**：**placeholder 时 caret 画在 x=396，和第一个字母同 x**，成片里是
  `|waiting`；typed 时 caret 在文字后，是对的。placeholder 从 0 就是
  `waiting for you…`，但 0–1.9 的 thread 里又有一条 `ELYMS is waiting for you...`。

#### 13 · VIEW / foot 面板

- **块**：`ELYMS ● ONLINE` / `FOOT // 160×90` / `● LIVE`；底部 `ELYMS` 22 px /
  `first contact` / `● idle` / `elyms-01 · 160×90 · 30 fps` / 波形 / MIC CAM ●。
- **审阅点**：A 段一直是 `● idle`（除了 Q/Y 的 `● typing`）；波形 idle 时也在
  动；`FOOT // 160×90` 是 cell 数，不是像素。

#### 14 · STATUS / 状态栏

- **一行**：`CONNECTED · 42 ms · TLS 1.3` … `19:46:12`（3.95 起 `19:47:02`）
  `aether 4.32`；8 px。
- **审阅点**：0.60 是 `19:46:12`，shot2 v0.0.2 尾帧是 `19:46:03`（+9 s）；
  3.95 跳到 `19:47:02`（+50 s）；8 px 是「信息」还是「氛围」。

### S1 · 六次 X / 假关闭（1.55–3.95）

#### 08 · X GROUP / 六次 X

- **块**：`you 19:46` + 6 个 44×38 的 `X` 气泡；1.89 / 2.24 / 2.80 / 3.22 /
  3.62 / 3.96 逐个出现；滚动 0→426。
- **审阅点**：六个 X 一模一样；没有时间戳；第 6 个和全屏 glitch 同一拍，
  观众可能只看到 5 个；X 是用户发的，但 composer 里只 typed 0.12 s，节奏偏快。

#### 02 · TITLE / 假关闭

- **closing**：2.45–2.77，整窗灰度 + 偏移 (−5,−4) + spinner `◐◓◑◒`；
  2.77 结束，2.80 回色。
- **审阅点**：2.77→2.80 是**硬切回彩色**；tooltip 2.72 才变 `not implemented`；
  观众要先看到 `closing…` 再看到「没实现」，因果是反的。

#### 12 · COMPOSER / 六次 typed X

- **typed**：1.77–1.89 / 2.12–2.24 / 2.75–2.82 / 3.12–3.24 / 3.52–3.64 /
  3.92–3.98；SEND 闪 1.83–1.95 等。
- **审阅点**：第 3 次 typed 只有 0.07 s；SEND 粉闪 0.12 s，够不够。

#### 13 · VIEW / 假关闭期间

- **状态**：`● idle`；卡面 glitch；窗口灰度。
- **审阅点**：窗口 fake close 时角色还在动，是否要一起降饱和/停一下。

### S2 · Q / 名字陷阱（3.95–5.30）

#### 09 · Q / 名字陷阱

- **块**：`ELYMS` + `19:47` → 泡 `你是想说你叫 X 吗？` 16 px，X 蓝色；
  3.95 出现，4.85 锁。
- **审阅点**：**Q 的前 0.67 s 在 3.90–4.62 的全屏 glitch 里**，4.62 才干净，
  4.85 就锁；真正干净可读只有 0.23 s。如果这是「名字陷阱」的关键句，建议
  给它一个干净的 hold。另：X 先以白字画出，再以蓝字覆盖（`char_locked`），
  位置基本对齐，肉眼基本看不出。

#### 01 · CHAR / pose-04

- **姿态**：3.95 切 pose-04；glow 0.30 + 0.25；glitch +1.1。
- **审阅点**：切换被 glitch 盖住；pose-04 和 pose-03 的差别是否够大。

#### 02 / 03 / 14 · 时钟

- 3.95 一帧：标题 `19:47`、侧栏 `19:47`、状态 `19:47:02`。
- **审阅点**：见 P1-2。

### S3 · 笑 / 表情包（5.30–7.20）

#### 01 · CHAR / pose-05 笑

- **姿态**：5.30 切 pose-05；glow 0.40；`glow_color` 从 MAUVE 变 PINK 直到
  7.50；`card_zoom` +0.015。
- **审阅点**：笑只持续到 7.50；5.30–7.20 有 1.9 s，够不够读表情。

#### 10 · STICKER / 表情包

- **块**：5.90 出 216×216 泡 + 虚线框 + `▣ sticker`；6.05–6.35 用
  `resize → resize NEAREST` 做像素重组；扫描线 + 粉圈；6.35 锁。
- **审阅点**：**图是 `sticker-elyms.jpg`，带 `5G` 状态栏和白色圆角边框**，读起来
  像一张手机截图，不像聊天贴纸；200×200 在 1080p 里够大，但图内字很小；
  6.05–6.35 的像素重组只有 0.30 s，够不够看清。

#### 09 / 12 / 13 · 周边

- Q 在 5.30 还在；composer 回到 `waiting for you…`；view `● idle`。
- **审阅点**：5.30 之后 thread 会从 Q 慢慢滚到 sticker（scroll 426→686 在
  1.92 s 内线性/ease 漂移），Q 会一边读一边往上走。

### S4 · Y 句（7.20–10.00）

#### 11 · Y / 那你可以叫我 Y！

- **块**：7.20 `ELYMS is typing`；7.50 泡 `那你可以叫我 Y！` 16 px，Y 紫色；
  8.30 锁；之后保持 1.7 s。
- **审阅点**：**Y 是回答「你叫什么名字？」还是回答 Q 的「你叫 X？」** 观众要
  自己接；Y 先白后紫，位置基本对齐；没有语音（已知开口）。

#### 01 / 02 / 03 / 10 / 12 / 13 / 14 · 周边

- pose-06；标题/侧栏 19:47；sticker 在 Y 上方；composer waiting；view
  `● typing` 到 8.30 边界，之后 idle；status 19:47:02。
- **审阅点**：8.30 的 `● typing` 和 Y 锁字同一帧，边界值；hold 1.7 s 是否太长。

### S5 · 吃醋 / 撕卡（10.00–12.60）

#### 15 · B MESSAGE / 吃醋句

- **块**：`ELYMS` + `19:47` → 泡 400×80 → `等等，你桌面上别的女人是谁？`
  16 px；10.40 typing、10.45 pose-01、10.60–11.60 逐字、11.60–11.85 停留；
  scroll 842→982。
- **审阅点**：**10.00–10.60 泡还在 fold 下**（10.60 scroll 842，泡 y=920，
  thread view 底 900），10.80 才完全进画；逐字从 10.60 就开始了。观众会先
  听到/看到字，再看到泡滚进来。**更重要的是：她说「你桌面上别的女人是谁」
  时，观众看不到壁纸上的 Nanally**（P1-1）。

#### 01 · CHAR / pose-01 + 撕卡

- **姿态**：10.45 pose-01；11.85–12.60 18 条横撕，卡左移 80 / 下 12，alpha 1−p；
  view 同时 OFFLINE。
- **审阅点**：撕卡是 B 的主要动效；18 条带在 612×980 的 view 里是否够碎；
  角色离开音效在 11.85（B 本地 1.85）和撕卡同起。

#### 13 · VIEW / RENDER STOPPED

- **块**：11.85 起 `ELYMS ● OFFLINE` / `● STOPPED` / `● offline` /
  `elyms-01 · render stopped` / `RENDER STOPPED` / `signal lost · 160×90`；
  波形压平 0.05；12.60 后卡空。
- **审阅点**：**`RENDER STOPPED` 16 px 在 612×980 的空面板里偏小**；12.60 后
  面板完全空，只剩 footer，是否要留一点「signal lost」的残影。

#### 02 / 14 · LIVE / CONNECTED 矛盾

- 11.85–12.85：VIEW 已 OFFLINE/STOPPED，TITLE 还是 `● LIVE 42 ms`，STATUS 还是
  `CONNECTED · 42 ms · TLS 1.3`。
- **审阅点**：P1-5；这是同屏三套状态。

#### 03 / 04 / 12 · 仍然「活着」

- sidebar badge 2 / `● connected`；thread head pinned；composer `waiting for you…`。
- **审阅点**：角色已经 render stopped，聊天框本身还活着是合理的；但
  `connected` 和 view 的 OFFLINE 要区分「窗口连接」和「角色渲染」。

### S6 · KILLED / 坍塌（12.60–13.40）

#### 02 · TITLE / KILLED

- 12.85 closing…；12.95 `KILLED` / `process terminated`；12.85 起坍塌。
- **审阅点**：**KILLED 出现时窗口已经 18% 坍塌，0.1 s 后就碎了**；观众很可能
  读不到 `KILLED / process terminated`。这是 shot3 的关键 beat（窗口被 kill），
  建议让标题先停 0.3–0.5 s 再坍塌，或把标题条独立出来不参与坍塌。

#### 16 · WALLPAPER / Nanally

- 12.85 起 `desktop = wallpaper`；硬切；窗口还全在，玻璃透出壁纸，整个窗口
  一帧变亮/变红；12.85–13.40 壁纸逐渐露出；13.40 后全屏。
- **审阅点**：**硬切发生在窗口还全在的时候**，不是「坍塌露出壁纸」；P1-8。
  壁纸很亮、很可爱，和 Catppuccin 的暗色语言冲突；是否做调色。

#### T3 · WINDOW COLLAPSE

- 36 条横带向 y=540 收拢；alpha 1−p；0.55 s（12.85–13.40）；全屏 glitch 叠加。
- **审阅点**：36 条带在 1080p 里每条约 30 px；坍塌很快，够不够看清；壁纸在
  碎片后面一直亮着，碎片对比度是否够。

#### T1 · CURSOR / 消失

- 12.60–12.70 到红点；12.85 点击；12.90 消失。
- **审阅点**：光标消失和壁纸露出同步（12.85 vs 12.90），差 0.05 s；是否要完全
  同帧。

### S7 · warning（13.35–15.233）

#### 17 · WARNING / 红色诊断条

- **块**：1480×130 @ (220,455)；header 条 28 px（字 12 px）· `⚠ ELYMS DIAGNOSTIC`；右上
  `WARNING // UNRESOLVED` 10 px；正文 24 px；红框、红 glow、红扫描线、抖动；
  13.35 淡入、13.50–14.15 逐字、14.15 后光标块闪烁。
- **审阅点**：**正文只有 24 px，右半 1480 宽基本空着**；整屏 red tint 很弱；
  壁纸仍然很亮。这是 shot4 的入口，建议加大到 32–40 px、给右半第二行
  （diagnostic / trace / `SUBJECT: NANALLY` 之类），或把条压得更暗、更红。
  另：`⚠` 36 px 和正文 24 px 的比例可以再调。

#### 16 · WALLPAPER / 尾帧

- 15.20：壁纸 + warning + 无光标；没有 c02；交给 shot4。
- **审阅点**：尾帧的 warning 位置在人物的躯干上，脸还在上面；构图是否要
  让 warning 更靠近脸/更压住画面。

---

## 5. 首轮发现（按优先级）

> 「确定要改」是代码级自洽问题；「需要你定」是口味/世界观/发布口径；
> 「知道就好」是记录事实。**没有把素材许可写成闸门**——按宪章 §6，公开口径
> 由发起人定，这里只记录事实。
>
> **2026-11-21 收口**：以下 P0/P1/P2 保留首轮事实；最终执行口径以
> [DECISIONS-2026-11-21.md](DECISIONS-2026-11-21.md) §1 为准。

### P0 · 接缝 / 版本

| # | 事实 | 在哪 | 决定 |
| --- | --- | --- | --- |
| P0-1 | shot3 起幅是 shot2 **v0.0.1 1080p** 的尾帧（`work/shot3/base/shot2-last.png`）；shot2 当前 base 是 **v0.0.2 2K**（2560×1440 / 208 f / 6.933 s）。2K 尾帧降到 1080p 后和 shot3 plate 的 **PSNR 仅 21.4 dB**（RMSE ≈ 21/255），不是编码噪声。内容也不同：hello `2.1 s`/`00:02`/`play` vs `0.8 s`/`00:00.8`/`replay`；greeting `00:04` vs `00:03`；badge `2` vs `0`；`♥ first` 泡外 vs 泡内；status `19:45:03` vs `19:46:03`。**如果成片切 2K，26.383 的接缝是硬跳。** | `tools/shot3/paths.py:8` / `scene.py:177` / `scene_b.py:87` | **已定 a（2026-11-21）**：整段 shot3 2K 重出；起幅用 shot2 v0.0.2 2K 尾帧；26.383 接缝按 2K 重做。1080p v0.0.1 保留为旧 cut / 归档。 |

**这一条不是 shot3 画面本身的问题**；但如果这一版要进 2K 母版，它比任何窗口
文案都优先。

**2K 边界（不是 bug，是空白）**：shot3 只有 1080p；2K 是重排，不是放大。
`BOX` / 所有窗口 / 字号 / 裁切都要按 4/3 或 1.25× 重出。按 BAR-CONTRACT，
shot3 是 inside mode，**不加 bar**。见 §8。

### P1 · 自洽 / 可读（10 项）

| # | 问题 | 位置 | 类型 | 怎么改 |
| --- | --- | --- | --- | --- |
| P1-1 | **桌面底图是 `SHOT2_LAST`（聊天框截图）再做模糊**：玻璃后面透出 `hello hello` / 旧消息的 ghost；Nanally 壁纸在 12.85 之前不可见 | `scene.py:179–206` / `draw_plate` `:289` | **已定（2026-11-21）：保留** | 发起人：桌面视觉锚点在 shot1，ghost 不视为问题；B 的壁纸保持 12.85 才露出。**不改 `desktop` 生成。** |
| P1-2 | 时钟不连续：0.00 plate 是 `19:45:03`，0.2 live 变 `19:46:12`（旧尾帧 +69 s）；即使换 v0.0.2 尾帧（`19:46:03`）也还有 +9 s；3.95 一帧跳 `19:47:02`（+50 s）；标题/侧栏 19:46→19:47 | STATUS `scene.py:472` / TITLE `:308` / SIDEBAR `:420` | 确定要改 | 用一个走秒的时钟：起 `19:46:04` 左右（接 shot2 尾），15.233 s 后约 `19:46:19`；消息统一 `19:46`，不要 19:47。或者加明确的时间跳切提示。 |
| P1-3 | 继承 shot2 v0.0.1 的旧元数据：hello `2.1 s` / `00:00 / 00:02` / `play` / `read` 常亮；greeting `00:04`；badge `2`；`♥ first` 在泡外 | HELLO `scene.py:533,539,544` / GREETING `:561` / SIDEBAR `:390` / `:571` | 确定要改 | 把 shot2 v0.0.2 的值移过来：`0.8 s` / `00:00.7 / 00:00.8` / `replay` / `00:03` / badge 0 / `♥ first` 回泡内；`read` 至少等锁字后。 |
| P1-4 | `♥ first` 三次跳变：0.00 plate 有；0.2–1.9 消失；1.9–3.4 出现；3.4 后消失 | NAME `scene.py:571–573` | 确定要改 | 定一个 diegetic 时间：如果它属于 shot2（4.90 已经发生过），就保持可见或干脆去掉；不要在 1.9 重新弹一次。 |
| P1-5 | 11.85–12.85：VIEW `OFFLINE / RENDER STOPPED`，TITLE `● LIVE 42 ms`，STATUS `CONNECTED · 42 ms · TLS 1.3` | VIEW `scene_b.py:230` / TITLE `:206` / STATUS `:277` | 确定要改 | title/status 跟 view 一起变：`SIGNAL LOST` / `—` / `CLOSED`，或把 view 的 offline 延后到 12.85。至少不要让三套状态同屏。 |
| P1-6 | B 的红点 tooltip 还是 `not implemented`，但这一击真的 kill 了窗口；`KILLED` 在 12.95 出现时窗口已 18% 坍塌，0.1 s 后碎掉 | `scene_b.py:298` / `:39` / `:432` | 确定要改 | B 的 tooltip 改成 `close` 或不显示；kill 后显示 `terminated`；让 `KILLED / process terminated` 在坍塌前停 0.3–0.5 s（标题条不参与坍塌，或先停再碎）。 |
| P1-7 | composer placeholder 的 caret 和第一个字母重叠：`｜waiting`；placeholder 从 0 就是 `waiting for you…`，和 `ELYMS is waiting for you...` 重复 | COMPOSER `scene.py:674–677` / `:509` | 确定要改 | placeholder 时 text x=400、caret x=394；typed 时 caret 在文字后（现在是对的）。placeholder 可改成 `message #first-contact` 到 6.05 再变 `waiting`，或删掉 thread 里的 waiting。 |
| P1-8 | 壁纸在 12.85 硬切，窗口还全在：整窗一帧变亮/变红，像 flash，不像「坍塌露出壁纸」 | `scene_b.py:427` | 确定要改 | 壁纸随 collapse 淡入/切换（例如 collapse>0.35 再切，或 crossfade 0.2 s），让「窗口碎掉→壁纸露出」的因果成立。 |
| P1-9 | warning 是 shot4 的入口，但 1480×130 的条里正文只有 24 px，右半空着；整屏 red tint 很弱，壁纸仍然很亮 | `scene_b.py:308–344` / `:405–412` | 需要你定 | 正文 32–40 px；右半加第二行（diagnostic / `SUBJECT: NANALLY` / trace）；red tint/scanline 加强；或把条压暗到接近黑红。 |
| P1-10 | sidebar 的 `online` 在右边缘被裁成 `onlin`（shot2 P1-2 未修） | `scene.py:406` | 确定要改 | status x 314→300；或 8 px→7 px；或只留状态圆点。 |

### P2 · 布局 / 口味（12 项）

| # | 问题 | 位置 | 类型 | 怎么改 |
| --- | --- | --- | --- | --- |
| P2-1 | 标题栏 `~` 是孤立 tilde，不像控件 | `scene.py:309` | 需要你定 | 删掉；或换最小化 `—` / 通知图标。 |
| P2-2 | 死数字：badge `2` 长亮；`v0.0.1` / `aether 4.32` 两个版本；`2 members · 1 online` 和 3 个 DM | `:390` / `:370,419` / `:479` | 需要你定 | badge 改成未读 0 或消息数；版本号统一口径；2 members 可改 `2 humans`/`1 online` 或删。 |
| P2-3 | sidebar 下半 500–986 基本空着 | `:416–419` | 知道就好 | 可补 `MEMBERS` / `PINNED` / `VOICE`；不补也成立，是安静侧栏。 |
| P2-4 | 状态栏 8 px；`19:46:12` / `aether 4.32` 在 1080p 里很小 | `:465–474` | 知道就好 | 信息就 9–10 px；氛围条就保持 8 px。 |
| P2-5 | view 小件：`FOOT // 160×90` 是 cell 数；idle 时波形也动；`you` 头像像双框 | `:443,455–457,356–364` | 需要你定 | 写 `160×90 cells`；idle 波形压平或降速；头像换干净的 user 图标。 |
| P2-6 | 表情包图是 `sticker-elyms.jpg`，带 `5G` 状态栏和白色圆角边框，像手机截图 | `scene.py:209–213` / `work/shot3/assets/sticker-elyms.jpg` | 需要你定 | 换一张无 UI 的贴纸；或把 `5G` 那一条裁掉；记录 source/license。 |
| P2-7 | A/B 接缝：B 第 0 帧 = A 尾帧（`render(299)`），base 里 10.00 有约 2 帧近乎静止 | `scene_b.py:421–424` / `:87` | 确定要改（低） | B 第 0 帧不要复制 A 尾，直接起 live 或让 A 多一帧；或接受 66 ms hold。 |
| P2-8 | fake close 2.77→2.80 从灰度/偏移硬切回彩色 | `scene.py:790–797` | 确定要改（低） | 加 2–3 帧 ease/glitch 盖住；或让回色也走 0.08 s。 |
| P2-9 | Q 在 3.90–4.62 的全屏 glitch 里出现；4.85 锁；干净可读只有 0.23 s；4.0–5.9 thread 还在慢滚 | `:284–285` / `SCROLL_KEYS :83` | 需要你定 | 把 Q 的出现/锁往后挪 0.2–0.3 s，或让 glitch 只撕窗口不撕 thread；给 Q 一个干净 hold。 |
| P2-10 | B MESSAGE 在 10.60 起逐字，但泡到 10.80 才完全进画（10.60 泡 y=920，thread 底 900） | `scene_b.py:91–96` / `:135` | 确定要改（低） | scroll 先到位（0.5–0.75）再起字；或把泡上移/缩短 scroll。 |
| P2-11 | 尾帧 0.033 s 是 B 最后一帧的 hold（base 457 帧） | `docs/film/shots/shot-03/README.md` | 知道就好 | 组装时注意 41.61 的接点；不要把这 1 帧当新内容。 |
| P2-12 | `ELYMS is waiting for you...`（thread）和 `waiting for you…`（composer）重复 | `scene.py:509` / `:674` | 需要你定 | 删一个；或 thread 的改成 `ELYMS is waiting`，composer 保持。 |

**P2 里最影响观感的三条**：P2-6（贴纸像截图）、P2-7（A/B 2 帧 hold）、
P2-9（Q 在 glitch 里）。

---

## 6. 建议的逐窗过法（一起过一遍）

> 这一节是「一个人一个窗口」的顺序；每一组只回答「保留 / 改 / 删」，
> 不在这里展开新问题。

1. **先认布局**：`00-scene-map.png` → `01-window-board.png`。这一步只确认
   「哪个窗口在哪个状态出现」，不评内容。
2. **P0-1 / A1 / A2 已定**：整段 2K / 4/3 铺满；音频 silent + BGM/SFX preview。
   开工直接按 [DECISIONS](DECISIONS-2026-11-21.md) §1，不再在 1080p 上做几何返工。
3. **S0（0.00–1.55）十个窗口**：01 CHAR → 02 TITLE → 03 SIDEBAR →
   04 THREAD HEAD → 05 HELLO → 06 GREETING → 07 NAME → 12 COMPOSER →
   13 VIEW → 14 STATUS。
   先看 0.18 的接缝（P0-1 已定 a；ghost 按已定保留，不评），再看 0.00/0.2/1.9 的 `♥ first`
   （P1-4），最后看继承段的旧值（P1-3）。
4. **S1（1.55–3.95）八个窗口**：08 X GROUP → 02 TITLE → 12 COMPOSER →
   01 CHAR → 03 SIDEBAR → 04 THREAD HEAD → 13 VIEW → 14 STATUS。
   先看 fake close 的灰度/回色（P2-8），再看六个 X 的节奏和 tooltip（P1-6）。
5. **S2（3.95–5.30）八个窗口**：09 Q → 08 X GROUP → 01 CHAR → 02 TITLE →
   03 SIDEBAR → 14 STATUS → 12 COMPOSER → 13 VIEW。
   先看 Q 在 glitch 里的可读性（P2-9），再定时钟（P1-2）。
6. **S3（5.30–7.20）七个窗口**：10 STICKER → 01 CHAR → 09 Q → 03 SIDEBAR →
   12 COMPOSER → 13 VIEW → 14 STATUS。
   先定贴纸资产（P2-6），再看像素重组 0.30 s。
7. **S4（7.20–10.00）八个窗口**：11 Y → 01 CHAR → 02 TITLE → 03 SIDEBAR →
   10 STICKER → 12 COMPOSER → 13 VIEW → 14 STATUS。
   先定 Y 的语义和 hold，再看 8.30 边界的 `● typing`。
8. **S5（10.00–12.60）八个窗口 + 两个过渡**：15 B MESSAGE → 01 CHAR →
   13 VIEW → 02 TITLE → 14 STATUS → 03 SIDEBAR → 04 THREAD HEAD →
   12 COMPOSER → T2 TEAR → T1 CURSOR。
   先定「吃醋句的触发物」（P1-1），再定 view/title/status 三套状态（P1-5）。
9. **S6（12.60–13.40）三个内容 + 两个过渡**：02 TITLE → 14 STATUS →
   T3 COLLAPSE → 16 WALLPAPER → T1 CURSOR。
   先定 `KILLED` 要不要停（P1-6），再定壁纸硬切（P1-8）。
10. **S7（13.35–15.233）两个窗口**：17 WARNING → 16 WALLPAPER。
    先定 warning 的力度/字号（P1-9），再看尾帧交给 shot4。
11. **收口**：把 §7 和 [DECISIONS](DECISIONS-2026-11-21.md) 的卡填完；
    2K 重出在新对话做，改 `scene.py` / `scene_b.py` 后重出 457 帧，再跑
    `python3 tools/shot3/make_window_review.py --out work/shot3/review-v2`，
    两套同名文件并排看。

**为什么不是一张大 contact**：15 秒的 contact 只能看「整片走完是什么样」，
看不到「这个窗口从 0 到 15.233 怎么变」。窗口审阅的最小单位是**窗口 × 时间**，
不是**整帧 × 时间**。

**为什么 GIF 只给 11 段**：GIF 是看动效的（拖入、假关闭、X、Q 锁、表情包、Y、
吃醋句、撕卡、坍塌、warning、glitch）；静态文案还是看 PNG hero/strip，GIF 的
128 色会吃掉细节。

---

## 7. 逐窗审核表（填这个）

> 结论填 ✅ 保留 / ✏️ 要改 / ❓ 要讨论；「要改什么」写一句就够。
> **2026-11-21：已按推荐全部收口。** 本表保留首轮问题和「首轮建议」作为索引；
> 最终结论以 [DECISIONS-2026-11-21.md](DECISIONS-2026-11-21.md) §1 / §3 为准，
> 不再需要逐行填。

| # | 窗口 | 先看什么 | 首轮建议 | 结论 | 要改什么 / 备注 |
| --- | --- | --- | --- | --- | --- |
| 01 | CHAR | pose 切换、3.95 被 glitch 盖、撕卡 | ✅ 内容保留；❓ 3.95 换姿势 |  |  |
| 02 | TITLE | `19:46/19:47`、`~`、tooltip、KILLED | ✏️ |  | P1-2 / P1-6 / P2-1 |
| 03 | SIDEBAR | `onlin` 裁切、badge 2、版本、空半屏 | ✏️ |  | P1-10 / P2-2 / P2-3 |
| 04 | THREAD HEAD | 2 members / 1 online、pinned、19:44:12 | ✅ |  | 可选 P2-2 |
| 05 | HELLO | 2.1 s / 00:02 / play / read | ✏️ |  | P1-3 |
| 06 | GREETING | 00:04 / seen | ✏️ |  | P1-3 |
| 07 | NAME | ♥ first 三次跳变、typing | ✏️ |  | P1-4 / P2-12 |
| 08 | X GROUP | 六个 X、第 6 个和 glitch 同拍 | ✅ |  | 可选 P2-9 |
| 09 | Q | glitch 里出现、4.85 锁、干净 0.23 s | ❓ |  | P2-9 |
| 10 | STICKER | 5G 状态栏、像素重组 0.30 s | ❓ |  | P2-6 |
| 11 | Y | 语义、hold 1.7 s、无语音 | ✅ |  | 已知开口 |
| 12 | COMPOSER | `｜waiting`、placeholder 从 0 | ✏️ |  | P1-7 |
| 13 | VIEW | idle/typing/offline、波形、RENDER STOPPED 大小 | ✏️ |  | P1-5 / P2-5 |
| 14 | STATUS | 19:46:12 → 19:47:02、8 px | ✏️ |  | P1-2 / P2-4 |
| 15 | B MESSAGE | 10.60 fold、逐字 | ❓ |  | P2-10 / B11 |
| 16 | WALLPAPER | 12.85 硬切、亮度 | ❓ |  | P1-8 / B6 |
| 17 | WARNING | 24 px、右半空、red tint | ✏️ |  | P1-9 |
| T1 | CURSOR | 拖入、六次点击、12.90 消失 | ✅ |  |  |
| T2 | PANEL TEAR | 18 条横撕、音效 | ✅ |  |  |
| T3 | WINDOW COLLAPSE | 36 条、壁纸硬切、KILLED | ✅ 动效；✏️ 壁纸切换 |  | P1-8 / P1-6 |

### 决策表（全部已定）

| # | 决定 | 选项 | 首轮建议 |
| --- | --- | --- | --- |
| D1 | 接缝/版本 | **已定 a**：整段 2K 重出 + shot2 v0.0.2 2K 尾帧 | — |
| D2 | 桌面底图 | **已定：保留现状**（视觉锚点在 shot1；ghost 不视为问题） | — |
| A1 | 2K 版式 | **已定 a**：4/3 / 2560×1440 铺满 | — |
| A2 | 音频 | **已定 a**：silent base + BGM/SFX preview | — |
| D3 / B1 | 时钟 | **已定 a**：走秒，起 19:46:04；消息 19:46 | — |
| D4 / B2 | 继承消息 | **已定 a**：移植 shot2 v0.0.2 的值 | — |
| D5 / B4 | B 的关闭语义 | **已定 a**：tooltip `close`；KILLED 停 0.5 s | — |
| D6 / B5 | warning 力度 | **已定 a**：36 px + 右半第二行 + 强 tint | — |
| D7 | 2K 范围 | **已定 a**：整段 shot3 2K / 4/3 / 无 bar | — |

---

## 8. 复跑

```sh
# 全套（scene map + board + 20 张 strip + 20 张 hero + 11 段 GIF）
python3 tools/shot3/make_window_review.py

# 只出某几个窗口（迭代时用）
python3 tools/shot3/make_window_review.py --only q,sticker,warning --skip-gifs

# 换一版 base（A/B 素材段 / 重出后）
python3 tools/shot3/make_window_review.py \
  --video work/shot3/renders/shot3-fake-close-1080p-bgm.mp4 \
  --out work/shot3/review-a
```

- 依赖：`ffmpeg` / `ffprobe`、ImageMagick 7（`magick` + `montage`）、
  Noto Sans CJK、JetBrainsMono Nerd Font（本机已有）；系统 `python3` 即可，
  这个脚本不 import PIL。
- 生成物默认在 `work/shot3/review/`；`work/*` 不进 git，只有脚本和本文件进 git。
- 脚本里的 `WINDOWS` / `SCENE_MAP` 是 v0.0.1 的几何/时刻；如果改了布局/时间，
  改这两张表；thread 子窗口的 `content_y` / `height` / `scroll` 跟着
  `scene.py` 的 `SCROLL_KEYS` 和 `scene_b.py` 的 `scroll_b`。
- 裁切来自 1920×1080 成片；要像素级核对，用 `work/shot3/stills/` 或直接
  `render.py --still`，不要用 720p preview。
- **2K 版不能直接复用这套坐标**：`WINDOWS` 是 1080p 屏幕坐标，2K 要重排。
  如果只把 1080p 拉大，文字/扫描线会糊，不算 2K。
- GIF 是 12 fps / 128 色，只用于动效；颜色/细节以 PNG 为准。

---

## 9. 这套东西不覆盖什么

- **声音**：shot3 没有 voice；A/B 是 BGM + 音效，B 的离开音效从 11.85（B 本地
  1.85）起、窗口坍塌静音、warning 静音；A/B 的 BGM 接缝、响度、#40 的 20 ms
  接缝都不在本包。见 #40。
- **2K / 母版**：P0-1 的接缝；shot3 1080p → 2K 的整段重排；全片 2K 母版
  等 #11。
- **shot4 的接法**：尾帧是壁纸 + warning + 无光标；c02 首帧还没定，不在
  shot3 范围内。
- **素材许可 / 公开风险**：按宪章 §6 由发起人定；本文件只记录成片里出现了
  什么（Nanally 壁纸、sticker-elyms.jpg、omarchy avatar）。
- **引擎侧**：shot3 是离线 Pillow 管线，不是 foot/Hyprland 实拍；契约/角色束
  见 `docs/film/shots/shot-03/README.md`。
- **观感调色**：这套 PNG 是成片直出，没有另做 LUT/对比；颜色以成片为准。
- **这一轮的边界**：**没有改 `scene.py` / `scene_b.py`**；`work/shot3/review/`
  是 v0.0.1 的首轮画面；P0/P1 的结论出来后，下一版重出再跑一次 `review-v2`。
