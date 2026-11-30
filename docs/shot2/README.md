# docs/shot2 —— 第一段对话（First Contact）

**当前决定（2026-11-19，v0.0.1 定稿）**：Shot 2 = 角色第一次和镜头对面的人打招呼。
6.93 s / 30 fps / 1920×1080，Catppuccin Mocha，延续 shot1 的玻璃终端、角色常驻
glitch 与卡面纹理。两段语音已进；`shot2-first-contact-1080p-voice-bgm.mp4` 和
`shot2-first-contact-1080p-bgm.mp4` 作为整段 shot2 的 base。tag `shot2-v0.0.1`。

**当前版本（2026-11-21，v0.0.2 2K）**：**2560×1440 / 30 fps / 208 f / 6.933333 s**，
按 **4/3 等比重出**（不是把 1080p 拉大）；起幅 = shot1 v0.0.2 尾帧，
角色卡锚 800×1350 @ (56,33)；base = **voice + silent**，BGM 只出 preview；
P1-1..P1-7 与 P2 默认已落地。tag `shot2-v0.0.2`。
确认单与决策记录：[2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md)。

> 这一段是 18 段里的第 2 段，也是 AGENTS 里说的「第二次取样」。
> 这次没有改 `tools/shot1/seg2.py`，而是起了独立的离线管线 `tools/shot2/`；
> 结论：没有改 `seg2.py`，不触发「>20 行」判据；不抽 `pipeline.py`。shot1 保留实拍 host，
> shot2 保留离线管线，两条生产路径各自成立；公共的只有契约、角色束和 Catppuccin 语言。

## 发起人的这段构思（2026-11-19）

1. 接 shot1 的最终画面；角色先**清空剩余终端**，然后把自己移到画面右侧。
2. 用终端“造”一个**聊天框窗口式画布**，把角色的 foot 嵌进去；
   角色表演“假装在构建终端、而且是不一样的终端”，一点点把自己嵌进聊天框。
3. 聊天框里角色在右侧；常见的聊天组件都要出现（都是假的，表演像即可）。
4. 聊天框成形动画**最多 2.5 s**；制作/嵌入要快。
5. 2.5 s 里，乱码逐渐合成醒目的 **“hello hello”** 特效字。
6. 接下来的时间角色打招呼，给后面的语音
   「镜头对面的人～ 你好呀 ～ 你叫什么名字」留位置；同时再播一次
   “从乱码合成可读特效字”的表演。
7. 这一整段就是角色第一次和用户对话：角色如何尝试制作聊天框、如何把字合成到框里、
   如何从乱码变成可读文字并和用户聊天。

## 这一版怎么落地

| 项 | 决定 |
| --- | --- |
| 起幅 | `shot1-full-1080p-bgm.mp4` 的最后一帧，逐像素复制；第 1 帧不做后期 |
| 清场 | 旧 VOICE / AUDIO / RENDER 三块 pane 被暗色 slab 自上而下覆盖，`clear --all` HUD 打出 |
| 角色右移 | 0.25–0.65 s，614×1037 → 600×1012 浮到右侧；1.55–2.05 s 再缩进 510×860 的 foot 面板 |
| 聊天框 | 从 680×380 的 builder 窗口长到全画布；玻璃 alpha 202/255（约 0.79）；右侧 foot 面板 612×980，角色卡 510×860 内嵌，四周留空 |
| 成形预算 | 0.72 → 3.20 s = **2.48 s** ≤ 2.5 s |
| hello | 2.05 s 开始逐字锁；2.70–2.94 白闪；2.95 s 完全可读 |
| 打招呼 | 3.35 s 切 pose-04；中文气泡从乱码锁到可读（`镜头对面的人，你好呀。`）；3.36 s 问候语音进入；5.72 s 第二问 |
| 结尾 | 6.10 s `first contact established` toast；6.9 s 尾帧 |
| 声音 | BGM + 两段语音：BGM 19.45–26.383 s（3 ms/15 ms 去咔哒）；`hello hello` 2.28 s；`镜头对面的人 你好呀` 3.36 s；两段可听语音都 -12 dB，BGM 侧链让位 |
| 实现 | 离线 Pillow + ffmpeg；角色帧来自 `assets/bundles/shot0-2026-11-13` |

