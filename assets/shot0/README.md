# shot0 —— Shot 0 的 pose 索引（19 个单元）

> **2026-11-30 clean start**：本目录只留 19 个 `manifest.json` + 本 README。
> `rgb/`、`rgba/`、`contact-sheet.jpg`、`preview.mp4` 与像素都在外置
> `assets-full-2026-11-30.tar.gz` / Windows 本机，不在 git；取回见
> [docs/ASSETS-EXTERNAL.md](../../docs/ASSETS-EXTERNAL.md)。

> 2026-11-13 从 `work/shot0/raw/` 迁到这里。**这里是成果，不是中间物**；`work/` 只留过程（`syn/` `probe/` `test/`）。
> 生成工具：[tools/shot0/](../../tools/shot0/)（`cut_pose.py` 真实段 / `synth_buffer.py` idle·talk·boil）。
> 逐 pose 的分析卡在 [docs/handoff/](../../docs/handoff/)；产出规则在 [2026-11-12-shot0-pose-rules.md](../../docs/handoff/2026-11-12-shot0-pose-rules.md)。

## 1. 目录约定

一个单元 = 一个目录：

```text
assets/shot0/<slug>/
├─ manifest.json           # 切点 / 模式 / 画幅 / 种子 / 脏帧表 / 逐文件 sha256 + rollup
└─ README.md
# rgb/ / rgba/ / contact-sheet.jpg / preview.mp4 在外置包或 Windows，不在 git
```

- `rgb/` 与 `rgba/` **同一批像素**，只有 alpha 通道不同。
- 统一参数：30 fps 帧复制（不插值）、`--seam 4` 锁死接缝（末帧与首帧逐字节相同）。
- **透明口径**：契约 v2 没有 alpha；按 [060 §2.2](../../docs/spec/060-playback-format.md) 已决由契约 v3 声明 `transparency`。v3 落地前 `rgba/` 只当剪影来源，不烤进 PPM。

## 2. 两个镜头，五个画幅

| 镜头 | 单元 | 画幅（窗口） | 比例 | 原生像素 |
| --- | --- | --- | --- | --- |
| clip 01（聊天窗） | `pose-01` … `pose-06-talk`（11 个） | `420×472 @1005,265` | 0.890 | 198,240 |
| clip 02（Y-SPEAK 直播窗） | `c02-pose-01/02/04/05`（4 个） | `680×584 @560,130` | 1.164 | 397,120 |
| 同上 | `c02-pose-06/07`（2 个） | `460×556 @740,150` | 0.827 | 255,760 |
| 同上 | `c02-pose-08` | `640×574 @700,170` | 1.115 | 367,360 |
| 同上 | `c02-pose-09` | `852×576 @700,170` | 1.479 | 490,752 |

**画幅不统一是刻意的**（规则第 6 条 2026-11-13 改）：「完整保留人物的剪裁」——上到呆毛尖、下到外衣下摆，按段取窗口。同一机位共用窗口，不同机位各自取；切成不同尺寸在剪辑里就成了推镜。

### 2.1 折成契约 cell 时的高度（1 cell = 1 列 × 2 像素）

按「cell 宽 160、保持比例、高度取偶」算：

| 画幅 | cell 宽 160 时 | cell 高 | L1 带宽（≤160×90） |
| --- | --- | --- | --- |
| 420×472 | 160×180 px | 90 | **刚好压线** |
| 680×584 | 160×138 px | 69 | 余 21 |
| 460×556 | 160×194 px | **97** | **超 7（8%）** |
| 640×574 | 160×144 px | 72 | 余 18 |
| 852×576 | 160×108 px | 54 | 余 36 |

**只有 `c02-pose-06/07` 那一组（460×556）放不进 160×90** —— 要守自家带宽口径就得把 cell 宽收到 **148**（148×178 px = 148×89 cell，人物小 7.5%）。

> **注意**：`160×90` 是**内容侧的带宽口径**（[060 §6](../../docs/spec/060-playback-format.md)「L1 动画 ≤160×90 cell」），**不是契约限制**。
> 契约只要求 `width == grid.cols`、`height == grid.rows × 2`，grid 没有上限（schema 只要 ≥1）。
> 一个 bundle 里可以同时有 160×90 / 160×69 / 160×97 几个不同 grid —— 已实测通过引擎检查器。
> 转契约用 [tools/shot0/to_bundle.py](../../tools/shot0/to_bundle.py)（旧的 `import_pose.py` 写死 160×180，会把非 0.889 的比例压扁，已弃用）。

## 3. 单元清单（19 个 / 1,783 帧 / rgb 623.4 MB + rgba 669.9 MB + sidecar 11.5 MB）

### clip 01 —— 11 个单元（1,212 帧）

