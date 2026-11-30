#!/usr/bin/env python3
"""Build a window-by-window review kit for Shot 6 v0.0.1.

The kit is cut from the canonical 1080p base, never from a still dump:

    work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4
    (1920x1080 / 222 encoded frames / 7.400 s)

Outputs land in ``work/shot6/review/`` (gitignored):

    00-scene-map.png             20 个状态/拍点（5×4）
    00a-seam.png                 shot5 尾帧 vs shot6 f0 + 亮度/MAE
    01-window-board.png          33 个区域/节点各一张 hero 的 board
    01a-window-board-act1.png    01–17（接 / 起 / 建）
    01b-window-board-act2.png    18–33（满 / 收 / 印）
    02-layout-start.png          0.567 s 的舞台 / 右侧 / 底条 / toast
    03-layout-mid.png            2.867 s 的 nightlight + 7 节点
    04-layout-full.png           5.633 s 的 13 节点全满 / 碰撞
    05-layout-dim.png            6.200 s 的变暗 / 停钟
    06-sheet-map.png             4×4 印相的 16 格 rect / 时间戳
    windows/NN-*.png             每个区域的时间条
    windows/hero-NN-*.png        每个区域的原尺寸 hero（读字用）
    gifs/*.gif                   关键动效
    manifest.json                产物清单 + 源片 sha256

Usage:
    work/shot2/.venv/bin/python tools/shot6/make_window_review.py
    work/shot2/.venv/bin/python tools/shot6/make_window_review.py \
        --only stage,mosaic,sheet --skip-gifs --skip-maps
    work/shot2/.venv/bin/python tools/shot6/make_window_review.py \
        --video work/shot6/base/v0.0.2/shot6-v0.0.2-1080p-bgm-sfx.mp4 \
        --out work/shot6/review-v002

The rects/times are v0.0.1 facts from ``tools/shot6/prototype_shot6.py``.
This kit does not modify the base or the renderer; it only reads the video
and writes ``work/shot6/review/``.  For a 2K redo the rects must be re-authored
(see the shot5 2K kit for the ``--scale`` precedent); do not just enlarge the
1080p crops.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[2]
VIDEO = ROOT / "work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4"
SHOT5_VIDEO = ROOT / "work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4"
DEFAULT_OUT = ROOT / "work/shot6/review"

W, H, FPS, FRAMES = 1920, 1080, 30, 222
LABEL = "v0.0.1"

FONT_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
FONT_CJK_BOLD = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
FONT_MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"

BG = "#0B0B12"
PANEL = "#11111B"
BORDER = "#313244"
TEXT = "#CDD6F4"
SUBTEXT = "#A6ADC8"
OVERLAY = "#6C7086"
LAVENDER = "#B4BEFE"
MAUVE = "#CBA6F7"
RED = "#F38BA8"
GREEN = "#A6E3A1"
YELLOW = "#F9E2AF"
BLUE = "#89B4FA"
PEACH = "#FAB387"
TEAL = "#94E2D5"

# 13-cell BSP layout from prototype_shot6.CELLS (x0, y0, x1, y1)
CELLS = (
    (1040, 92, 1425, 283),
    (1040, 482, 1230, 733),
    (1474, 482, 1860, 688),
    (1425, 92, 1651, 302),
    (1040, 733, 1248, 940),
    (1474, 688, 1690, 940),
    (1651, 92, 1860, 271),
    (1040, 283, 1425, 482),
    (1230, 482, 1474, 733),
    (1690, 688, 1860, 940),
    (1248, 733, 1474, 940),
    (1425, 302, 1651, 482),
    (1651, 271, 1860, 482),
)
CELL_RECT = tuple((x0, y0, x1 - x0, y1 - y0) for x0, y0, x1, y1 in CELLS)


@dataclass(frozen=True)
class Window:
    key: str
    number: str
    title: str
    subtitle: str
    note: str
    times: tuple
    cols: int
    tile: tuple
    crop: str = "fixed"
    rect: tuple = (0, 0, 0, 0)
    hero: float = 0.0
    hero_rect: tuple = (0, 0, 0, 0)
    hero_zoom: float = 1.0
    board: bool = True


WINDOWS = (
    Window(
        "seam", "01", "SEAM — shot5 尾帧 → shot6 第 0 帧",
        "shot5 15.1667 / 硬切 / shot6 f000 · 1920×1080 · 对比板 00a-seam",
        "成片里 shot5 最后可见帧 luma 37.9（v0.0.1 淡出），shot6 f0 luma 107.9；"
        "14 张 kept + 自拍 + toast 变成 4 张背景卡；舞台已满开",
        (0.000, 0.033, 0.067, 0.100), 2, (600, 338), "full", hero=0.000,
    ),
    Window(
        "desktop", "02", "DESKTOP / L0 — Elyms1 + 4 张背景拍立得",
        "全屏 · 同一张 Elyms1（shot5 素材）· `draw_photo_wall()` 4 张 c2 卡 · "
        "只有未填的格子露出",
        "0.000 起 · 13 格填满后被完全盖住；和 shot5 的 14 张 kept + 自拍不是同一面墙；"
        "壁纸自带 `ERROR OF ANOMALY!` / `OK` / `Welcome` 大字",
        (0.000, 0.567, 1.467, 2.400, 3.767, 4.100, 5.633), 4, (480, 270),
        "full", hero=0.567,
    ),
    Window(
        "bar-left", "03", "TOPBAR / LEFT — 真实 bar 左段 + 剧情标签",
        "真实 Omarchy 26 px · workspace 1–5（5 亮）· x=330 `desktop://today` + `● REC` · "
        "crop 0,0,900,26",
        "0.000–6.567 · `✓ saved` 分支在 f197 后被印相盖住，成片里从未可见；标签 10 px；"
        "workspace 5 在亮，故事里没有解释",
        (0.000, 0.467, 1.033, 1.467, 2.400, 3.333, 4.100, 4.733, 5.167, 5.633,
         6.200, 6.567), 2, (860, 25), "fixed", rect=(0, 0, 900, 26),
        hero=2.400, hero_zoom=2.0,
    ),
    Window(
        "bar-right", "04", "TOPBAR / RIGHT — 日期 / 钟 / 提醒 / 夜灯 / DND / widget",
        "`周五 20 11月` 8 px · 钟 10 px · ▲ 31–123 / ◔ 86+ / × 155+ · "
        "elyms widget 1392 · crop 1340,0,580,26",
        "0.000–6.567 · 钟每拍跳；`#` 乱码在跳变后 1 帧；日期和 shot5 2K 的 "
        "`周六 21 11月` 不一致（2K 重做统一）；widget 脸 4 帧一换",
        (0.000, 0.467, 1.033, 1.467, 2.067, 2.767, 3.333, 3.767, 4.100, 4.233,
         4.733, 5.167, 5.633, 6.200, 6.333, 6.567), 3, (560, 25),
        "fixed", rect=(1340, 0, 580, 26), hero=5.633, hero_zoom=2.0,
    ),
    Window(
        "clock", "05", "CLOCK — 14:47 → 23:59 / 日期与跳变",
        "crop 1640,0,280,26 · 8/10 px 字 · 每拍换值，23:59 停 · `#` 乱码 1 帧",
        "全片最重要的叙事字，但在 1080 全屏只占 0.6% 高度；hero 4×；"
        "`周五 20 11月` 是旧日期；f187 停钟后又闪一次 `2#:59`",
        (0.000, 0.467, 0.933, 1.367, 1.833, 2.300, 2.767, 3.233, 3.700, 4.167,
         4.600, 5.067, 5.533, 6.000, 6.200, 6.233), 4, (420, 39),
        "fixed", rect=(1640, 0, 280, 26), hero=5.633, hero_zoom=4.0,
    ),
    Window(
        "stage", "06", "STAGE — `stage://elyms` / 900×848",
        "110,92 · glass · 1080p // 30fps · TAKE xx/16 · frame f · scanline · "
        "c2 pose 按拍硬切",
        "0.000–6.200 · 第 0 帧已满开（没有入场）；6.567 后被印相盖；6.200 停钟时舞台仍亮；"
        "标题和 1080p 格式行互压",
        (0.000, 0.100, 0.467, 0.567, 1.033, 1.467, 1.933, 2.400, 2.867, 3.333,
         3.767, 4.100, 4.233, 4.733, 5.167, 5.633, 6.200), 4, (300, 283),
        "fixed", rect=(110, 92, 900, 848), hero=4.100,
    ),
    Window(
        "mosaic", "07", "MOSAIC — 右侧 13 格 dwindle",
        "1040,92–1860,940 · 13 格 BSP（最小 170×179）· 每格有 frame ring；空格露出壁纸",
        "0.000 0 格 → 5.633 13 格 · 空格没有深色底/4 px 接缝，壁纸直接露出；"
        "「13 格」只有填满才读成网格",
        (0.000, 0.567, 1.467, 2.400, 2.867, 3.767, 4.100, 4.233, 5.167, 5.633,
         6.200), 4, (300, 310), "fixed", rect=(1040, 92, 820, 848), hero=5.633,
    ),
    Window(
        "still", "08", "N01 · still here — `14:47 / 01`",
        "cell 0 · 385×191 @ 1040,92 · 拍立得 `pose-06-talk` · tilt -2° · 落位 f3 / 0.100",
        "0.100–5.633 · 全段不变；这是「今天的第一张」，不是 shot5 的自拍卡"
        "（概念说第 1 拍是自拍卡眨眼）",
        (0.100, 0.200, 0.567, 1.467, 2.867, 4.100, 5.633), 3, (360, 180),
        "fixed", rect=CELL_RECT[0], hero=0.567,
    ),
    Window(
        "fastfetch", "09", "N02 · fastfetch — 系统信息",
        "cell 3 · 226×210 @ 1425,92 · OS / Kernel / Uptime / Theme / WM / Shell · "
        "右下 14:47",
        "0.567–5.633 · 9 px 行；14:47 静态（可解释为开机时间，但没说明）；"
        "5.167–5.733 被 toast 压住标题",
        (0.567, 1.033, 1.467, 2.400, 4.100, 5.633), 3, (300, 280),
        "fixed", rect=CELL_RECT[3], hero=2.400,
    ),
    Window(
        "reminder", "10", "N03 · reminder — `20:30 出门`",
        "cell 7 · 385×199 @ 1040,283 · `in 4h 30m` · 右上 16:00 · 落位 f31 / 1.033",
        "1.033–4.100 · 4h30m 不随钟更新（到 20:18 应该是 0h12m）；"
        "chip 1.033–2.467 压住底行",
        (1.033, 1.467, 2.400, 2.867, 3.767, 4.100, 4.167), 3, (360, 186),
        "fixed", rect=CELL_RECT[7], hero=1.467,
    ),
    Window(
        "cliamp", "11", "N04 · cliamp — `Here we are again`",
        "cell 11 · 226×180 @ 1425,302 · CielA · 15 根频谱 · 进度 32% · "
        "`01:12 / 03:44`",
        "1.467–5.633 · 频谱动；时间字和进度条重叠 2 px，读不全",
        (1.467, 1.933, 2.400, 2.867, 3.767, 5.167, 5.633), 3, (300, 240),
        "fixed", rect=CELL_RECT[11], hero=1.933,
    ),
    Window(
        "photos2", "12", "N05 · photos2 — 两张 `17:14`",
        "cell 12 · 209×211 @ 1651,271 · 两张拍立得 02/03 · 打哈欠 + 说话",
        "1.933–5.633 · 两张都写 17:14；卡号 02/03；在 1080 全屏 label 7 px 基本是纹理",
        (1.933, 2.400, 2.867, 3.767, 5.167, 5.633), 3, (280, 280),
        "fixed", rect=CELL_RECT[12], hero=2.400,
    ),
    Window(
        "nvim", "13", "N06 · nvim — `no plans`",
        "cell 1 · 190×251 @ 1040,482 · `-- today` / `no plans` / 绿色块 · "
        "`-- NORMAL --` / ln 4",
        "2.400–5.633 · 概念说「一行行敲出」，成片是整窗一次出现；下半 2/3 空，壁纸透出",
        (2.400, 2.867, 3.333, 4.100, 5.167, 5.633), 3, (260, 300),
        "fixed", rect=CELL_RECT[1], hero=2.867,
    ),
    Window(
        "nightlight", "14", "N07 · nightlight — `18:27 / 4000K`",
        "cell 6 · 209×179 @ 1651,92 · 暖色渐变 + 太阳 + `sunset 18:31` · 无窗框",
        "2.867–6.200 · 卡上说 sunset 18:31，但全屏 18:27 就开始暖；"
        "底部字压在暖色线上",
        (2.867, 2.900, 3.000, 3.333, 4.100, 5.167, 5.633, 6.200), 4, (300, 256),
        "fixed", rect=CELL_RECT[6], hero=2.900,
    ),
    Window(
        "notices", "15", "N08 · notices — 3 张 deck",
        "cell 2 · 386×206 @ 1474,482 · chat 3 unread / calendar 19:30 会议 / "
        "battery 12% · `now`",
        "3.333–6.200 · `now` 静态；22:08/23:59 时 calendar 19:30 已过；"
        "卡片 352×52，右留 24 px",
        (3.333, 3.767, 4.100, 5.167, 5.633, 6.200), 3, (340, 185),
        "fixed", rect=CELL_RECT[2], hero=3.767,
    ),
    Window(
        "btop", "16", "N09 · btop — cpu/mem/gpu/net",
        "cell 8 · 244×251 @ 1230,482 · 62/48/71/36% · sparkline",
        "3.767–6.200 · 数值和 sparkline 都静止；中部约 80 px 空",
        (3.767, 4.100, 4.733, 5.167, 5.633, 6.200), 3, (280, 290),
        "fixed", rect=CELL_RECT[8], hero=4.100,
    ),
    Window(
        "cmatrix", "17", "N10 · cmatrix — 字符雨",
        "cell 9 · 170×252 @ 1690,688 · 8 px 字符 · 3 px/帧滚动",
        "3.767–6.200 · 格最窄；字符雨是全片少数持续动效",
        (3.767, 4.100, 4.733, 5.167, 5.633, 6.200), 3, (220, 320),
        "fixed", rect=CELL_RECT[9], hero=4.100,
    ),
    Window(
        "toasts", "18", "TOASTS — reminder / cleared / silenced",
        "430×48 @ x1460 · y36+i*54 · 1.033–6.333 · 三条 · 9–10 px",
        "1.033 提醒 / 4.100 清提醒 / 5.167 静音 · 第二条 toast y90 压住 "
        "fastfetch/nightlight 顶行",
        (1.033, 1.467, 2.400, 2.867, 3.767, 4.100, 4.233, 5.167, 5.633),
        3, (360, 115), "fixed", rect=(1420, 26, 470, 150), hero=5.633,
    ),
    Window(
        "chips", "19", "CHIPS — `SUPER+CTRL+R` / `+SHIFT+R` / `+ALT+,`",
        "cell 7 / cell 4 底部 · 9 px · 1.033–2.467 / 4.100–5.067 / 5.167–6.667",
        "chip 盖住 reminder 底行 / live 画面 / cava 柱子；无按下态；位置在格内，"
        "不像浮层",
        (1.033, 1.467, 2.400, 4.100, 4.233, 4.567, 5.167, 5.633), 4, (320, 166),
        "chip", hero=4.233,
    ),
    Window(
        "cursor", "20", "CURSOR — 箭头 + 取景框 + click ring",
        "220×220 跟随 · 每次落位画 7 帧 ring · 关键帧在落位帧（插值从落位帧才开始）",
        "ring 落在上一个格子；光标 6 帧后才到新格；6.200 从 photos3 移向舞台中心，"
        "6.400 才到，6.567 后隐藏",
        (0.100, 0.567, 1.033, 1.467, 2.400, 2.867, 4.233, 5.633, 6.200),
        3, (220, 220), "cursor", hero=1.033,
    ),
    Window(
        "warm", "21", "NIGHTLIGHT / WARM — 全屏变暖",
        "f86 2.867 起 10 帧 · R×1.07 / G×1.00 / B×0.86 · 整屏（含 bar/strip）",
        "2.867 起点与 nightlight 卡同帧；到 3.200 满；幅度温和；"
        "卡上 `sunset 18:31` 比暖屏晚 4 分钟",
        (2.800, 2.867, 2.900, 2.933, 3.000, 3.200, 3.767, 4.733), 4,
        (480, 270), "full", hero=3.000,
    ),
    Window(
        "empty", "22", "N10b-a · EMPTY — `No plans` 虚线空格",
        "cell 7 · 385×199 @ 1040,283 · 4.100 清提醒 / 4.100–4.233 空态 · "
        "`— / no plans`",
        "空态只有 f124–f126（3 帧 / 0.100 s）；f127 live 就住进来；"
        "「空出来」这个动作几乎没有停留",
        (4.100, 4.133, 4.167, 4.200, 4.233), 3, (360, 186), "fixed",
        rect=CELL_RECT[7], hero=4.167,
    ),
    Window(
        "live", "23", "N10b-b · LIVE — `● LIVE` 住进空格",
        "cell 7 · 385×199 @ 1040,283 · 内缩 12 px · c2 pose close→real→side→wand→close",
        "4.233–6.200 · title `● LIVE`；feed 用 blurred cover + contain；"
        "pose 排期 20:18 / 20:54 / 21:31 / 22:08 / 22:45",
        (4.233, 4.733, 5.167, 5.633, 5.867, 6.200), 3, (360, 186),
        "fixed", rect=CELL_RECT[7], hero=4.733,
    ),
    Window(
        "ascii", "24", "N11 · ascii — `transcode ascii`",
        "cell 5 · 216×252 @ 1474,688 · 30×24 字符 · 底部 `cells 160x90 · 14,400`",
        "4.733–6.200 · 实际 720 cells，不是 14,400；故事板写 48×40；三套数字不一致",
        (4.733, 5.167, 5.633, 6.200), 3, (280, 320),
        "fixed", rect=CELL_RECT[5], hero=5.167,
    ),
    Window(
        "cava", "25", "N12 · cava — 18 根频谱",
        "cell 4 · 208×207 @ 1040,733 · `cava // Here we are again` · 128 kbps · "
        "chip 压底",
        "5.167–6.200 · chip 5.167–6.667 盖住柱子和底标；在 1080 全屏标题 10 px",
        (5.167, 5.633, 6.200), 3, (300, 300),
        "fixed", rect=CELL_RECT[4], hero=5.633,
    ),
    Window(
        "photos3", "26", "N13 · photos3 — 三张扇形",
        "cell 10 · 226×207 @ 1248,733 · 17:14 / 18:02 / 22:08 · 113×191 卡 · "
        "无卡号",
        "5.633–6.200 · 标签被后一张压住；`18:02` 不在 13 拍时间轴上；"
        "左卡越界 3 px 进 cava",
        (5.633, 5.733, 6.200), 3, (300, 275), "fixed", rect=CELL_RECT[10],
        hero=5.733,
    ),
    Window(
        "strip", "27", "BOTTOM STRIP — `today 14:47 →` / 16 格",
        "110,956 · 1750×88 · 15 个 87×58 槽 · `NN / 16` · 每格整屏缩略",
        "0.000–6.567 · 只有 15 槽，最大 15/16；13/16 在 5.900（dim 后）；"
        "16 格 87×58 非等比，右侧留 275 px 空",
        (0.000, 0.367, 1.233, 2.200, 3.033, 3.967, 4.533, 5.033, 5.633, 5.867,
         6.200, 6.567), 2, (700, 35), "fixed", rect=(110, 956, 1750, 88),
        hero=5.633, hero_zoom=1.5,
    ),
    Window(
        "dim", "28", "FILL 1 · DIM — 世界压到 24%",
        "f176 5.867 起 8 帧 · bg + 13 节点压暗；舞台/底条保持；bar 压 25%；"
        "toast 压 55%",
        "5.800–6.200 · 舞台白脸和底条成为唯二亮面；对比很强，像 spotlight",
        (5.800, 5.867, 5.900, 5.933, 5.967, 6.000, 6.200), 3, (480, 270),
        "full", hero=6.000,
    ),
    Window(
        "stop", "29", "FILL 2 · STOP CLOCK — 23:59 / 全静止",
        "f186 6.200 · 钟 23:59 停；光标从 photos3 移到舞台中心 (960,560)；"
        "窗口内容静止",
        "6.200–6.567 · 钟只占 0.6% 高度；这个「停」在 1080 全屏几乎看不见；"
        "f187 又闪一次 `2#:59`；cursor 停在舞台脸上",
        (6.200, 6.233, 6.300, 6.400, 6.500, 6.533), 3, (480, 270),
        "full", hero=6.200,
    ),
    Window(
        "shutter", "30", "FILL 3 · SHUTTER — 白闪 → 印相",
        "f197 6.567 · 3 帧白闪 255/170/60 · f197 起印相；f199 全图",
        "6.533–6.700 · 白闪同时印相已铺；没有快门叶片/缩放；靠 0.1 s 闪遮接缝",
        (6.533, 6.567, 6.600, 6.633, 6.667, 6.700), 3, (480, 270),
        "full", hero=6.567,
    ),
    Window(
        "sheet", "31", "CONTACT SHEET — 4×4 / 15 张 + 第 16 格空",
        "6.567–7.400 · 449×218 格 / gap 10 · 15 张整屏缩略 · 16 格 "
        "`23:59 —` · 停 0.833 s",
        "缩略图 400×225 → 449×218 非等比（横向 ×1.12 / 纵向 ×0.97）；"
        "15 张几乎一样；第 16 格没有 `16`",
        (6.633, 6.700, 6.900, 7.200, 7.400), 3, (480, 270),
        "full", hero=7.000,
    ),
    Window(
        "sheet-caption", "32", "SHEET CAPTION — `23:59` / `day 001` / `16 frames · 13 beats`",
        "左下 38 px + 13 px；右下 12 px；`▌` 每 7 帧闪 · crop 0,980,1920,100",
        "6.633–7.400 · 38 px 的 23:59 是全片最大的时间字；"
        "`16 frames` 与 15 张缩略/1 空格的计数要说清",
        (6.633, 7.000, 7.400), 2, (640, 33), "fixed",
        rect=(0, 980, 1920, 100), hero=7.000, hero_zoom=1.5,
    ),
    Window(
        "sheet16", "33", "SHEET · CELL 16 — 留白 `23:59 —`",
        "cell 16 @ 1391,778 · 449×218 · 纸色 · 只有 23:59 + — · 无序号",
        "6.700–7.400 · 第 16 格是「一天没过完」的留白；没有 `16` 会让 4×4 "
        "计数断在 15",
        (6.700, 7.000, 7.400), 2, (300, 146), "fixed",
        rect=(1380, 766, 470, 240), hero=7.000,
    ),
)

BY_KEY = {window.key: window for window in WINDOWS}

# --- 20 scene-map moments ---------------------------------------------------

SCENE_MAP = (
    ("S0 接", 0, "SEAM · f000 / 0.000"),
    ("S0 接", 3, "N01 · f003 / 0.100"),
    ("S1 起", 14, "钟跳 · f014 / 0.467"),
    ("S1 起", 17, "N02 · f017 / 0.567"),
    ("S1 起", 31, "N03 · f031 / 1.033"),
    ("S1 起", 44, "N04 · f044 / 1.467"),
    ("S2 建", 58, "N05 · f058 / 1.933"),
    ("S2 建", 72, "N06 · f072 / 2.400"),
    ("S2 建", 86, "N07 · f086 / 2.867"),
    ("S2 建", 100, "N08 · f100 / 3.333"),
    ("S2 建", 113, "N09 · f113 / 3.767"),
    ("S3 满", 126, "EMPTY · f126 / 4.200"),
    ("S3 满", 127, "LIVE · f127 / 4.233"),
    ("S3 满", 142, "N11 · f142 / 4.733"),
    ("S3 满", 155, "N12 · f155 / 5.167"),
    ("S3 满", 169, "N13 · f169 / 5.633"),
    ("S4 收", 176, "DIM · f176 / 5.867"),
    ("S4 收", 186, "STOP · f186 / 6.200"),
    ("S4 收", 197, "SHUTTER · f197 / 6.567"),
    ("S5 印", 210, "SHEET · f210 / 7.000"),
)

# --- layout maps ------------------------------------------------------------

LAYOUTS = (
    ("02-layout-start.png", 17 / 30.0, (
        "bar-left", "bar-right", "stage", "mosaic", "still", "fastfetch",
        "toasts", "strip", "cursor",
    ), "START · 0.567s 舞台 / 右侧 / 底条 / toast 布局",
        "stage 900×848 @ 110,92 · mosaic 820×848 @ 1040,92 · "
        "still cell 385×191 · fastfetch 226×210 · strip 1750×88 @ 110,956"),
    ("03-layout-mid.png", 86 / 30.0, (
        "bar-left", "bar-right", "clock", "stage", "mosaic", "still",
        "fastfetch", "reminder", "cliamp", "photos2", "nvim", "nightlight",
        "toasts", "strip", "cursor",
    ), "MID · 2.867s 夜灯 + 7 节点布局",
        "7 nodes · nightlight cell 209×179 · reminder 385×199 · "
        "photos2 209×211 · 全屏已开始变暖 · toast 1 条"),
    ("04-layout-full.png", 169 / 30.0, (
        "stage", "mosaic", "still", "fastfetch", "nightlight", "live",
        "cliamp", "photos2", "nvim", "btop", "notices", "cava", "photos3",
        "ascii", "cmatrix", "strip", "toasts", "chips", "cursor",
    ), "FULL · 5.633s 13 节点全满 / 碰撞",
        "13 nodes · 13 格填满 · 第二条 toast y90 压住 fastfetch 标题 · "
        "chip 压住 cava 柱 · strip 仍 12/16"),
    ("05-layout-dim.png", 186 / 30.0, (
        "bar-left", "bar-right", "clock", "stage", "mosaic", "strip", "cursor",
    ), "DIM / STOP · 6.200s 变暗 + 停钟布局",
        "世界压到 24% · 舞台/底条保持 · bar 压 25% · "
        "cursor 从 photos3 移向舞台中心 · 钟 23:59"),
)

GIFS = (
    ("stage-beats", 0, 90, (110, 92, 900, 848), 720, 15),
    ("build-nodes", 0, 174, None, 960, 12),
    ("mosaic-fill", 0, 169, (1040, 92, 820, 848), 600, 10),
    ("warm", 84, 102, None, 960, 15),
    ("clear-live", 117, 147, CELL_RECT[7], 720, 15),
    ("cursor-lag", 0, 60, None, 960, 12),
    ("toasts", 27, 192, (1400, 20, 500, 160), 600, 8),
    ("strip", 0, 198, (110, 950, 1750, 100), 900, 10),
    ("dim-stop", 171, 198, None, 960, 15),
    ("shutter-sheet", 193, 221, None, 960, 15),
)


# ---------------------------------------------------------------- helpers

_font_cache = {}


def font(size, bold=False, mono=False):
    key = (size, bold, mono)
    if key not in _font_cache:
        if mono:
            path = FONT_MONO
        else:
            path = FONT_CJK_BOLD if bold else FONT_CJK
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def clamp(value, low, high):
    return max(low, min(high, value))


def wrap(draw, text, fnt, max_width):
    """Greedy character wrap; good enough for mixed CJK / ASCII captions."""
    lines = []
    current = ""
    for char in text:
        if char == "\n":
            lines.append(current)
            current = ""
            continue
        trial = current + char
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = char
    if current:
        lines.append(current)
    return lines or [""]


def draw_paragraph(draw, x, y, width, text, size, color, bold=False,
                   line_gap=6):
    fnt = font(size, bold=bold)
    lines = wrap(draw, text, fnt, width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        y += size + line_gap
    return y


def frame_of(t):
    return min(FRAMES - 1, max(0, int(round(t * FPS))))


class Extractor:
    def __init__(self, video, temp_dir, max_frames=None):
        self.video = video
        self.temp = temp_dir
        self.max_frames = FRAMES if max_frames is None else max_frames
        self.cache = {}

    def frame(self, n):
        n = clamp(int(n), 0, self.max_frames - 1)
        if n not in self.cache:
            out = self.temp / ("frame-%04d.png" % n)
            # Exact frame: fast input seeking can land one frame early at
            # 30 fps boundaries, which makes the f-labels lie.
            run([
                "ffmpeg", "-v", "error", "-y", "-i", str(self.video),
                "-vf", "select=eq(n\\,%d)" % n, "-frames:v", "1",
                "-update", "1", str(out),
            ])
            self.cache[n] = Image.open(out).convert("RGB")
        return self.cache[n]


def run(args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            "command failed (%d): %s\n%s"
            % (result.returncode, " ".join(map(str, args)),
               (result.stderr or "")[-1200:]))
    return result


def rect_of(window, t):
    n = frame_of(t)
    if window.crop == "full":
        return None
    if window.crop == "fixed":
        return window.rect
    if window.crop == "cursor":
        x, y = cursor_pos(n)
        half = 110
        return (clamp(x - half, 0, W - 2 * half),
                clamp(y - half, 0, H - 2 * half), 2 * half, 2 * half)
    if window.crop == "chip":
        return chip_rect(n)
    raise ValueError("unknown crop %r" % window.crop)


def cursor_pos(n):
    """prototype_shot6.cursor_at(), in frames (same lag included)."""
    pts = [
        (3, 1390, 196), (17, 1610, 232), (31, 1380, 380), (44, 1612, 452),
        (58, 1830, 452), (72, 1214, 700), (86, 1830, 252), (100, 1826, 664),
        (113, 1452, 700), (123, 1380, 380), (142, 1676, 916),
        (155, 1238, 916), (169, 1452, 916), (186, 960, 560),
    ]
    pos = (pts[0][1], pts[0][2])
    for i, (fr, x, y) in enumerate(pts):
        if n >= fr:
            if i == 0:
                pos = (x, y)
                continue
            pf, px, py = pts[i - 1]
            k = (n - fr) / 6.0
            k = clamp(k, 0.0, 1.0)
            k = k * k * (3.0 - 2.0 * k)
            pos = (int(px + (x - px) * k), int(py + (y - py) * k))
    return pos


def chip_rect(n):
    if n >= 155:
        return CELL_RECT[4]
    return CELL_RECT[7]


def fit_tile(image, width, height, border=True):
    image = ImageOps.contain(image, (max(2, width - 2), max(2, height - 2)),
                             Image.LANCZOS)
    tile = Image.new("RGB", (width, height), (18, 16, 26))
    tile.paste(image, ((width - image.width) // 2,
                       (height - image.height) // 2))
    if border:
        ImageDraw.Draw(tile).rectangle((0, 0, width - 1, height - 1),
                                       outline=BORDER)
    return tile


def make_header(width, window):
    pad = 20
    title_font = font(25, bold=True)
    sub_font = font(14)
    note_font = font(14)
    probe = Image.new("RGB", (width, 10), BG)
    d = ImageDraw.Draw(probe)
    title_lines = wrap(d, "%s · %s" % (window.number, window.title),
                       title_font, width - 2 * pad)
    sub_lines = wrap(d, window.subtitle, sub_font, width - 2 * pad)
    note_lines = wrap(d, window.note, note_font, width - 2 * pad)
    height = pad + len(title_lines) * 32 + 6 + len(sub_lines) * 21 + \
        len(note_lines) * 21 + 14
    strip = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(strip)
    y = pad
    for line in title_lines:
        d.text((pad, y), line, font=title_font, fill=LAVENDER)
        y += 32
    y += 2
    for line in sub_lines:
        d.text((pad, y), line, font=sub_font, fill=SUBTEXT)
        y += 21
    y += 2
    for line in note_lines:
        d.text((pad, y), line, font=note_font, fill=TEXT)
        y += 21
    d.line((pad, height - 7, width - pad, height - 7), fill=BORDER)
    return strip


def make_footer(width):
    strip = Image.new("RGB", (width, 28), BG)
    d = ImageDraw.Draw(strip)
    d.text((20, 7),
           "源 %s · 裁自 %dx%d 成片 · 时间=shot-local 秒 · "
           "生成 tools/shot6/make_window_review.py"
           % (VIDEO.name, W, H),
           font=font(12), fill=OVERLAY)
    return strip


def time_label(n):
    return "f%03d · %.3fs" % (n, n / float(FPS))


def build_strip(window, out_dir, temp_dir, extractor):
    cols = max(1, int(window.cols))
    rows = (len(window.times) + cols - 1) // cols
    tile_w, tile_h = window.tile
    gap = 10
    label_h = 22
    grid_w = cols * (tile_w + gap) - gap
    width = max(1400, grid_w + 40)
    header = make_header(width, window)
    body = Image.new("RGB", (width, rows * (tile_h + label_h + gap) + 6), BG)
    d = ImageDraw.Draw(body)
    start_x = (width - grid_w) // 2
    for index, t in enumerate(window.times):
        n = frame_of(t)
        col = index % cols
        row = index // cols
        x = start_x + col * (tile_w + gap)
        y = row * (tile_h + label_h + gap)
        rect = rect_of(window, t)
        image = extractor.frame(n)
        if rect is not None:
            x0, y0, w0, h0 = rect
            image = image.crop((x0, y0, x0 + w0, y0 + h0))
        tile = fit_tile(image, tile_w, tile_h)
        body.paste(tile, (x, y))
        d.text((x + tile_w // 2, y + tile_h + 4), time_label(n),
               font=font(12, mono=True), fill=TEXT, anchor="ma")
    footer = make_footer(width)
    out = out_dir / ("%s-%s.png" % (window.number, window.key))
    canvas = Image.new("RGB", (width, header.height + body.height +
                               footer.height), BG)
    canvas.paste(header, (0, 0))
    canvas.paste(body, (0, header.height))
    canvas.paste(footer, (0, header.height + body.height))
    canvas.save(out)
    return out


def build_hero(window, out_dir, extractor):
    if window.hero_rect != (0, 0, 0, 0):
        rect = window.hero_rect
    else:
        rect = rect_of(window, window.hero)
    n = frame_of(window.hero)
    image = extractor.frame(n)
    if rect is not None:
        x, y, w, h = rect
        image = image.crop((x, y, x + w, y + h))
    if window.hero_zoom != 1.0:
        image = image.resize((int(image.width * window.hero_zoom),
                              int(image.height * window.hero_zoom)),
                             Image.LANCZOS)
    out = out_dir / ("hero-%s-%s.png" % (window.number, window.key))
    image.save(out)
    return out


def board_tile(window, hero, temp_dir):
    canvas = Image.new("RGB", (380, 560), BG)
    d = ImageDraw.Draw(canvas)
    if isinstance(hero, (str, Path)):
        hero = Image.open(hero).convert("RGB")
    image = ImageOps.contain(hero, (356, 396), Image.LANCZOS)
    canvas.paste(image, (12 + (356 - image.width) // 2,
                         10 + (396 - image.height) // 2))
    d.rectangle((11, 9, 367, 405), outline=BORDER)
    y = 416
    y = draw_paragraph(d, 14, y, 352,
                       "%s · %s" % (window.number, window.title),
                       17, MAUVE, bold=True, line_gap=3)
    y = draw_paragraph(d, 14, y + 2, 352, window.subtitle, 12, SUBTEXT,
                       line_gap=2)
    draw_paragraph(d, 14, y + 2, 352, window.note, 12, TEXT, line_gap=2)
    return canvas


def build_board(windows, heroes, out_dir, temp_dir, name, title, note,
                cols=5):
    tiles = [board_tile(window, heroes[window.key], temp_dir)
             for window in windows]
    rows = (len(tiles) + cols - 1) // cols
    width = cols * 380 + (cols + 1) * 9
    header_h = 86
    canvas = Image.new("RGB", (width, header_h + rows * 578 + 12), BG)
    d = ImageDraw.Draw(canvas)
    d.text((22, 16), title, font=font(28, bold=True), fill=LAVENDER)
    d.text((22, 52), note, font=font(15), fill=SUBTEXT)
    for index, tile in enumerate(tiles):
        x = 9 + (index % cols) * 389
        y = header_h + (index // cols) * 578
        canvas.paste(tile, (x, y))
    out = out_dir / name
    canvas.save(out)
    return out


def build_scene_map(out_dir, temp_dir, extractor):
    cols = 5
    tile_w, tile_h = 480, 270
    label_h = 48
    width = cols * (tile_w + 10) + 10
    rows = (len(SCENE_MAP) + cols - 1) // cols
    header_h = 86
    canvas = Image.new("RGB", (width, header_h + rows * (tile_h + label_h + 8)
                               + 8), BG)
    d = ImageDraw.Draw(canvas)
    d.text((22, 16), "SHOT 6 %s · 二十个时刻 / SCENE MAP" % LABEL,
           font=font(28, bold=True), fill=LAVENDER)
    d.text((22, 52),
           "接 → 起 → 建 → 满 → 收 → 印 · 13 节点 + 3 fill + 首帧/印相 · "
           "全帧 1920×1080 → 480×270", font=font(15), fill=SUBTEXT)
    phase_colors = {
        "S0 接": RED, "S1 起": PEACH, "S2 建": YELLOW,
        "S3 满": GREEN, "S4 收": BLUE, "S5 印": MAUVE,
    }
    for index, (phase, n, label) in enumerate(SCENE_MAP):
        x = 10 + (index % cols) * (tile_w + 10)
        y = header_h + (index // cols) * (tile_h + label_h + 8)
        image = extractor.frame(n)
        tile = fit_tile(image, tile_w, tile_h)
        canvas.paste(tile, (x, y))
        d.text((x, y + tile_h + 5), "f%03d · %.3fs" % (n, n / FPS),
               font=font(12, mono=True), fill=TEXT)
        d.text((x, y + tile_h + 22), "%s · %s" % (phase, label),
               font=font(13), fill=phase_colors.get(phase, TEXT))
    out = out_dir / "00-scene-map.png"
    canvas.save(out)
    return out


def layout_rect(window, n):
    if window.crop == "cursor":
        x, y = cursor_pos(n)
        return (clamp(x - 110, 0, W - 220), clamp(y - 110, 0, H - 220),
                220, 220)
    if window.crop == "chip":
        return chip_rect(n)
    if window.crop == "full":
        return (0, 0, W, H)
    return window.rect


def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def build_layout_map(out_dir, temp_dir, extractor, name, t, keys, title, note):
    n = frame_of(t)
    src = extractor.frame(n)
    view_w, view_h = 1600, 900
    frame = src.resize((view_w, view_h), Image.LANCZOS)
    colors = [RED, GREEN, YELLOW, BLUE, PEACH, TEAL, MAUVE, LAVENDER]
    legend_h = 44 + ((len(keys) + 1) // 2) * 26
    canvas = Image.new("RGB", (view_w, 88 + view_h + legend_h), BG)
    canvas.paste(frame, (0, 88))
    d = ImageDraw.Draw(canvas)
    d.text((24, 14), title, font=font(26, bold=True), fill=LAVENDER)
    d.text((24, 52), note, font=font(15), fill=SUBTEXT)
    sx = view_w / float(W)
    sy = view_h / float(H)
    occupied = []
    for index, key in enumerate(keys, 1):
        window = BY_KEY[key]
        x, y, w, h = layout_rect(window, n)
        x0, y0 = int(x * sx), 88 + int(y * sy)
        x1, y1 = int((x + w) * sx), 88 + int((y + h) * sy)
        color = colors[(index - 1) % len(colors)]
        d.rectangle((x0, y0, x1, y1), outline=color, width=3)
        tx, ty = x0 + 4, y0 + 4
        if w >= W * 0.95 and h >= H * 0.95:
            tx, ty = 8, 88 + view_h - 32
        if ty + 22 > y1:
            ty = max(y0 + 2, y1 - 24)
        for _ in range(12):
            box = (tx, ty, tx + 42, ty + 22)
            if not any(overlap(box, other) for other in occupied):
                break
            ty += 24
            if ty + 22 > 88 + view_h:
                ty = 88 + 8
                tx = min(view_w - 44, tx + 46)
        occupied.append((tx, ty, tx + 42, ty + 22))
        d.rounded_rectangle((tx, ty, tx + 42, ty + 22), radius=4, fill=color)
        d.text((tx + 21, ty + 11), str(index), font=font(14, bold=True),
               fill=BG, anchor="mm")
    base_y = 88 + view_h + 16
    d.text((24, base_y), "图例 / AREA RECTS（成片 f%03d / %.3fs）" % (n, n / FPS),
           font=font(17, bold=True), fill=LAVENDER)
    for i, key in enumerate(keys):
        window = BY_KEY[key]
        x, y, w, h = layout_rect(window, n)
        col = 0 if i < (len(keys) + 1) // 2 else 1
        row = i if col == 0 else i - (len(keys) + 1) // 2
        lx = 24 + col * 790
        ly = base_y + 28 + row * 26
        color = colors[i % len(colors)]
        d.rectangle((lx, ly + 5, lx + 12, ly + 17), fill=color)
        d.text((lx + 18, ly), "%02d  %s  ·  %d×%d @ (%d,%d)"
               % (i + 1, window.title, w, h, x, y),
               font=font(14), fill=TEXT)
    out = out_dir / name
    canvas.save(out)
    return out


def luma(image):
    return ImageStat.Stat(image.convert("L")).mean[0]


def build_seam(out_dir, extractor):
    if not SHOT5_VIDEO.exists():
        return None
    shot5 = Extractor(SHOT5_VIDEO, extractor.temp, max_frames=456)
    a = shot5.frame(455)
    b = extractor.frame(0)
    # MAE via PIL only, no numpy
    pa = a.tobytes()
    pb = b.tobytes()
    total = 0
    count = 0
    for x, y in zip(pa, pb):
        total += abs(x - y)
        count += 1
    mae = total / float(count)
    width = 1860
    header_h = 112
    panel_w, panel_h = 900, 506
    bar_h = 42
    footer_h = 90
    canvas = Image.new("RGB", (width, header_h + panel_h + 30 + bar_h * 2 +
                               20 + footer_h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((22, 16), "SHOT 5 → SHOT 6 接缝 / SEAM", font=font(28, bold=True),
           fill=LAVENDER)
    d.text((22, 52),
           "左：shot5 v0.0.1 最后帧 f455（末帧 luma %.1f）· 右：shot6 f000 "
           "（luma %.1f）· MAE %.2f" % (luma(a), luma(b), mae),
           font=font(15), fill=TEXT)
    d.text((22, 76),
           "film cut 1–6 的实际切点在 n2147 / 71.5667s；shot5 最后可见帧 n2146 "
           "luma 37.9，shot6 f0 luma 107.9。这个差值不是一条淡出，是一次 reset。",
           font=font(14), fill=SUBTEXT)
    y = header_h
    for index, (image, label) in enumerate(((a, "shot5 f455 · 15.1667s"),
                                            (b, "shot6 f000 · 0.000s"))):
        x = 22 + index * (panel_w + 16)
        panel = image.resize((panel_w, panel_h), Image.LANCZOS)
        canvas.paste(panel, (x, y))
        d.rectangle((x, y, x + panel_w - 1, y + panel_h - 1), outline=BORDER)
        d.text((x + 4, y + 4), label, font=font(15, bold=True),
               fill=LAVENDER)
    y += panel_h + 16
    for index, (image, label) in enumerate(((a, "shot5 bar 0–1920 / 26 px"),
                                            (b, "shot6 bar 0–1920 / 26 px"))):
        x = 22
        yy = y + index * (bar_h + 8)
        bar = image.crop((0, 0, W, 26)).resize((1800, bar_h), Image.LANCZOS)
        canvas.paste(bar, (x, yy))
        d.rectangle((x, yy, x + 1799, yy + bar_h - 1), outline=BORDER)
        d.text((x + 4, yy + 2), label, font=font(12, bold=True),
               fill=LAVENDER)
    y += bar_h * 2 + 30
    d.text((22, y), "结论：第 0 帧不是 shot5 的尾帧。照片墙（14 kept + 自拍）、"
           "toast、live cam、顶栏标签全部换了；舞台从无到满。",
           font=font(16), fill=YELLOW)
    d.text((22, y + 26), "选择：A 接 shot5 2K 尾帧（推荐）；B 保留 reset；"
           "C 加 3–6 帧转场。见 WINDOW-REVIEW §0.6 Q1。",
           font=font(15), fill=TEXT)
    out = out_dir / "00a-seam.png"
    canvas.save(out)
    return out


def build_sheet_map(out_dir, extractor, t=7.0):
    n = frame_of(t)
    src = extractor.frame(n)
    view_w, view_h = 1600, 900
    frame = src.resize((view_w, view_h), Image.LANCZOS)
    legend_h = 44 + 8 * 26
    canvas = Image.new("RGB", (view_w, 88 + view_h + legend_h), BG)
    canvas.paste(frame, (0, 88))
    d = ImageDraw.Draw(canvas)
    d.text((24, 14), "CONTACT SHEET · 4×4 / f%03d / %.3fs" % (n, n / FPS),
           font=font(26, bold=True), fill=LAVENDER)
    d.text((24, 52),
           "格 449×218 / gap 10 / 起点 44,44 · 15 张整屏缩略（400×225 → "
           "449×218，非等比）+ 第 16 格空；红框 = 第 16 格",
           font=font(15), fill=SUBTEXT)
    sx = view_w / float(W)
    sy = view_h / float(H)
    colors = [RED, GREEN, YELLOW, BLUE, PEACH, TEAL, MAUVE, LAVENDER]
    for k in range(16):
        cx = 44 + (k % 4) * (449 + 10)
        cy = 44 + (k // 4) * (218 + 10)
        x0 = int(cx * sx)
        y0 = 88 + int(cy * sy)
        x1 = int((cx + 449) * sx)
        y1 = 88 + int((cy + 218) * sy)
        col = RED if k == 15 else colors[k % len(colors)]
        d.rectangle((x0, y0, x1, y1), outline=col, width=3)
        d.rounded_rectangle((x0 + 3, y0 + 3, x0 + 37, y0 + 23), radius=4,
                            fill=col)
        d.text((x0 + 20, y0 + 13), "%02d" % (k + 1), font=font(12, bold=True),
               fill=BG, anchor="mm")
    base_y = 88 + view_h + 16
    d.text((24, base_y), "图例 / CELLS（48×48 起点；449×218）", font=font(17),
           fill=LAVENDER)
    clocks = ["14:47", "15:24", "16:00", "16:37", "17:14", "17:51",
              "18:27", "19:04", "19:41", "20:18", "20:54", "21:31",
              "22:08", "22:45", "23:59", "23:59"]
    for i in range(16):
        col = 0 if i < 8 else 1
        row = i if col == 0 else i - 8
        lx = 24 + col * 790
        ly = base_y + 28 + row * 26
        color = RED if i == 15 else colors[i % len(colors)]
        d.rectangle((lx, ly + 5, lx + 12, ly + 17), fill=color)
        detail = "空白 / 23:59 —" if i == 15 else "缩略 · %s" % clocks[i]
        d.text((lx + 18, ly), "%02d  %s  ·  cell @ %d,%d"
               % (i + 1, detail, 44 + (i % 4) * 459,
                  44 + (i // 4) * 228), font=font(14), fill=TEXT)
    out = out_dir / "06-sheet-map.png"
    canvas.save(out)
    return out


def build_gif(name, start, end, rect, width, fps, gifs_dir, extractor):
    filters = []
    if rect is not None:
        x, y, w, h = rect
        filters.append("crop=%d:%d:%d:%d" % (w, h, x, y))
    filters.append("scale=%d:-2:flags=lanczos" % width)
    filters.append("fps=%d" % fps)
    filters.append(
        "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];"
        "[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle")
    out = gifs_dir / (name + ".gif")
    run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", "%.4f" % (start / float(FPS)),
        "-t", "%.4f" % ((end - start) / float(FPS)),
        "-i", str(VIDEO), "-vf", ",".join(filters), "-loop", "0", str(out),
    ])
    return out


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    global VIDEO, FRAMES, LABEL
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", default=str(VIDEO))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--only", default="", help="comma-separated window keys")
    parser.add_argument("--skip-strips", action="store_true")
    parser.add_argument("--skip-gifs", action="store_true")
    parser.add_argument("--skip-board", action="store_true")
    parser.add_argument("--skip-maps", action="store_true")
    parser.add_argument("--skip-scene-map", action="store_true")
    parser.add_argument("--keep-temp", action="store_true")
    parser.add_argument("--label", default="v0.0.1")
    parser.add_argument("--frames", type=int, default=222)
    args = parser.parse_args()

    VIDEO = Path(args.video)
    FRAMES = args.frames
    LABEL = args.label
    if not VIDEO.exists():
        raise SystemExit("missing video: %s" % VIDEO)

    out = Path(args.out)
    windows_dir = out / "windows"
    gifs_dir = out / "gifs"
    for directory in (out, windows_dir, gifs_dir):
        directory.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="shot6-review-"))
    extractor = Extractor(VIDEO, temp_dir)
    try:
        windows = list(WINDOWS)
        if args.only:
            wanted = {item.strip() for item in args.only.split(",")
                      if item.strip()}
            unknown = wanted - set(BY_KEY)
            if unknown:
                raise SystemExit("unknown window keys: %s"
                                 % ", ".join(sorted(unknown)))
            windows = [window for window in WINDOWS if window.key in wanted]

        heroes = {}
        if args.skip_strips:
            for window in windows:
                heroes[window.key] = windows_dir / (
                    "hero-%s-%s.png" % (window.number, window.key))
                if not heroes[window.key].exists():
                    raise SystemExit("missing hero: %s" % heroes[window.key])
        else:
            for window in windows:
                print("strip", window.number, window.key)
                build_strip(window, windows_dir, temp_dir, extractor)
                heroes[window.key] = build_hero(window, windows_dir, extractor)

        if not args.skip_board and len(windows) == len(WINDOWS):
            print("board all")
            build_board(
                list(WINDOWS), heroes,
                out, temp_dir, "01-window-board.png",
                "SHOT 6 %s · 窗口总览 / WINDOW BOARD" % LABEL,
                "33 个内容区域/过渡（节点 + 顶栏 + 底条 + 三个 fill + 印相）· "
                "按场景排序 · 每格是该区域 hero · 逐窗细看 windows/NN-*.png",
                cols=5,
            )
            build_board(
                list(WINDOWS[:17]), heroes,
                out, temp_dir, "01a-window-board-act1.png",
                "SHOT 6 %s · ACT 1 / 接 + 起 + 建（01–17）" % LABEL,
                "接缝 + 顶栏 + 舞台 + 前 7 个节点 + toasts/chips/cursor/warm",
                cols=5,
            )
            build_board(
                list(WINDOWS[17:]), heroes,
                out, temp_dir, "01b-window-board-act2.png",
                "SHOT 6 %s · ACT 2 / 满 + 收 + 印（18–33）" % LABEL,
                "empty/live + ascii/cava/photos3 + strip + dim/stop/shutter + 印相",
                cols=5,
            )
        if not args.skip_scene_map:
            print("scene map")
            build_scene_map(out, temp_dir, extractor)
        if not args.skip_maps:
            print("seam")
            build_seam(out, extractor)
            print("layout maps")
            for name, t, keys, title, note in LAYOUTS:
                build_layout_map(out, temp_dir, extractor, name, t, keys,
                                 title, note)
            print("sheet map")
            build_sheet_map(out, extractor, 7.0)
        if not args.skip_gifs:
            for name, start, end, rect, width, fps in GIFS:
                print("gif", name)
                build_gif(name, start, end, rect, width, fps, gifs_dir,
                          extractor)

        manifest = {
            "shot": "shot6",
            "label": LABEL,
            "source": {
                "path": str(VIDEO.resolve().relative_to(ROOT))
                if VIDEO.resolve().is_relative_to(ROOT) else str(VIDEO),
                "size_bytes": VIDEO.stat().st_size,
                "sha256": sha256(VIDEO),
                "video_frames": FRAMES,
                "video_duration": FRAMES / FPS,
                "width": W,
                "height": H,
                "fps": FPS,
            },
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "windows": [
                {
                    "number": window.number,
                    "key": window.key,
                    "title": window.title,
                    "rect": list(window.rect),
                    "crop": window.crop,
                    "times": list(window.times),
                    "hero": window.hero,
                }
                for window in WINDOWS
            ],
            "scene_map": [
                {"phase": phase, "frame": n, "t": n / FPS, "label": label}
                for phase, n, label in SCENE_MAP
            ],
            "outputs": sorted(
                str(path.relative_to(out))
                for path in out.rglob("*") if path.is_file()
            ),
        }
        (out / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        print("wrote", out)
    finally:
        if args.keep_temp:
            print("temp", temp_dir)
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
