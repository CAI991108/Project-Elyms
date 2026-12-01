# NEXT 历史段落（2026-11-22 – 2026-11-27）

> 2026-11-27 从 [NEXT.md](../NEXT.md) 整体迁出；内容未改，只加这一行。
> 保留在 `docs/` 根是为了让原文里的相对链接继续可用；不要在这里追加新内容。

## 2026-11-22 23:47：A1 3:44 全长已出

- **2K 母版**：`work/film/renders/elyms-ep-a1-1440p-voice-bgm.mp4`
  （224.000 s / 6720 f / 2560×1440 / 30 fps / High L5.1 / BT.709 / AAC 320k；
  359,539,235 B / sha256 `bc73e70c…09368e`）。
- **720p 预览**：`work/film/renders/elyms-ep-a1-720p-preview.mp4`
  （70,539,296 B / sha256 `9179a0f4…11a8e0b`）。
- **尾段**：`_coda-a1-2k-silent.mp4`（145.000 s / 4350 f）；21 张 / 6.90 s / T1/T2/T3 每张轮换。
- **验收**：前 79 s stream copy MAE 0；79.0 硬切（MAE 107，故意）；音频 −14.54 LUFS / TP −2.01；
  223.9 帧均值 5.44（淡黑）。
- **Contact**：`work/film/stills/ep-a1/ep-a1-contact.jpg`；文档 [film/EP-A1-3M44-2026-11-22.md](../film/EP-A1-3M44-2026-11-22.md)。
- **下一步**：发起人过目；通过后定 tag / 是否出 1080p。

## 2026-11-22 23:20：A1 v3 smooth motion test

- **旧版抽动**：每帧整数 `resize/crop`，zoom/pan 四舍五入到整像素；2K 下每几帧跳 1 px。
  不是播放器/编码问题，旧做法进成片也会抽。
- **修法**：亚像素仿射 + float pan；竖版静态模糊底 + 平滑主图；文字层缓存，0.14 s 淡出 + 0.14 s 淡入。
- **量化**：4 s 纯运动段，旧横版帧差 std 0.648 → 新 0.009；旧竖版 0.216 → 新 0.003。
- **横版**：`work/film/design/A1-motion-smooth-2k.mp4` / 720p（84.5–94.5，T1→T2→T3）。
- **竖版**：`work/film/design/A1-motion-smooth-portrait-2k.mp4` / 720p（104–114，P/T1→P/T2→L/T3）。
- **待确认**：推进是否够顺；0.45 s 溶解保留；文字 0.14 s 淡出/淡入是否合适。
- **下一步**：smooth motion 过了才写正式 coda、拼 3:44；现在没有全长。

## 2026-11-22 22:42：A1 拍板 + 21 张壁纸 v3 contact（T1/T2/T3 每张轮换）

- **方向**：A1 SCREENSAVER（全屏壁纸 + 缓推 + 巨字），不做尾卡。
- **移除** 08（Elyms-Y）、23/24（异环全家福 ×2）；剩 **21 张唯一壁纸**，补入 Elyms桌面壁纸.JPG。
- **时长**：每张 **6.90 s**，21 × 6.90 = 145.0 s；0.45 s crossfade。
- **文本**：T1→T2→T3 **每张轮换**，第 n 张 = ((n-1)%3)+1；21 张正好 7 轮。
- **手机壁纸**：7 张；模糊底 + 右侧竖版主图（高 1180）。
- **最后 12.1 s 尾段**：第 20 张 T2 + 第 21 张 T3 继续轮播；223.0 起淡黑；没有尾卡。
- **文案**：保留「侵凌」「空想故知」；T3 副句 = **点赞投币助力项目开源**。
- **Contact**：`work/film/design/A1-contact-v3.jpg` + `A1-playlist-v3.jpg`；
  方案 `docs/film/A1-CODA-PLAN-2026-11-22.md`。
- **下一步**：最后确认 contact → 只做 10 s motion test → 过了才拼 3:44。

## 2026-11-22 16:40：尾段方向重选（两个极端 × 3 稿）

- **旧制作板版被否**：发起人判断它是「最不好的中间态」——不够简洁，也不够极客；
  文件保留在 `work/film/renders/elyms-ep-1440p-voice-bgm.mp4`，只作对照。
- **新方向**：A 极简（壁纸/屏保/巨字）× 3 稿；B 极繁（production.log / 代码墙 / 满终端）× 3 稿。
  每稿 3 个 act + 100% 细节，只出 contact / stills，**没有 preview / 全长**。
- **总览**：`work/film/design/contact-all.jpg`；单稿 `contact-A1…B3.jpg`。
- **推荐**：A1（公开放）/ B1（项目原生）；A2/A3/B2/B3 是加强版。
- **文档**：[film/CODA-DIRECTIONS-2026-11-22.md](../film/CODA-DIRECTIONS-2026-11-22.md)。
- **下一步**：发起人拍板一稿；只做 10 s motion test；过了再拼全长。

## 2026-11-22 16:10：全长 EP 3:44 占位版（已否）

- **输出**：`work/film/renders/elyms-ep-1440p-voice-bgm.mp4`
  （**224.000 s / 6720 f / 2560×1440 / 30 fps / High L5.1 / BT.709 / AAC 320k**；
  207,145,762 B / sha256 `780fc475…306239`）；720p 预览 40,405,659 B。
- **做法**：前 79 s 原样 stream copy（逐帧 MAE 0）；79–224 s 用 `tools/film/coda_ep.py`
  渲染一张 18 格制作板（01–06 锁定 / 07–18 待补），三段文案 + 整曲波形 + 时间码；
  79.8 s 从 shot6 end card 扫描擦除进入，108.07 / 158.38 两次 glitch 换段，
  211.92 起 THANKS FOR LISTENING 尾卡，223.0 淡黑。
