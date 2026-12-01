# Shot 2 窗口审阅包（v0.0.1，2026-11-21）

> 目的：把 shot2 的 **6 个画面状态 / 16 个窗口区域**逐个过一遍——不是再看一遍
> 13 格 contact，而是「一个窗口一张时间条 + 一张原尺寸 hero + 关键窗口一段 GIF」。
> 基线是 v0.0.1 的 BGM-only base
> `work/shot2/renders/shot2-first-contact-1080p-bgm.mp4`
> （1920×1080 / 6.933 s / 208 帧 / 30 fps）。交付面
> `shot2-first-contact-1080p-voice-bgm.mp4` 画面同源；本包用 BGM-only 起步，
> 语音只写进时间线和审阅点。
>
> 生成物在 `work/shot2/review/`（本地，不进 git）；生成器
> `tools/shot2/make_window_review.py` 可复跑。
>
> **2026-11-21 收工收纳**：v0.0.1 审阅包已移到
> `work/shot2/archive/2026-11-21-2k-final/review-v0.0.1/`；下文 `work/shot2/review/`
> 是当时的路径，现以归档路径为准。2K v0.0.2 审阅包在
> `work/shot2/archive/2026-11-21-2k-final/review-2k/`。
>
> **2026-11-21：首轮审阅包。没有改 `scene.py`。** 结论填 §7；P0/P1/P2 在 §5，
> 都标了「确定要改 / 需要你定 / 知道就好」。
>
> **2026-11-21 决策（已收口）**：S0 三项 ✅ 保留；P0-1 = **b) 用 2K 尾帧重出
> shot2 开场**；**A = b：整段 shot2 2K**；**H = a：base 只出 silent + voice，BGM
> 出 preview**；B–G 按推荐默认。本对话只做决策；视频在新对话做。见 §0.5。
>
> **2K 开工前确认单（待拍板）**：
> [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md)。
> eDP-2 是 2560×1600（16:10），shot1 2K 是 2560×1440（16:9）；shot2 v0.0.1
> 是离线 Pillow 合成，不是实机录屏。制作路径 / 2K 布局 / 画布 / P2-6 未定前不渲染。

---

## 0.5 决策记录（2026-11-21，已收口）

> 本对话只做决策，不动 `scene.py`、不渲染；新对话按这张表开工。

### 已定

| # | 决策 | 结论 | 影响 |
| --- | --- | --- | --- |
| S0 | 01 CHAR / 02 OLD PANES / 03 CLEAR HUD | **✅ 全部保留，不改**（观感 OK） | 0.00–0.72 的设计/观感不动；A=b 后只重测几何 |
| P0-1 | 2K 接缝 | **b) 用 2K 尾帧重出 shot2 开场** | 起幅、清场、角色起点按 2K 尾帧重做 |
| **A** | 2K 重出的范围 | **b) 整段 shot2 2K**：16 个窗口按 1.25× / 原生 2K 重排 | 1080p 坐标只作内容参考；2K kit 要重出 |
| **H** | 新 base 音频 | **a) 按 #40：silent + voice**；BGM 出 preview（建议 voice+BGM，可选 BGM-only） | BGM 不进 base；preview 用于审阅 |

### B–G 开工默认（推荐值；新对话里要改再说）

| # | 决策 | 默认 | 备注 |
| --- | --- | --- | --- |
| B | 时钟 | **a**：起始 `19:45:57`，问候 / toast `19:46` | 状态栏用 t 走秒；不要写死 `19:45:03` |
| C | 语音时长标签 | **a**：hello `00:01` / greeting `00:03` | 实测 0.750 / 2.307 s |
| D | player / read | **a**：player 跟 hello 2.28–3.03；`read` 2.95 后 | |
| E | speaking / pose | **a**：`speaking` 2.28–2.98 + 3.36–5.63；`pose-04-idle` 到 2.28，`pose-06-talk` 2.28–3.20，3.20 起 `pose-04-talk` | |
| F | chatbox 双重内缩 | **a**：修（crop 到 BOX 再 scale/paste） | A=b 后 2K 重排一起做 |
| G | 版本号 | **b**：把 `v0.0.1` 标成 film/OS 水印 | 如果三个数本来就是不同版本线，改 **c** 保留 |

> **A=b 的技术含义**：不是把 1080p 拉大，而是按 shot1 v0.0.2 的 1.25× / 原生 2K
> 重排。16 个窗口的坐标/字号/裁切全部重出；当前 `tools/shot2/make_window_review.py`
> 的 `WINDOWS` 是 1080p 几何，**不能直接用于 2K 版**。BGM preview 是独立产物，
> 不进 base 的交付面。

**低风险默认项**（除非你反对，新对话按这个做）：P2-1 删 `~`；P2-2 badge 改成
未读 0/消息数；P2-3 toast 移到 pinned 下方；P2-4 builder 100% 停 0.2 s；
P2-5 保留缩略；P2-7 `♥ first` 放回气泡内；P2-9 侧栏留空；P2-10 状态栏保持
8 px；P2-11 玻璃保持 0.79；P2-12 改 README 到 104 px。

---

## 0. 一分钟结论

- shot2 不是「一个画面」，是 **6 个状态 / 16 个窗口区域**（§2 / §3）。16 个里，
  **chatbox 的 11 个区域**（shell / title / rail+sidebar / thread / composer / status /
  view / hello / greeting / second / toast）+ **5 个壳外/过渡**（角色卡、旧 pane、
  clear HUD、builder、capture）。
- 现有 `shot2-contact-final` 的 13 格只覆盖整片的 13 个瞬间，**看不到**
  builder 的 7 行 log、sidebar 的 DM 状态、composer 的 caret、hello 的
  2.70→2.95 锁字、问候的乱码→可读、toast 压 pinned 这些细节。这套包补的就是这些。
- 首轮扫出 **1 个边界 P0（2K 接缝）**、**8 个 P1（自洽/可读）**、
  **12 个 P2（布局/口味）**（§5）。
