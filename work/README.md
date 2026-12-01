# work —— 工作区（不进 git）

> 这里放**可重建的中间物**和**第三方二进制**。只跟踪本文件。
> **2026-11-30：Arch 本机已压到约 780 MB**；保留集见下。

## 先看你在哪台机

⚠️ **`work/` 是分机器的。** 本机（**ROG-Zephyrus-M16 / Arch**，2026-11-30 实测）
只剩最终片、六段定稿 base、混音 stem、检查环境和两类重录 / 重渲输入，共 **约 780 MB**。
Windows 那台仍在用（内容侧）；它的清单见
[docs/archive/ASSETS-INVENTORY-2026-11-13.md](../docs/archive/ASSETS-INVENTORY-2026-11-13.md)，
本机不直接验证。

## 最终保留集（Arch，2026-11-30）

| 路径 | 是什么 | 体积 |
| --- | --- | --- |
| `shot1/renders/shot1-v0.0.2-1440p-silent.mp4` | 段 1 定稿 base | 14.9 MB |
| `shot2/renders/shot2-first-contact-1440p-silent.mp4` + `…-voice.mp4` | 段 2 定稿 base / 人声 | 26.8 MB |
| `shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4` + `…-sfx.wav` | 段 3 定稿 base / SFX | 32.2 MB |
| `shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4` | 段 4 定稿 base | 29.8 MB |
| `shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4` + `shot5/sfx/shot5-sfx.wav` | 段 5 定稿 base / SFX | 15.8 MB |
| `shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4` + `shot6/sfx/shot6-sfx.wav` | 段 6 定稿 base / SFX | 9.1 MB |
| `film/renders/elyms-shot1-6-1440p-voice-bgm.mp4` | **79 s 最终片** | 120.1 MB |
| `film/renders/elyms-ep-a1-1440p-voice-bgm.mp4` | **3:44 EP 母版** | 342.9 MB |
| `film/renders/elyms-shot1-6-720p-preview.mp4` + `…ep-a1-720p-preview.mp4` | 两条 720p 预览 | 92.3 MB |
| `shot1/phone-dial/u3/` | 手机拨号定稿（重录 shot1 用） | 14 MB |
| `shot5/assets/` | shot5 / shot6 重渲的 bg、bar、shot4 尾帧 | 7.4 MB |
| `shot2/.venv/` | numpy + pillow 检查环境 | 73 MB |
| `film/renders/verify-*.json` | 验收记录 | < 1 MB |
| **合计** | | **约 780 MB** |

## 已删（2026-11-30）

- 全部 `review*/`、`stills*/`、`film/design`、`film/seam`、`dry/`、`takes/`、旧 base、旧 film cuts、中间段；
- `shot1/bundles`（可从 `assets/bundles/shot0-2026-11-13` 重建）、`shot0/` 全部（可重建）、
  `shot3/handoff-2k`（可从 shot3 定稿 base 重建）、`shot4/opening-2k`（可从 handoff 重建）、
  `shot5/archive` 与 `shot5/build`（`assets/` 已移到 `shot5/assets/`）、`shot6/prototype`（SFX 已移到 `shot6/sfx/`）；
- `work/inbox-assets/`（发起人 2026-11-30 确认可删）。

## 重建

- **79 s 成片**：`python3 tools/film/assemble_shot1_6_2k.py`；需要上表六段 base、三条 SFX / voice stem、`assets/audio/` 的 BGM。
- **EP 3:44**：`assemble_ep_a1_2k.py` 还需要 `_coda-a1-2k-silent.mp4` 与 `_ep-2k-mix.wav`，这两个已删；
  重新生成要 A1 壁纸（Windows `assets/raw/`）。**最终 EP 母版已在上表，重拼不是必须的。**
- **逐段重渲**：输入已删，按 `docs/shotN/` 与 `tools/shotN/` 重建。
  - shot1：需要重新录屏（桌面 + 引擎）；
  - shot2 / 3 / 5 / 6：从 `assets/bundles/` + `tools/` 重建；
  - shot4：从 shot3 定稿 base 重建 `handoff-2k/` 与 `opening-2k/`。
- **检查环境**：`work/shot2/.venv`；缺包用
  `uv pip install --python work/shot2/.venv/bin/python <pkg>`。

## 和 assets/ 的分工

| 目录 | 放什么 | 跟踪 |
| --- | --- | --- |
| `assets/bundles/` | **契约 v2/v3 单元**（跨机复用的成果） | 否（2026-11-30 起外置，见 [ASSETS-EXTERNAL](../docs/ASSETS-EXTERNAL.md)） |
| `assets/raw/` | 媒体原件（母版视频、切段） | 否（**2026-12-01 起两台机都无副本**） |
| `assets/shot0/` | shot0 pose 成果的索引（像素不进） | 索引 |
| `assets/shot1/`–`assets/shot6/` | 各段成品索引（MANIFEST + 接触表 + 720p 预览 + stills） | **是**（MANIFEST + contact；预览 / stills 已外置） |
| `assets/audio/` `assets/bar/` | 成片 BGM / 真实 bar 条 | **是**（ADR-0004） |
| `work/` | 最终片、定稿 base、混音 stem、检查环境、重录 / 重渲输入 | 否（只留本 README） |
| `tools/` | **我们自己写的代码** | **是** |

一句话：**成果归 assets（索引进 git，像素留本机），过程归 work，代码归 tools。**

## 删除纪律

- **别删**：本页「最终保留集」里的任何文件。
- **可删**：`review*/`、`stills*/`、`archive/`、`dry/`、`takes/`、旧 base、临时 `build/`。
- 删除前先确认它能从 `assets/bundles/` + `tools/` 重建，或已有最终 master。
- 密钥不入库，也不进任何 md —— 唯一去处是仓库根的 `.env`（见 [docs/ENVIRONMENT.md](../docs/ENVIRONMENT.md) §3）。
