# Shot 6 · 段 6

> **2026-11-30 clean start**：旧 commit/tag 已删；`assets/shot6` 只留 MANIFEST + contact，preview/stills 外置（[ASSETS-EXTERNAL](../../ASSETS-EXTERNAL.md)）。


> 段表事实来自 [010-film.md](../../spec/010-film.md)（2026-11-16 定稿）。段轴与场景画布由发起人定。
> **2026-11-22 出 2K v0.0.2**：2560×1440 / 222 f / 7.400 s；A《今天 / TODAY》+ 观感 v2
> （舞台/live/ascii = c2，照片 = shot1–4 的 `pose-01…06`）+ shot1 原生 2560×33 bar；
> base 在 `work/shot6/base/v0.0.2-2k/`（**无 BGM，只有 SFX，按 #40**），`shot6-v0.0.2`（2026-11-30 发布即验收）。
> 2K 施工单：[2K-RENDER-2026-11-22](shot-06/2K-RENDER-2026-11-22.md)。
> **2026-11-20 定稿 v0.0.1（历史）**：1080p / BGM+SFX，base 在
> `work/shot6/base/v0.0.1/`，tag **`shot6-v0.0.1`**；不覆盖。
> 概念：[docs/film/shots/shot-06/CONCEPT-2026-11-20.md](shot-06/CONCEPT-2026-11-20.md)；
> 逐拍 / 坐标 / 节点：[STORYBOARD-2026-11-20.md](shot-06/STORYBOARD-2026-11-20.md)。

| 事实 | 值 |
| --- | --- |
| index | 6 |
| t0 → t1 | 1:11.61 → 1:18.99 |
| dur | 7.38 s |
| 电平 | 0.94 |
| onset 密度 | 0.07 |
| 低频比 | 0.13 |
| 质心 | 2952 Hz |

## 段轴（v0.1，2026-11-20）

| 字段 | 值 |
| --- | --- |
| section | `hook`（B1 副歌一的最后 4 小节；发起人 2026-11-20 听后确认） |
| unit | `c02-pose-01-idle` / `-02-real` / `-04-real` / `-05-real` / `-06-idle` / `-07-idle` / `-08-idle`（`-09-idle` 备用）；舞台沿用 shot5 坐标 110,92–1010,940；窗口 mock 沿用 shot4/5 的 glass/chrome + 拍立得 |
| hold / loop | 16 拍逐拍落位（13 记网格重拍 + 3 记 fill）；第 13 拍最满；**78.16 起静止 0.83 s**（接触印相）到段尾 |
| hyprland | 右侧 dwindle 区 13 格（最小 170×179）+ 顶栏（钟/提醒/夜灯/DND/小部件）+ 底条 16 格；第 7 拍 `omarchy toggle nightlight`，第 10 拍 `SUPER+CTRL+SHIFT+R` 清提醒，第 12 拍 `SUPER+CTRL+ALT+,` 静音通知 |
| deliver | 接 shot5 最后一帧（**硬切**，去掉预览 0.2 s 淡出）→ 14:47→23:59 一天赛跑 → 快门 → 4×4 接触印相 → **硬切 shot7**（79.08 的重低音在 shot7 前两帧） |

## 场景画布（v0.1，2026-11-20）

**一句话**：第 0 帧接 shot5 的桌面；14:47 → 23:59，**同一块屏不切**，每拍在右侧
dwindle 区落下「今天的一个瞬间」；顶栏时钟跟着跳、18:27 整屏变暖；到 `No plans`
把提醒清空，她的小 live cam 住进那个格；最后三记 fill：变暗 → 停钟 → 快门，
整块画布收成一张 **4×4 接触印相**，停 0.83 s **硬切**。

- **形态**：onset 密度只有 0.07，但**每拍都有一记底鼓**——所以是「每拍加一个东西，
  加到满，然后停」，不是跟着鼓点抖。13 记网格重拍 = 13 个节点；3 记 fill = 3 个收尾手势。
- **四句**：71.66 / 73.55 / 75.70 / 77.47；`No plans`（75.70）清提醒，`Oh stay`（77.47）
  进三个手势。
- **收尾**：78.40 之后人声和鼓都没了，78.5–79.05 近乎空白，79.08 的重低音在 shot7 里；
  shot6 **切在空白里**——不是淡出，是屏住呼吸。
- **和 shot5 的关系**：同一张 Elyms1、同一套玻璃窗/拍立得/顶栏/c2 pose；变的是
  「时间第一次开始动」：钟每拍跳一次、18:27 整屏变暖、最后变暗。
- **13 个节点**：still here / fastfetch / 20:30 提醒 / cliamp / 两张拍立得 / nvim 的
  `no plans` / 夜灯 / 三张通知 / btop + cmatrix / 清提醒（虚线空格）/ 她的 live cam 住进去 /
  ASCII 的她 / cava + 静音 / 三张拍立得。