- 最值得先定的 5 件事：
  1. **2K 接缝（已定 b + A=b）**：shot2 起幅是 shot1 **v0.0.1 1080p** 尾帧；shot1 现在是
     **v0.0.2 2K**。已定 **用 2K 尾帧重出 shot2 开场，整段 shot2 走 2K**；
     16 窗按 1.25× / 原生 2K 重排；本包 1080p 坐标只作内容/时序参考。
  2. **时钟**：状态栏 `19:45:03`、标题 `19:45`、消息 `19:46`；7 s 内跨分钟，
     且状态栏不走。
  3. **语音时长**：hello 标 `2.1 s` / `00:02`，实际 0.75 s；问候 chip
     `00:04`，实际 2.31 s。
  4. **view 的 `● idle` / `● speaking`**：hello 语音 2.28–2.98 时显示 idle；
     问候语音 5.63 结束后还显示 speaking 到 6.20。
  5. **composer caret**：placeholder 时 caret 和第一个字母重叠
     （`|message`、`|waiting`）。
- 建议的过法：先看 `00-scene-map.png` 认状态，再看 `01-window-board.png`
  认窗口，然后按 §6 一个状态一个状态过。

---

## 1. 怎么用这套东西

| 文件 | 用途 |
| --- | --- |
| `work/shot2/review/00-scene-map.png` | 6 个状态 × 4 个时刻 = 24 格全帧：先认「什么时候屏幕上有什么」 |
| `work/shot2/review/01-window-board.png` | 14 个窗口各一张 hero 的 contact board：先认「有哪些窗口」 |
| `work/shot2/review/windows/NN-*.png` | **主审阅面**：同一窗口 5–10 个时刻的时间条，标签是成片秒 |
| `work/shot2/review/windows/hero-*.png` | 每个窗口的 hero 原尺寸裁切，读小字用（时间条是缩过的） |
| `work/shot2/review/gifs/*.gif` | 14 段短循环：清场、右移、生长、嵌入、锁字、问候、toast |
| `work/shot2/review/manifest.json` | 产物清单 + 源片 sha256 |

**建议的审阅动作**：每个窗口只回答三件事——

1. **内容**：这些字/数/时间/版本可信吗？和别处对得上吗？
2. **可读**：在 1080p 成片里，观众真的读得到吗？读不到是「纹理」还是「信息」？
3. **去留**：保留 / 改文案 / 改数值 / 改布局 / 删掉。

回答直接写在 §7 的表里（✅ / ✏️ / ❓），或者按窗口编号回我。

**一个几何前提**：`scene.py` 的 chatbox 是在 1920×1080 的 layer 里按
`BOX (8,8,1912,1072)` 画的，然后整层缩到生长中的 rect 再贴上去。全尺寸时：

```text
screen = (8 + layer_x * 1904 / 1920, 8 + layer_y * 1064 / 1080)
```

所以成片里的外壳实际约 **1888×1048 @ (16,16)**，不是 README 写的
`1904×1064 @ (8,8)`。角色卡、cursor、clear HUD、builder HUD、toast 是屏幕
坐标，不经过这层缩放。§3 的几何用**成片实际坐标**；括号里给代码坐标。

---

## 2. 时钟口径与六个画面状态

**一个时钟**：成片 t，0.00–6.93 s。审阅包所有标签用这个。语音时间也是成片 t
（`voice_mix.py` 的 `HELLO_AT=2.28` / `GREETING_AT=3.36`）。

| 状态 | 成片 t | 画面 | 窗口 |
| --- | --- | --- | --- |
| **S0** 接缝 / 清场 | 0.00–0.72 | shot1 尾帧 → 旧 pane 被暗色 slab 覆盖 → 角色左→右 → `clear --all` | CHAR · OLD PANES · CLEAR HUD |
| **S1** 生长 | 0.72–1.55 | builder 打出构建日志；chatbox 从 680×380 长到全画布；侧栏/消息流/输入框就位；角色悬浮右侧 | CHAR · BUILDER · SHELL · TITLE · RAIL/SIDEBAR · THREAD · COMPOSER · STATUS |
| **S2** 嵌入 / 成形 | 1.55–2.05 | chatbox 全尺寸；角色浮卡缩进 foot 面板；capture 框跟随；1.96 view chrome 淡入 | CHAR · SHELL · VIEW · CAPTURE |
| **S3** hello | 2.05–3.20 | 第一条消息泡；乱码大字 2.10–2.95 锁成 `hello hello`；2.70 player/transcript；2.95 可读 | HELLO · COMPOSER · THREAD |
| **S4** 问候 | 3.20–5.72 | pose-04；第一条中文气泡 3.35 乱码→3.73 可读；问候语音 3.36–5.63；4.90 `♥ first` | CHAR · GREETING · VIEW |
| **S5** 第二问 / 收尾 | 5.72–6.93 | 第二条气泡 `你叫什么名字？`；6.05 composer `waiting for you…`；5.96–6.68 toast；3% push-in | SECOND · TOAST · COMPOSER · VIEW |

**状态里最容易漏的**：

- **0.00 是 shot1 尾帧的逐像素复制**；0.03 起才进 post（扫描线/颗粒/调色）。
- **0.34 旧角色位变成 `// char detached`**，和 0.12–0.46 的 slab 清场不是同一时刻。
- **1.55 是 chatbox 全尺寸 + 角色开始嵌入**；**1.96 才是 view chrome 淡入**。
  不是 1.55 一次性全部就位。
- **2.02 SEND / 2.10 大字开始 / 2.70 player / 2.95 锁字 / 3.03 hello voice 结束**
  是五个时刻；不是「2.95 一次性全部出现」。
