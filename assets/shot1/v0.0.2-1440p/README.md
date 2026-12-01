# Shot 1 v0.0.2 · 2560×1440（2K 重录）

2026-11-21 在 eDP-2 上重录的 Shot 1。**v0.0.1（1920×1080）不动**；这一套是独立的
2K 资产集，tag `shot1-v0.0.2`。

## 规格

| 项 | 值 |
| --- | --- |
| 画面 | 2560×1440 / 30 fps / yuv420p / H.264 High CRF 16 / 顶栏 33 px |
| master | **584 帧 / 19.4667 s**（seg1 148 + seg2 436） |
| 采集 | eDP-2 2560×1600 @ scale 1.0，场景 (0,0)，crop `2560x1440+0+0`，1:1 不缩放 |
| 构图 | 1080p 构图 **1.25× 等比重排**（TUI 列数/文案不变） |
| 顶栏 | **1.25× 真实 Omarchy bar**（2560×33）后期 `overlay=0:0`，正文从 y=33 开始 |
| 音频 | **silent base（无 BGM，#40）= 交付 base**；720p 预览也是 silent |
| 手机窗 | A / U3 定稿，800×1350，mpv + Hyprland opacity 0.65 / 圆角 22 |
| 帧对齐 | 手机窗与源帧 0 偏移（互相关 0.99）；同步标记在裁切线外 |

## 进 git 的

| 文件 | 是什么 |
| --- | --- |
| `preview/shot1-v0.0.2-1440p-720p-preview.mp4` | 1280×720 **silent**（#40 no-BGM base 的预览） |
| `contact/shot1-v0.0.2-1440p-contact.jpg` | 10 格接触表（0.1–19.4 s，含 1.25× 顶栏） |
| `stills/*.jpg` | 4.9 / 8.0 / 19.4 s 三张 2560×1440 静帧 |
| `MANIFEST.json` | 规格 + 逐文件 sha256 + 本地 master 记录 + 决策链接 |
| `README.md` | 本文件 |

## 留在本机（不进 git）

| 文件 | 字节 |
| --- | --- |
| `work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4` | 15.6 MB（**画面 master**，sha256 `2114ded0…bc96`） |
| `work/shot1/renders/seg1-v0.0.2-1440p-silent.mp4` | 148 f（**仍含 1.0 bar**；master 合成时被 1.25 贴片覆盖） |
| `work/shot1/renders/seg2-v0.0.2-1440p-silent.mp4` | 436 f（同上） |
| `work/shot1/takes/seg{1,2}-v0.0.2-1440p-raw.mp4` | 原始 2560×1600 采集（含 1.0 bar） |
| `work/shot1/archive/2026-11-21-2k-review/` | BGM preview（review only）+ 测试 take/分段中间件；canonical 不在这里 |

**BGM preview 不是交付 base**：按 #40，交付面就是 silent；带 BGM 的版本已归档在
`work/shot1/archive/2026-11-21-2k-review/`，只作当时审阅。成片的 BGM 用完整音乐
连续铺一次；shot1→shot2 的 20 ms 音频洞和 loudnorm 在 #40 / #11 处理。

## 复跑

```sh
cd tools/shot1

# 2K 手机片（800×1350 silent）
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3.py \
  --size 800x1350 --silent-only --no-bgm

SHOT1_PROFILE=1440p SEG1_TAG=v0.0.2 ./seg1.py
SHOT1_PROFILE=1440p SEG2_TAG=v0.0.2 ./seg2.py
SHOT1_PROFILE=1440p ./stitch.py

# 链路自检
SHOT1_PROFILE=1440p ./stitch.py --verify
```

## 关联

- 开工前确认单 + 结果：[docs/film/shots/shot-01/2K-RERECORD-2026-11-21.md](../../../docs/film/shots/shot-01/2K-RERECORD-2026-11-21.md)
- 顶栏资产（1.25× 真实 bar）：[assets/bar/README.md](../../bar/README.md)
- 手机窗定稿：[docs/film/shots/shot-01/PHONE-DIAL-2026-11-21.md](../../../docs/film/shots/shot-01/PHONE-DIAL-2026-11-21.md)
- 逐窗 review（v0.0.1）：[docs/film/shots/shot-01/WINDOW-REVIEW-2026-11-21.md](../../../docs/film/shots/shot-01/WINDOW-REVIEW-2026-11-21.md)
- 音频口径：#40
