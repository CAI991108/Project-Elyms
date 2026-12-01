# Shot 3 · 段 3

> **2026-11-30 clean start**：旧 commit/tag 已删；`assets/shot3` 只留 MANIFEST + contact，preview/stills 外置（[ASSETS-EXTERNAL](../../ASSETS-EXTERNAL.md)）。


> 段表事实来自 [010-film.md](../../spec/010-film.md)（2026-11-16 定稿）。段轴与场景画布见 [docs/film/shots/shot-03/](shot-03/README.md)（2026-11-21 v0.0.2 2K 定稿）。

> **2026-11-21 22:45 定稿**：Shot 3 **v0.0.2 / 2560×1440 / 457 f** 已出；
> v0.0.1 / 1920×1080 保留为旧 cut。bar 契约
> （[BAR-CONTRACT](../../film/BAR-CONTRACT-2026-11-21.md)）把 Shot 3 归为
> inside mode：**不加 shell bar**。执行票 #42。

| 事实 | 值 |
| --- | --- |
| index | 3 |
| t0 → t1 | 0:26.38 → 0:41.61 |
| dur | 15.23 s |
| 电平 | 0.86 |
| onset 密度 | 0.16 |
| 低频比 | 0.17 |
| 质心 | 2180 Hz |

## 段轴

> 2026-11-21 v0.0.2 2K 定稿；事实来源 [docs/film/shots/shot-03/README.md](shot-03/README.md)。

| 字段 | 值 |
| --- | --- |
| section | A 0:00–10.00 假关闭 / 六次 X / 名字陷阱 / Y 句；B 10.00–15.233 吃醋离开 / KILLED 坍塌 / 红色 warning |
| unit | shot0 角色帧 + tools/shot3/ 的 A/B 场景；A 10.0 s、B 5.2 s |
| hold / loop | 不循环；A 10.0 + B 5.2 = 15.2，base 15.233（尾部 0.033 s hold） |
| hyprland | 无实拍：离线 Pillow 逐帧合成（tools/shot3/ + ffmpeg）；2K 是 4/3 重排 |
| deliver | **v0.0.2**：`shot3-v0.0.2-1440p-silent.mp4` + `-sfx` + `-bgm-preview` — 2560×1440 / 30 fps / 457 f / 15.233 s / 无 bar |
| 旧 cut | `shot3-v0.0.1-1080p-bgm.mp4` — 1920×1080 / 30 fps / 457 f / BGM A+B（保留） |

## 场景画布

> 2026-11-19 定稿。完整逐拍见 [docs/film/shots/shot-03/README.md](shot-03/README.md) 与 [shot3b.md](shot-03/shot3b.md)。

**A 0:00–10.00。** 接 shot2 尾帧；假关闭：点红点只闪 not implemented；六次 X、名字陷阱、Y 句；角色保持 pose-05/pose-06-talk 的对话姿态，表情包像素重组。

**B 10.00–15.233。** 壁纸露出 Nanally；Elyms 吃醋离开，角色卡横撕、view 报 RENDER STOPPED；用户点红点后窗口 KILLED，36 条碎片 0.55 s 坍塌；壁纸 + 大号红色 WARNING // UNRESOLVED（36 px + `SUBJECT: NANALLY` 第二行），无光标，交给 Shot 4。

- 2K 版：A/B 同一走秒时钟（19:46:03 起）；B 第 0 帧 live（不复制 A 尾）；
  壁纸随 collapse 0.2 s crossfade；KILLED 标题独立 0.5 s。
- **shot4 2K 接缝**：`work/shot3/handoff-2k/` 29 帧 warning 连续帧
  （`t=5.2+i/30`）；shot4 2K 用同一 `scene_b.render_tail`，切点仍 41.61。

- 索引：[assets/shot3/v0.0.2-1440p/MANIFEST.json](../../../assets/shot3/v0.0.2-1440p/MANIFEST.json)；720p 预览与接触表在同目录。
- v0.0.2 base 只在本机：`work/shot3/base/v0.0.2/`；索引
  `assets/shot3/v0.0.2-1440p/MANIFEST.json`。
- v0.0.1 base 22 MB 也只在本机：`work/shot3/base/v0.0.1/`。

## 执行

- 票：**#42**（v0.0.2 2K）；v0.0.1 无独立执行票。
- 状态：executed（2026-11-21）。
- 代码：`tools/shot3/`；文档：`docs/film/shots/shot-03/`；确认单
  [2K-RERECORD-2026-11-21.md](shot-03/2K-RERECORD-2026-11-21.md)。