- **3.35 问候气泡 / 3.36 voice / 3.73 chip + 锁字 / 4.90 reaction** 是四个时刻。
- **5.72 第二问 / 5.96 toast / 6.05 composer waiting** 是三个时刻。
- **the 2.48 s 成形预算**（0.72→3.20）包含 hello 锁字，不是 chatbox 长到全尺寸的
  0.83 s（0.72→1.55）。窗口在 1.55 已经全尺寸，hello 是后面一个 beat。

---

## 3. 窗口清单（16 个 + 2 个过渡）

几何用**成片 1920×1080 屏幕 px**；chatbox 内区域经过 0.9917× / 0.9852× 缩放，已换算。
「实现」列给 `scene.py` 的入口；「首次出现」是第一次可见，不是可读。

| # | 窗口 / 区域 | 屏上标题 / 内容 | 实际几何 | 实现 | 首次出现 | 在成片里的可读性 |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | CHAR / 角色卡 | 角色卡 + 扫描线/摩尔纹/glitch | 614×1037 @ (19,11) → 600×1012 @ (1280,56) → 510×860 @ (1323,120) → 3% push-in | `characters.draw_card` / `scene.py:663` | 0.00 | 高（主体） |
| 02 | OLD PANES / 旧四块 | 旧 VOICE / AUDIO / RENDER / STATUS | 4 块：614×1038 @ (649,11) · 615×530 @ (1284,11) · 615×498 @ (1284,551) · 1250×18 @ (649,1053) | `draw_clear` / `scene.py:185` | 0.00 | 低（0.46 前被覆盖，只作过渡） |
| 03 | CLEAR HUD / 清场命令 | `aether // clear` / `elyms@prism:~$ clear --all` / `[ ok ]` | 452×60 @ (660,884)（屏幕坐标） | `draw_clear_hud` / `scene.py:218` | 0.03 | 中（9/12 px，能读） |
| 04 | BUILDER HUD / 构建日志 | `aether://build` / 7 行 log / 进度条 / `0.0.1` | 560×236，位置跟随生长中的 chatbox | `draw_builder` / `scene.py:239` | 0.70 | 高（10 px，全尺寸） |
| 05 | CHATBOX / 整窗 | `aether://chat` 外壳 + 6 个区域 | 实际 1888×1048 @ (16,16)（layer BOX 8,8） | `draw_chatbox` / `scene.py:320` | 0.72（0.88 玻璃） | 高（1.55 后）/ 低（0.88–1.45 缩略） |
| 06 | TITLE / 标题栏 | `◆ aether://chat/#first-contact` / `● LIVE 42 ms 19:45 ~` / 红绿黄 | 1888×40 @ (16,16) | `draw_title` / `draw_window_controls` | 1.45（按钮） | 中（12 px） |
| 07 | RAIL + SIDEBAR / 导航 | `ELYMS PRISM v0.0.1` / 4 频道 / 3 DM / 3 文件 / connected | 330×1009 @ (16,55)（rail 68 + sidebar 264） | `draw_rail` / `draw_sidebar` | 0.88 | 中（12 px；`online` 被裁） |
| 08 | THREAD HEAD / 频道头 | `# first-contact` / `2 members · 1 online` / pinned v0.1 / 19:44:12 | 904×120 @ (345,55) | `draw_thread` 头部 / `scene.py:511` | 0.88 | 中（10–20 px） |
| 09 | COMPOSER / 输入框 | `> hello` → SEND → placeholder → `waiting for you…` | 875×109 @ (360,909) | `draw_composer` / `scene.py:540` | 0.88（1.30 打字） | 高（15 px） |
| 10 | CHAR VIEW / foot 面板 | `ELYMS` / `ONLINE` / `FOOT // 160×90` / nameplate / 波形 / MIC / CAM | 607×965 @ (1269,71)（scene 612×980 @ 1272,64） | `draw_view_background` / `draw_view_chrome` | 1.55（背景）/ 1.96（chrome） | 高（主体） |
| 11 | CAPTURE / 嵌入框 | dashed rect + 扫描线 + `CAPTURE 160×90` | 跟随角色卡（600×1012 / 510×860） | `draw_embed_chrome` / `scene.py:481` | 1.53 | 低（0.54 s 过渡） |
| 12 | HELLO / 第一条消息 | `hello_hello.wav` / `terminal-native · 2.1 s` / `hello hello` 大字 / play / transcript / `✓✓ read` | 772×339 @ (416,220)（含 12 px margin） | `draw_hello_message` / `hello.draw` | 2.02 | 高（大字 104 px） |
| 13 | GREETING / 第一条问候 | `镜头对面的人，你好呀。` / `▸ 00:04` / `seen` / `♥ first` | 678×80 @ (416,619)；审阅裁 768×150 | `draw_greeting` / `scene.py:621` | 3.35 | 高（16 px） |
| 14 | SECOND / 第二问 | `你叫什么名字？` / `✓✓` / `ELYMS is waiting for you` | 584×80 @ (416,733)；审阅裁 620×130 | `draw_greeting` 第二段 / `scene.py:639` | 5.72 | 高（16 px） |
| 15 | TOAST / 首次接触 | `✓ first contact established` / `19:46` | 407×38 @ (761,114) | `scene.py:768` | 5.96 | 高（11 px） |
| 16 | STATUS / 状态栏 | `CONNECTED · 42 ms · TLS 1.3 · 19:45:03 · aether 4.32` | 873×20 @ (361,1048)；审阅裁 930×22 @ (330,1050) | `draw_status` / `scene.py:499` | 0.88 | 低（8 px）；文字只在左段，1.55–2.05 角色浮卡压 chatbox 右下 |

> 注：chatbox 内区域按 0.9917× / 0.9852× 换算后取整，±2 px；greeting/second
> 的 678×80 / 584×80 是 layer 值（成片约 672×79 / 579×79），composer 的
> 875×109 是审阅裁切（内容约 873×106）。

**两个过渡**：02 OLD PANES 和 11 CAPTURE 不放进 window board——它们是过渡，
不是可留可删的内容窗口；时间条仍然给。

