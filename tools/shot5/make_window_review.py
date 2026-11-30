#!/usr/bin/env python3
"""Build a window-by-window review kit for Shot 5 v0.0.1.

The kit comes from the canonical 1080p base, never from a still dump:

    work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4
    (1920x1080 / 456 encoded frames / 15.200 s video, last frame 15.1667 / 15.230 s audio)

Outputs land in ``work/shot5/review/`` (gitignored):

    00-scene-map.png             12 个状态 × 4 个时刻 = 48 格全帧
    01-window-board.png          35 个内容区域/过渡各一张 hero 的 board
    01a-window-board-seg1.png    seg1 的 19 个区域
    01b-window-board-seg2.png    seg2 的 16 个区域
    02-layout-seg1.png           1.90 s 的舞台/四摊位/电影条/keycap 布局
    03-layout-clip.png           4.50 s 的抓拍卡/气泡/剪贴板扇形布局
    04-layout-annotate.png       5.70 s 的标注窗（含拖拽）布局
    05-layout-keep.png           8.60 s 的钉墙/host cam/转码/底栏布局
    06-layout-desktop.png        11.80 s 的照片墙/live cam/气泡布局
    07-layout-selfie.png         12.60 s 的自拍/toast 布局
    08-photo-wall-map.png        14 张 kept 卡的 rect / 时间戳
    windows/hero-*.png           每个区域 hero 原尺寸裁切（读字用）
    windows/NN-*.png             每个区域的时间条（3–15 个时刻）
    gifs/*.gif                   关键动效
    manifest.json                产物清单 + 源片 sha256

Clock
-----
One clock: shot-local t = 0.00–15.1667 s in the encoded video.  The code's
DURATION is 15.230 (audio tail), but the video has 456 frames = 15.200 s
(last frame PTS 15.1667);
this kit never asks ffmpeg for a frame beyond f455.  Story cut points:
opening 0.30, seg1 0.30–7.382, seg2 7.382–10.15, desktop 10.15–15.02,
fade 15.02–15.23 (the last two frames are not in the video).

Usage:
    work/shot2/.venv/bin/python tools/shot5/make_window_review.py
    work/shot2/.venv/bin/python tools/shot5/make_window_review.py \
        --only stage,annotate --skip-gifs --skip-maps
    work/shot2/.venv/bin/python tools/shot5/make_window_review.py \
        --video work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4 \
        --out work/shot5/review-v001
    work/shot2/.venv/bin/python tools/shot5/make_window_review.py \
        --video work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4 \
        --out work/shot5/review-2k --scale 1.3333333333 \
        --label "v0.0.2 2K" --frames 457

The kit is 1080p by default.  The 2K master (2560x1440 / 457 f) is reviewed
with ``--scale 1.3333333333 --frames 457``: every screen rect is multiplied
by 4/3 exactly once, while the sheets stay 1080p-sized (same montages, crops
come out of the 2K frames).

The rects/times are v0.0.1 facts from ``tools/shot5/prototype_shot5.py``;
update WINDOWS / SCENE_MAP / PHOTO_CARDS when the base changes.
"""

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
VIDEO = ROOT / "work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4"
DEFAULT_OUT = ROOT / "work/shot5/review"

W, H, FPS = 1920, 1080, 30
FRAMES = 456  # encoded video; audio is 15.230 s
LABEL = "v0.0.1"
SCALE = 1.0  # 1.0 = 1080p design px; 2K master = 1.3333333333

FONT_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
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

# --- fixed screen rects (x, y, w, h) ------------------------------------

CLICK = (740, 640, 360, 240)
STAGE = (110, 92, 900, 848)
THEME = (1040, 92, 440, 328)
BTOP = (1500, 92, 360, 328)
CLIP = (1040, 440, 440, 300)
SIGN = (1500, 440, 360, 300)
FILM = (110, 956, 1750, 88)
KEYCAP_WIDE = (1420, 880, 440, 70)
CANDID = (540, 190, 840, 580)
BUBBLE_TAKEN = (950, 100, 500, 120)
CLIPFAN = (660, 250, 680, 320)
ANNOTATE = (680, 220, 980, 620)
SAVE_TOAST = (1440, 790, 420, 110)
BUBBLE_KEEP = (700, 740, 420, 120)
HOSTCAM = (40, 280, 700, 472)   # 880x576 window @ 80,400 + pad
TRANSCODE = (1340, 280, 520, 540)
SHELLSTRIP = (40, 830, 1360, 96)
SAVERCAM = (1480, 740, 360, 260)
DESKTOPCAM = (40, 360, 640, 560)
BUBBLE_LIKE = (690, 680, 480, 130)
SELFIE = (840, 240, 640, 430)
TOAST_HERE = (1425, 65, 410, 115)   # v0.0.2 toast 533x139 @ 1907,93 + 1px outline
CAPTIONS = (0, 1000, 1920, 60)
# 2K: the story clock sits at 2560-bar x 1206-1350 (= design 905-1013), so
# the split is 900 design px and 05-bar-right actually contains 14:32/14:47.
BAR_LEFT = (0, 0, 900, 70)
BAR_RIGHT = (900, 0, 1020, 70)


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
    crop: str  # "fixed" | "full" | "cursor"
    rect: tuple = (0, 0, 0, 0)
    hero: float = 0.0
    hero_rect: tuple = (0, 0, 0, 0)
    board: bool = True