### 2026-11-19 第二轮调整（发起人反馈）

- 聊天框字体整体 ×1.15（`tui.UI_SCALE`；大号 hello 字不缩放）。
- 右侧不再让角色卡占满整列：foot 面板 612×980 内嵌在聊天框里，角色卡 510×860，
  左右留 50 px、上下留 50–60 px；面板自身离聊天框边 16–28 px。
- 角色嵌入动画：0.25–0.65 s 先浮到右侧（600×1012），1.55–2.05 s 平滑缩进 510×860；
  capture 框/扫描线跟随角色框，面板 chrome 在 1.96–2.12 s 淡入。
- 红绿黄窗口按钮从聊天框左上移到整体布局右上角（foot 面板上方），1.45–1.65 s 淡入。
- 问候句改为 `屏幕对面的人，你好呀。`（**2026-11-19 语音接入时又改回 `镜头对面的人，你好呀。`**）。

## 为什么是离线，不是 foot 实拍

- 这一版要反复改场景/空间；Pillow 时间线改一个常量就能重出，不用重新排窗口和录屏。
- shot1 的「代码逐帧渲染的 TUI 影调」本来就是片子口径；离线合成把这条口径落到 shot2。
- 角色帧仍走 shot0 契约束，卡面/pose 与 shot1 同源；玻璃、扫描线、moiré、RGB fringe、
  Catppuccin 调色都按 shot1 的配方重建。
- 代价：不是真终端的字体 hinting/窗口阴影；如果发起人要求“必须实拍”，再把这套时间线
  迁回 `tools/shot1/` 的 host。

## 语音（2026-11-19）

发起人提供了两段视频，已抽成 mono/44.1k，去首尾空白后转成 mp3（工作区，不进 git）：

| 文件 | 来源 | 裁剪后 | 放置 |
| --- | --- | --- | --- |
| `work/shot2/audio/hello-trim.mp3` | `hellohello.mp4` | 0.75 s | **2.28 s** 进入；2.31–2.98 实际发声，正好压住 hello 字锁定 |
| `work/shot2/audio/greeting-trim.mp3` | `镜头对面的人你好呀.mp4` | 2.31 s | **3.36 s** 进入；实际 3.40–5.63，和第二气泡（5.72 s）错开 |

`tools/shot2/voice_mix.py` 负责侧链压低 BGM、混音、封 voice+BGM / BGM-only 两版和 720p 预览。
**“你叫什么名字？”目前只有字，没有语音**；等发起人补这一段。

## v0.0.1 定稿（2026-11-19）

- **两个 base**：`shot2-first-contact-1080p-voice-bgm.mp4`（语音 + BGM，交付面）和
  `shot2-first-contact-1080p-bgm.mp4`（BGM-only，同画面）。
- **索引**：`assets/shot2/v0.0.2-1440p/MANIFEST.json`；v0.0.1 顶层索引已删（2026-11-30）。
  `python3 tools/shot2/make_index.py --check` 通过。
- **进 git 的预览**：`assets/shot2/v0.0.2-1440p/preview/shot2-720p-preview.mp4` + `assets/shot2/v0.0.2-1440p/contact/shot2-contact-final.jpg`。旧 1080p preview / 顶层 contact 已于 2026-11-30 删除。
- **归档**：`work/shot2/archive/2026-11-19-pre-v0.0.1/`（**2026-11-30 已删**），含旧 stills、背景研究图、
  render 日志、75%/60% 两版试听 mp3。
- **第二次取样结论**：不抽 `pipeline.py`；理由见上。
- **tag**：`shot2-v0.0.1`。执行票 #39 收口。

## v0.0.2 2K（2026-11-21）

> 发起人 2026-11-21 17:05 拍板：**A 离线 2K / a 4/3 铺满 / a 2560×1440 / a P2-6 保留**。
> 确认单与理由：[2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md)。

- **规格**：2560×1440 / 30 fps / **208 f / 6.933333 s**；4/3 等比重绘，
  不是把 1080p 拉大。
- **起幅**：shot1 v0.0.2 的最后一帧（2560×1440，含 33 px 1.25× 真实 bar），
  逐像素复制；0.22–0.62 的 plate 过渡把 bar 融掉，聊天框起长后不再有 bar。
