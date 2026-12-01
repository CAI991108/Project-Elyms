# docs/shot3 —— Shot 3 v0.0.2 2K

**当前定稿：v0.0.2 / 2560×1440 / 30 fps / 15.233333 s。**
v0.0.1（1920×1080）保留为旧 cut，不覆盖。

## 定稿 base v0.0.2

| 项 | 值 |
| --- | --- |
| 时长 / 帧数 | **15.233333 s / 457 帧** |
| 分辨率 | **2560×1440 / 16:9 / 30 fps** |
| 画面 | H.264 High / CRF 16 / yuv420p / **level 5.1** |
| 画面 base | `work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4`（32,280,371 B / `8847b69f…d564`） |
| 声音 base | `...-1440p-sfx.mp4`（**silent + SFX，无 BGM**，按 #40；32,362,999 B / `58820f81…f89e`） |
| BGM preview | `...-1440p-bgm-preview.mp4`（只做审阅；32,912,927 B / `368a12e4…972a`） |
| 720p | `...-1440p-720p-preview.mp4`（6,496,096 B / `12fef73e…8a10`） |
| 索引 | `assets/shot3/v0.0.2-1440p/MANIFEST.json`（contact 683,879 B / `3e736008…fbcc`） |
| 审阅包 | `work/shot3/review-2k/`（2K 逐窗；本地，不进 git） |
| tag | **`shot3-v0.0.2`** |

- A 0–10.0：假关闭、六次 X、名字陷阱、Y 句。
- B 10.0–15.233：吃醋离开、KILLED 坍塌、红色 warning clue。
- **起幅**：shot2 v0.0.2 的最后一帧（2560×1440，无 bar），第 0 帧逐像素复制；
  0.18 s 溶进 live。时钟从 **19:46:03** 连续走秒到 19:46:18；标题/侧栏/消息
  统一 `19:46`，不再出现 `19:47`。
- **A/B 接缝**：B 第 0 帧改成 live（不再复制 A 尾帧）；A299→B0 的 MAE 约 0.36，
  和普通帧步进同量级；457 帧仍由 A 300 + B 156 + 尾 hold 1 组成。
- **warning**：正文 36 px（2K 约 48）、右半第二行
  `SUBJECT: NANALLY · STATUS: UNRESOLVED` 11 px（2K 约 15）、条 1480×150；
  强 red tint / scanline；13.35 起、14.15 锁、尾段保持。
- **shot4 2K 的接缝资产**：`work/shot3/handoff-2k/` —— 29 帧 warning 连续帧
  （`t = 5.2 + i/30`，2560×1440），shot4 2K 开场直接消费；不重跑 1080p v0.0.5。
  共享渲染器是 `scene_b.render_tail(t)`；shot3 尾与 shot4 头用同一个全局时钟。

## 本轮落地的内容（B1–B11 / P1 / P2）

| 项 | 落地 |
| --- | --- |
| B1 时钟 | `19:46:03 + t` 走秒；标题/侧栏/消息 19:46 |
| B2 继承 | hello `0.8 s` / `00:00.7 / 00:00.8` / `replay` / `read`；greeting `00:03`；badge 0；`♥ first` 泡内 |
| B3 offline | view `RENDER STOPPED`；title `● OFFLINE`；status `DISCONNECTED · — · TLS 1.3` |
| B4 KILLED | tooltip `close`；标题独立于 body，KILLED 停 0.5 s 后淡出 |
| B5 warning | 36 px + 右半第二行 + 更强 red tint/scanline |
| B6 壁纸 | collapse 0.35 起 0.2 s crossfade，不再硬切 |
| B7 composer | caret x394 / text x400；删 thread 的重复 waiting |
| B8 `♥ first` | 泡内、全程可见 |
| B9 Q | 4.15 出现、5.05 锁；glitch 4.62 结束 |
| B10 贴纸 | 裁掉 `5G` 状态栏/白边，只留角色；200×200 设计（2K 267） |
| B11 B 消息 | scroll 0.50–0.70；0.70–1.70 逐字；1.70–1.85 停留 |
| P1-10 | sidebar `online` x 300，不再裁字 |
| P2-1 / P2-2 | 删标题 `~`；badge 0 |
| P2-5 | **`FOOT // 160×90`**：为保 0.18 s 起幅逐像素连续，没有加 `cells`（见“已知”） |
| P2-8 | fake close 回色加 ease，不再 2.77 硬切 |
| P2-12 | 删 `ELYMS is waiting for you...` |