WINDOWS = (
    Window(
        "handoff", "01", "HANDOFF — shot4 尾帧 / friendship 窗口雨",
        "1920×1080 · shot4 B2 最后一帧（窗口雨 + `[ 好呀 ]`）· 0.00–0.30 压住 · opening()",
        "成片 0.00–0.30 · 0.08 点击；0.14 白闪；0.30 收束到 Elyms1；hero 0.05；先看 0.00/0.20/0.30 的接缝",
        (0.00, 0.04, 0.07, 0.10, 0.14, 0.20, 0.26, 0.29), 4, (480, 270),
        "full", hero=0.05,
    ),
    Window(
        "click", "02", "CLICK — `[ 好呀 ]` 按钮 / 点击涟漪",
        "按钮 @ (852,745) · 15 px 字 · 0.08 click ring 18→76 px · 缩放围绕按钮 · opening()",
        "成片 0.02–0.26 · 0.08 光标到点；0.08–0.14 白闪 + ring；0.20 后窗口缩到按钮；hero 0.08",
        (0.02, 0.05, 0.08, 0.10, 0.12, 0.16, 0.20, 0.26), 3, (300, 200),
        "fixed", rect=CLICK, hero=0.08,
    ),
    Window(
        "reveal", "03", "REVEAL — 窗口收束 / Elyms1 桌面露出",
        "0.08–0.30 scale 1→0.08、alpha→0；0.30 全亮 Elyms1 + 真实 bar + 四摊位同时出现",
        "成片 0.10/0.16/0.22/0.28/0.30 · 0.30 舞台按 boot scale 从 0 长到 900×848；注意顶栏是突然出现的",
        (0.08, 0.12, 0.16, 0.20, 0.24, 0.28, 0.30), 4, (480, 270),
        "full", hero=0.22,
    ),
    Window(
        "bar-left", "04", "TOPBAR / LEFT — 真实 shell bar 左段 + 剧情标签",
        "**2560×33 原生 2K bar** · workspace 1–5 · 剧情标签 x=330（2K 440）：`stage://elyms ● REC` / `keeps://shot_003.png ● KEPT` / `desktop://first-day ● KEPT`",
        "成片 0.30–15.02（9.23–10.15 屏保隐藏）· 7.382 和 10.15 切标签；真实 workspace 5 在亮",
        (0.32, 1.00, 3.00, 6.00, 7.45, 10.20, 12.60, 14.80), 2, (540, 70),
        "fixed", rect=BAR_LEFT, hero=3.00,
    ),
    Window(
        "bar-right", "05", "TOPBAR / RIGHT — 真实日期 / 时间 / 天气 / 电量",
        "2K bar 右段 · 故事时间 `周六 21 11月 14:32`（0.30–10.17）→ `14:47`（10.17–末帧）· 咖啡杯 + 四个天气图标保留",
        "成片 0.30–末帧（9.23–10.15 屏保隐藏）· D2：只 patch 烘焙字字形框，`16:01` 不再出现；photo wall 14:32–14:45 / selfie 14:47:03 对得上",
        (0.32, 1.00, 3.00, 6.00, 7.45, 10.20, 12.60, 14.80), 2, (410, 70),
        "fixed", rect=BAR_RIGHT, hero=3.00,
    ),
    Window(
        "stage", "06", "STAGE — `stage://elyms` 直播间 / c02 表演",
        "900×848 @ (110,92) · glass chrome · 1080p // 30fps · 底部 TAKE %02d / 04 + frame %04d · 4 行 scanline",
        "成片 0.30–7.38 · pose 01→04→05→08→02→08→07→06；boot 0.30–0.75；底部状态和 filmstrip 的 SHOTS 计数不是同一套",
        (0.32, 0.50, 0.75, 1.20, 1.90, 2.50, 3.00, 3.50, 4.00, 5.20, 6.00, 7.30),
        4, (300, 283), "fixed", rect=STAGE, hero=1.90,
    ),
    Window(
        "theme", "07", "THEME STALL — 7 张主题卡",
        "440×328 @ (1040,92) · 4+3 张 92×86 卡 · 高亮 `i=int(t*2)%7`，2.3 后固定 elyms · 底部 SUPER+CTRL+T",
        "成片 0.30–7.38 · 0.3–2.3 高亮轮换（tokyo-night / latte …）；2.3 后 elyms；3.45 后被抓拍卡/标注窗挡住",
        (0.60, 1.00, 1.90, 2.40, 3.00, 3.40), 3, (300, 224),
        "fixed", rect=THEME, hero=2.40,
    ),
    Window(
        "btop", "08", "BTOP // NVIM — 第二摊",
        "360×328 @ (1500,92) · cpu/mem/gpu/net bars + colors.toml 6 行 + `git: first-day` · 字 10–11 px",
        "成片 0.30–7.38 · bars 正弦；nvim 光标 blink；下半约 2/3 空；3.45 后被抓拍卡/标注窗挡住",
        (0.60, 1.90, 3.00, 3.40), 3, (300, 273),
        "fixed", rect=BTOP, hero=1.90,
    ),
    Window(
        "clipboard", "09", "CLIPBOARD STALL — `clipboard history`",
        "440×300 @ (1040,440) · 3 张 128×77 缩略图 `shot_001/002/003`（1.85 / 2.77 / 3.45 渐进）· `> bored` 3.45 后 · SUPER+CTRL+V",
        "成片 0.30–7.38 · D7：0.6 0 张、1.9 一张、2.77 两张、3.45 三张（3.45 起 candid 卡压住缩略图区，三张要看 16 CLIPBOARD FAN / gif）；无 `shot_004`；4.28 起被 fan/标注窗挡住",
        (0.60, 1.90, 3.60, 4.20, 4.30, 4.50), 3, (300, 205),
        "fixed", rect=CLIP, hero=4.50,
    ),
    Window(
        "branding", "10", "BRANDING // SCREENSAVER — 招牌摊",
        "360×300 @ (1500,440) · `I USE / ARCH / BTW` 32 px + `(doge)` · 居中于 30 px title 下",
        "成片 0.30–7.38 只显示 ARCH；`use_elyms = t >= 9.2` 在这段永远不触发；ELYMS 只在 9.23 全屏屏保出现",
        (0.60, 1.90, 3.00, 3.40), 3, (300, 250),
        "fixed", rect=SIGN, hero=1.90,
    ),
    Window(
        "filmstrip", "11", "FILMSTRIP — SHOTS 计数 / 3 张拍立得",
        "1750×88 @ (110,956) · SHOTS NN + 286×72 卡 · shot_001 1.85 / shot_002 2.77 / shot_003 3.45 · label 11 px",
        "成片 0.30–7.38 · 卡时间 14:32:07 / 14:32:11 / 14:32:19；SHOTS 03 与 stage 的 TAKE 02/04 不是同一套",
        (0.60, 1.84, 1.90, 2.76, 2.90, 3.44, 3.60, 4.50, 6.40, 7.30),
        3, (560, 28), "fixed", rect=FILM, hero=6.40,
    ),
    Window(
        "keycap", "12", "KEYCAP — 键位提示浮层",
        "30 px high · PRINT SCREEN 1.35–2.05 / SUPER+CTRL+V 4.28–4.72 / SUPER+CTRL+W 10.1–10.8 · 按下的键亮粉边",
        "成片 1.50/1.85/4.40/4.60/10.30/10.50 · 10.1–10.8 的 SUPER+CTRL+W 压在 photo wall 的 kept-12/13 卡上",
        (1.50, 1.85, 2.00, 4.40, 4.55, 4.70, 10.30, 10.50, 10.70),
        3, (320, 50), "fixed", rect=KEYCAP_WIDE, hero=1.85,
    ),
    Window(
        "cursor", "13", "CURSOR — 取景框 / 箭头 / 拖拽",
        "白色箭头 + 四角 bracket 16–19 px + hot 粉圈 · cursor_pos 关键帧 0.00–14.20 · 5.55–5.95 跟 annotation 平移",
        "成片全段 · D3：13.60 到 (1780,145)（2K 2373,193）点 widget toast；12.40 仍在 selfie 卡里面",
        (0.05, 0.08, 1.90, 3.60, 4.50, 5.60, 6.40, 7.50, 12.40, 13.60),
        3, (220, 220), "cursor", hero=3.60,
    ),
    Window(
        "candid", "14", "CANDID — `shot_003` 抓拍大卡",
        "760×500 拍立得 @ (580,220) · shot_003 / 14:32:19 · 3.45 滑入、3.9 转 2° · `frame 0x1A // eyes closed`",
        "成片 3.45–4.62 · 3.45 从右下 40/30 px 滑入；4.62 annotation 打开时整卡硬切消失",
        (3.46, 3.50, 3.60, 3.80, 3.95, 4.10, 4.30, 4.50, 4.60),
        3, (300, 205), "fixed", rect=CANDID, hero=3.60,
    ),
    Window(
        "bubble-taken", "15", "BUBBLE — `别发那张！我看起来好无聊`",
        "430×~62 @ (980,130) · 字 22 px · 3.8 淡入，压在 theme stall 上 · bubble()",
        "成片 3.80–4.62 · 气泡尾巴指向左下；4.5 仍完整；和 theme 的 title bar / 卡片重叠",
        (3.80, 3.90, 4.05, 4.25, 4.45, 4.60), 3, (320, 75),
        "fixed", rect=BUBBLE_TAKEN, hero=4.10,
    ),
    Window(
        "clipfan", "16", "CLIPBOARD FAN — 剪贴板历史扇形",
        "3 张 300×185 @ (700,330) + `> bored` 640×44 bar · 4.28–4.64 · tilt -10/0/+9 · 与右侧 stall 重复",
        "成片 4.28–4.64 · 3 张 shot_003/002/001；bar 从 680 到 1300，压住 candid 左半；和静止 clipboard stall 同时存在",
        (4.28, 4.32, 4.38, 4.44, 4.50, 4.58, 4.63), 2, (340, 160),
        "fixed", rect=CLIPFAN, hero=4.50,
    ),
    Window(
        "annotate", "17", "ANNOTATE — `omasnap // annotate` 标注窗",
        "880×564 @ (760,248) · 560×350 图 + MARKUP 5 工具 + OCR + KEEP/DELETE · 4.62–6.42 · drag -70,-18 → spring",
        "成片 4.62–6.42 · D9：截图里本身带 `I look so bored`，OCR 框选的是这行实际存在的字；5.02 heart / 5.15 OCR / 5.55–5.95 拖动 + 回弹 / 6.2 KEEP 白框",
        (4.62, 4.70, 4.85, 5.00, 5.15, 5.30, 5.45, 5.55, 5.65, 5.75, 5.85, 5.95, 6.10, 6.25, 6.40),
        3, (440, 290), "fixed", rect=ANNOTATE, hero=5.70,
    ),
    Window(
        "save-toast", "18", "TOAST — `saved to ~/Pictures/Screenshots`",
        "360×64 @ (1470,820) · 绿 ✓ + `shot_003.png · 3.4 MB` · 6.32–7.12 · toast()",
        "成片 6.32–7.12 · annotation 6.42 才关，toast 与面板底边只差 8 px；背景是 wallpaper 的 `loading` 字",
        (6.32, 6.36, 6.40, 6.50, 6.70, 6.90, 7.05), 3, (320, 75),
        "fixed", rect=SAVE_TOAST, hero=6.50,
    ),
    Window(
        "bubble-keep", "19", "BUBBLE — `……这张，真的留着？`",
        "360×~62 @ (720,760) · 字 22 px · 6.75–7.38 · 左下角，压 wallpaper 的 `OK` 字块边缘",
        "成片 6.75–7.38 · 7.38 硬切 seg2 时气泡还在；这是 seg1 的最后一个情绪点",
        (6.75, 6.85, 7.00, 7.20, 7.35), 3, (320, 80),
        "fixed", rect=BUBBLE_KEEP, hero=7.00,
    ),
    Window(
        "cut1", "20", "CUT — SEG1 → SEG2 硬切",
        "f221 (7.3667) → f222 (7.400)；代码阈值 7.382 落在两帧之间 · 前：annotation 收、save toast 尾；后：scrapbook 墙 + 3 kept + host cam + transcode",
        "成片 7.350/7.3667/7.400 · 代码阈值 7.382 落在 f221(7.3667)→f222(7.400) 之间；无视觉转场；顶栏标签切 `keeps://`",
        (7.350, 7.3667, 7.400, 7.450), 2, (480, 270),
        "full", hero=7.400,
    ),
    Window(
        "scrapbook", "21", "SCRAPBOOK — 钉墙 / 网格 / 3 张 kept",
        "全屏 · 36 px 深色网格 + 中央 glow + 3 张 220×140 kept.png（左上/右上/右下）+ 78 alpha wash",
        "成片 7.382–10.15 · 背景 Elyms1 被压暗约 22%；3 张 kept 都写 `kept.png` / `14:32`；网格延伸到 bar 下",
        (7.382, 7.400, 7.450, 7.600, 8.000, 8.600, 9.000, 9.200), 4, (480, 270),
        "full", hero=8.600,
    ),
    Window(
        "pinned", "22", "PINNED — 坏照片钉墙",
        "620×400 @ (700,220) · shot_003 / 14:32:19 · tape ×2 · tilt -2° · 白边 10 px",
        "成片 7.382–9.23 · 7.382 已在；9.23 屏保盖住；卡面 c02-08 与 seg1 抓拍是同一帧",
        (7.382, 7.450, 7.700, 8.000, 8.600, 9.000, 9.200), 3, (330, 220),
        "fixed", rect=(680, 200, 660, 440), hero=8.000,
    ),
    Window(
        "hostcam", "23", "HOST CAM — 左侧 c02-02 live cam",
        "2K 880×576 @ (80,400) · `cam://elyms` + `cam 01 // 30fps` + `CAM 01` / `c02-02` · 无 TAKE/frame（D8）",
        "成片 7.382–10.15 · D8 之后 chrome 与 seg1 舞台不同（无 TAKE/frame）；9.23 后被屏保盖住，review 只取到 9.22",
        (7.450, 7.600, 8.000, 8.600, 9.000, 9.150, 9.220),
        3, (340, 236), "fixed", rect=HOSTCAM, hero=8.600,
    ),
    Window(
        "transcode", "24", "TRANSCODE — `omarchy transcode ascii`",
        "480×500 @ (1360,300) · 5 行命令 7.45+i*0.14 · ASCII preview 440×248 从 8.15 起 · 字 11 px",
        "成片 7.382–9.23 · 7.45 只有第一行，面板大半空；8.15 预览；9.23 屏保盖住；命令 `--cols 160` 与 14,400 cells 对得上",
        (7.382, 7.450, 7.600, 7.750, 8.000, 8.150, 8.400, 8.600, 9.000, 9.100),
        2, (300, 312), "fixed", rect=TRANSCODE, hero=8.600,
    ),
    Window(
        "shellstrip", "25", "SHELL STRIP — `cp shot_003.png ~/Pictures/keeps/`",
        "1260×62 @ (60,846) · `$` + 命令 + blink 光标 · 7.50 起 · 字 15 px",
        "成片 7.50–9.23 · 底栏很宽但只有一行；9.23 屏保盖住；和 transcode 的 `writing …screensaver.txt` 是两条不同目的",
        (7.450, 7.500, 7.550, 7.700, 8.000, 8.600, 9.000), 2, (680, 48),
        "fixed", rect=SHELLSTRIP, hero=8.000,
    ),
    Window(
        "screensaver", "26", "SCREENSAVER — 全屏 ASCII `I LIKE ELYMS BTW`",
        "全屏 160×90 ASCII（12 px/cell）· **64 px** 标题 + `branding // screensaver` + `[ any key to wake ]` · 9.23–10.15",
        "成片 9.23–10.15 · 0.16 s 淡入 / 10.03–10.15 淡出；9.23–10.15 顶栏隐藏；ASCII 由 c02-06 第 45 帧生成",
        (9.220, 9.250, 9.300, 9.500, 9.800, 10.000, 10.050, 10.100, 10.140),
        3, (480, 270), "full", hero=9.500,
    ),
    Window(
        "savercam", "27", "SCREENSAVER LIVE CAM — 右下小窗",
        "320×220 @ (1500,760) · c02-02 循环 + `● live` + 8 px 边 · fit_cover 312×192 · 4 px scanline",
        "成片 9.23–10.15 · 画面被 scanline 压成白色块；和全屏 ASCII 的 live cam 同位；9.23 前是 scrapbook 的 host cam",
        (9.300, 9.500, 9.800, 10.000, 10.100), 3, (300, 217),
        "fixed", rect=SAVERCAM, hero=9.500,
    ),
    Window(
        "wake", "28", "WAKE — 屏保淡出 → 照片墙桌面（f305）",
        "10.03 开始淡出，10.15 屏保 alpha 到 0；但 30 fps 下首张桌面帧是 10.1667（f305） · 顶栏 desktop://first-day",
        "成片 10.130/10.150/10.1667/10.200 · 10.150 还是 keep 尾，10.1667 才切桌面；无闪白、无 crossfade",
        (10.130, 10.150, 10.1667, 10.200), 2, (480, 270),
        "full", hero=10.1667,
    ),
    Window(
        "photowall", "29", "PHOTO WALL — 14 张 kept 卡",
        "全屏 · 14 张 **360×224** 卡（tilt ±5°）+ Elyms1 原壁纸 · kept-01 `14:32:07` → kept-14 `14:45:46`（D5）",
        "成片 10.1667–末帧 · 所有卡在 10.1667 同时存在；卡位置见 08-photo-wall-map；12.35 后自拍卡叠加；标签 13 px（2K）",
        (10.1667, 10.200, 10.500, 11.000, 11.450, 11.800, 12.350, 12.600, 13.700, 14.800),
        3, (480, 270), "full", hero=11.000,
    ),
    Window(
        "desktopcam", "30", "DESKTOP LIVE CAM — 左下大窗",
        "600×520 @ (60,380) · 无 title chrome · `● LIVE` badge + c02-02 · 4 px scanline · 与 photo wall 卡重叠",
        "成片 10.15–15.02 · stage(chrome=False)；600×520 原生 160×138 放大 3.75×；左下角压 kept-01/06/12 等",
        (10.200, 10.600, 11.000, 11.450, 11.800, 12.350, 12.600, 13.700, 14.800),
        3, (300, 263), "fixed", rect=DESKTOPCAM, hero=11.800,
    ),
    Window(
        "bubble-like", "31", "BUBBLE — `……嗯，我也喜欢有你在这里。`",
        "460×~62 @ (700,700) · 字 22 px · 11.45–12.35 · 压在 live cam 右侧/photo wall 上",
        "成片 11.45–12.35 · 12.35 自拍卡出现前消失；这是第四句歌词的唯一字幕",
        (11.450, 11.550, 11.700, 11.900, 12.100, 12.250, 12.340), 3, (320, 80),
        "fixed", rect=BUBBLE_LIKE, hero=11.800,
    ),
    Window(
        "selfie", "32", "SELFIE — `shot_006` / 14:47:03",
        "600×390 @ (860,260) · 心形贴纸 + 12.35 0.1 s 白闪 + 卡硬切（k 未用）· 只有 Elyms 一人 · cursor 12.40 在卡内",
        "成片 12.35–15.02 · 卡压住 kept-04/05/09/10；`我们` 的自拍没有用户；白闪 0.1 s 和卡硬切同时",
        (12.350, 12.400, 12.500, 12.700, 13.000, 13.700, 14.800), 3, (400, 269),
        "fixed", rect=SELFIE, hero=12.600,
    ),
    Window(
        "toast-here", "33", "TOAST — `Elyms is here`",
        "**533×139 @ (1907,93)** · 144×113 像素 sprite · `Elyms is here` / `she kept the photo` · 13.34 起淡入",
        "成片 13.40–末帧（13.40 已可见、13.48 满、13.55 完整）· D3：13.60 光标 (2373,193) 点在 toast 上",
        (13.550, 13.600, 13.700, 13.900, 14.200, 14.800), 3, (320, 75),
        "fixed", rect=TOAST_HERE, hero=13.800,
    ),
    Window(
        "captions", "34", "CAPTIONS — `first day // kept` / `~/Pictures/keeps`",
        "底部 (70,1030) 16 px / 右 (1850,1030) 13 px · 10.15 起 · 压在 wallpaper 的 `SAI` 大字上",
        "成片 10.15–15.02 · 左下有 `@...` 水印；对比度低；和 photo wall 的 14:32–14:47 时间线没有关系",
        (10.200, 11.000, 12.600, 13.700, 14.800), 2, (640, 20),
        "fixed", rect=CAPTIONS, hero=14.800,
    ),
    Window(
        "fade", "35", "END — 15.02 → 末帧（D1 无淡出）",
        "D1：删掉 15.02 的全局淡出；457 f / 15.2333 s，末帧 15.20 仍全亮；音频 15.230 s",
        "成片 15.00–15.20（f455 / f456）· 末帧 luma 101.64 与 14.67 的 101.64 一致；shot6 从同一张 Elyms1 + 14:47 硬切进来",
        (15.000, 15.030, 15.060, 15.090, 15.120, 15.150, 15.1667, 15.200), 4,
        (480, 270), "full", hero=15.200,
    ),
)

