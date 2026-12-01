# docs/shot3 —— 聊天→桌面的 5.2 s 交接（v4）

**当前状态（2026-11-19，第四版）**：Shot 3B = 0:36.38–0:41.58，5.2 s / 30 fps /
1920×1080。起点是 shot3 v4 尾帧。Elyms 因壁纸上的 **Nanally** 吃醋，发
`等等，你桌面上别的女人是谁？`，切 **pose-01-talk**；角色卡撕成条带、view 报
`RENDER STOPPED`；用户点红点后窗口**被 kill**（`KILLED / process terminated`），
0.55 s 内 36 条横排碎片坍塌；壁纸露出时光标同步消失；随后桌面中央炸出**大号红色
warning**（`⚠ ELYMS DIAGNOSTIC` / `WARNING // UNRESOLVED`），红字 36 px（2K 约 48）、右半第二行 `SUBJECT: NANALLY · STATUS: UNRESOLVED` 11 px、红框、
红 glow、红色扫描线、整屏红色 tint、轻微抖动，作为 shot4 的 clue。

**音效规则（本版硬性）**：只保留**角色离开**的音效（1.85 s）；**窗口坍塌/关闭完全
静音**，没有 click/thud/boom，没有 warning beep，也没有逐字 tick。BGM 继续。**没有
voice。**

> 时间账：前段 0.00–1.85；角色离开 1.85–2.60；点击 2.85；kill+坍塌 2.85–3.40；
> 红色 warning 3.35–5.20（4.15 后保持）。壁纸尾段 2.85–5.20 = 1.7 s；shot3 全长
> 15.233；10.0 + 5.2 = 15.2，接 shot4 留 0.03 s 组装余量；BGM 36.383–41.58。壁纸
> 来自 Omarchy 当前壁纸，本地副本 `work/shot3/assets/wallpaper-nanally.jpeg`。

## 逐拍

| t | 画面 |
| --- | --- |
| 0.00–0.45 | shot3 v4 尾帧：pose-06、Y 句、表情包 |
| 0.45–0.60 | 新消息 typing；切 **pose-01-talk** |
| 0.60–1.60 | `等等，你桌面上别的女人是谁？` 逐字锁（1.0 s） |
| 1.60–1.85 | 停留读句 |
| 1.85–2.60 | 卡 18 条横撕；view `ELYMS OFFLINE` / `● STOPPED` / `RENDER STOPPED` / `signal lost`；**角色离开音效** |
| 2.60–2.85 | 光标到红点；tooltip `not implemented` |
| 2.85 | 点击；标题 `closing…` → **`KILLED` / `process terminated`**；光标 2.90 消失；**全程静音** |
| 2.85–3.40 | 36 条横排碎片 0.55 s 坍塌；壁纸露出；**无音效** |
| 3.35–3.55 | 桌面中央炸出**大号红色 warning**：红框 + 红 glow + 红色扫描线 + 整屏红 tint + 抖动 |
| 3.50–4.15 | `⚠ 等等，你桌面上别的女人是谁？` 红色 36 px（2K 约 48）逐字锁；`⚠ ELYMS DIAGNOSTIC`、`WARNING // UNRESOLVED` |
| 4.15–5.20 | 保持：Nanally 壁纸 + 红色 warning + 无光标；交给 shot4（2K 由 `handoff-2k/` 29 帧交给 shot4） |

## 机制

- **音效**：只有角色离开的 glitch/power-down/static/whoosh；窗口 kill/坍塌、红色
  warning、逐字显示全部无声；BGM 铺底。
- **角色离开**：卡面 18 条横撕 + 位移/透明；view 报 `RENDER STOPPED`、`signal lost`、
  `● STOPPED`、`render stopped`；2.60 后 view 空。
- **窗口 kill**：标题 `KILLED / process terminated`，36 条横排碎片 0.55 s 坍塌；光标
  2.90 消失，和壁纸露出同步。
- **红色 warning clue**：1480×130 的大警告框；红色 header `⚠ ELYMS DIAGNOSTIC`，
  右上 `WARNING // UNRESOLVED`；警告句 36 px（2K 约 48）红字 + 第二行；红框、红 glow、红色扫描线、整屏
  red tint、warning 抖动/闪烁；整个桌面被 Elyms 的怒气影响，作为 shot4 的强 clue。
- **壁纸**：Omarchy 当前壁纸（Nanally）；2.85 关窗后露出；尾段 1.7 s。


## 2K v0.0.2 追加（2026-11-21）

- B 第 0 帧改成 **live**（不再复制 A 尾）；A299→B0 的 MAE 约 0.36。
- 标题/状态/view 同一走秒时钟（19:46:03 起）；OFFLINE 时 title `● OFFLINE`、
  status `DISCONNECTED · — · TLS 1.3`。
- KILLED 标题独立于 body，停 0.5 s 后淡出；壁纸随 collapse 0.2 s crossfade。
- warning 36 px + 第二行 + 更强 red tint；尾部用 `render_tail(t)` 出 29 帧
  2K handoff，shot4 2K 直接接。

## shot4 的首帧

- 5.2 s 最后一帧：Nanally 壁纸 + 大号红色 warning + 无光标；没有 c02。
- shot4 可以从这张桌面开始：c02 的 Elyms 出现 / warning 展开成终端或日志；壁纸上的
  Nanally 是第一个调查目标。首个 c02 pose 还没定。

## 已知开口

- 5.2 与 shot4 之间 0.03 s 余量；要精确到 41.61 可拉到 5.23 s（157 帧）。
- warning 的红字 36 px（2K 约 48）、框 1480×150；还可以再大/再抖，或加整屏倾斜。
- 整屏 red tint/scanline 的强度可调。
- 壁纸是否做 Catppuccin 调色待定。
- c02 首帧 / shot4 开场还没设计。
