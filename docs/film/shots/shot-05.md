# Shot 5 · 段 5

> **2026-11-30 clean start**：旧 commit/tag 已删；`assets/shot5` 只留 MANIFEST + contact，preview/stills 外置（[ASSETS-EXTERNAL](../../ASSETS-EXTERNAL.md)）。


> 段表事实来自 [010-film.md](../../spec/010-film.md)（2026-11-16 定稿）。段轴与场景画布由发起人定。
> **2026-11-20 草稿**：四句歌词 / 两段场景的时间拆分与《街角演出 / 截图日记》推荐概念见
> [docs/film/shots/shot-05/CONCEPT-2026-11-20.md](shot-05/CONCEPT-2026-11-20.md)；可拍版（c2 pose 分配、
> 舞台坐标、逐拍、预览）见 [docs/film/shots/shot-05/STORYBOARD-2026-11-20.md](shot-05/STORYBOARD-2026-11-20.md)。
> 本文只放段轴与画布短版，等发起人看完预览后再收敛。

| 事实 | 值 |
| --- | --- |
| index | 5 |
| t0 → t1 | 0:56.38 → 1:11.61 |
| dur | 15.23 s |
| 电平 | 0.94 |
| onset 密度 | 0.09 |
| 低频比 | 0.12 |
| 质心 | 2862 Hz |

## 段轴（草稿 2026-11-20）

| 字段 | 值 |
| --- | --- |
| section | `chorus`（B1 副歌一；待发起人听后确认） |
| unit | `c02-pose-01-idle`（开场）/ `-04-real`（摆拍/自拍）/ `-05-real`（把戏）/ `-02-real`（快门冻结 + **seg2 live cam 全程**）/ `-08-idle`（抓拍）/ `-07-idle`（气鼓鼓）/ `-06-idle`（近景/顶栏）/ `-09-idle`（照片墙/自拍备选）；窗口 mock 沿用 shot4 的 glass/chrome 语法 |
| hold / loop | 四句各 8 拍；seg1 56.380–63.762（222 帧，7.400 s @30fps）/ seg2 63.762–71.610（235 帧，7.833 s @30fps）；第四句后 1 拍尾，段尾 0.46 s hold |
| hyprland | 先 mock「桌面夜市」：窗口摊位 + 顶栏灯串 + 拍立得卡片；真 Omasnap / 剪贴板 / 屏保录屏后补 |
| deliver | 接 shot4 最后一帧（friendship 窗口雨）→ 点 `好呀` + 窗口收束 → 全亮 Elyms1 桌面 → 拍/留两段 → Elyms1 + 照片墙 + 真实 shell bar；硬切 shot6 |

## 场景画布（草稿 2026-11-20）

> 完整逐拍、歌词对齐、manual/本机改动清单见
> [docs/film/shots/shot-05/CONCEPT-2026-11-20.md](shot-05/CONCEPT-2026-11-20.md)。

**seg1 56.380–63.762（7.382 s / 16 拍 / 222 帧）「拍」。** 接 shot4 最后一帧
（friendship 窗口雨）；0–0.3 s 点 `[ 好呀 ]`、窗口向按钮收束，露出 shot4 刚换好的
Elyms1 壁纸；舞台/玻璃摊位在壁纸上亮起。Elyms 把 Omarchy 功能当街角把戏表演；
用户拿截图当相机拍她。
7 张主题卡当第一摊，btop/nvim 当第二摊；第三张抓拍到她 `c02-pose-08-idle` 的 3/4 侧、
半睁眼（短段用 `c02-pose-02-real` 做半帧 glitch），她扑向镜头说「别发那张！我看起来好无聊」；
用户打开剪贴板历史（`Super+Ctrl+V`）、在标注器里画她、用 OCR 抽出 `I look so bored`；
最后点「保存」而不是「删除」。

**seg2 63.762–71.610（7.848 s / 17 拍 / 235 帧）「留」。** 坏照片被钉在桌面；
`omarchy transcode ascii` 把她变成字符；ASCII 设为屏保（招牌从 `I USE ARCH BTW`
改成 `I USE ELYMS BTW`）；照片墙叠在 Elyms1 壁纸上。
seg2 左侧 live cam 全程 `c02-pose-02-real` 讲话。顶栏是真实 Omarchy shell bar；
v0.0.1 不再加 Elyms 小部件，照片墙保持 v0.3 密度。
她小声说「……嗯，我也喜欢有你在这里」；最后一张「我们」的自拍，hold 1 拍，硬切 shot6。