BY_KEY = {window.key: window for window in WINDOWS}

# --- 12 states x 4 moments -------------------------------------------------

SCENE_MAP = (
    ("S0 承接 / 点击", 0.00, "S0 · 0.00 尾帧"),
    ("S0 承接 / 点击", 0.05, "S0 · 0.05 光标"),
    ("S0 承接 / 点击", 0.10, "S0 · 0.10 点击"),
    ("S0 承接 / 点击", 0.20, "S0 · 0.20 收束"),
    ("S1 收束 / 桌面", 0.26, "S1 · 0.26 收束"),
    ("S1 收束 / 桌面", 0.30, "S1 · 0.30 露出"),
    ("S1 收束 / 桌面", 0.50, "S1 · 0.50 boot"),
    ("S1 收束 / 桌面", 0.75, "S1 · 0.75 舞台满"),
    ("S2 表演 / 第一张", 1.20, "S2 · 1.20 pose 04"),
    ("S2 表演 / 第一张", 1.85, "S2 · 1.85 快门 1"),
    ("S2 表演 / 第一张", 1.92, "S2 · 1.92 卡 1"),
    ("S2 表演 / 第一张", 2.40, "S2 · 2.40 pose 05"),
    ("S3 第二张 / 抓拍", 2.77, "S3 · 2.77 快门 2"),
    ("S3 第二张 / 抓拍", 3.20, "S3 · 3.20 pose 08"),
    ("S3 第二张 / 抓拍", 3.45, "S3 · 3.45 抓拍"),
    ("S3 第二张 / 抓拍", 3.60, "S3 · 3.60 大卡"),
    ("S4 反应 / 气泡", 3.80, "S4 · 3.80 气泡"),
    ("S4 反应 / 气泡", 4.00, "S4 · 4.00 卡 + 气泡"),
    ("S4 反应 / 气泡", 4.20, "S4 · 4.20 手挡"),
    ("S4 反应 / 气泡", 4.40, "S4 · 4.40 fan 起"),
    ("S5 剪贴板 / 标注", 4.50, "S5 · 4.50 fan"),
    ("S5 剪贴板 / 标注", 4.65, "S5 · 4.65 标注开"),
    ("S5 剪贴板 / 标注", 5.00, "S5 · 5.00 heart"),
    ("S5 剪贴板 / 标注", 5.30, "S5 · 5.30 OCR"),
    ("S6 拖拽 / 保存", 5.55, "S6 · 5.55 拖拽"),
    ("S6 拖拽 / 保存", 5.75, "S6 · 5.75 回弹"),
    ("S6 拖拽 / 保存", 6.35, "S6 · 6.35 save"),
    ("S6 拖拽 / 保存", 6.80, "S6 · 6.80 留？"),
    ("S7 钉墙 / 转码", 7.400, "S7 · 7.40 硬切"),
    ("S7 钉墙 / 转码", 7.50, "S7 · 7.50 钉墙"),
    ("S7 钉墙 / 转码", 7.80, "S7 · 7.80 命令"),
    ("S7 钉墙 / 转码", 8.60, "S7 · 8.60 ASCII"),
    ("S8 屏保", 9.23, "S8 · 9.23 入"),
    ("S8 屏保", 9.50, "S8 · 9.50 满"),
    ("S8 屏保", 9.90, "S8 · 9.90 保持"),
    ("S8 屏保", 10.10, "S8 · 10.10 淡出"),
    ("S9 照片墙", 10.167, "S9 · 10.17 桌面"),
    ("S9 照片墙", 10.40, "S9 · 10.40 keycap"),
    ("S9 照片墙", 11.00, "S9 · 11.00 墙"),
    ("S9 照片墙", 11.30, "S9 · 11.30 墙"),
    ("S10 说话 / 自拍", 11.60, "S10 · 11.60 说话"),
    ("S10 说话 / 自拍", 12.00, "S10 · 12.00 说"),
    ("S10 说话 / 自拍", 12.35, "S10 · 12.35 自拍"),
    ("S10 说话 / 自拍", 12.60, "S10 · 12.60 卡"),
    ("S11 结尾 / 淡出", 13.60, "S11 · 13.60 toast"),
    ("S11 结尾 / 淡出", 14.00, "S11 · 14.00 hold"),
    ("S11 结尾 / 淡出", 14.80, "S11 · 14.80 尾"),
    ("S11 结尾 / 淡出", 15.15, "S11 · 15.15 淡出"),
)