- **声音**：整曲 BGM 从 0.010 s 铺一次，shot2 voice / shot3/5/6 SFX 原位；
  去掉 79.0 的 250 ms 淡出；整片 +1.51 dB → **−14.50 LUFS / TP −1.93 / LRA 5.1**；
  前 79 s 比短版整体 −0.14 dB；79.0 接缝无断点。
- **文档**：[film/EP-3M44-2026-11-22.md](../film/EP-3M44-2026-11-22.md)；
  代码 `tools/film/coda_ep.py`、`tools/film/assemble_ep_2k.py`；
  验收 `work/film/renders/verify-ep-2k.json`；stills `work/film/stills/ep-3m44/`。
- **下一步（历史）**：此版已否；不再按制作板推进。新方向见 16:40 段。

## 2026-11-22 04:10：Shot 6 2K base + 全片 v0.0.2 2K

- **Shot 6 2K base**（#40 口径，无 BGM）：
  `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-sfx.mp4`
  （2560×1440 / 30 fps / **222 f / 7.400 s** / High L5.1 / AAC 320k；
  8,149,402 B / sha256 `5c74f2a2…6efa4f0441`）。silent / BGM 预览 / 720p /
  contact / 6 张 2K stills 同目录；索引 `assets/shot6/v0.0.2-1440p/`。
- **重排**：`prototype_shot6.py` 改成 shot5 2K 同款「1080p 设计坐标 + 设备像素渲染」
  （`configure(2560)` / `SD` / `F()` / `TWd()`）；bar 换 shot1 原生 2560×33；
  f0 = shot5 2K f456（PNG 逐像素 0）；底条 16 槽 116×77、印相 599×291 重算；
  1080 回归 MAE 0.15（>2 像素 0.16%）。
- **全片 v0.0.2 2K**：`work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4`
  （**79.000 s / 2370 f** / 2560×1440 / H.264 High L5.1 / AAC 320k；
  125,884,971 B / sha256 `64760aac…d81d2c74`）；720p 预览 26.2 MB；
  contact / 16 张 2K stills 在 `work/film/stills/`；验收 `verify-2k.json`。
- **声音（#40）**：BGM 源曲从 0.010 s 起整片铺一次（0.832 / −1.6 dB），
  shot2 人声 −6 dB 侧链、+2 dB；shot2 voice / shot3/5/6 SFX 按切点叠；
  最终 **−14.50 LUFS / TP −1.79 / LRA 5.0**；5 个接点无音乐断点。
  shot1 / shot4 没有独立 SFX stem（#40 待办）。
- **接法**：shot5 取 456 f（shot6 f0 = shot5 f456）；切点 19.4667 / 26.4000 /
  41.6333 / 56.4000 / 71.6000；shot6 前与 1080 版同为 71.600。
- **没有 tag**：等发起人过目 Shot 4 / 5 / 6 后再定。
- 文档：`docs/film/shots/shot-06/2K-RENDER-2026-11-22.md`、`docs/film/README.md`、
  `docs/film/shots/shot-06.md`；代码：`tools/shot6/prototype_shot6.py --2k`、
  `tools/shot6/assemble_shot6_2k.py`、`tools/film/assemble_shot1_6_2k.py`。

## 2026-11-22 02:00：Shot 5 v0.0.2 2K 出片

- **画面**：`work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4`
  （2560×1440 / 30 fps / **457 f / 15.233333 s**；H.264 High level 5.1 / AAC 48k stereo 320k；
  13,589,867 B / sha256 `b024fe99…10dd44`）。
- **重排**：`prototype_shot5.py` 改成「1080p 设计坐标 ×4/3 + 设备像素 native 字号」
  （`SD` / `F()` / `TWd()`）；c2 仍 NEAREST；Elyms1 用 shot4 2K 尾帧、承接帧抽 shot4 2K f442。
- **顶栏**：shot1 原生 **2560×33**；只 patch 烘焙字字形框（2K x 1206–1352），咖啡杯与四个
  天气图标保留；`周六 21 11月 14:32`（0.30–10.17）→ `14:47`（10.17–末帧，f305 切）。
- **D1–D9**：无淡出 / widget toast 533×139 + 13.60 光标 (2373,193) /
  `I LIKE ELYMS BTW` 64 px / 照片墙 14:32:07–14:45:46 / 剪贴板 3 张 /
  host cam `cam://elyms` 880×576 / OCR 选截图里真实存在的字。
- **构建期额外修正**：承接按钮中心 (852,745) → (852,761)；舞台/摄像头标题与格式行互压
  （格式行挪到标题右侧 18 px）。
- **验收**：`tools/shot5/check_shot5_2k.py` 全 PASS（`verify.json`）；bar 模板匹配
  f9/150/270 = 14:32、f305/456 = 14:47；D1 luma f456/f440 ≈ 1.000；母版=生成器 worst MAE 2.921；
  音频 −13.9 LUFS（v0.0.1 −14.0）；v0.0.1 base 未覆盖（sha256 不变）。
- **审阅件**：`assets/shot5/v0.0.2-1440p/`（720p / 24 格 contact / 6 张 2K stills / MANIFEST）；
  2K 逐窗套件 `work/shot5/review-2k/`（`--scale 1.3333333333`）。
