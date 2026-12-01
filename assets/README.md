# assets —— 媒体资产根目录

大文件不进 git（宪章附则 A）。2026-11-30 clean start 起，
**bundles / BGM / previews / stills 全部外置**，取回见 [docs/ASSETS-EXTERNAL.md](../docs/ASSETS-EXTERNAL.md)。
本目录只留索引、接触表、参考图与 bar 条。

## 子目录（2026-11-30 clean start）

| 目录 | 放什么 | 体积 |
| --- | --- | --- |
| `shot0/` | **shot0 pose 索引** —— 19 个 `manifest.json` + README（像素 / contact / preview 在外置） | 约 0.2 MB |
| `shot1/` | v0.0.2 的 `MANIFEST` + contact + `phone-dial/u3` + `refs/` | 约 2.7 MB |
| `shot2/` | v0.0.2 的 `MANIFEST` + contact | 约 0.4 MB |
| `shot3/` | v0.0.2 的 `MANIFEST` + contact | 约 0.7 MB |
| `shot4/` | v0.0.5 的 `MANIFEST` + contact | 约 0.5 MB |
| `shot5/` | v0.0.2 的 `MANIFEST` + contact | 约 0.9 MB |
| `shot6/` | v0.0.2 的 `MANIFEST` + contact + 跨版本 `MANIFEST.json` | 约 1.6 MB |
| `audio/` | 来源记录 / `info.json`；**MP3 外置** | 1 KB |
| `bar/` | 真实 Omarchy shell bar 条（1.25× / 2560×33） | 80 KB |
| `raw/` | 母版视频与切段（本地原件，不可再生） | 不进 git |

> **2026-11-30 clean start**：旧 commit / 19 个 tag 已由 orphan 重写移除；
> `bundles/`、`audio/*.mp3`、各段 `preview/` / `stills/`、`shot0` 的 contact / preview
> 不再在 git。旧版文件在 `assets-full` / `shot0-bundle` 外置包；issue 里的旧 hash 只是文字。

链路：Windows `raw/clips/`（母版）→ `shot0/`（切段 + 合成）→
外置 `shot0-bundle-2026-11-13.tar.gz`（L1 契约单元）→ Arch；shot1–6 的渲染由
`tools/shotN/` 在本机产出，`work/` 留最终片 / 定稿 base，`shotN/` 留索引。
成片另配外置 BGM 与 [010-film](../docs/spec/010-film.md) 的八拍网格。

各 README 分工：[shot0](shot0/README.md) 记 19 单元与重建命令；
[shot1](shot1/README.md)–[shot6](shot6/README.md) 记各段当前索引；
[audio](audio/README.md) 记来源与转码；本文记 `raw/` 的来源与三类判定；
外置资产见 [docs/ASSETS-EXTERNAL.md](../docs/ASSETS-EXTERNAL.md)。

> ⚠️ **`raw/` 现在两台机都没有副本**（2026-12-01 Windows 清空重拉时删除，见
> [ENVIRONMENT-WINDOWS.md](../docs/ENVIRONMENT-WINDOWS.md) §4.1）。`shot0/` 的
> `rgb/` `rgba/` 像素是 git 忽略的本地派生件，也一起没了；重建要么从外置
> `shot0-bundle` 取，要么按 `manifest.json` 记的源 clip 重新拿到 `raw/clips/`，
> 再跑 `tools/shot0/synth_buffer.py`。
> 在 Arch 上重建 shot0/shot1/shot2 的束，靠的是外置 `shot0-bundle` 与
> `tools/shot0/derive_keyed_preview.py`，不需要 `raw/`。

> 2026-11-13 之前进 git 的 13 个量化束（chatbox 与 clip-01…06 的不透明 / 透明键两版）
> 已退出 git，落在 `work/retired/bundles/`（可重建）；2026-11-30 起 bundle 也不再进 git。

## raw/ —— 原始素材（仅本地，已被 git 忽略）

用途：抠像、分图层、重绘管线的输入。这里的文件是**只读原件**：

- 母版（`bilibili/` 与将来的 `self/`）不裁切、不转码、不覆盖；派生结果另建目录（如 `assets/derived/`）。
- 例外：`clips/` 放**处理中的切段**（2026-11-11 发起人指定落在 `raw/` 下）。它派生自母版、同样不进 git，见下。
- 重新下载时跳过已有条目，绝不覆盖已核验的原件。

### 布局

```text
assets/raw/
├─ bilibili/
│  ├─ BV1PWxT6cE4E_p1 - 《异环》特别剧情短片丨X+Y=10KB世界 p01 【中】….mp4
│  ├─ BV1PWxT6cE4E_p1 - ….info.json     # yt-dlp 元数据：来源、标题、分P
│  ├─ BV1PWxT6cE4E - ….info.json        # 多P合集级元数据（可选，本批已清理）
│  └─ …
├─ clips/                               # 处理中的切段：派生，非母版
│  └─ BV1PWxT6cE4E_p1/
│     ├─ 01_00m28s-00m37s.mp4 …
│     ├─ contact-sheet.jpg              # 3×2 画面索引
│     └─ MANIFEST.md                    # 切法、时长/帧数/sha256、切点距离
├─ MANIFEST.md                          # 本地清单：时长、分辨率、大小、sha256
├─ MANIFEST.json                        # 同上，机器可读；完整校验和
└─ .download-archive.txt                # yt-dlp 断点/去重记录
```

