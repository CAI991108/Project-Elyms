# Shot 3 2K 重出：开工决定（2026-11-21，已收口）

> **状态：全部按推荐 a / 默认收口；没有待答卡。** 本对话只落决定；
> 2K 重出已在 2026-11-21 22:45 由 #42 执行完成，结果见
> [README.md](README.md) 与 `assets/shot3/v0.0.2-1440p/MANIFEST.json`。
>
> 依据：[WINDOW-REVIEW-2026-11-21.md](WINDOW-REVIEW-2026-11-21.md) 的首轮逐窗
> 审阅包。原问答卡的选项见 commit `fe5d390`；本文是收口后的执行口径。

---

## 1. 最终决定

| # | 项 | 决定 | 2K 落地要点 |
| --- | --- | --- | --- |
| **D1** | 2K / 起幅 | **整段 shot3 2K 重出；起幅用 shot2 v0.0.2 2K 尾帧** | 26.383 接缝按 2K 重做；1080p v0.0.1 保留为旧 cut / 归档，不覆盖 |
| **A1** | 2K 版式 | **4/3 等比重排，2560×1440 铺满** | 1080p 坐标 ×4/3；字号/裁切原生 2K 重排，不放大 1080p |
| **A2** | 音频交付面 | **base = silent（无 voice）；BGM + SFX 出 preview** | `-silent.mp4` + `-bgm-preview.mp4`；BGM/SFX 按 #40 在成片铺 |
| **B1** | 时钟 | **一个走秒时钟：起 `19:46:04`，结束约 `19:46:19`**；消息统一 `19:46` | 状态栏 `19:46:04 + t` 走秒；标题/侧栏 `19:46`；不要再出现 `19:47` |
| **B2** | 继承 shot2 三条消息 | **移植 shot2 v0.0.2 的值** | hello `0.8 s` / `00:00.7 / 00:00.8` / `replay`；greeting `00:03`；badge `0`；`♥ first` 泡内；`read` 从 0 可见 |
| **B3** | B 的离线状态 | **区分两层**：view `RENDER STOPPED`；title `● OFFLINE`；status `CONNECTED · — · TLS 1.3` | 11.85 起；窗口仍活到 12.85，红点仍可点 |
| **B4** | 红点语义 + KILLED | **B tooltip 改 `close`，点击即隐藏；`KILLED` 标题独立于 body，停 0.5 s** | 12.85 click；12.95 KILLED；12.95–13.45 标题保持；body 仍 12.85–13.40 坍塌；warning 13.35 不受影响 |
| **B5** | warning 力度 | **正文 36 px；右半第二行 11 px；强 red tint / scanline**；第二行 `SUBJECT: NANALLY · STATUS: UNRESOLVED` | 条保持 1480×130（放不下再 +20 高）；红框/glow/扫描线加强；整屏 tint 加强 |
| **B6** | 壁纸硬切 | **壁纸随 collapse 淡入**：collapse 0.35 起、0.2 s crossfade | 不再 12.85 硬切；窗口碎到约 35% 时开始换底 |
| **B7** | COMPOSER | **修 caret；保留 `waiting for you…`；删 thread 的重复 waiting** | placeholder text x=400、caret x=394；thread 的 `ELYMS is waiting for you...` 删除 |
| **B8** | `♥ first` | **泡内、全程可见** | 按 shot2 v0.0.2 的相对位置放进 greeting 泡内；不再 1.9–3.4 弹入/消失 |
| **B9** | Q 在 glitch 里 | **Q 4.15 出现、5.05 锁** | 时钟/标题不跟 `Q_AT` 绑定；4.62 glitch 结束后有约 0.43 s 干净可读 |
| **B10** | 表情包资产 | **裁掉 `5G` 状态栏 / 白边，只留角色贴纸** | 200×200 内裁；不换新素材；保留像素重组 6.05–6.35 |
| **B11** | B MESSAGE 滚动 | **scroll 0.50–0.70；0.70 起逐字；1.70 锁；1.70–1.85 停留 0.15 s** | 11.70 锁；11.85 撕卡；不再出现 10.60 泡还在 fold 下 |

### 低风险默认（已采纳）

| 项 | 决定 |
| --- | --- |
| P1-10 `online` 裁切 | status x 314→300 |
| P2-1 标题 `~` | 删 |
| P2-2 死数字 | badge 2→0；`v0.0.1` / `aether 4.32` / `2 members` 保留 |
| P2-3 sidebar 下半空 | 保留 |
| P2-4 status 8 px | 保留（2K 约 10.7 px） |
| P2-5 view 小件 | `FOOT // 160×90 cells`；idle 波形压平；`you` 头像保留 |
| P2-7 A/B 2 帧 hold | 去掉 B 第 0 帧的复制，直接起 live |
| P2-8 fake close 硬切回色 | 加 2–3 帧 ease/glitch |
| P2-11 尾帧 0.033 s hold | 保留 |
| P2-12 重复 waiting | 跟 B7 一起删 |