- **结果文档**：[shot5/2K-RENDER-2026-11-22.md](../film/shots/shot-05/2K-RENDER-2026-11-22.md)；执行票 #44。
- **无 tag**：等发起人过目；1080p v0.0.1 不替换；film cut 1–6 不动。
- **下一步**：发起人过目 Shot 4 / Shot 5 的 2K；通过后定 tag / 全片 2K（#11）；
  **shot6 按 2K 素材重做**（统一 `周六 21 11月 14:47`）；#40 仍开着。

## 2026-11-22 03:55：Shot 6 审阅收尾 / 制作交接

- **33 个窗口全部过完**；A–F 六批决定全部落进 final candidate：
  `work/shot6/preview-v002/shot6-v0.0.2-candidate-1080p-bgm-sfx.mp4`
  （1920×1080 / 222 f / 7.400 s / BGM+SFX / 5,391,849 B / sha256 `1804a245f956…`）。
- 制作交接：[shot6/HANDOFF-2026-11-22.md](../film/shots/shot-06/HANDOFF-2026-11-22.md)
  —— 新对话从这里开始出 **2K shot6 base**；tag `shot6-v0.0.2`；不要覆盖 v0.0.1。
- **没有下一轮审阅了**；只剩新对话制作、2K 重排、tag、film cut #11。

## 2026-11-22 02:40：Shot 6 逐窗审阅包

- 基线：`work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4`
  （1920×1080 / 222 f / 7.400 s / sha256 `763a50b4…1f20c1`）。
- 文档：[shot6/WINDOW-REVIEW-2026-11-22.md](../film/shots/shot-06/WINDOW-REVIEW-2026-11-22.md)
  —— 6 幕 / 13 节点 / 33 个区域；首轮 2 P0 + 11 P1 + 17 P2，10 个决定 Q1–Q10。
- 套件：`work/shot6/review/`（本地，不进 git）；生成器
  `tools/shot6/make_window_review.py`（精确帧抽取，可复跑）。
- 下一步：**发起人从 A 批（01–07）开始过**；Q1 接缝 / Q2 时间可读性 / Q4 右侧表面
  是 A 批的三个结构项；Q4 已定 B（保持壁纸），A 已否决。base 未改；2K 重做仍等 shot5 2K 过目。

### 2026-11-22 02:55 · Shot 6 pass 1（Q1/Q2 = A，Q4 = B）

- 决定：Q1=A（接 shot5 2K f456 + 3 帧扫描擦除）、Q2=A（日期/钟/底条当前时间/停钟不闪）、
  **Q4=B（保持壁纸露出；深色底 A 已否决）**；P1-1 stage 标题、P2-13 乱码帧、
  P2-17 contact 标签一并修。
- 候选：`work/shot6/preview-v002/shot6-v0.0.2-candidate-1080p-bgm-sfx.mp4`
  （222 f / 7.400 s / BGM+SFX）；720p / stills / contact / compare 同目录。
- 代码：`tools/shot6/prototype_shot6.py --pass1`；**不加 --pass1 仍是 v0.0.1**；
  base 未覆盖、未 tag。shot5 2K 尾帧素材：`work/shot6/assets/shot5-2k-last.png`（本地）。
- 仍是候选；Q3/Q5/Q6/Q7/Q8/Q9/Q10 按 B–F 批继续。A 批先看
  `compare-seam.png` / `compare-clock.png`。
- **B 批 08–13 已按建议落码**（`work/shot6/preview-v002/review-b.png`）：
  Q8 相对时间随钟 / calendar `missed` / fastfetch `boot 14:47`；Q9 nvim 0.3 s 逐字；
  B2 cliamp 去重复时间；B3 保留新 still。
- **C 批 14–19 已按建议落码**：Q5 toast 单条 / chip 按下态、C1 sunset 加粗、
  C2 btop ±1% 呼吸、C3 cmatrix 停滚；candidate 重出。
- **D 批 20–26 已按建议落码**：Q3 live f130 / 空态 6 帧、D1 cursor 落位即到、
  D2 ascii 30×24/720、D3 photos3 底栏三标签；candidate 重出。
- **E/F 收尾 27–33 首轮已过**（`review-ef.png`）：Q6 底条/计数、E1 停钟 cursor、
  E2 shutter scale、Q7 印相 aspect/16；33 窗全过完，只剩这 4 个决定。

## 2026-11-22 01:20：Shot 5 决策 pass 1（D1–D9）

- **已定 D1–D9**：[DECISIONS-2026-11-22.md](../film/shots/shot-05/DECISIONS-2026-11-22.md)。
  ① **取消结尾淡出**，硬切 shot6（shot6 第 0 帧是同一张 Elyms1 + 照片墙 + 14:47）；
  ② **顶栏换 shot1 最新 2K bar**（`assets/bar/omarchy-shell-bar-2k-1.25x.png`），
  确认正确时间是 **`周六 21 11月 14:32 → 14:47`**（不是旧 1080p 的周五 20 / 20:25，
  也不是烘焙的 16:01）；1080p 只做审阅代理，2K 母版用原生 2560×33；
  ③ Elyms 小组件裁成 **96×76 像素 sprite**，放进 400×104 toast，13.40 出现、
  13.60 光标 (1780,145) 点击；④ 屏保标题 **`I LIKE ELYMS BTW`**；
  ⑤ photo wall 时间戳修成 14:32:07–14:45:46；⑥ P0 关闭；
  ⑦ **Q2 = B**：剪贴板 3 张渐进，删 `shot_004`，`> bored` 3.45 后；
  ⑧ **Q3 = A**：host cam 改 `cam://elyms` / `CAM 01` / `c02-02`，去 TAKE/frame；
  ⑨ **Q4 = A**：`shot_003` 卡面/标注图带 `I look so bored`，OCR 选实际存在的字。
  **Q6（自拍只有她）/ Q8（背景 UI）保持原样，不做改动。**