- **角色卡**：锚到 2K 尾帧的 **800×1350 @ (56,33)**；浮起 800×1349 @ (1707,75)，
  嵌入 680×1147 @ (1764,160)；P2-6 保留。
- **布局**：`BOX (8,8,1912,1072)` × 4/3 = 2539×1419 @ (11,11)；`VIEW` 816×1307 @
  (1696,85)；16 个窗口/字号/裁切按 4/3 重排。
- **内容修复**：P1-1 时钟（19:45:57 起走秒，3.0 后 19:46）/ P1-2 `online` 完整可见 /
  P1-3 语音时长 0.8 s、00:03 / P1-4 speaking 两段 / P1-5 player 走时 + read 2.95 后 /
  P1-6 placeholder caret / P1-7 双重内缩（F）已修；P2-1 去 `~`、P2-2 badge 0、
  P2-3 toast 移到 pinned 下、P2-4 builder 100% 停 0.18 s、P2-7 `♥ first` 回泡内、
  P2-8 2.28 前 idle；P2-5/6/9/10/11 保留。
- **声音**：base = `voice` + `silent`（两段 voice -12 dB，**无 BGM**）；
  `bgm-preview` 只做审阅；第二问仍只有字。
- **产物**：`work/shot2/renders/shot2-first-contact-1440p-{voice,silent,bgm-preview}.mp4`
  + `...-720p-preview.mp4`；索引 `assets/shot2/v0.0.2-1440p/MANIFEST.json`；
  2K 逐窗审阅 `work/shot2/archive/2026-11-21-2k-final/review-2k/`。
- **tag**：`shot2-v0.0.2`；执行票 #41（已关）。
- **收工（2026-11-21 17:50）**：canonical 仍在 `work/shot2/renders/`；
  审阅包/测试帧收纳到 `work/shot2/archive/2026-11-21-2k-final/`；
  下一步 **Shot 3（新对话）**。

## 窗口审阅（2026-11-21）

- [WINDOW-REVIEW-2026-11-21.md](WINDOW-REVIEW-2026-11-21.md)：**逐窗审阅包**（v0.0.1）——
  6 个状态 / 16 个窗口区域的内容地图、首轮 P0/P1/P2、逐窗审核表。
- **2026-11-21 决策**：S0 ✅ 保留；P0-1 b；**整段 shot2 2K**；base = silent + voice，
  BGM 只出 preview；B–G 默认见 §0.5。视频在新对话做。
- **[2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md)：2K 开工前确认单（已拍板）**。
  关键事实：eDP-2 是 2560×1600（16:10），shot1 v0.0.2 的 2K 母版是
  2560×1440（16:9）；shot2 v0.0.1 是离线 Pillow 合成，不是实机录屏。
  决定：A 离线 2K / 4/3 / 2560×1440 / P2-6 保留。
- 生成器 `tools/shot2/make_window_review.py`；v0.0.1 产物在 `work/shot2/archive/2026-11-21-2k-final/review-v0.0.1/`，
  v0.0.2 2K 产物在 `work/shot2/archive/2026-11-21-2k-final/review-2k/`（本地，不进 git）。基线分别是
  1080p 与 1440p 的 master/preview。

## 当前产物（本地，不进 git）

`work/shot2/renders/`：

- **当前交付面**：`shot2-first-contact-1440p-voice.mp4`（voice base）+
  `shot2-first-contact-1440p-silent.mp4`；`...-bgm-preview.mp4` 只做审阅。
- `shot2-first-contact-1440p-720p-preview.mp4`；poster 两张（1440p）。
- 历史：`shot2-first-contact-1080p-voice-bgm.mp4` / `-bgm.mp4` / `-silent.mp4` /
  `-720p-preview.mp4` / `shot2-poster-*.png`（v0.0.1）。
- `work/shot2/stills-2k/`：13 张关键帧 + 接触表；`work/shot2/stills/` 是 v0.0.1。
- `work/shot2/audio/`：BGM、voice mix、BGM preview mix、两段 trim 与 -12 dB 试听版。

## 还开着的（不阻塞 v0.0.1）

- `你叫什么名字？` 目前只有字，没有语音；发起人补素材后按 5.72 s 加。
- Shot 3 从 26.38 s 起；场景未开始。
- `hello_hello.wav` 仍是表演用的占位；语音 chip 已改为 `00:03`。