---

## 2. 2K 开工规格

| 项 | 值 |
| --- | --- |
| 画布 | **2560×1440 / 16:9 / 30 fps** |
| 时长 / 帧数 | **15.233 s / 457 帧**（A 300 + B 156 + 尾 hold 1） |
| 倍率 | 4/3；1080p 坐标 ×4/3；字号/行高/裁切原生 2K |
| bar | **无**（inside mode，按 BAR-CONTRACT） |
| 起幅 | shot2 v0.0.2 尾帧，第 0 帧逐像素复制；0.18 s 溶进 live |
| 版本 | 建议 `shot3-v0.0.2-1440p-*`；v0.0.1 留档 |
| 音频 | silent base + BGM/SFX preview（A2） |

**起幅文件**：新对话里从
`work/shot2/renders/shot2-first-contact-1440p-silent.mp4` 抽最后一帧，落到
`work/shot3/base/shot2-last-2k.png`；不要再用 1080p 的
`work/shot3/base/shot2-last.png` 作为 live 的 plate。

**几何**：`BOX (8,8,1912,1072)` ×4/3 → 约 `(11,11,2549,1429)`；所有窗口
（`VIEW` / `THREAD_VIEW` / `COMPOSER` / `WARNING` 等）按同一倍率重排。不要
把 1080p 帧拉大后用。

---

## 3. 按窗口的修改清单

> 这是给 2K 重出的执行单；窗口编号与
> [WINDOW-REVIEW §3](WINDOW-REVIEW-2026-11-21.md#3-窗口清单17-个内容区域--3-个过渡)
> 一致。

| # | 窗口 | 2K 版要做什么 |
| --- | --- | --- |
| 01 | CHAR | 4/3；pose 时间（1.75 / 2.80 / 3.95 / 5.30 / 7.50）不变；撕卡/坍塌不变 |
| 02 | TITLE | 时钟 B1；`~` 删；B tooltip 改 `close`；KILLED 独立停 0.5 s |
| 03 | SIDEBAR | 时钟 B1；`online` x→300；badge 0；版本/成员数保持 |
| 04 | THREAD HEAD | 内容不变；4/3 |
| 05 | HELLO | B2：0.8 s / 00:00.7 / 00:00.8 / replay；read 从 0 可见 |
| 06 | GREETING | B2：`00:03`；`seen` 保留 |
| 07 | NAME | B8：`♥ first` 泡内全程可见；B7：删 `ELYMS is waiting for you...` |
| 08 | X GROUP | 内容不变；4/3 |
| 09 | Q | B9：4.15 出现、5.05 锁；X 蓝字覆盖保留 |
| 10 | STICKER | B10：裁 `5G`/白边；像素重组 6.05–6.35 保留 |
| 11 | Y | 内容不变；4/3 |
| 12 | COMPOSER | B7：caret x394/text x400；placeholder `waiting for you…` |
| 13 | VIEW | B3：`OFFLINE` / `RENDER STOPPED` / `signal lost`；`160×90 cells`；idle 波形压平 |
| 14 | STATUS | B1 走秒；B3 `CONNECTED · — · TLS 1.3` |
| 15 | B MESSAGE | B11：scroll 0.50–0.70；0.70–1.70 逐字；1.70 锁 |
| 16 | WALLPAPER | B6：collapse 0.35 起 0.2 s crossfade；不再硬切 |
| 17 | WARNING | B5：36 px + 第二行 + 强 tint；14.15 后保持 |
| T1 | CURSOR | 路径/点击/12.90 消失不变；4/3 |
| T2 | PANEL TEAR | 18 条横撕不变；4/3 |
| T3 | WINDOW COLLAPSE | 36 条不变；标题独立于 body（B4） |

---

## 4. 新对话开工顺序

1. 读本文 + [WINDOW-REVIEW](WINDOW-REVIEW-2026-11-21.md) §0.5；
2. 抽 shot2 v0.0.2 2K 尾帧，建 `shot2-last-2k.png`；第 0 帧逐像素复制；
3. 把 `scene.py` / `scene_b.py` 按 2560×1440 / 4/3 重排（不要拉大 1080p）；
4. 按 §3 的逐窗清单改内容；低风险默认按 §1；
5. 音频按 A2 出 silent + BGM/SFX preview；
6. 出 457 帧 / 2560×1440 / 30 fps；先出 720p preview 自检；
7. 2K 版 `make_window_review.py` 需要**新的 `WINDOWS` 表**（1080p 坐标不能直接
   复用），跑 `review-2k-v2`，和本包并排看；
8. 收口后再决定 film cut 是否切 2K（#11 / #40）。

---

## 5. 本次对话不做

- 不改 `scene.py` / `scene_b.py`；
- 不渲染、不重出 457 帧；
- 不更新 `work/shot3/base/v0.0.1/`；
- 不动 film cut（1080p v0.0.1 仍是当前 cut）。