- **改动**：`tools/shot5/prototype_shot5.py`（未覆盖 v0.0.1 base）；
  本地资产 `work/shot5/assets/elyms-widget/`；预览
  `work/shot5/preview-v002/`（still + widget-click.gif + changes-contact.png）。
- **还没重出整条 base**：v0.0.2 正式母版按 **2K 重排**（bar 原生 2560×33）；
  施工单 [2K-BUILD-2026-11-22.md](../film/shots/shot-05/2K-BUILD-2026-11-22.md)，执行票 **#44**。
  1080p 只作为审阅代理。**shot6 之后也要按 2K 素材重做**，统一到
  `周六 21 11月 14:47`；在它重做前，shot5→shot6 日期差异是已知临时状态。
- **审阅**：A 批 01–05 已过（04/05 按 D2）；B 批 09 按 D7、C 批 17 按 D9、
  D 批 23 按 D8；B–F 其余窗口继续按表过。
- **并行**：Shot 4 2K 仍待过目；#40 仍开着。

## 2026-11-22 00:40：Shot 4 v0.0.5 2K 出片

- **画面**：`work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4`
  （2560×1440 / 30 fps / **443 f / 14.766667 s**；H.264 High level 5.1 /
  AAC 48k stereo 320k；31,269,450 B / sha256 `09ce7e16…a156db`）。
- **段轴**：opening 29 f（`work/shot4/opening-2k/`，shot3 2K handoff + 光标）
  + seg1 127 f + seg2 228 f + B2 59 f；切点 41.61；无 bar。
- **重排**：seg2 / B2 都改成按宽度 4/3 重排、字号 native 2K
  （`tools/shot4/render_scale.py`）；1080p 全量回归逐字节不变
  （seg2 228 帧 + B2 59 帧与 HEAD 旧版比对，0 帧不同）。
- **验收**：`tools/shot4/check_shot4_2k.py` 全通过；opening 与 handoff
  光标走廊外 max diff 0；shot3 编码尾帧→2K f000 **MAE 2.7345**（≤3）。
- **审阅件**：`assets/shot4/v0.0.5-1440p/`（720p / contact / 5 stills /
  MANIFEST）；2K 逐窗套件 `work/shot4/review-2k/`。
- **结果文档**：[shot4/2K-RENDER-2026-11-22.md](../film/shots/shot-04/2K-RENDER-2026-11-22.md)；
  执行票 #43。
- **无 tag**：等发起人过目；1080p v0.0.4 不替换。
- **下一步**：发起人过目 2K；通过后 tag `shot4-v0.0.5` + 全片 2K 母版 #11；
  #40 仍待修。

## 2026-11-22 00:30：Shot 5 首轮逐窗审阅

- **审阅包**：[docs/film/shots/shot-05/WINDOW-REVIEW-2026-11-22.md](../film/shots/shot-05/WINDOW-REVIEW-2026-11-22.md)
  （3 场景 / 12 状态 / 35 区域含 6 过渡；1 P0 + 8 P1 + 13 P2）；
  生成器 `tools/shot5/make_window_review.py`；套件 `work/shot5/review/`
  （本地，1080p 代理）。
- **基线**：`work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4`
  （1920×1080 / 456 编码帧 / 15.200 s 视频（末帧 15.1667）/ 15.23 s 音频）。
- **P0**：结尾淡出没做完（末帧 mean 0.148，没到黑）；**P1 重点**：真实 bar
  20:25 vs 故事 14:32–14:47、剪贴板 0.3 s 起就有 4 张（含不存在的 shot_004）、
  host cam 仍用 `stage://elyms`、photo wall 时间戳 `14:310:31…14:315:46`、
  13.6 光标点空、OCR 读自己画的字、自拍只有她一人、背景 Elyms1 UI 抢读。
- **下一步（当时）**：按 §6 的 A–F 六批过；填 §7 表；定 Q1–Q8。
  **已由上面 01:20 的决策 pass 1 接续：D1–D9 已改，v0.0.2 candidate 在走，
  正式 2K 重排待做。**
- **并行**：Shot 4 2K 仍待过目；#40 仍开着。

## 2026-11-21 23:37–23:55：Shot 4 逐窗审阅 + 内容审 + 只做 2K

- **审阅包**：[docs/film/shots/shot-04/WINDOW-REVIEW-2026-11-21.md](../film/shots/shot-04/WINDOW-REVIEW-2026-11-21.md)
  （12 状态 / 29 区域 + 5 过渡；**P0 = warning handoff 时钟**，§2.5）；
  生成器 `tools/shot4/make_window_review.py`；套件 `work/shot4/review/`
  （本地，1080p 代理审阅）。
- **决定**：**只做 2K，不补 1080p v0.0.5**；2K 开场用 shot3
  `handoff-2k/` 29 帧（`t=5.2+i/30`，S=4/3），seg1 红底用
  `warning_frame(5.2)` 的 2K 帧；切点仍 41.61。
- **默认收口**：光标入场、palette 从 hex 取色、pose 标签右对齐、
  B2 ok 窗挪位、B2 背景 −15%、nvim 循环、pipeline 数字修正等，逐项见
  [WINDOW-REVIEW](../film/shots/shot-04/WINDOW-REVIEW-2026-11-21.md) §0.6。
- **O1/O2 已定**：Elyms1 接受 1.16× 放大 + 上下各裁 ~94 px；拼图保持
  2K 竖构图（她 1280 + 两侧 640 mirror）。
- **内容审 S2–S11**：见 WINDOW-REVIEW §7.5；C1–C18 清单 + 2K 字符串清单
  （1920x1080 → 2560x1440 / 3440 → 2560 / 090/090 → 180/180 / crop +0+94）。