# --- cursor keys ------------------------------------------------------------
# 与 prototype_shot5.cursor_pos() 同步（键值逐项对齐；只缩放，不改形状）。
# 13.60 是决策 D3 后的值：光标在 widget toast 上 (1780,145)，
# 不是 v0.0.1 的 (1710,27)。

CURSOR_KEYS = [
    (0.00, (1660, 980)), (0.35, (1500, 900)), (1.20, (1080, 520)),
    (1.85, (980, 540)), (2.20, (1300, 300)), (2.77, (1260, 290)),
    (3.10, (980, 560)), (3.45, (900, 560)), (3.90, (760, 600)),
    (4.28, (1240, 600)), (4.56, (980, 460)), (4.90, (1320, 420)),
    (5.20, (1420, 380)), (5.55, (1200, 270)), (5.75, (1130, 252)),
    (5.95, (1200, 270)), (6.30, (1427, 750)),
    (6.80, (1080, 700)), (7.38, (1200, 680)), (8.20, (1600, 600)),
    (9.20, (1300, 600)), (10.15, (1500, 300)), (11.20, (1400, 400)),
    (12.00, (1200, 520)), (12.40, (1200, 520)), (13.60, (1780, 145)),
    (14.20, (1500, 700)),
]

# --- photo wall (prototype_shot5.make_collage) ------------------------------