- 四句切点：56.380 / 60.070 / 63.762 / 67.455 / 71.147；尾巴 71.147–71.610。
- seg1/seg2 切点：**63.762（帧 222）**；若贴气口可后移 4 帧到 63.90（不推荐第一版）。
- **v0.0.1 base（当前）**：`work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4`；
  720p `work/shot5/preview/shot5-v0.0.1-720p-preview.mp4`；contact
  `work/shot5/contact/shot5-contact.jpg`；索引 `assets/shot5/`（preview + contact + MANIFEST）。
- 验证物（本机 `work/`）：`work/shot5/analysis/shot5-lines-mix.mp3`、`shot5-vocal.png`；
  `work/shot5/stills/shot5-*.png`；`work/shot5/preview/shot5-preview.gif`。
- 已接进 film cut 1–5：`work/film/renders/elyms-shot1-5-1080p-voice-bgm.mp4`
  （71.618 s；接缝 56.367→56.380，0.06 s acrossfade 补 AAC priming）。

## 灵感索引

- [2026-11-20-003-shot-05-omarchy-playdate · 第五段：街角演出 / 截图日记——和用户一起逛 Omarchy](../inspiration/2026-11-20-003-shot-05-omarchy-playdate.md) — 全段 56.38–71.61 · distilled

## 执行

- 执行票：**#44（2K 重排，已关闭 / delivered）**；v0 预览已出（c2 pose / 720p + BGM / GIF / contact）。
- **2026-11-22 首轮逐窗审阅**：[docs/film/shots/shot-05/WINDOW-REVIEW-2026-11-22.md](shot-05/WINDOW-REVIEW-2026-11-22.md)
  （3 场景 / 12 状态 / 35 区域含 6 过渡；1 P0 + 8 P1 + 13 P2；
  套件 `work/shot5/review/`，生成器 `tools/shot5/make_window_review.py`）。
  **P0 = 结尾淡出没做完（456 f / 15.200 s 视频，末帧 15.1667 vs 音频 15.23 s）**；
  待发起人按 §6 的 A–F 批过、填 §7 表并定 Q1–Q8。
- **2026-11-22 决策 pass 1（v0.0.2 candidate，D1–D9）**：
  [docs/film/shots/shot-05/DECISIONS-2026-11-22.md](shot-05/DECISIONS-2026-11-22.md)。
  已定：取消结尾淡出 / 顶栏换 shot1 最新 2K bar，正确时间
  **`周六 21 11月 14:32 → 14:47`** / Elyms 像素 widget toast /
  屏保 `I LIKE ELYMS BTW` / photo wall 时间戳修复 / 剪贴板 3 张渐进 /
  host cam `cam://elyms` / OCR 截图内带字；**Q6/Q8 保持原样**。
  v0.0.1 base 未覆盖，候选预览在 `work/shot5/preview-v002/`。
- **2026-11-22 v0.0.2 2K 母版**：`work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4`
  （2560×1440 / 30 fps / **457 f / 15.233333 s**；H.264 High L5.1 / AAC 48k stereo 320k；
  13,589,867 B / sha256 `b024fe99…10dd44`）。D1–D9 全部落地；
  top bar = shot1 原生 **2560×33**，`周六 21 11月 14:32 → 14:47`（切点 f305）；
  无淡出；host cam 880×576 `cam://elyms`；OCR 选截图里真实存在的字。
  索引 [assets/shot5/v0.0.2-1440p/](../../../assets/shot5/v0.0.2-1440p/)；验收
  `tools/shot5/check_shot5_2k.py`（全 PASS，报告 `verify.json`）；
  2K 逐窗套件 `work/shot5/review-2k/`；结果页
  [2K-RENDER-2026-11-22.md](shot-05/2K-RENDER-2026-11-22.md)。
  `shot5-v0.0.2`（2026-11-30 发布即验收）；施工单 [2K-BUILD](shot-05/2K-BUILD-2026-11-22.md)、执行票 #44。
  **shot6 之后也要按 2K 素材重做（统一到 `周六 21 11月 14:47`）。**
- 可拍版：[docs/film/shots/shot-05/STORYBOARD-2026-11-20.md](shot-05/STORYBOARD-2026-11-20.md)。
- 概念稿：[docs/film/shots/shot-05/CONCEPT-2026-11-20.md](shot-05/CONCEPT-2026-11-20.md)。
- 原始灵感：[2026-11-20-003-shot-05-omarchy-playdate](../inspiration/2026-11-20-003-shot-05-omarchy-playdate.md)。
- 资产：`assets/bundles/shot0-2026-11-13`（契约 v3，19 单元）；shot4 的窗口/壁纸代码可复用。
