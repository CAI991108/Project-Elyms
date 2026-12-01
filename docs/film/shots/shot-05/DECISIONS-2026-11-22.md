# Shot 5 决策记录（2026-11-22）

> 状态：**v0.0.2 2K 母版已出（2026-11-22）** →
> [2K-RENDER-2026-11-22.md](2K-RENDER-2026-11-22.md)；1080p v0.0.1 冻结、不替换。
> 基线仍是 `work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4`（**2026-11-30 已删**）；
> D1–D9 的 2K 落点见 [2K 施工单](2K-BUILD-2026-11-22.md) 与结果页，v0.0.1 未被覆盖。
>
> 审阅包：[WINDOW-REVIEW-2026-11-22.md](WINDOW-REVIEW-2026-11-22.md)。
> 本页只记已经拍板的事；Q6/Q8 已明确**保持原样**，不再是待定项。

---

## 0. 先确认：shot5 的正确时间

**用 shot1 的最新 2K 实拍 bar（`assets/bar/omarchy-shell-bar-2k-1.25x.png`），
日期是 `周六 21 11月`；shot5 的故事时间是 `14:32 → 14:47`。**

- 不是旧 1080p bar 的 `周五 20 11月 20:25`；
- 也不是 shot1 bar 里烘焙的 `16:01`；
- 0.30–10.17：`周六 21 11月 14:32`；
- 10.17–15.23：`周六 21 11月 14:47`；
- **shot6 最后也要重做**；当前 shot6 还是 `周五 20 11月 14:47`，这次不动它。
  等 shot6 按最新 2K 素材重做后，两段统一到 `周六 21 11月`。在那之前，
  shot5→shot6 的日期不一致是**已知临时状态**，不是 shot5 要回退的理由。

> 1080p 审阅代理：把 2560×33 的 2K bar 按 0.75× 下采样到 1920×26；
> 2K 母版直接用 2560×33 原生，不再用旧的 1920×26 实拍条。

---

## 1. 已定（D1–D9）

| # | 项 | 决定 | 落点 |
| --- | --- | --- | --- |
| **D1** | 结尾淡出 | **取消**。shot6 第 0 帧是同一张 Elyms1 + 照片墙 + 14:47 的延续，硬切读作「同一天继续」；淡出黑反而像章节结束。最后一个可播帧保持全亮。 | `frame()` 删掉 `t > 15.02` 的淡出块；下次 master 457 f / 15.23 s |
| **D2** | 真实顶栏 | **用 shot1 最新 2K bar**（2560×33），patch 掉烘焙的 `周六 21 11月 16:01`，写故事时间 **14:32 → 14:47**；日期固定 **`周六 21 11月`**。1080p 代理 0.75× 下采样；2K 母版原生。 | `build_bar_base()` + `draw_topbar()`；源 `assets/bar/omarchy-shell-bar-2k-1.25x.png` |
| **D3** | Elyms 小组件 | 用发起人截图的 chibi，裁掉字幕/B 站 UI，做成 **96×76 / 32 色**像素 sprite；放进 **400×104** toast。**13.40** 淡入，**13.60** 光标 (1780,145) 点击；13.55–13.75 白 outline，13.60–13.95 心形脉冲。 | `WIDGET` / `load_widget()` / `elyms_widget_toast()`；资产 `work/shot5/assets/elyms-widget/`（本地） |
| **D4** | 屏保文字 | `I USE ELYMS BTW` → **`I LIKE ELYMS BTW`**。 | `screensaver()` |
| **D5** | photo wall 时间戳 | 修掉 `14:3%d:%02d` 拼接 bug；`kept-01` 14:32:07 → `kept-14` 14:45:46。 | `make_collage()` |
| **D6** | P0 淡出/长度 | **关闭**。取消淡出后不需要补黑帧；v0.0.2 master 按 15.23 s / 457 f 出。 | 与 D1 同一处 |
| **D7** | Q2 剪贴板 | **B：3 张，渐进出现**。`shot_001` 1.85 / `shot_002` 2.77 / `shot_003` 3.45 才进 stall；`> bored` 3.45 后出现；删掉从未拍过的 `shot_004`。 | `stall_clip()`；与 filmstrip 的 `SHOTS 03` 一致 |
| **D8** | Q3 host cam | **A：`cam://elyms`**，左上 `cam 01 // 30fps`，底左 `CAM 01` / 底右 `c02-02`；去掉 `TAKE`/`frame`。 | `stage(..., cam=True, title="cam://elyms")` |
| **D9** | Q4 OCR | **A：让截图本身含这行字**。`shot_003` 的卡面/标注图底面都带 `I look so bored`；OCR 选择框选的是这行实际存在的字，不再选标注层自己画的字。 | `photo_card(osd=...)` + `annotation()` |