## 交付 v0.0.2（2026-11-22，2K，当前）

| 文件 | 内容 |
| --- | --- |
| `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4` | **画面 base**：2560×1440 / 222 f / 7.400 s / 无声（本地） |
| `work/shot6/sfx/shot6-sfx.wav` | **SFX stem**（7.400 s）；原 `…-sfx.mp4` 合版已于 2026-11-30 删除 |
| `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4` | 无声母版 |
| `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-bgm-preview.mp4` | BGM+SFX 预览（只作参考） |
| `assets/shot6/v0.0.2-1440p/preview/shot6-v0.0.2-720p-preview.mp4` | 720p 预览（进 git） |
| `assets/shot6/v0.0.2-1440p/contact/shot6-v0.0.2-contact.jpg` | 16 格 2K contact（进 git） |
| `assets/shot6/v0.0.2-1440p/stills/` | 6 张 2560×1440 关键帧（进 git） |
| `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-sheet.png` | 片内接触印相（f215） |

- 索引：`work/shot6/base/v0.0.2-2k/manifest.json` + `assets/shot6/MANIFEST.json`；
  验收：`work/shot6/base/v0.0.2-2k/verify.json`。
- 代码：`tools/shot6/prototype_shot6.py --pass1 --2k`；打包：`tools/shot6/assemble_shot6_2k.py`。
- 成片（film cut 1–6 v0.0.2 2K）：`work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4`
  （79.000 s / 2370 帧）；shot5→6 在 **71.600 s**（shot6 f0 = shot5 2K f456 + 3 帧擦除）。
- **tag**：`shot6-v0.0.2`（2026-11-30 发布即验收）。

## 交付 v0.0.1（2026-11-20，1080p，历史冻结）

| 文件 | 内容 |
| --- | --- |
| `work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4` | 旧 base：1080p / 222 f / BGM+SFX（4.8 MB，本地） |
| `work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-silent.mp4` | 旧无声母版 |
| `assets/shot6/preview/` | 旧 720p 预览（**2026-11-30 已删**；见 tag `shot6-v0.0.1`） |
| `assets/shot6/contact/shot6-contact.jpg` | 旧 16 格 contact（历史） |

- tag `shot6-v0.0.1`；旧 film cut 1–6：`work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4`
  （78.997 s / 2369 帧）。
- 旧版（v0.1 合成 bar / v1 全 c2 / v3 混用）→
  `work/shot6/archive/2026-11-20-v0.1-looks/`。

- 代码：`tools/shot6/prototype_shot6.py`；SFX：`tools/shot6/make_sfx.py`。
- 定稿内容：13 拍累积 → `No plans` 清提醒 + 虚线格里的 live cam → 三记 fill
  （变暗 / 停钟 / 快门）→ 4×4 接触印相（第 16 格留空）。
- 顶栏 = shot5 实拍 `real-shell-bar.png`（右侧烘焙时钟用虚化切片盖掉后重画）；
  live cam 按拍轮换 c2（close→real→side→wand→close）；照片 = shot1–4。

## 灵感索引

- [2026-11-20-004-shot-06-one-day-one-screen · 第六段：一张桌面，一天赛跑——13 拍 13 个今天的瞬间，最后收成一张接触印相](../inspiration/2026-11-20-004-shot-06-one-day-one-screen.md) — 全段 71.61–78.99 · distilled

## 审阅

- 逐窗审阅包（2026-11-22）：[docs/film/shots/shot-06/WINDOW-REVIEW-2026-11-22.md](shot-06/WINDOW-REVIEW-2026-11-22.md)
  —— 6 幕 / 13 节点 / 33 个区域；套件在 `work/shot6/review/`（本地）；
  生成器 `tools/shot6/make_window_review.py`。首轮 P0/P1/P2 与 Q1–Q10 都在这页。
- **Q1–Q10 全部落码**；final candidate：
  `work/shot6/preview-v002/shot6-v0.0.2-candidate-1080p-bgm-sfx.mp4`
  （1080p / 222 f / 7.400 s）；33 窗审阅完成。
- **2K 已出**：`docs/film/shots/shot-06/2K-RENDER-2026-11-22.md`；shot6 2K base 无 BGM（#40），
  成片 shot1–6 2K 已合成并用于 2026-11-23 发布；tag `film-v0.0.2`。
- 制作交接：[HANDOFF-2026-11-22.md](shot-06/HANDOFF-2026-11-22.md)。

## 执行

- 执行票：等发起人看完 v0.1 预览再开；画面方向已定，票上只放「成片化」的改动清单
  （shot5 尾帧对接、真 bar / 真录屏、pose hold、最终混音）。
- 音频验证物（本机 `work/shot6/analysis/`）：`analyze6.py` / `beat.json` / `song-mono-22k.wav`。
- 资产：`assets/bundles/shot0-2026-11-13`（契约 v3，19 单元）