PHOTO_CARDS = (
    ("wand", 20, 100, -5),
    ("magic", 310, 78, 3),
    ("close", 600, 122, -2),
    ("shut", 890, 84, 4),
    ("side", 1180, 130, -3),
    ("full", 1470, 96, 2),
    ("close", 120, 520, 3),
    ("magic", 520, 560, -2),
    ("wand", 920, 520, 4),
    ("shut", 1320, 560, -3),
    ("close", 1460, 700, 3),
    ("magic", 1620, 760, -3),
    ("wand", 1180, 770, 2),
    ("shut", 860, 780, -2),
)

# --- key motions ------------------------------------------------------------

GIFS = (
    ("opening", 0.00, 0.32, None, 1000, 14),
    ("reveal", 0.24, 0.36, None, 1000, 14),
    ("stage-boot", 0.30, 1.00, "stage", 900, 12),
    ("screenshot", 1.72, 2.10, "stage", 900, 14),
    ("candid", 3.35, 4.20, "candid", 900, 12),
    ("clipfan", 4.24, 4.66, "clipfan", 900, 12),
    ("annotate", 4.62, 6.45, "annotate", 1000, 10),
    ("drag", 5.48, 6.00, "annotate", 1000, 14),
    ("save", 6.25, 7.10, None, 1000, 12),
    ("cut1", 7.30, 7.60, None, 1000, 14),
    ("transcode", 7.38, 9.20, "transcode", 800, 12),
    ("screensaver", 9.20, 10.18, None, 1000, 12),
    ("photowall", 10.15, 10.80, None, 1000, 12),
    ("like", 11.40, 12.40, None, 1000, 12),
    ("selfie", 12.30, 13.00, "selfie", 1000, 12),
    ("ending", 13.45, 14.20, None, 1000, 10),
    ("fade", 15.00, 15.1667, None, 1000, 14),
)


# --- 2K / scale -------------------------------------------------------------
# Screen rects are authored in 1080p design px.  ``rescale()`` multiplies every
# screen-space rect exactly once; montage / tile / caption sizes stay 1080p.
# Rects that live in tables (module constants, WINDOWS, CURSOR_KEYS,
# PHOTO_CARDS) are scaled in rescale(); design tuples returned from functions
# go through ``_scale_rect((...), SCALE)``; ``crop_for()`` and
# ``output_rect()`` only ever see screen px.  Never scale the same rect twice.


def _scale_rect(rect, scale):
    return tuple(int(round(value * scale)) for value in rect)


def rescale(scale):
    """Switch every screen rect from 1080p design px to the master's px.

    2K = 1.3333333333: crops come out of the 2560x1440 master while the review
    sheets stay 1080p-sized.  SCENE_MAP (times/labels) and GIFS' width/fps are
    not scaled.
    """
    global W, H, SCALE, WINDOWS, BY_KEY, CURSOR_KEYS, PHOTO_CARDS
    SCALE = scale
    W = int(round(1920 * scale))
    H = int(round(1080 * scale))
    for name in ("CLICK", "STAGE", "THEME", "BTOP", "CLIP", "SIGN", "FILM",
                 "KEYCAP_WIDE", "CANDID", "BUBBLE_TAKEN", "CLIPFAN",
                 "ANNOTATE", "SAVE_TOAST", "BUBBLE_KEEP", "HOSTCAM",
                 "TRANSCODE", "SHELLSTRIP", "SAVERCAM", "DESKTOPCAM",
                 "BUBBLE_LIKE", "SELFIE", "TOAST_HERE", "CAPTIONS",
                 "BAR_LEFT", "BAR_RIGHT"):
        globals()[name] = _scale_rect(globals()[name], scale)
    WINDOWS = tuple(
        replace(window,
                rect=_scale_rect(window.rect, scale),
                hero_rect=_scale_rect(window.hero_rect, scale))
        for window in WINDOWS)
    BY_KEY = {window.key: window for window in WINDOWS}
    CURSOR_KEYS = [(t, (x * scale, y * scale)) for t, (x, y) in CURSOR_KEYS]
    PHOTO_CARDS = tuple(
        (key, int(round(x * scale)), int(round(y * scale)), angle)
        for key, x, y, angle in PHOTO_CARDS)


# ---------------------------------------------------------------- helpers

def clamp(value, low, high):
    return max(low, min(high, value))


def lerp(a, b, p):
    return a + (b - a) * p