- **2K 施工单已出**：[2K-BUILD-2026-11-21](../film/shots/shot-04/2K-BUILD-2026-11-21.md)；
  opening + cursor 已生成（`work/shot4/opening-2k/`），seg1 已能出 2K 帧；
  seg2 / B2 待 4/3 重排。
- **下一步**：新对话做 shot4 2K 成片（按施工单）；2K base 出来后再跑
  一份 2K 逐窗套件（1080p 坐标不能直接放大用）。

## 2026-11-21 22:45：Shot 3 v0.0.2 2K 定稿

- **画面**：`work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4`
  （2560×1440 / 30 fps / **457 f / 15.233333 s** / 无音轨）。
- **声音**：`...-sfx.mp4`（silent + SFX，无 BGM，按 #40）；`...-bgm-preview.mp4`
  只做审阅；720p 预览同目录。
- **内容**：B1–B11 + P1/P2 默认全落地；时钟 19:46:03 起走秒；warning 36 px +
  第二行；KILLED 标题独立 0.5 s；壁纸 crossfade；贴纸裁掉 5G/白边。
- **接缝**：B 第 0 帧 live（A299→B0 MAE ≈0.36）；`work/shot3/handoff-2k/`
  29 帧 warning 连续帧（`t=5.2+i/30`）给 shot4 2K；切点仍 41.61。
- **索引**：`assets/shot3/v0.0.2-1440p/MANIFEST.json` + 720p + contact + 3 stills；
  2K 逐窗审阅 `work/shot3/review-2k/`。
- **tag**：`shot3-v0.0.2`；执行票 #42（已关）。
- **注意**：shot3 v0.0.2 是 4/3 重排，**不进当前 1080p cut**；等 #11 的 2K 母版。
- **下一步**：Shot 4 2K（发起人稍后另做，用 `handoff-2k/`）；#40 连续 BGM；
  全片 2K 母版 #11。

## 2026-11-21 定稿：01-char-seg1 手机拨号 = A / PIXEL + U3

- **定稿主片**：`work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-bgm.mp4`
  （640×1080 / 30 fps / 148 f / 4.933 s；sha256 `24cd7b83…55c247`）。
  silent 同目录；360p / contact / hero / manifest 在 `assets/shot1/phone-dial/u3/`。
- **叙事**：0–0.55 手机从字符雨里显影；0.55–1.55 `DIAL TONE`；1.584–3.252
  六次按键；3.3–3.9 carrier 风暴 / `SIGNAL LOST`；4.10 接通、手机屏出现 Elyms；
  4.70–4.90 通话窗扩大 + 白闪 + 块溶解 + RGB split，落到完整 pose-04。
- **特效**：音频包络 + 六次精确 burst；远雨/环境雨/屏幕雨；linescan、块位移、
  RGB split、HUD `SIG / PKT LOSS / LINK ESTABLISHED`；背景 blur + 手机锐利。
- **归档**：A/B/C tilted、U1/U2/U3 选型稿、P1/P2/P3 过猛版都在
  `assets/shot1/phone-dial/archive/2026-11-21/` + `work/shot1/archive/2026-11-21-phone-dial/`。
- **下一步已完成（2026-11-21 15:42）**：eDP-2 上录完 **2560×1440** 的 shot1
  v0.0.2（1.25× 等比重排，手机窗 800×1350，mpv + Hyprland 0.65 玻璃，
  P3 `ATDT 316651`）。见下面 §2026-11-21 15:42。
- 详情：[shot1/PHONE-DIAL-2026-11-21.md](../film/shots/shot-01/PHONE-DIAL-2026-11-21.md)。

## 2026-11-21 16:12：Shot 1 v0.0.2 2K 定稿

- **画面 base**：`work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4`
  （2560×1440 / 30 fps / **584 f / 19.4667 s** / **无 BGM**；15.6 MB，
  sha256 `2114ded0…bc96`）；seg1 148 f + seg2 436 f。
- **音频**：按 #40，交付面就是 **silent（无 BGM）**；带 BGM 的 preview 已归档到
  `work/shot1/archive/2026-11-21-2k-review/`（-17.5 LUFS / LRA 10.7 / TP -6.0，
  没有 loudnorm，**只做当时审阅**）。
- **构图**：1080p 构图 1.25× 等比重排（term 12→15 / char 5.5→7.5，窗口整数倍）；
  eDP-2 临时 scale 1.0，场景 (0,0)，crop 2560×1440 1:1；正文顶 33。
- **顶栏**：1.0 的 26 px 真实 bar 被判效果不好；改成单独抓 **1.25× 真实 bar**
  （2560×33，`assets/bar/omarchy-shell-bar-2k-1.25x.png`）后期 overlay；时钟静态
  16:01；后续 shot 可复用。
- **手机窗**：A/U3 800×1350（raw pipe 最近邻 1.25×）+ mpv/Hyprland 0.65 玻璃；
  与源帧 offset 0（互相关 0.99）。
- **审阅件**：`assets/shot1/v0.0.2-1440p/`（silent 720p + 10 格 contact + 3 张 still +
  MANIFEST）；细节 [shot1/2K-RERECORD-2026-11-21.md](../film/shots/shot-01/2K-RERECORD-2026-11-21.md) §8–§10。
- **状态**：v0.0.2 **定稿**；测试 take / 分段中间件 / BGM preview 已收纳到
  `work/shot1/archive/2026-11-21-2k-review/`。下一次：**Shot 2**（新对话）。