当前批次：9 个投稿、12 个文件（官方 PV 保留中配 / 日配；英配、韩配已清理），
1080p H.264 + AAC，约 1.0 GB。B 站匿名只给到 1080P；大会员高码率 / 4K
需要在补下时自行提供 cookies。

2026-11-09 01:44 补入 2 篇剧情解析 / 建模吐槽（B 类）；其中 `BV1zZ4q6GEDi`
已在本批，按「已有则跳过、绝不覆盖」未重下。

文件名规则：`<BV号>_p<N> - <标题>.mp4`。分P视频一个文件一P，语言版本靠标题里的
`【中】/【日】/【英】/【韩】` 区分；本批只保留 `【中】` 与 `【日】`。

### 三类来源（2026-11-09 定）

本目录同时装三种性质完全不同的东西，**不分开记就没法用**。判定靠 `MANIFEST` 的「上传者」字段：

| 类 | 判定 | 例 | 能做什么 | `public` |
| --- | --- | --- | --- | --- |
| **A 官方宣发** | 上传者 = 官方号（异环） | 角色 PV、剧情短片 | 只作 L3 参照与内部研究；**不裁进片子** | **false** |
| **B 第三方二创 / 解析** | 上传者 ≠ 官方号 | 吐槽、剧情解析、混剪 | 只看，不作素材：叠了 UP 主与官方两层权利 | **false** |
| **C 自录实机** | 自己录，放 `assets/raw/self/` | 角色界面、待机、战斗 | 050-spec「实机录屏可用」唯一覆盖的一类 | 逐条判 |

字段约定：`MANIFEST.json` 每条带 `sourceClass: "A" | "B" | "C"`；12 条已按上传者补齐
（A 4 / B 8，2026-11-09），`MANIFEST.md` 同步列出「类」列。

**A 类不要截帧当参照板**：那不属于「实机录屏」，是「官方视频的帧」，性质与官方立绘同级。

> **2026-11-10 发起人授权（例外）**：官方素材可直接进片子，权限由发起人负责与异环官方沟通。因此 `assets/bundles/chatbox-2026-11-10` 的两个单元标 `public: true`（`license` 仍 `unlicensed`，书面许可待补）。其余 A / B 类素材仍按上表处理。

### clips/ —— 处理中的切段（2026-11-11 起）

把一段母版按时间戳切出来给处理管线（抽帧、抠像、分层、重绘）用。它**不是母版**，
也不替代母版：

- 一批一目录：`clips/<BV号>_p<N>/`；文件 `<序号>_<起>m<秒>s-<起>m<秒>s.mp4`，序号即批次内的顺序。
- 编码 `libx264 -crf 14 -preset slow`（视觉接近无损，抠像不吃二压噪点），音频 AAC 192k，
  保持原分辨率与原帧率（24000/1001 不改成 24）。
- 切点按帧号定，不按秒凑：请求时间落在上一镜、转场或单帧闪格里就往后挪到本镜首帧，尾部同理
  （首批 6 段最多挪 0.45 s）。文件名仍写请求区间，实际起止按帧号记在批次 `MANIFEST.md`。
- 出片前用 `ffprobe -count_frames` 对一遍帧数，和 `MANIFEST.md` 里记的期望值逐段对齐。
- 每批配 `contact-sheet.jpg`（每段取中点帧），扫一眼就知道切到了什么。
- 许可、`public` 沿用母版那条台账；本目录本身仍不进 git。

### 补下 / 重下

```powershell
yt-dlp --download-archive assets/raw/.download-archive.txt `
  --write-info-json --continue `
  --merge-output-format mp4 `
  -f "bv*[height<=1080][vcodec^=avc1]+ba/b[height<=1080]" `
  -o "assets/raw/bilibili/%(id)s - %(title).120B.%(ext)s" `
  "https://www.bilibili.com/video/<BV号>/"
```

`--download-archive` 会跳过已完成的条目；`--continue` 续传 `.part`。
注意：删了文件不会自动删归档记录；要重下被删的条目，先删
`.download-archive.txt` 里对应行，否则会被当成「已完成」跳过。

### 边界

- 区域整体不进 git：`git status` 不应出现 `assets/raw/` 下的任何文件。
- 素材可能含第三方版权，按宪章 §6 只作内部研究与 L3 参照；公开分发前单独确认范围。
- 来源、许可、能否商用按 `docs/spec/050-assets.md` 的台账字段登记；本目录的
  `MANIFEST.md` / `MANIFEST.json` 只保证「文件 ↔ 来源 URL ↔ 校验和」可追溯。