**不是窗口的**：

- **CURSOR**（0.80–2.06）：箭头 + `ELYMS` 小标，路径 820,330 → 300,210 →
  620,520 → 980,260 → 720,610 → 1176,952，1.02 / 1.52 / 1.94 三次点击涟漪；
  它在 1.94 点 SEND，2.02 消息发出。它是「角色在搭界面」的手，不算内容窗口。
- **REACTION `♥ first`**（4.90）：66×24 的浮层，挂在第一条问候右侧；
  放在 13 的 strip 里看，不单独编号。
- **全帧 post**：扫描线 / 颗粒 / vignette / 慢扫描带 / 2 处 chromatic tear
  （0.34–0.44、3.20–3.32）/ 2.68–2.94 白闪；不是窗口。
- **声音**：BGM / hello voice / greeting voice / sidechain；见 §9。

---

## 4. 逐窗内容地图

> 只列「画面上有什么」和「哪些是活的」。完整逐行文案在 `scene.py` / `tui.py`；
> 这一节是为了审阅时知道该盯哪几行。**加粗**是首轮觉得要确认的点。

### S0 · 接缝 / 清场（0.00–0.72）

#### 01 · CHAR / 角色卡

- **束**：`assets/bundles/shot0-2026-11-13` 的 `pose-04-talk` / `pose-06-talk`；
  0.55 起 pose-06，3.20 切 pose-04（3.35 是问候气泡）；180 帧循环。
- **动线**：0.25–0.65 左→右（614×1037 → 600×1012，带 10 px lift）；
  0.34 旧位打成 `// char detached`；1.55–2.05 浮卡缩进 510×860；
  3.35–6.9 在 view 里做 3% push-in。
- **glitch**：0.25–0.47、0.55–0.74、3.21–3.43、4.55–4.70、6.55–6.75 五次 pulse；
  0–0.14 用 `exact_blend` 从 shot1 尾帧融进来。
- **审阅点**：右移 0.40 s 的速度；浮卡 1.55–2.05 不裁切，底边压到 chatbox 右下（view 下沿；
  status 文字在左段，见 P2-6）；push-in 3% 是否够；卡面永久扫描线/摩尔纹的强度。

#### 02 · OLD PANES / 旧四块

- **四块**：旧 VOICE (649,11) / AUDIO (1284,11) / RENDER (1284,551) /
  STATUS (649,1053)；0.12–0.46 暗色 slab 自上而下覆盖，每块写 `// cleared`。
- **旧角色位**：0.34 起打成 `(19,11,614,1037)` 的暗板，写 `// char detached`；
  一直留到 1.62，等 chatbox 盖住。
- **审阅点**：slab 是 244/255（约 96%），旧内容会有 4% 鬼影；这是「清掉」还是
  「压暗」？旧 pane 只活 0.34 s，观众是否看清了清场？`char detached` 的大空位
  留 1.1 s，是否需要更多信息。

#### 03 · CLEAR HUD / 清场命令

- **块**：`aether // clear` 9 px → `elyms@prism:~$ clear --all` 12 px 逐字 →
  0.18 后 `[ ok ]` 12 px；0.03–0.62，光标 0.18 s 闪。
- **审阅点**：HUD 在 (660,884)，0.35–0.50 会和右移中的角色卡交叠（它画在卡上面，
  注释写的是「floating above the character」）；`elyms@prism` 的 prompt user 和
  chat 里的 `you` 不是同一个身份，是否需要解释。

### S1 · 生长（0.72–1.55）

#### 04 · BUILDER HUD / 构建日志

- **块**：红绿黄 + `aether://build` + `0.0.1` → 7 行 log →
  `[###-------] 26%` 进度条；0.70–1.42，1.10–1.28 淡出。
- **7 行**：`$ aether build --target chatbox` / `[ok] surface 1920x1080 @ 30` /
  `[ok] palette catppuccin/mocha` / `[..] shell cells 192x54` /
  `[..] thread #first-contact` / `[..] viewport capture 160x90` /
  `[..] hello.effect compile`。
- **审阅点**：进度条在可见时最多到 ~95%，1.24 到 100% 时 alpha 只剩 0.22，
  观众看不到「100%」；`0.0.1` 和 sidebar 的 `v0.0.1` / 状态栏 `aether 4.32`
  三个版本号要不要统一；`cells 192x54` 和 1920×1080 的 10×20 px 网格是否自洽。

#### 05 · CHATBOX / 整窗

- **生长**：0.72 从 (620,350,680,380) 开始，0.72–1.55 ease 到 BOX；
  0.88–1.06 玻璃 alpha 淡入；1.45–1.65 右上红绿黄；1.55 全尺寸。
- **外壳**：玻璃 alpha 202/255 ≈ 0.79；`BOX` 是 layer 坐标，整层 0.9917× / 0.9852× 贴到
  b_rect，所以成片实际 1888×1048 @ (16,16)。
- **审阅点**：0.88–1.45 的 chatbox 是**整窗缩略**（1920 内容压到 680–1900 px），
  字只有 2–4 px，读不到；这是「缩略预览」还是「窗口生长」？builder HUD 是全尺寸，
  两者尺度差得很明显。0.79 的玻璃比 shot1 的 0.65/0.72 重，是否要回到 0.72。

#### 06 · TITLE / 标题栏

- **左**：`◆ aether` / `://` / `chat` / `/` / `#first-contact`。
- **右**：`● LIVE` / `42 ms` / `19:45` / `~`；右上 traffic lights 在
  (1816/1834/1852, 28)。
- **审阅点**：`~` 是什么控件？现在是一个孤立的 tilde，既不像最小化也不像通知；
  `19:45` 静态；traffic lights 在 layout 最右上，不在标题栏右簇里，是否要贴紧
  `19:45`。

#### 07 · RAIL + SIDEBAR / 导航