def smoothstep(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def ease_out_back(u):
    u = clamp(u, 0.0, 1.0)
    c1 = 1.35
    c3 = c1 + 1.0
    return 1.0 + c3 * (u - 1.0) ** 3 + c1 * (u - 1.0) ** 2


def cursor_pos(t):
    if 5.55 <= t < 5.95:
        dx, dy = drag_offset(t)
        return (1200 + dx, 270 + dy)
    if t <= CURSOR_KEYS[0][0]:
        return CURSOR_KEYS[0][1]
    for i in range(len(CURSOR_KEYS) - 1):
        t0, p0 = CURSOR_KEYS[i]
        t1, p1 = CURSOR_KEYS[i + 1]
        if t0 <= t <= t1:
            k = smoothstep((t - t0) / max(1e-6, t1 - t0))
            return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    return CURSOR_KEYS[-1][1]


def drag_offset(t):
    if not (5.55 <= t < 5.95):
        return 0, 0
    if t < 5.75:
        k = smoothstep((t - 5.55) / 0.20)
    else:
        k = 1.0 - ease_out_back((t - 5.75) / 0.20)
    return int(-70 * k), int(-18 * k)


def annotation_rect(t):
    dx, dy = drag_offset(t)
    # design px (including the drag offset) -> screen px, once
    return _scale_rect((760 + dx, 248 + dy, 880, 564), SCALE)


def layout_rect(window, t):
    """Actual on-screen window rect (screen px) for the layout maps.

    The literal tuples below are 1080p design values and get scaled once here;
    ``window.rect`` (and the full-screen branch) are already screen px after
    ``rescale()`` and must not be scaled again.
    """
    if window.key == "annotate":
        return annotation_rect(t)
    if window.key == "cursor":
        x, y = cursor_pos(t)
        pad = int(round(60 * SCALE))
        size = int(round(220 * SCALE))
        return (int(x) - pad, int(y) - pad, size, size)
    if window.key == "candid":
        return _scale_rect((580, 220, 760, 500), SCALE)
    if window.key == "clipfan":
        return _scale_rect((680, 272, 620, 276), SCALE)
    if window.key == "keycap":
        return _scale_rect((1420, 880, 440, 70), SCALE)
    if window.key == "bubble-taken":
        return _scale_rect((980, 130, 430, 62), SCALE)
    if window.key == "bubble-keep":
        return _scale_rect((720, 760, 360, 62), SCALE)
    if window.key == "bubble-like":
        return _scale_rect((700, 700, 460, 62), SCALE)
    if window.key == "save-toast":
        return _scale_rect((1470, 820, 360, 64), SCALE)
    if window.key == "toast-here":
        # D3: 2K widget toast 533x139 @ (1907,93) -> design (1425,65,410,115)
        return _scale_rect((1425, 65, 410, 115), SCALE)
    if window.key == "hostcam":
        # v0.0.2 master uses 880x576 @ (80,400) = design (60,300,660,432)
        return _scale_rect((60, 300, 660, 432), SCALE)
    if window.key == "transcode":
        return _scale_rect((1360, 300, 480, 500), SCALE)
    if window.key == "shellstrip":
        return _scale_rect((60, 846, 1260, 62), SCALE)
    if window.key == "savercam":
        return _scale_rect((1500, 760, 320, 220), SCALE)
    if window.key == "desktopcam":
        return _scale_rect((60, 380, 600, 520), SCALE)
    if window.key == "selfie":
        return _scale_rect((860, 260, 600, 390), SCALE)
    if window.key == "captions":
        return _scale_rect((70, 1014, 1780, 30), SCALE)
    if window.key in ("scrapbook", "photowall", "screensaver",
                      "handoff", "reveal", "cut1", "wake", "fade"):
        return (0, 0, W, H)
    if window.key in ("bar-left", "bar-right"):
        return window.rect
    return window.rect


def even(value):
    return int(value) - int(value) % 2


def output_rect(rect):
    x, y, w, h = rect
    x = even(clamp(round(x), 0, W - 2))
    y = even(clamp(round(y), 0, H - 2))
    w = even(clamp(round(w), 2, W - x))
    h = even(clamp(round(h), 2, H - y))
    return x, y, w, h


def frame_time(t):
    """Snap to the nearest encoded frame, then seek 1 ms before its pts."""
    n = min(FRAMES - 1, int(round(t * FPS)))
    return max(0.0, n / float(FPS) - 0.001)


class Extractor:
    def __init__(self, video, temp_dir):
        self.video = video
        self.temp = temp_dir
        self.cache = {}

    def frame(self, t):
        key = int(round(t * FPS))
        if key in self.cache:
            return self.cache[key]
        out = self.temp / ("frame-%04d.png" % key)
        run([
            "ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % frame_time(t),
            "-i", str(self.video), "-frames:v", "1", "-update", "1",
            str(out),
        ])
        self.cache[key] = out
        return out

    def crop(self, t, rect, out, width=None, height=None, letterbox=False):
        out.parent.mkdir(parents=True, exist_ok=True)
        src = self.frame(t)
        args = ["magick", str(src)]
        if rect is not None:
            x, y, w, h = output_rect(rect)
            args += ["-crop", "%dx%d+%d+%d" % (w, h, x, y), "+repage"]
        if width or height:
            fit = "%sx%s" % (width or "", height or "")
            args += ["-resize", fit]
            if letterbox:
                args += ["-background", BG, "-gravity", "center",
                         "-extent", "%dx%d" % (width, height)]
        args += [str(out)]
        run(args)
        return out


def run(args, capture=False):
    result = subprocess.run(args, capture_output=capture, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            "command failed (%d): %s\n%s"
            % (result.returncode, " ".join(map(str, args)),
               (result.stderr or "")[-1200:])
        )
    return result


def esc(text):
    return text.replace("%", "%%")


def image_font(size):
    return ImageFont.truetype(FONT_CJK, size)


def draw_text(draw, xy, value, size, fill, anchor="la"):
    draw.text(xy, value, font=image_font(size), fill=fill, anchor=anchor)


def caption(width, height, value, pointsize, color, font=FONT_CJK,
            gravity="west"):
    fd, name = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    path = Path(name)
    run([
        "magick", "-background", PANEL, "-fill", color, "-font", font,
        "-pointsize", str(pointsize), "-size", "%dx%d" % (width, height),
        "-gravity", gravity, "caption:" + esc(value), str(path),
    ])
    return path


def append_images(paths, out):
    run(["magick", *map(str, paths), "-append", str(out)])


def header(width, window):
    return [
        caption(width, 46, window.number + " · " + window.title, 30, MAUVE),
        caption(width, 38, window.subtitle, 15, SUBTEXT),
        caption(width, 38, window.note, 15, TEXT),
    ]


def footer(width):
    return caption(
        width, 26,
        "源 %s · 裁自 %dx%d 成片 · 时间=shot-local 秒 · "
        "生成 tools/shot5/make_window_review.py" % (VIDEO.name, W, H),
        14, OVERLAY,
    )


def crop_for(window, t, extractor):
    if window.crop == "full":
        return None
    if window.crop == "fixed":
        return window.rect
    if window.crop == "cursor":
        x, y = cursor_pos(t)
        half = int(round(110 * SCALE))  # 110 design px *SCALE, once
        x = clamp(x - half, 0, W - 2 * half)
        y = clamp(y - half, 0, H - 2 * half)
        return (x, y, 2 * half, 2 * half)
    raise ValueError("unknown crop %r" % window.crop)


def build_strip(window, out_dir, temp_dir, extractor):
    tiles = []
    for index, t in enumerate(window.times):
        rect = crop_for(window, t, extractor)
        tile = temp_dir / ("%s-%02d.png" % (window.key, index))
        extractor.crop(t, rect, tile, width=window.tile[0],
                       height=window.tile[1], letterbox=True)
        tiles.append(tile)
    montage_args = [
        "montage", "-background", BG, "-fill", TEXT, "-font", FONT_MONO,
        "-pointsize", "18",
    ]
    for t, tile in zip(window.times, tiles):
        montage_args += ["-label", esc("成片 %.2fs" % t), str(tile)]
    montage_args += [
        "-tile", "%dx" % window.cols,
        "-geometry", "%dx%d+7+7" % window.tile,
        str(temp_dir / (window.key + "-body.png")),
    ]
    run(montage_args)
    body = temp_dir / (window.key + "-body.png")
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    if width < 1200:
        height = int(run(["magick", "identify", "-format", "%h", str(body)],
                         capture=True).stdout)
        padded = temp_dir / (window.key + "-body-pad.png")
        run([
            "magick", str(body), "-background", BG, "-gravity", "center",
            "-extent", "1200x%d" % height, str(padded),
        ])
        body = padded
        width = 1200
    head = header(width, window)
    foot = footer(width)
    out = out_dir / ("%s-%s.png" % (window.number, window.key))
    append_images([*head, body, foot], out)
    for path in head + [foot]:
        path.unlink(missing_ok=True)
    return out


def build_hero(window, out_dir, extractor):
    if window.hero_rect != (0, 0, 0, 0):
        rect = window.hero_rect
    else:
        rect = crop_for(window, window.hero, extractor)
    out = out_dir / ("hero-%s-%s.png" % (window.number, window.key))
    if rect is None:
        extractor.crop(window.hero, None, out, width=1280, height=720)
    else:
        extractor.crop(window.hero, rect, out)
    return out


def board_tile(window, hero, temp_dir):
    tile_img = temp_dir / ("board-%s-img.png" % window.key)
    run([
        "magick", str(hero), "-resize", "360x400",
        "-background", BG, "-gravity", "center", "-extent", "360x400",
        "-bordercolor", BORDER, "-border", "1", str(tile_img),
    ])
    lines = [
        caption(380, 34, window.number + " · " + window.title, 20, MAUVE),
        caption(380, 24, window.subtitle.split(" · ")[0], 14, SUBTEXT),
        caption(380, 22, window.note.split(" · ")[0], 14, OVERLAY),
    ]
    tile = temp_dir / ("board-%s.png" % window.key)
    append_images([tile_img, *lines], tile)
    for line in lines:
        line.unlink(missing_ok=True)
    return tile


def build_board(windows, out_dir, temp_dir, name, title, note, cols=5):
    tiles = [board_tile(window, hero, temp_dir)
             for window, hero in windows]
    body = temp_dir / (name + "-body.png")
    run([
        "montage", *map(str, tiles), "-tile", "%dx" % cols,
        "-geometry", "380x520+9+9", "-background", BG, str(body),
    ])
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, title, 30, LAVENDER),
        caption(width, 26, note, 16, SUBTEXT),
    ]
    out = out_dir / name
    append_images([*head, body], out)
    for line in head:
        line.unlink(missing_ok=True)
    return out