- **下一步**：#40 连续 BGM / 20 ms 接缝 / loudnorm；全片 2K 母版等 #11；其余 shot 仍是 1080p。

## 2026-11-21 17:30：Shot 2 v0.0.2 2K 重出

- **画面**：`work/shot2/renders/shot2-first-contact-1440p-silent.mp4`
  （2560×1440 / 30 fps / **208 f / 6.933333 s** / 无音轨）；voice base 与
  `-bgm-preview` 同目录。
- **决定**：A 离线 2K / 4/3 铺满 / 2560×1440 / P2-6 保留；起幅 = shot1 v0.0.2
  尾帧；base = voice + silent（无 BGM），BGM 只出 preview。
- **布局**：4/3 等比重绘；角色卡 800×1350 @ (56,33)；`BOX` 2539×1419 @ (11,11)；
  16 窗/字号/裁切按 4/3。
- **内容**：P1-1..P1-7 全做；P2-1/2/3/4/7/8 默认落地；P2-5/6/9/10/11 保留；
  builder 100% 停 0.18 s；toast 移到 pinned 下；`♥ first` 回泡内。
- **审阅件**：`assets/shot2/v0.0.2-1440p/`（MANIFEST + 3 stills + contact + 720p）；
  2K 逐窗审阅 `work/shot2/archive/2026-11-21-2k-final/review-2k/`。
- **tag**：`shot2-v0.0.2`；执行票 #41；确认单
  [shot2/2K-RERECORD-2026-11-21.md](../film/shots/shot-02/2K-RERECORD-2026-11-21.md)。
- **收工（2026-11-21 17:50）**：tag `shot2-v0.0.2`；#41 已关；
  canonical 留在 `work/shot2/renders/`；审阅包/测试帧收纳到
  `work/shot2/archive/2026-11-21-2k-final/`（README 内有 hashes/清单）。
- **下一步**：**Shot 3（新对话）**；#40 连续 BGM / 20 ms 接缝 / loudnorm；
  全片 2K 母版等 #11；`你叫什么名字？` 语音仍缺。

## 下一步：Shot 3（新对话）+ #40 音频管线（2026-11-21 17:50）

> **2026-11-21 17:50 定**：Shot 2 v0.0.2 2K 定稿收工；发起人下一次新对话做
> **Shot 3**；#40 的音频规矩仍先立，Shot 7 顺延。
>
> **Shot 3 现状**：v0.0.1 / 1920×1080 / 15.233 s（0:26.38–0:41.61），
> base 在 `work/shot3/base/v0.0.1/`，索引 `assets/shot3/MANIFEST.json`；
> 文档 [shot3/README.md](../film/shots/shot-03/README.md) / [film/shots/shot-03.md](../film/shots/shot-03.md)。
> **2K 版未做**；bar 契约（[film/BAR-CONTRACT-2026-11-21.md](../film/BAR-CONTRACT-2026-11-21.md)）
> 把 Shot 3 归为 inside mode：**不加 shell bar**。
>
> **2026-11-21 21:50 定**：D1 = **a：整段 shot3 2K 重出，起幅用 shot2 v0.0.2
> 2K 尾帧**；P1-1 = **保留**（桌面视觉锚点在 shot1，ghost 不视为问题）。首轮逐窗
> 审阅包 [shot3/WINDOW-REVIEW-2026-11-21.md](../film/shots/shot-03/WINDOW-REVIEW-2026-11-21.md)；
> 余下问题用问答卡收在 [shot3/DECISIONS-2026-11-21.md](../film/shots/shot-03/DECISIONS-2026-11-21.md)
> （**全部按推荐 a / 默认收口**）。**2K 重出在新对话做；本对话不渲染、不重出视频。**
>
> Shot 2 的审阅/2K 决定/结果已收口，详见
> [shot2/2K-RERECORD-2026-11-21.md](../film/shots/shot-02/2K-RERECORD-2026-11-21.md) 与上面
> §2026-11-21 17:30；不再占 NEXT。
>
> **2026-11-21 声音/接缝复核**：shot1 段 loudness 实测 -14.2 LUFS / TP -1.0 / LRA 2.9
> （base 是 -17.5 / 10.7 / -6.0）；成片 shot1→shot2 视频切点 19.4667（README 19.433），
> 19.455–19.475 有 ~20 ms 静音，A mix 里就有。详见
> [shot1/SOUND-SEAM-REVIEW-2026-11-21.md](../film/shots/shot-01/SOUND-SEAM-REVIEW-2026-11-21.md)。
> #40 的 loudness 口径和 A 的 shot1→shot2 接缝要一起修。

- **#40 音频管线**（新开）：shot base 只带 **silent + SFX + voice**，BGM 在成片用完整音乐
  按时间轴铺一次。理由：每段 base 的音频/视频长度不一致（shot1–4 差 68 ms、shot5 +30 ms），
  拼接必然在接缝处丢几十毫秒，音乐不可能连续；今天是发起人听出来的。
- 建议顺序：① shot5 / shot6 出 no-bgm base（SFX stem 都在）；② 成片改一条连续 BGM
  + SFX/voice 对齐；③ shot1–4 的 SFX/voice 分离；④ 再收 #9 镜头表 / #11 母版。
- **Shot 7 概念**（1:18.99–1:25.92，6.93 s，副歌后的 break：低音脉冲、留白多）——
  等 #40 的规矩立好再开工，避免又用带 BGM 的 base。
- 收工状态：film cut 1–6 = `work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4`
  （2369 帧 / 78.997 s，review cut，无二次 loudnorm）；shot6 base tag `shot6-v0.0.1`；
  shot5 base tag `shot5-v0.0.1`。今天的复盘见
  [journal/2026-11.md](../journal/2026-11.md) 末尾。