| slug | 模式 | 帧 | 播放 | rgb | rgba | rollup |
| --- | --- | --- | --- | --- | --- | --- |
| `pose-01` | 真实段 | 44 | 1.467 s | 13.34 MB | 14.28 MB | `62d23959…` |
| `pose-01-idle` | idle | 90 | 3.00 s | 27.14 MB | 29.03 MB | `aa392a88…` |
| `pose-01-talk` | talk | 180 | 6.00 s | 54.23 MB | 58.02 MB | `0ca9ab1f…` |
| `pose-02-idle` | idle | 90 | 3.00 s | 26.09 MB | 27.93 MB | `3d7d2c2e…` |
| `pose-03-idle` | idle | 90 | 3.00 s | 25.29 MB | 26.93 MB | `23622c71…` |
| `pose-04-idle` | idle | 90 | 3.00 s | 26.46 MB | 28.37 MB | `aab71fa1…` |
| `pose-04-talk` | talk | 180 | 6.00 s | 52.94 MB | 56.77 MB | `9affc1c6…` |
| `pose-05-idle` | idle | 90 | 3.00 s | 25.72 MB | 27.61 MB | `04b31751…` |
| `pose-05-boil` | **煮线** | 88 | 2.93 s | 25.85 MB | 27.83 MB | `6ef1c894…` |
| `pose-06-idle` | idle | 90 | 3.00 s | 27.05 MB | 28.95 MB | `1ac58f5f…` |
| `pose-06-talk` | talk | 180 | 6.00 s | 54.13 MB | 57.93 MB | `64af1278…` |

六个 pose 的 idle 全齐；talk 只有 01 / 04 / 06；煮线只有 05。

### clip 02 —— 8 个单元（571 帧）

| slug | 模式 | 帧 | 播放 | 窗口 | rgb | rgba | rollup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c02-pose-01-idle` | idle | 90 | 3.00 s | 680×584 | 45.79 MB | 49.40 MB | `e91fb67e…` |
| `c02-pose-02-real` | 真实段 | 23 | 0.767 s | 680×584 | 11.83 MB | 12.76 MB | `d20914ff…` |
| `c02-pose-04-real` | 真实段 | 70 | 2.333 s | 680×584 | 36.01 MB | 38.84 MB | `98267f49…` |
| `c02-pose-05-real` | 真实段 | 28 | 0.933 s | 680×584 | 13.94 MB | 15.07 MB | `e908b19a…` |
| `c02-pose-06-idle` | idle | 90 | 3.00 s | 460×556 | 28.49 MB | 30.62 MB | `b7858d00…` |
| `c02-pose-07-idle` | idle | 90 | 3.00 s | 460×556 | 28.14 MB | 30.28 MB | `20e0daa7…` |
| `c02-pose-08-idle` | idle | 90 | 3.00 s | 640×574 | 42.01 MB | 45.35 MB | `f6c0d717…` |
| `c02-pose-09-idle` | idle | 90 | 3.00 s | 852×576 | 58.98 MB | 63.90 MB | `643a8e1f…` |

- 这支素材的**上限就是 7 段**：`c02-pose-03` 出了又删（与 01 视觉重复）。
- **08 / 09 都留**（发起人 2026-11-13 定）：08 切手、画面干净；09 右手 + 小头像面板完整，代价是面板与定住的桌面光标。
- 掩膜：点位网纹背景下 `fit` 失效，全部走 `bright`（阈值 110）。

## 4. git 怎么处理

**像素默认不进 git**（`.gitignore` 里挡 `assets/shot0/**/rgb/` 与 `assets/shot0/**/rgba/`）。
进 git 的是**索引**：19 份 `manifest.json` + 接触表 + 预览 mp4，共 60 个文件 / 11.5 MB —— 足以校验「原件是哪一批、逐帧 sha256 对不对」。

**跨机给 Arch 用的是另一份东西**：契约 v3 bundle（cell 宽 160，19 单元合计 **139.59 MB**），不是这里的原件。

```powershell
python tools/shot0/to_bundle.py --unit assets/shot0/<slug> [--unit ...] `
    --cell-width 160 --colors 32 --out assets/bundles/shot0-2026-11-13 --public null
python C:\Users\jim_c\Downloads\Project\ElymsPrism\tools\check_bundle.py assets\bundles\shot0-2026-11-13
```

要改成「原件进 git」有两条路，见清点文档 §8：
- **LFS**：删掉那两行 `.gitignore`，`.gitattributes` 加 `assets/shot0/**/rgb/*.png filter=lfs`，`git lfs install`（Arch 那台也要）。
- **普通 git**：rgb 623.4 MB 直接进库，`.git` 从 16.6 MB 涨到约 640 MB，**永久留在历史里**。

## 5. 重建

每张卡（`docs/handoff/2026-11-12-shot0-*.md` 与 `2026-11-13-shot0-*.md`）都带完整命令，`--out` 已经指向 `assets/shot0/<slug>`。

需要 `assets/raw/clips/BV1PWxT6cE4E_p1/01_00m28s-00m37s.mp4`（clip 01）与 `02_01m46s-01m57s.mp4`（clip 02）+ ffmpeg；这两支母版**不在 git 里**（宪章附则 A），**2026-12-01 起两台机都没有副本** —— 重建前先按 `BV1PWxT6cE4E` 重新下载。

## 6. 已知边界

- 19 个单元里 **5 个是同一个正面站姿**（c02 01/02/04/06/07）—— 素材上限，不是漏做。
- **没有眨眼**：idle 的「活」只有墨线微颤 + 3 个脏帧（06 的脏帧落 y 450–550）。
- **alpha 是硬边二值**，没有发丝级 matting；要柔边等契约 v3。
- clip 02 正面组左下角带进直播间「Y-SPEAK」小标签 —— 发起人说**不碍事，保留**。
- `c02-pose-06/07` 的 460×556 在 160×90 带宽下必须缩到 cell 宽 148（见 §2.1）。