- **rail**：`E`（selected）/ `#` / `◆` / `~` / `+`；底部 `you` 头像。
- **sidebar**：`ELYMS PRISM v0.0.1` / `/ search` / `CHANNELS`
  （first-contact 2 / general / voice-lab / renders）/ `DIRECT MESSAGES`
  （you online / aether host / mika idle）/ `FILES`（hello.txt / chatbox.ans /
  first-contact.log）/ `● connected` / `aether 4.32` / `19:45`。
- **审阅点**：**`online` 在右边缘被裁成 `onli`**（x=314，sidebar 右边 340）；
  badge `2` 在选中的频道上、从 1.70 到 6.80 不变；`mika` 是谁；sidebar 下半
  500–986 空着，要不要补 members/pins。

#### 08 · THREAD HEAD / 频道头

- **块**：`# first-contact` 20 px / `the first hello · 2 members · 1 online`
  / 右上 `/` `≡` `⋯` / pinned `first contact protocol v0.1`
  / `— channel created by aether · 19:44:12 —` / 滚动条。
- **审阅点**：`2 members · 1 online` 和 sidebar 的 3 个 DM 不是一回事（频道成员 vs
  DM），但如果观众数人头会疑惑；pinned 的时间线和 hello 的 19:45 是否对得上；
  toast 会压到 pinned 条（P2-3）。

#### 09 · COMPOSER / 输入框

- **块**：`>` / 逐字 `hello hello`（1.30–2.00）/ SEND（1.92–2.14 粉闪）/
  2.05 起 placeholder `message #first-contact` / 6.05 起 `waiting for you…` /
  `@ : ) +` / `ENTER to send · SHIFT+ENTER newline`。
- **审阅点**：**placeholder 时 caret 画在 x=396，和第一个字母同 x**，成片里是
  `|message`、`|waiting`；typed 时 caret 在文字后，是正确的。SEND 的粉闪只有
  0.22 s，是否够；`waiting for you…` 和 typing 的 `ELYMS is waiting for you`
  同时出现，是否重复。

#### 16 · STATUS / 状态栏

- **一行**：`CONNECTED · 42 ms · TLS 1.3` … `19:45:03` `aether 4.32`；8 px。
- **审阅点**：`19:45:03` 静态，但消息 3.4 s 后就到 19:46；8 px 是「信息」还是
  「氛围」；`42 ms` 和标题栏重复；1.55–2.05 角色浮卡压 chatbox 右下（status 文字在左段，
  不受影响）。

### S2 · 嵌入 / 成形（1.55–2.05）

#### 10 · CHAR VIEW / foot 面板

- **块**：`ELYMS ● ONLINE` / `FOOT // 160×90` / `● LIVE` pill；
  底部 `ELYMS` 22 px / `first contact` / `● speaking`/`● idle` /
  `elyms-01 · 160×90 · 30 fps` / 波形 / `MIC` `CAM` `●`。
- **动线**：1.55 view 背景已在；1.53–2.07 capture 框；1.96–2.12 chrome 淡入；
  2.05 角色就位；3.35 起 speaking；6.9 push-in 尾帧。
- **审阅点**：**hello 语音 2.28–2.98 时 nameplate 还是 `● idle`**（speaking 从
  3.35 才开始）；问候语音 5.63 结束后还显示 speaking 到 6.20；波形在 idle 时
  也一直在动；`FOOT // 160×90` 的 160×90 是 cell 数，不是像素，观众会不会误读。

#### 11 · CAPTURE / 嵌入框

- **块**：dashed rect 跟着角色卡 ±4 px；`CAPTURE 160×90` pill 在卡底；
  1.55–2.00 一条扫描线从上到下；1.53–2.07 整体淡出。
- **审阅点**：浮卡阶段（1.55–1.85）框在 view 外：上 15 px、下 32 px，
  压到 chatbox 右下（view 下沿）；1.96–2.07 和 view chrome 重叠；`CAPTURE 160×90` 是「捕获
  160×90 cells」还是「捕获这 600×1012 的卡」——字面容易误解。

### S3 · hello（2.05–3.20）

#### 12 · HELLO / 第一条消息

- **块**：`ELYMS` + `HOST` + `19:45` + `first message` → 消息泡
  `hello_hello.wav` / `terminal-native · 2.1 s` / `0x01` → 大字 104 px
  （2.10–2.95 乱码→锁）→ 2.70 `▶ play` / `00:00 / 00:02` / 波形 →
  `transcript hello hello` / `✓✓ read` → `♥ 1` `◆ 2` / `19:45`。
- **活的值**：lock 曲线、glitch、色差、白闪 2.68–2.94、player 波形；
  player 时间和 `read` 是静态的。
- **审阅点**：**大字实际 104 px，`tools/shot2/README.md` 写 116**；104 px 的
  字宽约 760，正好卡在泡内（421–1181）；116 会溢出。`2.1 s` / `00:02` 和
  实际 0.75 s 对不上；player 从 2.70 到 6.93 一直 `00:00 / 00:02`；
  `✓✓ read` 在 2.70 就出现，早于 2.95 锁字；player/transcript 在 2.71 就
  可读，也比锁字早 0.24 s。

### S4 · 问候（3.20–5.72）

#### 13 · GREETING / 第一条问候

- **块**：`ELYMS` + `19:46` → 气泡 `镜头对面的人，你好呀。` 16 px →
  `▸ 00:04`（3.73 起）/ `seen`（3.35 起）/ `♥ first`（4.90 起）/
  `ELYMS is typing…`。
- **动线**：3.35 起乱码 0.38 s；3.73 锁字 + chip；3.36 voice 进入，
  3.40–5.63 发声；4.90 reaction。
- **审阅点**：**`00:04` 和实际 2.31 s 对不上**；`seen` 在乱码阶段就出现；
  `♥ first` 在气泡右侧 12 px 外，像浮层不像 reaction；`19:46` 和状态栏
  `19:45:03` 冲突。

### S5 · 第二问 / 收尾（5.72–6.93）