## Shot 6 v0.0.1（2026-11-20 定稿）

- 方向 **A《今天 / TODAY》**；观感 **v2**（舞台/live/ascii = c2，照片 = shot1–4 的
  `pose-01…06`）；顶栏 = shot5 的**真实 Omarchy shell bar**（右侧烘焙时钟重画）。
- 段 6 = 1:11.61–1:18.99，7.382 s；16 拍；13 记网格重拍 + 3 记 fill；
  78.4 之后人声和鼓都停，79.08 的重低音落在 shot7。
- base：`work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4`（4.8 MB，本地）；
  索引 `assets/shot6/MANIFEST.json` + `preview/` 720p + `contact/` 16 格。
- 代码 `tools/shot6/prototype_shot6.py --look v2` + `make_sfx.py`；
  旧版在 `work/shot6/archive/2026-11-20-v0.1-looks/`。
- 文档：[STORYBOARD-2026-11-20.md](../film/shots/shot-06/STORYBOARD-2026-11-20.md) /
  [CONCEPT-2026-11-20.md](../film/shots/shot-06/CONCEPT-2026-11-20.md) /
  [film/shots/shot-06.md](../film/shots/shot-06.md)。
- film cut 1–6：`work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4` +
  `elyms-shot1-6-720p-preview.mp4` + `work/film/stills/elyms-shot1-6-contact.jpg`；
  脚本 `tools/film/assemble_shot1_6.py`；shot5→6 是硬切（见 film README 已知）。

## 现在：Shot 5 v0.0.1 base（2026-11-20）

- 15.230 s / 456 帧（编码）/ 33 拍；seg1「拍」56.380–63.762，seg2「留」63.762–71.610。
- base：`work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4`（本地，8.21 MB）；
  720p：`work/shot5/preview/shot5-v0.0.1-720p-preview.mp4`；
  contact：`work/shot5/contact/shot5-contact.jpg`；索引 `assets/shot5/`。
- 收纳：`work/shot5/{base,preview,contact,stills,assets,sfx,analysis,archive,build}`；
  v0.3 全 mock 在 `archive/v0.3-composite/`，v1 真 foot 实验在
  `archive/v1-real-base/`。
- 策略：保留真实 Omarchy shell bar（26 px）；舞台/btop/nvim/主题卡/剪贴板/
  标注器回到合成版；0.30 走 `好呀` → 舞台 boot；branding 文字居中。
- 代码：`tools/shot5/prototype_shot5.py` + `make_sfx.py`；bar 素材
  `work/shot5/assets/real-shell-bar.png`。
- 文档：[CONCEPT-2026-11-20.md](../film/shots/shot-05/CONCEPT-2026-11-20.md) /
  [STORYBOARD-2026-11-20.md](../film/shots/shot-05/STORYBOARD-2026-11-20.md)；段卡
  [film/shots/shot-05.md](../film/shots/shot-05.md)。

## 现在：Shot 2 v0.0.1 定稿（2026-11-19）

- 6.93 s / 30 fps / 1920×1080 / 208 帧；0:19.45–0:26.38；tag `shot2-v0.0.1`。
- 两个 base：`shot2-first-contact-1080p-voice-bgm.mp4`（两段语音 + BGM）和
  `shot2-first-contact-1080p-bgm.mp4`（BGM-only，同画面）。
- 角色先清场右移，聊天框 2.48 s 成形，hello hello 2.95 s 锁字；3.36 s 问候语音，
  5.72 s 第二问。
- 索引：`assets/shot2/MANIFEST.json`（6 canonical 渲染 + 8 音频/素材），
  `python3 tools/shot2/make_index.py --check` 通过；接触表 + 720p 预览进 git。
- 预 v0.0.1 过程物：`work/shot2/archive/2026-11-19-pre-v0.0.1/`。
- 文档：[docs/film/shots/shot-02/README.md](../film/shots/shot-02/README.md)、[shot-02.md](../film/shots/shot-02.md)、
  [assets/shot2/README.md](../../assets/shot2/README.md)。
- **第二次取样结论**：没有改 `tools/shot1/seg2.py`，不触发 >20 行判据；**不抽**
  `pipeline.py`。shot1 实拍 host 与 shot2 离线管线各自保留。
- Shot 1 仍是 `shot1-full-1080p-bgm.mp4` / tag `shot1-v0.0.1`；
  [docs/film/shots/shot-01/README.md](../film/shots/shot-01/README.md)。

## 现在：Shot 3 v0.0.1 定稿（2026-11-19）

- 15.233 s / 30 fps / 1920×1080；A 0–10.0 + B 10.0–15.233；tag `shot3-v0.0.1`。
- base 22 MB 只在本机 `work/shot3/base/v0.0.1/`；仓内索引 `assets/shot3/MANIFEST.json` + 720p 预览 + 接触表。
- A：假关闭、六次 X、名字陷阱、Y 句；B：吃醋离开、KILLED 坍塌、红色 warning，交给 Shot 4。
- 文档：[docs/film/shots/shot-03/README.md](../film/shots/shot-03/README.md)、[shot3b.md](../film/shots/shot-03/shot3b.md)、[shot-03.md](../film/shots/shot-03.md)。
- 无独立执行票（直接交付）；下一段起按 #39 模式开票。

## 现在：Film 进度 cut 1–6（2026-11-20）

- shot1 + shot2 + shot3 + shot4(v0.0.4) + shot5(v0.0.1) + shot6(v0.0.1) 已接成
  **78.997 s / 1080p30 / 2369 帧** 的当前进度版：
  `work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4`（80.2 MB）。
