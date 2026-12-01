# Shot 5 v0.0.2 · 2K 交付索引

Shot 5 **v0.0.2**（2560×1440 / 30 fps / **457 f / 15.2333 s** / BGM + SFX，无 voice）。
2K 母版**不进 git**（本地 `work/shot5/base/v0.0.2-2k/`）；仓里保留索引、720p 预览、
24 格 contact、6 张 2K stills。

| 文件 | 是什么 |
| --- | --- |
| MANIFEST.json | 母版路径/大小/sha256、preview/contact/stills、分段、bar、音频、决策 |
| preview/shot5-v0.0.2-720p-preview.mp4 | 15.2333 s / 1280×720 预览，BGM + SFX |
| contact/shot5-v0.0.2-contact.jpg | 24 格接触表（4×6），标签是「成片秒 / 源曲秒」 |
| stills/shot5-*.png | 6 张 2K 关键帧（0.60 / 5.70 / 8.60 / 9.50 / 10.20 / 13.60） |

- 母版本地路径：`work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4`
- 规格：2560×1440 / 30 fps / 457 f / 15.2333 s；H.264 High **level 5.1** / yuv420p；
  AAC 48 kHz stereo **320 kbps**
- BGM：源曲 **56.380–71.610 s**（0.88）+ SFX stem（0.85），`amix normalize=0` + limiter 0.95；
  实测与 v0.0.1 混音同量级（−14 LUFS 带）
- 验收：`tools/shot5/check_shot5_2k.py` → `work/shot5/base/v0.0.2-2k/verify.json`
- 逐窗审阅（本地）：`work/shot5/review-2k/`
- 代码：`tools/shot5/prototype_shot5.py` + `assemble_shot5_2k.py` + `check_shot5_2k.py`
- 文档：[docs/film/shots/shot-05/2K-RENDER-2026-11-22.md](../../../docs/film/shots/shot-05/2K-RENDER-2026-11-22.md)；
  施工单 [2K-BUILD](../../../docs/film/shots/shot-05/2K-BUILD-2026-11-22.md)；决策 [DECISIONS](../../../docs/film/shots/shot-05/DECISIONS-2026-11-22.md)

## 这一版相对 v0.0.1（1080p 审阅代理）

- **2560×1440 重排**：坐标 ×4/3、字号 native 2K（不是把 1080p 整帧拉大）；
  c2 单元 160×138 仍用 NEAREST，保留像素感。
- **顶栏**：shot1 的 **2560×33 原生** bar（`assets/bar/omarchy-shell-bar-2k-1.25x.png`），
  只 patch 掉烘焙的 `周六 21 11月 16:01` 字形框；日期/时钟重画成
  **`周六 21 11月 14:32`（0.30–10.17）→ `14:47`（10.17–末帧）**；
  咖啡杯与四个天气图标保留。旧 1920×26 条不再使用。
- **D1 取消结尾淡出**：457 f / 15.2333 s，末帧全亮，硬切 shot6。
- **D3** Elyms 像素 widget toast：533×139 @ (1907,93)，144×113 原生 sprite，
  13.40 淡入、13.60 光标点 toast。
- **D4** 屏保标题 `I LIKE ELYMS BTW` 64 px。
- **D5** photo wall 时间戳 `14:32:07`–`14:45:46`（`14:%02d:%02d`）。
- **D7** 剪贴板 3 张渐进（`shot_001/002/003` 于 1.85/2.77/3.45），无 `shot_004`。
- **D8** host cam `cam://elyms` / `cam 01 // 30fps` / `CAM 01` / `c02-02`，无 TAKE/frame。
- **D9** `shot_003` 卡面与标注图内带 `I look so bored`，OCR 框选实际存在的字。
- **Q6 / Q8 保持原样**：自拍只有她；背景 Elyms1 自带 UI 保留、不加 scrim。

## 分段（成片 t）

| 段 | 成片 t | 帧 | 内容 |
| --- | --- | --- | --- |
| 承接 | 0.000–0.300 | 0–8 | shot4 2K 尾帧 → 点 `好呀` → 收束 Elyms1 |
| seg1 拍 | 0.300–7.400 | 9–221 | 舞台 + 四摊位 + 3 张截图 + 抓拍 + 剪贴板 + 标注 + 保存 |
| seg2 留 | 7.400–10.167 | 222–304 | 钉墙 + transcode + 屏保 |
| 桌面 | 10.167–15.2333 | 305–456 | 照片墙 + live cam + 自拍 + widget + 结尾 |

## 旧版

- **v0.0.1 / 1920×1080**（审阅代理，冻结）：`work/shot5/base/v0.0.1/` +
  仓内 `assets/shot5/`（MANIFEST + 720p + contact）。
- v0.3 全 mock pane / v1 真实 foot 实拍：`work/shot5/archive/`（本地，已不采用）。