#### 14 · SECOND / 第二问

- **块**：`ELYMS` + `19:46` → 气泡 `你叫什么名字？` 16 px → `✓✓`（6.06）/
  `ELYMS is waiting for you`（5.72 起）；composer 6.05 起 `waiting for you…`。
- **审阅点**：第二问只有字、没有语音（已知开口）；5.72 出现时问候语音 5.63 刚
  结束，9 ms 间隔是否够；`ELYMS is waiting for you` 和 composer 的
  `waiting for you…` 重复；`✓✓` 在 6.06 锁字后。

#### 15 · TOAST / 首次接触

- **块**：`✓ first contact established` 11 px + `19:46`；5.96–6.12 淡入，
  6.48–6.68 淡出；407×38 @ (761,114)。
- **审阅点**：**压在 pinned 条右段上**（pinned y=120–144，toast y=114–152）；
  pinned 文字在左边，所以没撞字，但 toast 的 panel 在 pinned panel 里，看起来
  像 pinned 的一部分；`19:46` 同上。

---

## 5. 首轮发现（按优先级）

> 「确定要改」是代码级自洽问题；「需要你定」是口味/世界观/发布口径；
> 「知道就好」是记录事实。**没有把素材许可写成闸门**——按宪章 §6，公开口径
> 由发起人定，这里只记录事实。

### P0 · 接缝 / 边界

| # | 事实 | 在哪 | 决定 |
| --- | --- | --- | --- |
| P0-1 | shot2 v0.0.1 的起幅是 shot1 **v0.0.1 1080p** 的尾帧（`work/shot2/shot1-last.png`）；shot1 当前 base 是 **v0.0.2 2K**，尾帧构图不同（1.25×、VOICE/AUDIO/RENDER 位置不同）。2K 尾帧降到 1080p 后和 shot2 首帧的 RMSE 约 0.217；v0.0.1 尾帧和 `shot1-last.png` 只差编码噪声（RMSE 约 0.018）。**如果成片切到 2K，19.4667 的接缝是硬跳。** | `tools/shot2/paths.py:8` / `scene.py:111` / `docs/film/shots/shot-01/2K-RERECORD-2026-11-21.md` | **已定（2026-11-21）：b) 用 2K 尾帧重出 shot2 开场；A=b：整段 shot2 2K**。16 个窗口按 1.25× / 原生 2K 重排；清场 rect、角色起点、旧 pane 位置按 2K 尾帧重算；本包 1080p 坐标只作内容/时序参考。 |

**这一条不是 shot2 画面本身的问题**；但如果这一版要进 2K 母版，它比任何窗口
文案都优先。

### P1 · 自洽 / 可读（8 项）

| # | 问题 | 位置 | 类型 | 怎么改 |
| --- | --- | --- | --- | --- |
| P1-1 | 时钟不连续：状态栏 `19:45:03`、标题/侧栏 `19:45`、hello `19:45`、问候/ toast `19:46`；7 s 内跨分钟，状态栏不走 | STATUS `scene.py:506` / TITLE `:343` / GREETING `:626` / TOAST `:777` | 确定要改 | 把起始时钟改成 `19:45:57`，让 3.4 s 后的问候落在 `19:46`；或者所有消息都用 `19:45`，不跨分钟。状态栏要么用 t 走秒，要么标成 `session 19:45:57`，不要写死 `19:45:03`。 |
| P1-2 | sidebar 的 DM 状态 `online` 在右边缘被裁成 `onli` | RAIL/SIDEBAR `scene.py:422` | 确定要改 | status x 314 → 300；或 8 px → 7 px；或只留状态圆点 + hover/tooltip。 |
| P1-3 | 语音时长和实际素材对不上：hello 标 `2.1 s`、player `00:02`，实际 `0.750 s`；问候 chip `00:04`，实际 `2.307 s` | HELLO `scene.py:594,611` / GREETING `:635` | 确定要改 | 用实测：hello `00:00.8` / `00:01`，greeting `00:02` / `00:03`；或者把这些数字改成 `take 03` / `segment` 这类非时长标签。 |
| P1-4 | view 的 `● idle` 在 hello 语音（2.28–2.98）期间不变；问候语音 5.63 结束后还显示 `● speaking` 到 6.20 | VIEW `scene.py:467,803` | 确定要改 | `speaking` 改成 2.28–2.98 + 3.36–5.63 两段；hello 期间可以显示 `● playback`；或者用音频包络驱动。 |
| P1-5 | player 从 2.70 到 6.93 一直 `00:00 / 00:02`，`▶ play` 不变；`✓✓ read` 在 2.95 锁字前就出现 | HELLO `scene.py:608–619` | 确定要改 | 用 t 驱动 player 时间（2.28–3.03），锁字后显示 `00:00.8` / `replay`；`✓✓ read` 至少等到 2.95 之后。 |
| P1-6 | composer placeholder 的 caret 和第一个字母重叠：`\|message`、`\|waiting` | COMPOSER `scene.py:556` | 确定要改 | placeholder 时 text x=400、caret x=394；typed 时 caret 在文字后（现在是对的）。 |
| P1-7 | chatbox 几何双重内缩：`BOX (8,8,1912,1072)` 在 1920 layer 里，整层缩到 1904×1064 后贴到 (8,8)，成片实际约 1888×1048 @ (16,16)；所有子区域也 0.9917× / 0.9852× | SHELL `scene.py:706–719` | 确定要改（或改文档） | 先把 layer crop 到 BOX 再 scale/paste；或者把 BOX 改成 `(0,0,1904,1064)` 并平移所有子 rect；如果保留现状，README 的 `8,8→1912,1072` 要改成「layer 坐标，成片实际 16,16」。 |
| P1-8 | 版本号三个口径：sidebar `ELYMS PRISM v0.0.1`、builder `0.0.1`、状态栏 `aether 4.32` | SIDEBAR `scene.py:384` / BUILDER `:256` / STATUS `:507` | 需要你定 | 如果 `4.32` 是 aether 版本，`v0.0.1`/`0.0.1` 不应同时出现；改成 `aether 4.32` 一致，或明确 `film v0.0.1` 是片子水印，不要混进 in-world UI。 |

