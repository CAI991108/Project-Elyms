# assets 状态总表（2026-11-30 clean start）

> 2026-11-30 的 orphan 重写删除了旧 commit 与 **19 个 tag**；下表 tag 列是**旧版名字**，
> 不是当前可 checkout 的 ref。旧版只在外置 `Project-Elyms-full-2026-11-30.bundle`。
> 当前 HEAD 只保留索引 / 接触表 / 参考图；bundles、BGM、previews、stills 见
> [docs/ASSETS-EXTERNAL.md](../docs/ASSETS-EXTERNAL.md)。

## 成片资产（视觉）

| 段 | 当前版本 | 时长 / 帧 | 旧 tag（已删） | 主文件（本机 work） | 公开 |
| --- | --- | --- | --- | --- | --- |
| Shot 1 | v0.0.2 2K | 19.467 s / 584 f | `shot1-v0.0.2` | `work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4` | 否（官方素材派生） |
| Shot 2 | v0.0.2 2K | 6.933 s / 208 f | `shot2-v0.0.2` | `work/shot2/renders/shot2-first-contact-1440p-silent.mp4` | 否 |
| Shot 3 | v0.0.2 2K | 15.233 s / 457 f | `shot3-v0.0.2` | `work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4` | 否 |
| Shot 4 | v0.0.5 2K | 14.767 s / 443 f | `shot4-v0.0.5` | `work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4` | 否 |
| Shot 5 | v0.0.2 2K | 15.233 s / 457 f | `shot5-v0.0.2` | `work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4` | 否 |
| Shot 6 | v0.0.2 2K | 7.400 s / 222 f | `shot6-v0.0.2` | `work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4` + `work/shot6/sfx/shot6-sfx.wav` | 否 |
| 全片 1–6 | v0.0.2 2K | 79.000 s / 2370 f | `film-v0.0.2` | `work/film/renders/elyms-shot1-6-1440p-voice-bgm.mp4` | 否 |
| 全长 EP | A1 3:44 | 224.000 s / 6720 f | `ep-a1-v0.0.1` | `work/film/renders/elyms-ep-a1-1440p-voice-bgm.mp4` | 否 |

发布件：A1 母版的前 101 s（2026-11-23），记录见
[docs/film/RELEASE-2026-11-23.md](../docs/film/RELEASE-2026-11-23.md)；
旧 tag `release-2026-11-23` 已随重写删除，只在备份 bundle。

## 输入 / 外置资产

| 资产 | 位置 | 规模 | 公开 |
| --- | --- | --- | --- |
| 契约束 | 外置 `shot0-bundle-2026-11-13.tar.gz` | 21 MB / 1,783 PPM / 19 单元 | 逐单元（`bundle.json` 的 `public`） |
| Shot 0 索引 | `assets/shot0/` | 约 0.2 MB（只有 manifest + README） | 否 |
| BGM | 外置 `assets-full` / `assets/audio` 记录 | 5.1 MB | 否（官方录音，ADR-0004） |
| 真实 bar | `assets/bar/omarchy-shell-bar-2k-1.25x.png` | 77 KB | 否（含壁纸） |
| 每段 preview / stills | 外置 `assets-full-2026-11-30.tar.gz` | 约 38 MB | 否 |

## 口径

- 当前版本以本表 + 各段 `v0.0.x-1440p/MANIFEST.json` 为准；`docs/NEXT.md` / `docs/film/README.md` 是叙述层。
- **HEAD 不再有 bundles / BGM / previews / stills**；需要时按 [docs/ASSETS-EXTERNAL.md](../docs/ASSETS-EXTERNAL.md) 取回。
- 公开仓不复制本目录：素材是官方派生 / 官方录音，按宪章 §5「第三仓」另做 clean-room。