> **Q6（自拍只有 Elyms）**：发起人确认**保持原样**，只有她一个人是对的；
> 文案是歌词，不要改。**Q8（背景 Elyms1 自带 UI）**：**不用管**，保持原样。
> 这两条不再列为待定项，也不做代码改动。

> **D3 资产说明**：截图来源是发起人提供的 B 站视频帧
> `screenshot-2026-11-21_13-47-11-chromium.png`；裁剪框 `(620,220,1980,1290)`，
> 去掉底部字幕、B 站水印和播放器 UI。`work/shot5/assets/elyms-widget/README.md`
> 记了 source / license / public 三项事实；公开口径由发起人负责。
> 资产只在本地 `work/`，不进 git；代码缺失时 toast 退回纯文字，不阻塞重建。

---

## 2. 小项（按默认做，不阻塞）

| # | 问题 | 默认 |
| --- | --- | --- |
| q1 | toast 文案 `she kept the photo` | 保留（Q6 不改，文案只是歌词） |
| q2 | selfie 12.35 硬切，`k` 未用 | 先保留硬切；白闪已经遮住 |
| q3 | widget toast 400×104 / 13.40 / 光标 (1780,145) | 按 D3；觉得大/小再调 |
| q4 | 顶栏日期 | `周六 21 11月`（D2；不是周五 20，也不是 16:01） |

---

## 3. 本轮改了什么

| 文件 | 改动 |
| --- | --- |
| `tools/shot5/prototype_shot5.py` | ① `frame()` 删淡出；② `build_bar_base()` 改读 2K bar + 周六日期；③ `draw_topbar()` 14:32/14:47；④ `WIDGET` / `elyms_widget_toast()`；⑤ `I LIKE ELYMS BTW`；⑥ `make_collage()` 时间戳；⑦ `stall_clip()` 3 张渐进；⑧ `stage(cam=True)`；⑨ `photo_card(osd=...)` + annotation OCR 选择框 |
| `work/shot5/assets/elyms-widget/` | 截图 crop、96/72/144 px sprite、README（本地） |
| `work/shot5/preview-v002/` | 0.60 / 1.90 / 2.90 / 3.60 / 4.50 / 5.70 / 7.45 / 8.60 / 9.50 / 10.20 / 13.60 / 15.16 still + widget-click.gif + changes-contact.png（本地） |
| `docs/film/shots/shot-05/WINDOW-REVIEW-2026-11-22.md` | 头部 / P0-P1 状态 / Q2-Q4 处理记录 |
| `docs/film/shots/shot-05/DECISIONS-2026-11-22.md` | 本页 |

### 验证

- `work/shot2/.venv/bin/python -m py_compile tools/shot5/prototype_shot5.py` 通过。
- 预览 still 用更新后的 `Renderer.frame(t)` 直接渲染；**没有重出整条 base**。
- v0.0.1 base / review kit 未被覆盖；`work/shot5/base/v0.0.1` 已于 2026-11-30 删除（git 历史 / tag 仍可查）。

---

## 4. 下一步

1. **按 2K 重排 shot5**：所有坐标/字号按 4/3 归一，bar 用 2560×33 原生；
   1080p 只作为审阅代理，不再作为交付 master。
   施工单：[2K-BUILD-2026-11-22.md](2K-BUILD-2026-11-22.md)；执行票 **#44**。
2. 出 **v0.0.2 2K master** 后重跑逐窗套件；B–F 的 1080p 审阅已收口到
   P2 口味项（字号、密度、小窗、keycap 位置、transcode 首帧等），不阻塞出片。
3. **shot6 按最新 2K 素材重做**，统一到 `周六 21 11月 14:47`；
   在 shot6 重做前，shot5→shot6 的日期差异是已知临时状态。