### P2 · 布局 / 口味（12 项）

| # | 问题 | 位置 | 类型 | 怎么改 |
| --- | --- | --- | --- | --- |
| P2-1 | 标题栏 `~` 是一个孤立 tilde，不像控件 | TITLE `scene.py:343` | 需要你定 | 删掉；或换成最小化 `—` / 通知图标；如果它是装饰，给它一个位置/语义。 |
| P2-2 | 选中频道的 badge `2` 从 1.70 到 6.80 不变；1.70 时频道里只有 1 条 aether 消息 | SIDEBAR `scene.py:394` | 需要你定 | 做成未读数（正在看频道时为 0），或消息数（1→3），或删掉；不要让它在选中频道上长亮。 |
| P2-3 | toast 压在 pinned 条右段（pinned y=120–144，toast y=114–152） | THREAD/TOAST `scene.py:518,770` | 需要你定 | 移到 y=160（pinned 下方）或右上角；或者把 toast 做成 thread 里的一条系统消息。 |
| P2-4 | builder 进度条在可见时最多 ~95%；1.24 到 100% 时 alpha 只剩 0.22 | BUILDER `scene.py:258,243` | 需要你定 | 在 100% 停 0.2 s 再淡出；或 1.28 之后直接收掉，不要让「100%」出现在快消失的帧里。 |
| P2-5 | 0.88–1.45 的 chatbox 是整窗缩略（约 2.8× 缩小），字只有 2–4 px；builder HUD 全尺寸压在上面 | SHELL `scene.py:706` | 需要你定 | 如果这是「缩略预览」，保留；如果要像「窗口生长」，缩略期用线框/空白 shell，不要画全 UI。 |
| P2-6 | 角色浮卡 1.55–2.05 不裁切：上 15 px、下 32 px 超出 view，底边压 chatbox 右下（view 下沿）；卡片底边 1068 > chatbox 底 1064 | CHAR/CAPTURE `scene.py:735–745` | 需要你定 | 从 1.55 起把角色 clip 到 VIEW；或把浮卡上移/缩小 32 px；如果「浮在面板前」是有意的，保留。 |
| P2-7 | `♥ first` 在气泡右侧 12 px 外，像浮层不像 reaction | GREETING `scene.py:654` | 需要你定 | 放到气泡右下角内侧，或气泡下方和 `seen` 同排；如果它是「first」徽章，给它一个清楚的形状/标签。 |
| P2-8 | pose-06 从 0.55 开始张嘴，但 audio 到 2.28 才有 hello 声；speaking 从 3.35 才开始 | CHAR `scene.py:686–694,803` | 需要你定 | 2.28 前用 `pose-04-idle`（闭嘴），2.28 切 `pose-06-talk`；或在 0.72–1.55 加一点 build SFX/低鸣，让「无声说话」有解释。 |
| P2-9 | sidebar 下半 500–986 基本空着 | SIDEBAR `scene.py:379` | 知道就好 | 可以补 `MEMBERS` / `PINNED` / `VOICE` 区块；不补也成立，是安静侧栏。 |
| P2-10 | 状态栏 8 px，`19:45:03` / `aether 4.32` 在 1080p 里很小 | STATUS `scene.py:499` | 知道就好 | 如果是信息，9–10 px；如果是氛围条，保持 8 px。 |
| P2-11 | chatbox 玻璃 alpha 202/255 ≈ 0.79，比 shot1 的 0.65/0.72 重 | SHELL `scene.py:322` | 需要你定 | 想回到 shot1 的语言就 0.72；想强调「这是一个完整应用」就 0.79。 |
| P2-12 | `tools/shot2/README.md` 写 hello 大字 `字号 116`，`scene.py` 实际传 104；104 已经卡满泡宽，116 会溢出 | HELLO `scene.py:605` / README | 知道就好 / 改文档 | 把 README 改成 104；或者改 116 后重测泡宽/位置。 |

**P2 里最影响观感的三条**：P2-6（浮卡出界）、P2-8（无声张嘴）、
P2-3（toast 压 pinned）。其余是口味。

---

## 6. 建议的逐窗过法（一起过一遍）

> 这一节是「一个人一个窗口」的顺序；每一组只回答「保留 / 改 / 删」，
> 不在这里展开新问题。

1. **先认布局**：`00-scene-map.png` → `01-window-board.png`。这一步只确认
   「哪个窗口在哪个状态出现」，不评内容。
2. **P0-1 已定 b，A=b：整段 shot2 2K**；新对话先按 1.25× 重出 2K 的
   16 窗坐标/字号/裁切/kit，再按 §0.5 B–G 默认做内容修正。
3. **S0（0.00–0.72）三个窗口**：01 CHAR → 02 OLD PANES → 03 CLEAR HUD。
   先看「清场」是否成立，再看角色右移，最后看 `clear --all` 的位置/大小。
4. **S1（0.72–1.55）七个窗口**（CHAR 已在 S0 过）：04 BUILDER → 05 SHELL → 06 TITLE →
   07 RAIL/SIDEBAR → 08 THREAD HEAD → 09 COMPOSER → 16 STATUS。
   这一组是「一个应用在成形」的完整叙事；先过 builder 的 7 行 log 和 100%
   进度，再走 sidebar 的 `online` 裁切/badge/版本，最后过 composer 的 caret。
5. **S2（1.55–2.05）两个窗口**：10 VIEW → 11 CAPTURE。
   先定 view 的 `idle/speaking` 和波形，再定浮卡出界/capture 框。
6. **S3（2.05–3.20）一个窗口**：12 HELLO。
   先定大字 104/116 和锁字节奏，再定 player/read 的静态问题，最后定时长数字。