## 2K 渲染

- `tools/shot3/profile.py`：1080p / 1440p 两套；`S=4/3`，设计坐标仍是 1920×1080，
  `tui.Canvas(scale=S)` 统一放大；直接像素操作逐处乘 S。
- `tools/shot3/render_master.py`：457 帧单条 master；`--still/--stills/--video/
  --preview/--handoff`。
- `tools/shot3/render.py` / `render_b.py`：A/B 分段 still（不是 master）。
- 旧 1080p 复现：`SHOT3_PROFILE=1080p`；v0.0.1 base 不再覆盖。

## v0.0.1 旧 cut（保留）

| 项 | 值 |
| --- | --- |
| 文件 | `work/shot3/base/v0.0.1/shot3-v0.0.1-1080p-bgm.mp4` |
| 规格 | 1920×1080 / 30 fps / 457 帧 / 15.233 s / BGM |
| tag | `shot3-v0.0.1` |
| 索引 | `assets/shot3/v0.0.2-1440p/MANIFEST.json` + `preview/` + `contact/`（旧顶层索引已删） |

当前 film cut（1080p）仍用 v0.0.1；shot3 v0.0.2 是 4/3 重排，降到 1080p
不等于旧版，**不要硬塞进当前 cut**，等 #11 的 2K 母版。

## 目录

```text
tools/shot3/
  profile.py               1080p / 1440p 两套 profile
  scene.py render.py       A（10.0 s）
  scene_b.py render_b.py   B（5.2 s）
  render_master.py         v0.0.2 457 帧 master + 2K handoff
  characters.py palette.py tui.py hello.py paths.py
  make_audio.py            silent / SFX / BGM preview
  make_index.py            assets/shot3/v0.0.2-1440p
  make_window_review.py    2K 逐窗审阅包生成器
docs/film/shots/shot-03/
  README.md                本文件
  shot3b.md                B 的逐拍/机制细节
  2K-RERECORD-2026-11-21.md 开工前确认单 + 接缝方案 + 决定
  WINDOW-REVIEW-2026-11-21.md 首轮 1080p 审阅包
  DECISIONS-2026-11-21.md  2K 重出的问答卡（已收口）
work/shot3/
  base/v0.0.1/             旧 1080p base
  base/v0.0.2/             v0.0.2 silent / sfx / bgm-preview / 720p
  handoff-2k/              29 帧 warning 连续帧 + manifest
  renders/ A/B 分段素材
  stills-2k/               2K stills + contact
  audio/                   A/B BGM / SFX / mix
  assets/                  wallpaper / sticker / omarchy avatar
  review-2k/               2K 逐窗审阅包（本地，不进 git）
```

## 音频口径

- base 不带 BGM：`-1440p-sfx.mp4` = 画面 + A/B SFX stem；BGM preview 只做审阅。
- BGM 源区间：A `26.383–36.383`，B `36.383–41.583`；尾 0.033 s hold。
- 成片按 #40 用一条连续 BGM 铺一次；shot3→shot4 的 27 ms BGM 空隙在母版里补。

## 已知 / 余量

- **P2-5**：为保起幅逐像素连续，`FOOT // 160×90` 没有加 `cells`；如果要加，
  必须同时改 shot2 2K 尾帧，否则 0.18 s 溶接会 ghost。
- **P1-1**：桌面底图仍是 shot2 尾帧模糊，玻璃后仍有 `hello hello` ghost；
  发起人已定保留（桌面视觉锚点在 shot1）。
- **shot4 2K**：由发起人稍后另做；用 `handoff-2k/` 的 29 帧 + 同一
  `render_tail` 模块。1080p cut 的旧接缝不在本轮修。
- **全片 2K 母版**：等 #11；shot3 v0.0.2 暂不进 1080p cut。
- 素材许可 / 公开风险按宪章 §6 由发起人负责；这里只记录资产事实。
