# 外置资产（2026-11-30 clean start）

> 2026-11-30 起，**仓里不再放 bundles / BGM / previews / stills**。
> 这些文件只在外置备份 / GitHub Release；本页是唯一的取回说明。
> 仓内保留：`docs/`、`tools/`、`persona/`、各段 `MANIFEST` + `README` + `contact`、
> `phone-dial/u3`、`refs/`、`bar/`。口径见 [spec/050](spec/050-assets.md) §存储与发布体积。

## 外置文件

| 文件 | 内容 | 大小 | sha256（前 16 位） |
| --- | --- | --- | --- |
| `shot0-bundle-2026-11-13.tar.gz` | 契约束：19 单元 / 1,783 帧 / 契约 3.0 | 21 MB | `a19d1cac9e3f41ee` |
| `assets-full-2026-11-30.tar.gz` | 当前 `assets/` 全量快照（含 bundles / BGM / previews / stills / shot0） | 79 MB | `1f68d5cc81ffcaf8` |
| `work-final-2026-11-30.tar.gz` | 最终片 + 六段 base + stems + phone-dial u3 | 699 MB | `e80edf336ff5f2ed` |
| `Project-Elyms-full-2026-11-30.bundle` | 重写前的完整 git 历史 / 19 个 tag | 246 MB | `4883510628811608` |

本地备份目录（Arch）：

```
~/项目/备份/Project-Elyms-2026-11-30/
```

> 该目录还在同一块盘上；**需要再复制一份到移动硬盘 / Windows**。GitHub Release 只是
> 分发副本，不是唯一备份。

## 取回

```bash
# 全量 assets（推荐；恢复后和 2026-11-30 之前完全一样）
tar -xzf assets-full-2026-11-30.tar.gz -C .

# 或只恢复 bundle
mkdir -p assets/bundles
tar -xzf shot0-bundle-2026-11-13.tar.gz -C assets/bundles

# 最终片 / base
tar -xzf work-final-2026-11-30.tar.gz -C .
```

恢复后 `assets/bundles/shot0-2026-11-13/` 就是引擎跨机输入；`work/` 的最终片路径
与 [work/README](../work/README.md) 一致。

## Release（已上传）

<https://github.com/CAI991108/Project-Elyms/releases/tag/clean-2026-11-30>

- `shot0-bundle-2026-11-13.tar.gz`（21 MB）
- `assets-full-2026-11-30.tar.gz`（79 MB）

本地备份仍是主副本；Release 是分发副本。若以后重建仓，重新上传同一对文件。

## 视觉素材 raw1（2026-12-19）

Release：<https://github.com/CAI991108/Project-Elyms/releases/tag/visual-assets-2026-12-19>

发起人 2026-12-19 提供的本地 `raw1` 5 张。原文件 `raw1 (1).jpg`–`raw1 (5).jpg`
实际都是带透明通道的 PNG，扩展名误标；上传时只改扩展名并按内容命名，字节与
sha256 未变，**5 张都不进 git**。来源 / 许可 / public 见
[050-assets S-026](spec/050-assets.md)。Windows 本机的原图仍在 `Downloads/raw1/`，
按内容命名的暂存副本在 `work/release-visual-raw1-2026-12-19/`（均不进 git）。

| Release 资产 | 原文件 | 内容 | 尺寸 | 字节 | sha256（前 16 位） |
| --- | --- | --- | --- | --- | --- |
| `elyms-chibi-sticker-sheet-12-expressions.png` | `raw1 (1).jpg` | 曳尔沐 Q 版表情贴纸 12 联（3×4） | 1448×1086 | 2.38 MB | `e8d9795f326d9493` |
| `elyms-winged-phone-device.png` | `raw1 (2).jpg` | 带双翼的 Elyms 手机 / 终端插画（屏幕内是像素空间与图标） | 1122×1402 | 1.55 MB | `2c44d14c6f7b7167` |
| `elyms-pixel-window-icons-7.png` | `raw1 (3).jpg` | 7 个复古窗口 + 像素图标（爱心 / 外星人 / 问号 / 土星 / 光标 / 棋盘格 / 轨道） | 1448×1086 | 1.39 MB | `fd28b778e2a444fe` |
| `elyms-chibi-pixel-icon-sheet.png` | `raw1 (4).jpg` | Q 版 Elyms + 像素图标混合表（外星人 / 土星 / 月牙 / 爱心 / 问号 / 光标 / 棋盘格 / 星芒 / 立方体 / 宝石等） | 1448×1086 | 1.73 MB | `6b9c10ca3e07146b` |
| `elyms-chibi-fullbody.png` | `raw1 (5).jpg` | Q 版 Elyms 全身立绘 | 1254×1254 | 1.29 MB | `e4118322557f83a2` |

取回：`gh release download visual-assets-2026-12-19 -R CAI991108/Project-Elyms -D <目录>`。

## 旧历史

2026-11-30 的 orphan 重写删除了旧 commit / 19 个 tag；旧版只在
`Project-Elyms-full-2026-11-30.bundle`。issue 正文里的旧 commit hash 仍是文字，
需要查旧文件时从 bundle 恢复，不要在 GitHub 上找。