- 720p：`work/film/renders/elyms-shot1-6-720p-preview.mp4`；contact：
  `work/film/stills/elyms-shot1-6-contact.jpg`；详细接点/命令/已知见
  [docs/film/README.md](../film/README.md)。
- 接点：19.433 / 26.367 / 41.600 / 46.800 / 54.400 / 56.367→56.380 /
  **71.600（shot5→6 硬切）**。
- shot5→6 在 71.600 硬切：shot5 停在照片墙，shot6 从同一块桌面 reset 到 14:47。
- **音频 2026-11-20 重做**：第一版拼接的 ffmpeg 输入下标错了（shot5 段放成 shot1 的音乐、
  shot6 段放成 shot5 的），现在 numpy 首尾相接 A→B→C，三段与 base 相关度 0.999–1.000。
  脚本：`tools/film/assemble_shot1_6.py`。

## 现在：Shot 4 v0.0.4 定稿（2026-11-20）

- 段 4 = 0:41.61–0:56.38，**14.770 s**（base 14.767 s / 443 帧）；
  130 BPM 下正好 8 小节 / 32 拍。
- **base**：`work/shot4/base/v0.0.3/shot4-v0.0.3-1080p-bgm.mp4`
  （20,711,969 bytes；sha256 `c383d5e4…96dc490`；1920×1080 / 30 fps /
  H.264 High CRF 16 / AAC 48 kHz stereo 320 kbps / **BGM 41.610–56.380**）。
- **preview**：`assets/shot4/preview/shot4-v0.0.3-720p-preview.mp4`；
  **contact**：`assets/shot4/contact/shot4-contact.jpg`（15 格）+
  **glitch 条带** `shot4-glitch-strip.jpg`；
  索引 `assets/shot4/MANIFEST.json` / `README.md`；tag **`shot4-v0.0.3`**。
- **拼接**：`tools/shot4/assemble_shot4_v3.py`——v0.0.1 rebase；seg1
  overload 5.20 + seg2 v3.3 7.59 + friendship B2 1.98；只在 seg1
  f145–f155（4.833–5.166 s）做全局像素/颗粒 glitch + 1–3 px shake；
  seg2 初始帧/平铺动画未改；seg2→B2 硬切。
- **v0.0.2**：CRT 版，已弃用；base 留在 `work/shot4/base/v0.0.2/`，tag
  保留；预览/CRT 条带在 `assets/shot4/archive/v0.0.2-crt/`。
- **v0.0.1**：上一版（无转场），base 留在 `work/shot4/base/v0.0.1/`，
  tag `shot4-v0.0.1`。
- **friendship B2**：从 seg2 尾帧 Elyms1 起，沿用 B 版窗口雨/台词；
  `我们做朋友吧！！！` / `一起玩，好不好？` / `你愿意吗？` / `好呀`；
  旧 B 已进 `work/shot4/archive/friendship-old-b/`，B2 在
  `work/shot4/friendship/b2/`。
- 完整清单/资产：[docs/film/shots/shot-04/README.md](../film/shots/shot-04/README.md)。
- 文档：[SEG1-NOTES](../film/shots/shot-04/SEG1-NOTES-2026-11-20.md) /
  [SEG2-NOTES](../film/shots/shot-04/SEG2-NOTES-2026-11-20.md) /
  [DECISIONS](../film/shots/shot-04/DECISIONS-2026-11-20.md) /
  [shot-04.md](../film/shots/shot-04.md)。
- 归档：`work/shot4/archive/`（旧 seg1 cover/patch/4.70、seg2 mock v0/v1、
  旧 B、A/C、mosaic、wallpaper mock、旧 stack、CRT v0.0.2；v0.0.1 base
  不归档，v0.0.2 CRT base 留在 `base/v0.0.2/`）。
- **下一步：Shot 5**（从 56.38 s 接；Shot 4 收工）。
- 历史：旧三段 2/3/3、旧 seg2 拼图、旧 seg3 壁纸 mock、旧 B/A/C 已淘汰；
  对应原型/变体/对照在 `work/shot4/archive/`（见 `archive/README.md`）。
- 代码：`prototype_seg1.py` / `prototype_seg2.py` /
  `prototype_friendship_b2.py` / `assemble_shot4_v3.py`（v0.0.3）+
  `assemble_shot4_v2.py`（v0.0.2 CRT，弃用）/ `assemble_shot4.py`（v0.0.1）。
- 概念稿：[docs/film/shots/shot-04/CONCEPT-2026-11-20.md](../film/shots/shot-04/CONCEPT-2026-11-20.md)
- 决策清单：[docs/film/shots/shot-04/DECISIONS-2026-11-20.md](../film/shots/shot-04/DECISIONS-2026-11-20.md)
- 段卡：[shot-04.md](../film/shots/shot-04.md)
- 灵感：[2026-11-20-001-shot-04-terminal-mosaic](../film/inspiration/2026-11-20-001-shot-04-terminal-mosaic.md) /
  [2026-11-20-002-shot-04-friendship-burst](../film/inspiration/2026-11-20-002-shot-04-friendship-burst.md)
- **已无阻塞**：Shot 4 v0.0.3 已定稿；CRT 已弃用，seg1 尾帧 glitch 已采用。
  下一步是 Shot 5 接法；真实终端内容、真 picker 录屏留作后续可选替换。
  全量清单：[docs/film/shots/shot-04/README.md](../film/shots/shot-04/README.md)。
- 可选、不阻塞：补 `你叫什么名字？` 的语音，按 Shot 2 的 5.72 s 位置加。
- 引擎侧契约 v3 不变；Shot 4 用不用角色 pane 由场景决定。
