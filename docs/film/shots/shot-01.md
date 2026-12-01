# Shot 1 · 段 1

> **2026-11-30 clean start**：旧 commit/tag 已删；`assets/shot1` 只留 MANIFEST + contact，preview/stills 外置（[ASSETS-EXTERNAL](../../ASSETS-EXTERNAL.md)）。


> 段表事实来自 [010-film.md](../../spec/010-film.md)（2026-11-16 定稿）。段轴与场景画布由发起人定。

| 事实 | 值 |
| --- | --- |
| index | 1 |
| t0 → t1 | 0:00.00 → 0:19.45 |
| dur | 19.45 s |
| 电平 | 0.58 |
| onset 密度 | 0.09 |
| 低频比 | 0.24 |
| 质心 | 1831 Hz |

## 段轴

> 2026-11-19 定稿 **v0.0.1**：seg1 仍是 Wide Prism base，seg2 提升为 Aether Voice，合成整片。
> 事实来源 [docs/film/shots/shot-01/](shot-01/README.md)。

| 字段 | 值 |
| --- | --- |
| section | 两截：`0:00.00–0:04.94` 鼓点前 awake ＋ `4.94–19.45` 鼓点后 aether voice |
| unit | seg1 `shot1-char-v2`（awake-loading 198 帧 + pose-04-idle 90 帧）· seg2 `seg2-fx-base`（char 436 帧） |
| hold / loop | 两截的角色轨都是 `fill: hold`；seg1 148 ticks，seg2 436 ticks（30 fps） |
| hyprland | workspace 9 / DP-1；玻璃 foot `alpha=0.65`（seg2 新终端 0.72）+ blur；rounding 18、border 1；crop 2000×1126 @ (720,158) → 1920×1080 |
| deliver | `shot1-full-1080p-bgm.mp4` — 1920×1080 / 19.45 s / 583 帧 / BGM 0–19.45 |

## 场景画布

> 2026-11-17 录完 base 基线。下面是**实际拍出来的**，不是构图提案。

**0:00–4.94 鼓点前（awake）。** 角色居左 640×1080；右侧一个宽 162×22 的主 pane、
下面并排 80×22 两个 pane、最下一条 162×1 状态条。全部是玻璃 foot，壁纸透过来。
角色不是直接出现：8×8 像素块 + 扫描带 + 色阶把它组装出来，末尾 0.6 s glitch/白闪，
落在第一个鼓点上。4.80 s 进度到 100%、4.75 s 打出 `[ AWAKE ]`。

**4.94–19.45 鼓点后（aether voice）。** 旧 pane 快速滑出；角色从左侧移到右列。
0.67 s 起 fetch 162×20 + btop 162×24 两列打开；2.60 s 关菜单、fetch/top 以 60 Hz
`resize`+`move` 从 1296 px 收到 640 px，中间槽弹出 80×45 的 aether runtime TUI
（queue → template stream → diff → log 五阶段）。7.40 s APPLY，角色背景用自上而下
linescan + 块状 materialise 换成 shot0 原始浅青/薰衣草卡面；之后常驻扫描线 + 摩尔纹不恢复干净。
7.9 s 角色窗口提到最上层，0.40 s 从右列滑回左列，旧 fetch/top/aether 从它下面左滑出屏；
8.35 / 8.45 / 8.55 s VOICE（中列）/ AUDIO、RENDER（右列）依次 popin，8.60 s render 起。
最终三列：角色左 640×1080 / VOICE 中 640×1080 / AUDIO+RENDER 右 640×528+640×528。
姿势序列 `pose-04-talk` → `pose-06-talk` →（10.87）`pose-05-boil` 一轮 88 帧 →（13.80）`pose-04-talk`。

接触表：`assets/shot1/contact/shot1-full-contact.jpg`（6 格，可看整条走完是什么样）。

## 灵感索引

（暂无 —— 用 `python tools/film/new_inspiration.py --shot 1 ...` 追加）

## 执行

- 票：[#38 Shot 1：场景画布与段轴](https://github.com/CAI991108/Project-Elyms/issues/38)（已交付关闭）
- 决定：[docs/film/shots/shot-01/seg1.md](shot-01/seg1.md)（seg1 = B Wide Prism）·
  [docs/film/shots/shot-01/seg2.md](shot-01/seg2.md)（seg2 = Aether Voice base）
- 代码：`tools/shot1/`（`seg1.py` / `seg2.py`，路径走 `paths.py`）
- 资产：`assets/bundles/shot0-2026-11-13`（契约 v3，19 单元）→ `tools/shot0/derive_keyed_preview.py`
  → shot1 的两个束（见 `tools/shot1/README.md` §束的重建链）
- 成品索引：`assets/shot1/MANIFEST.json`（29 个渲染，逐文件 sha256）；
  `python3 tools/shot1/make_index.py --check`
- 原件：`work/shot1/renders/`（本地，git 忽略）
- **状态：0.0.1 定稿**（2026-11-19，tag `shot1-v0.0.1`；19.45 s 整片已合成）