def build_scene_map(out_dir, temp_dir, extractor):
    tiles = []
    for index, (phase, t, label) in enumerate(SCENE_MAP):
        tile = temp_dir / ("map-%02d.png" % index)
        extractor.crop(t, None, tile, width=480, height=270, letterbox=True)
        tiles.append((tile, label, phase))
    montage_args = [
        "montage", "-background", BG, "-fill", TEXT, "-font", FONT_CJK,
        "-pointsize", "17",
    ]
    for tile, label, phase in tiles:
        montage_args += ["-label", esc(label), str(tile)]
    montage_args += [
        "-tile", "6x", "-geometry", "480x270+7+7",
        str(temp_dir / "map-body.png"),
    ]
    run(montage_args)
    body = temp_dir / "map-body.png"
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 5 %s · 十二个状态 / SCENE MAP" % LABEL, 30,
                LAVENDER),
        caption(width, 26,
                "12 个状态 × 4 个时刻 · 全帧 %dx%d → 480×270 · "
                "S0 承接 / S1 boot / S2 表演 / S3 抓拍 / S4 反应 / S5 剪贴板 "
                "/ S6 保存 / S7 钉墙 / S8 屏保 / S9 照片墙 / S10 自拍 / S11 结尾"
                % (W, H),
                16, SUBTEXT),
    ]
    out = out_dir / "00-scene-map.png"
    append_images([*head, body], out)
    for line in head:
        line.unlink(missing_ok=True)
    return out


def build_layout_map(out_dir, temp_dir, extractor, t, keys, title, note,
                     name):
    src = extractor.frame(t)
    view_w, view_h = 1600, 900
    frame = Image.open(src).convert("RGB").resize(
        (view_w, view_h), Image.LANCZOS)
    colors = [RED, GREEN, YELLOW, BLUE, PEACH, TEAL, MAUVE, LAVENDER]
    legend_h = 40 + ((len(keys) + 1) // 2) * 28
    canvas = Image.new("RGB", (view_w, 88 + view_h + legend_h), BG)
    canvas.paste(frame, (0, 88))
    d = ImageDraw.Draw(canvas)
    draw_text(d, (24, 14), title, 26, LAVENDER)
    draw_text(d, (24, 50), note, 16, SUBTEXT)
    sx = view_w / float(W)
    sy = view_h / float(H)
    occupied = []
    for index, key in enumerate(keys, 1):
        window = BY_KEY[key]
        x, y, w, h = layout_rect(window, t)
        x0, y0 = int(x * sx), 88 + int(y * sy)
        x1, y1 = int((x + w) * sx), 88 + int((y + h) * sy)
        color = colors[(index - 1) % len(colors)]
        d.rectangle((x0, y0, x1, y1), outline=color, width=3)
        tx, ty = x0 + 4, y0 + 4
        if w >= W * 0.95 and h >= H * 0.95:
            tx, ty = 8, 88 + view_h - 32
        if ty + 22 > y1:
            ty = max(y0 + 2, y1 - 24)
        for _ in range(10):
            box = (tx, ty, tx + 42, ty + 22)
            if not any(overlap(box, other) for other in occupied):
                break
            ty += 24
            if ty + 22 > 88 + view_h:
                ty = 88 + 8
                tx = min(view_w - 44, tx + 46)
        occupied.append((tx, ty, tx + 42, ty + 22))
        d.rounded_rectangle((tx, ty, tx + 42, ty + 22), radius=4, fill=color)
        d.text((tx + 21, ty + 11), str(index), font=image_font(14),
               fill=BG, anchor="mm")
    # legend
    base_y = 88 + view_h + 18
    draw_text(d, (24, base_y - 2), "图例 / AREA RECTS（成片秒 %.3f）" % t,
              18, LAVENDER)
    for i, key in enumerate(keys):
        window = BY_KEY[key]
        x, y, w, h = layout_rect(window, t)
        col = 0 if i < (len(keys) + 1) // 2 else 1
        row = i if col == 0 else i - (len(keys) + 1) // 2
        lx = 24 + col * 790
        ly = base_y + 28 + row * 28
        color = colors[i % len(colors)]
        d.rectangle((lx, ly + 5, lx + 12, ly + 17), fill=color)
        label = "%02d  %s  ·  %d×%d @ (%d,%d)" % (
            i + 1, window.title, w, h, x, y)
        draw_text(d, (lx + 18, ly), label, 15, TEXT)
    out = out_dir / name
    canvas.save(out)
    return out


def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def photo_stamp(index):
    # D5: 14:32:07 -> 14:45:46, one card every 63 s (14 cards, no 14:310 bug).
    seconds = 14 * 3600 + 32 * 60 + 7 + index * 63
    return "%02d:%02d:%02d" % (seconds // 3600, seconds % 3600 // 60,
                               seconds % 60)


def photo_cards():
    cards = []
    card_w = int(round(270 * SCALE))
    card_h = int(round(168 * SCALE))
    for i, (key, x, y, ang) in enumerate(PHOTO_CARDS):
        base = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0)).rotate(
            ang, expand=True)
        cards.append({
            "index": i + 1,
            "key": key,
            "x": x,
            "y": y,
            "w": base.width,
            "h": base.height,
            "angle": ang,
            "name": "kept-%02d.png" % (i + 1),
            "stamp": photo_stamp(i),
        })
    return cards


