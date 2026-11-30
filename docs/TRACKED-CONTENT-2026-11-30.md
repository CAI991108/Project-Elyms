# Git 跟踪内容清单（2026-11-30 clean start）

> 2026-11-30 做了一次 orphan 重写：旧历史 / 19 个 tag 已删除，HEAD 只留
> 代码、文档、索引、接触表。外置资产见 [ASSETS-EXTERNAL](ASSETS-EXTERNAL.md)。
> 口径是 **工作树 tracked**；旧 `.git` 的 282 MB 已不在新历史里。

## 0. 总量

| 项 | 文件 | 体积 |
| --- | --- | --- |
| `docs/` | 228 | **8.07 MB** |
| `tools/` | 205 | **2.04 MB** |
| `assets/` | 58 | **6.98 MB** |
| `persona/` | 3 | < 0.1 MB |
| 根文件 | 5 | < 0.1 MB |
| **合计** | **499** | **约 17.1 MB** |

新 `.git` 预计 **约 14 MB**（orphan 单提交；实测临时仓 14 MB）。
当前 clone / checkout 合计约 **31 MB**。

## 1. `assets/` 明细（只留索引）

| 组 | 文件 | 体积 | 是什么 |
| --- | --- | --- | --- |
| `assets/shot6/.../contact` | 1 | 1.58 MB | 16 格 2K contact |
| `assets/shot5/.../contact` | 1 | 0.91 MB | 24 格 contact |
| `assets/shot1/phone-dial/u3` | 6 | 1.9 MB | A/U3 审阅件（contact / 360p 预览 / MANIFEST） |
| `assets/shot1/.../contact` | 1 | 0.69 MB | 10 格 contact |
| `assets/shot3/.../contact` | 1 | 0.65 MB | contact |
| `assets/shot4/.../contact` | 1 | 0.44 MB | 15 格 contact |
| `assets/shot2/.../contact` | 1 | 0.35 MB | 13 格 contact |
| `assets/bar` | 2 | 80 KB | 真实 bar 条 |
| `assets/shot1/refs` | 2 | 0.1 MB | 手机参考 |
| `assets/shot0` | 20 | 0.2 MB | 19 个 `manifest.json` + README |
| `assets/audio` | 2 | 1 KB | 来源记录 + info.json |
| `assets/*/README` / `STATUS` | 9 | < 0.1 MB | 索引说明 |

**不在 HEAD**：`bundles/` 139.6 MB、BGM 5.1 MB、各段 preview / stills 约 38 MB、
shot0 的 contact / preview 约 11.3 MB。它们在外置：
`shot0-bundle-2026-11-13.tar.gz`（21 MB）与 `assets-full-2026-11-30.tar.gz`（79 MB）。

## 2. 最大的 tracked 文件

| 大小 | 文件 |
| --- | --- |
| 1.58 MB | `assets/shot6/v0.0.2-1440p/contact/shot6-v0.0.2-contact.jpg` |
| 0.91 MB | `assets/shot5/v0.0.2-1440p/contact/shot5-v0.0.2-contact.jpg` |
| 0.84 MB | `assets/shot1/phone-dial/u3/phone-A-u3-contact.png` |
| 0.69 MB | `assets/shot1/v0.0.2-1440p/contact/shot1-v0.0.2-1440p-contact.jpg` |
| 0.65 MB | `docs/film/assets/2026-11-20-001-shot-04-terminal-mosaic/002.png` |
| 0.65 MB | `assets/shot3/v0.0.2-1440p/contact/shot3-contact.jpg` |
| 0.62 MB | `assets/shot1/phone-dial/u3/phone-A-u3-360x608-preview.mp4` |
| 0.61 MB | `docs/film/assets/2026-11-20-002-shot-04-friendship-burst/001.png` |

## 3. 目标体积

| 目标 | 保留 | 预计 |
| --- | --- | --- |
| **私有仓现状（已选）** | docs + tools + persona + 索引 / contact | **17.1 MB tracked / `.git` 约 14 MB** |
| 公开 clean-room | `docs/` + `tools/` + 合成夹具 | **约 4.5 MB / `.git` 约 1.6 MB** |
| 外置资产 | bundle + full assets | 21 MB + 79 MB（Release / 本地备份） |

## 4. 结论

- 旧 HEAD 的 210.8 MB 已降到 **17.1 MB**；旧 `.git` 282 MB 已由 orphan 压到约 **14 MB**。
- 不再使用 LFS；公开 clone 不需要 `git lfs`。
- 旧历史 / tag 只在 `Project-Elyms-full-2026-11-30.bundle`；issue 里的旧 hash 是文字，不是链接。