7. **S4（3.20–5.72）一个窗口**：13 GREETING。
   先定 `00:04` 和 `seen` 时机，再定 `♥ first` 的位置。
8. **S5（5.72–6.93）两个窗口**：14 SECOND → 15 TOAST。
   先定第二问的出现时机/重复文案，再定 toast 压 pinned。
9. **收口**：把 §7 填完；确定要改的按 P1/P2 进 `scene.py`，重出 208 帧，
   再跑 `python3 tools/shot2/make_window_review.py --out work/shot2/review-v2`，
   两套同名文件并排看。

**为什么不是一张大 contact**：13 格 contact 只能看「整片走完是什么样」，看不到
「这个窗口从 0 到 6.93 怎么变」。窗口审阅的最小单位是**窗口 × 时间**，不是
**整帧 × 时间**。

**为什么 GIF 只给 14 段**：GIF 是看动效的（清场、右移、生长、嵌入、锁字、
问候、toast）；静态文案还是看 PNG hero/strip，GIF 的 128 色会吃掉细节。

---

## 7. 逐窗审核表（填这个）

> 结论填 ✅ 保留 / ✏️ 要改 / ❓ 要讨论；「要改什么」写一句就够。
> **2026-11-21：S0 01–03 已定 ✅；其余待过。P0-1 已定 b，范围见 §0.5 A。**

| # | 窗口 | 先看什么 | 结论 | 要改什么 / 备注 |
| --- | --- | --- | --- | --- |
| 01 | CHAR | 右移、浮卡、嵌入、push-in、卡面纹理 | ✅ 保留 | S0 定：观感 OK，不改 |
| 02 | OLD PANES | slab 96%、`// cleared`、`// char detached` | ✅ 保留 | S0 定：观感 OK，不改 |
| 03 | CLEAR HUD | 命令大小/位置、和角色卡交叠 | ✅ 保留 | S0 定：观感 OK，不改 |
| 04 | BUILDER | 7 行 log、100% 进度、`0.0.1` |  |  |
| 05 | CHATBOX | 生长、0.79 玻璃、0.88–1.45 缩略 |  |  |
| 06 | TITLE | `19:45`、`~`、traffic lights |  |  |
| 07 | RAIL + SIDEBAR | `onli` 裁切、badge 2、版本、空半屏 |  |  |
| 08 | THREAD HEAD | 2 members / 1 online、pinned、toast |  |  |
| 09 | COMPOSER | caret、SEND 闪、placeholder/waiting |  |  |
| 10 | CHAR VIEW | idle/speaking、波形、nameplate |  |  |
| 11 | CAPTURE | 浮卡越界、和 view chrome 重叠 |  |  |
| 12 | HELLO | 大字 104、锁字、player、read、时长 |  |  |
| 13 | GREETING | `00:04`、`seen`、`♥ first` |  |  |
| 14 | SECOND | 第二问时机、重复 waiting、无语音 |  |  |
| 15 | TOAST | 压 pinned、19:46、宽度 |  |  |
| 16 | STATUS | 19:45:03 静态、8 px |  |  |

---

## 8. 复跑

```sh
# 全套（scene map + board + 16 张 strip + 16 张 hero + 14 段 GIF）
python3 tools/shot2/make_window_review.py

# 只出某几个窗口（迭代时用）
python3 tools/shot2/make_window_review.py --only hello,greeting --skip-gifs

# 换一版 base（voice+BGM / 重出后）
python3 tools/shot2/make_window_review.py \
  --video work/shot2/renders/shot2-first-contact-1080p-voice-bgm.mp4 \
  --out work/shot2/review-voice
```

- 依赖：`ffmpeg` / `ffprobe`、ImageMagick 7（`magick` + `montage`）、
  Noto Sans CJK、JetBrainsMono Nerd Font（本机已有）；系统 `python3` 即可，
  这个脚本不 import PIL。
- 生成物默认在 `work/shot2/review/`；`work/*` 不进 git，只有脚本和本文件进 git。
- 脚本里的 `WINDOWS` / `SCENE_MAP` 是 v0.0.1 的几何/时刻；如果改了布局/时间，
  改这两张表；`char_rect()` 跟着 `scene.py` 的 `T_MOVE0/1`、`T_EMBED0/1`。
- 裁切来自 1920×1080 成片；要像素级核对，用 `work/shot2/stills/` 或直接
  `render.py --still`，不要用 720p preview。
- **A=b 后 shot2 是 2560×1440**；这套 1080p kit 只作内容/时序基线，2K 版
  需要新的 `WINDOWS` 坐标表/2K kit，不能直接复用裁切。
- GIF 是 8–12 fps / 128 色，只用于动效；颜色/细节以 PNG 为准。

---

## 9. 这套东西不覆盖什么

- **声音**：BGM / hello voice / greeting voice 的同步、响度、sidechain；
  见 #40 和 `tools/shot2/voice_mix.py`。本包只把语音时间写进时间线。
- **2K / 母版**：P0-1 的接缝；shot1 v0.0.2 2K 与 shot2 1080p 的接法；
  全片 2K 母版等 #40 / #11。
- **shot1→shot2 的 20 ms 音频洞**：见 `docs/film/shots/shot-01/SOUND-SEAM-REVIEW-2026-11-21.md`；
  归 #40。
- **素材许可 / 公开风险**：按宪章 §6 由发起人定；本文件只记录成片里出现了什么。
- **引擎侧**：shot2 是离线 Pillow 管线，不是 foot/Hyprland 实拍；契约/角色束
  见 `docs/film/shots/shot-02/README.md`。
- **观感调色**：这套 PNG 是成片直出，没有另做 LUT/对比；颜色以成片为准。
- **这一轮的边界**：**没有改 `scene.py`**；`work/shot2/review/` 是 v0.0.1 的
  首轮画面；P1/P2 的结论出来后，下一版重出再跑一次 `review-v2`。