def build_photo_wall_map(out_dir, temp_dir, extractor, t):
    src = extractor.frame(t)
    view_w, view_h = 1600, 900
    frame = Image.open(src).convert("RGB").resize(
        (view_w, view_h), Image.LANCZOS)
    cards = photo_cards()
    legend_h = 40 + ((len(cards) + 1) // 2) * 26
    canvas = Image.new("RGB", (view_w, 88 + view_h + legend_h), BG)
    canvas.paste(frame, (0, 88))
    d = ImageDraw.Draw(canvas)
    draw_text(d, (24, 14),
              "PHOTO WALL · 14 张 kept 卡（成片 %.2fs）" % t, 26, LAVENDER)
    draw_text(d, (24, 50),
              "prototype_shot5.make_collage · 270×168 / tilt ±5° · "
              "时间戳 `14:%02d:%02d` 每张 +63 s：14:32:07 → 14:45:46",
              16, SUBTEXT)
    sx = view_w / float(W)
    sy = view_h / float(H)
    colors = [RED, GREEN, YELLOW, BLUE, PEACH, TEAL, MAUVE, LAVENDER]
    for card in cards:
        color = colors[(card["index"] - 1) % len(colors)]
        x = int(card["x"] * sx)
        y = 88 + int(card["y"] * sy)
        w = max(2, int(card["w"] * sx))
        h = max(2, int(card["h"] * sy))
        d.rectangle((x, y, x + w, y + h), outline=color, width=3)
        tx, ty = x + 3, y + 3
        d.rounded_rectangle((tx, ty, tx + 34, ty + 20), radius=4, fill=color)
        d.text((tx + 17, ty + 10), str(card["index"]),
               font=image_font(13), fill=BG, anchor="mm")
    base_y = 88 + view_h + 18
    draw_text(d, (24, base_y - 2), "图例 / CARDS", 18, LAVENDER)
    for i, card in enumerate(cards):
        col = 0 if i < (len(cards) + 1) // 2 else 1
        row = i if col == 0 else i - (len(cards) + 1) // 2
        lx = 24 + col * 790
        ly = base_y + 28 + row * 26
        color = colors[i % len(colors)]
        d.rectangle((lx, ly + 4, lx + 12, ly + 16), fill=color)
        stamp = card["stamp"]
        bad = stamp.count(":") != 2 or len(stamp.split(":")[1]) > 2
        label = "%02d  %s  %s  ·  %s @ (%d,%d) %+d°" % (
            card["index"], card["name"], stamp, card["key"],
            card["x"], card["y"], card["angle"])
        draw_text(d, (lx + 18, ly), label, 14, RED if bad else TEXT)
    out = out_dir / "08-photo-wall-map.png"
    canvas.save(out)
    return out


def gif_rect(kind, t, extractor):
    """Crop rect for a gif: table rects are screen px after rescale()."""
    if kind is None:
        return None
    rects = {
        "stage": STAGE,
        "candid": CANDID,
        "clipfan": CLIPFAN,
        "annotate": ANNOTATE,
        "transcode": TRANSCODE,
        "selfie": SELFIE,
    }
    if kind not in rects:
        raise ValueError("unknown gif kind %r" % kind)
    return rects[kind]


def build_gif(name, start, end, kind, width, fps, out_dir, extractor):
    rect = gif_rect(kind, start, extractor)
    filters = []
    if rect is not None:
        x, y, w, h = output_rect(rect)
        filters.append("crop=%d:%d:%d:%d" % (w, h, x, y))
    filters.append("scale=%d:-2:flags=lanczos" % width)
    filters.append("fps=%d" % fps)
    filters.append(
        "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];"
        "[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle"
    )
    out = out_dir / (name + ".gif")
    run([
        "ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % start,
        "-t", "%.3f" % (end - start), "-i", str(VIDEO),
        "-vf", ",".join(filters), "-loop", "0", str(out),
    ])
    return out


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def manifest_path(path):
    """Repo-relative source path (a relative --video still works)."""
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def main():
    global VIDEO, LABEL, FRAMES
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
    parser.add_argument("--scale", type=float, default=1.0,
                        help="screen rect scale (2K = 1.3333333333)")
    parser.add_argument("--label", default="v0.0.1")
    parser.add_argument("--frames", type=int, default=456,
                        help="encoded frame count (2K master = 457)")
    args = parser.parse_args()

    LABEL = args.label
    FRAMES = args.frames
    if args.scale != 1.0:
        rescale(args.scale)

    VIDEO = Path(args.video)
    if not VIDEO.exists():
        raise SystemExit("missing video: %s" % VIDEO)

    out = Path(args.out)
    windows_dir = out / "windows"
    gifs_dir = out / "gifs"
    for directory in (out, windows_dir, gifs_dir):
        directory.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="shot5-review-"))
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
                [(window, heroes[window.key]) for window in WINDOWS], out,
                temp_dir, "01-window-board.png",
                "SHOT 5 %s · 窗口总览 / WINDOW BOARD" % LABEL,
                "35 个内容区域/过渡（19 seg1 + 16 seg2）· 按时间排序 · "
                "每格是该区域 hero · 逐窗细看 windows/NN-*.png；"
                "布局看 02–07；动效看 gifs/",
                cols=5,
            )
            build_board(
                [(window, heroes[window.key]) for window in WINDOWS[:19]],
                out, temp_dir, "01a-window-board-seg1.png",
                "SHOT 5 %s · SEG1 窗口 / 19 个区域" % LABEL,
                "承接 + 舞台 + 四摊位 + 电影条 + 抓拍 + 剪贴板 + 标注 + 保存",
                cols=5,
            )
            build_board(
                [(window, heroes[window.key]) for window in WINDOWS[19:]],
                out, temp_dir, "01b-window-board-seg2.png",
                "SHOT 5 %s · SEG2 窗口 / 16 个区域" % LABEL,
                "钉墙 + transcode + 屏保 + 照片墙 + live cam + 自拍 + 结尾",
                cols=4,
            )
        if not args.skip_scene_map:
            print("scene map")
            build_scene_map(out, temp_dir, extractor)
        if not args.skip_maps:
            print("layout maps")
            build_layout_map(
                out, temp_dir, extractor, 1.90,
                ["bar-left", "bar-right", "stage", "theme", "btop",
                 "clipboard", "branding", "filmstrip", "keycap", "cursor"],
                "SEG1 · 1.90s 舞台 / 四摊位 / 电影条 布局",
                "舞台 900×848 + 右侧 2×2 摊位（440/360 宽）+ 1750×88 电影条 · "
                "keycap 在 1500,900 · cursor 取景框",
                "02-layout-seg1.png",
            )
            build_layout_map(
                out, temp_dir, extractor, 4.50,
                ["stage", "theme", "btop", "clipboard", "branding",
                 "filmstrip", "keycap", "cursor", "candid", "bubble-taken",
                 "clipfan"],
                "SEG1 · 4.50s 抓拍卡 / 气泡 / 剪贴板扇形 布局",
                "candid 760×500 @ 580,220 · bubble @ 980,130 · clipfan 620×276 "
                "@ 680,272 · 右侧 clipboard stall 仍在",
                "03-layout-clip.png",
            )
            build_layout_map(
                out, temp_dir, extractor, 5.70,
                ["stage", "theme", "btop", "branding", "filmstrip",
                 "cursor", "annotate"],
                "SEG1 · 5.70s 标注窗（拖拽中 -59,-15）布局",
                "annotate 880×564 @ 760,248 + drag offset · 图 560×350 · "
                "右栏 MARKUP/OCR/KEEP/DELETE · 压住 stage 右半",
                "04-layout-annotate.png",
            )
            build_layout_map(
                out, temp_dir, extractor, 8.60,
                ["bar-left", "bar-right", "scrapbook", "pinned", "hostcam",
                 "transcode", "shellstrip", "cursor"],
                "SEG2 · 8.60s 钉墙 / host cam / transcode / 底栏 布局",
                "scrapbook 全屏 · pinned 620×400 @ 700,220 · hostcam 880×576 "
                "@ 80,400 · transcode 480×500 @ 1360,300 · shellstrip 1260×62",
                "05-layout-keep.png",
            )
            build_layout_map(
                out, temp_dir, extractor, 11.80,
                ["bar-left", "bar-right", "photowall", "desktopcam",
                 "bubble-like", "captions", "cursor"],
                "SEG2 · 11.80s 照片墙 / live cam / 气泡 布局",
                "photowall 全屏 14 卡 · desktopcam 600×520 @ 60,380 · "
                "toast 533×139 @ 1907,93 · bubble 460×62 @ 700,700 · captions 底部",
                "06-layout-desktop.png",
            )
            build_layout_map(
                out, temp_dir, extractor, 12.60,
                ["bar-left", "bar-right", "photowall", "desktopcam",
                 "selfie", "toast-here", "captions", "cursor"],
                "SEG2 · 12.60s 自拍 / toast 布局",
                "selfie 600×390 @ 860,260 · toast 533×139 @ 1907,93 · "
                "desktopcam 600×520 @ 60,380 · photowall 全屏",
                "07-layout-selfie.png",
            )
            print("photo wall map")
            build_photo_wall_map(out, temp_dir, extractor, 11.00)
        if not args.skip_gifs:
            for name, start, end, kind, width, fps in GIFS:
                print("gif", name)
                build_gif(name, start, end, kind, width, fps, gifs_dir,
                          extractor)

        manifest = {
            "shot": "shot5",
            "label": LABEL,
            "source": {
                "path": manifest_path(VIDEO),
                "size_bytes": VIDEO.stat().st_size,
                "sha256": sha256(VIDEO),
                "video_frames": FRAMES,
                "video_duration": FRAMES / FPS,
                "audio_duration": 15.230,
                "width": W,
                "height": H,
                "fps": FPS,
                "rect_scale": SCALE,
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
                {"phase": phase, "t": t, "label": label}
                for phase, t, label in SCENE_MAP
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
