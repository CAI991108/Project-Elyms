#!/usr/bin/env python3
"""Build a window-by-window review kit for Shot 4 v0.0.4.

The kit comes from the canonical 1080p base, never from a still dump:

    work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4
    (1920x1080 / 14.7667 s / 443 f / 30 fps)

Outputs land in ``work/shot4/review/`` (gitignored):

    00-scene-map.png          12 个状态 × 4 个时刻 = 48 格全帧
    01-window-board.png       29 个内容区域 + 5 个过渡各一张 hero 的 board
    02-seg1-tile-map-clean.png   片段一 26 块终局网格（4.60 s，clean）
    03-seg1-tile-map-wrong.png   同 26 块在 3.20 s 的错片段/错位状态
    04-echo-map.png           8 个边缘 echo
    05-b2-window-map.png      friendship B2 的 30 个窗口
    windows/hero-*.png        每个区域 hero 原尺寸裁切（读字用）
    windows/NN-*.png          每个区域的时间条（同一区域 4–8 个时刻）
    gifs/*.gif                关键动效（点掉 warning、脸块、遮挡、错片段、
                              修落位、sync、glitch、nvim/lazygit/日志、picker、
                              切主题、铺开、B2 窗口雨/impact）
    manifest.json             产物清单 + 源片 sha256

Why 1080p only
--------------
Shot 4 v0.0.4 is 1920x1080.  Shot 3 is now 2560x1440 (v0.0.2) and the 2K
handoff frames live in ``work/shot3/handoff-2k/``; shot4 2K is a re-author
(see docs/film/shots/shot-03/2K-RERECORD-2026-11-21.md §6), not an upscale.  Every rect
below is 1080p screen px from the renderers.

Clock
-----
One clock: film t = 0.00–14.7667 s.  Segment-local times:
seg1 local = t (0–5.20); seg2 local = t − 5.20 (0–7.59);
friendship B2 local = t − 12.80 (0–1.9667).
This file always labels film t; the doc writes local values in parentheses.

Usage:
    python3 tools/shot4/make_window_review.py
    python3 tools/shot4/make_window_review.py --only face,cover,deny --skip-gifs
    python3 tools/shot4/make_window_review.py \
        --video work/shot4/base/v0.0.3/shot4-v0.0.3-1080p-bgm.mp4 \
        --out work/shot4/review-v3

The rects/times are v0.0.4 facts; update WINDOWS/TILES/B2_WINDOWS/SCENE_MAP
when the base changes.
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

ROOT = Path(__file__).resolve().parents[2]
VIDEO = ROOT / "work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4"
DEFAULT_OUT = ROOT / "work/shot4/review"

W, H, FPS = 1920, 1080, 30
FRAMES = 443  # 14.7667 s at 30 fps
SCALE = 1.0
LABEL = "v0.0.4"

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

# --- fixed screen rects (x, y, w, h) ------------------------------------
WARNING = (200, 435, 1520, 170)
FACE_REGION = (600, 10, 760, 720)
COVER_REGION = (430, 80, 1180, 920)
LATE_REGION = (820, 40, 560, 560)
DENY = (1430, 640, 440, 350)
SYNC_BLOCK = (630, 20, 660, 220)
NVIM = (12, 12, 540, 600)
LAZYGIT = (12, 624, 540, 444)
LOG = (572, 188, 478, 820)
PALETTE = (1040, 60, 280, 950)
POSE = (1332, 12, 576, 1056)
B2_PORTRAIT = (30, 50, 400, 580)
B2_FRIEND = (1370, 20, 540, 590)
B2_DIALOG = (520, 280, 880, 540)
B2_PLAY = (1100, 760, 540, 300)
B2_YOU = (660, 800, 460, 290)
B2_OK = (1400, 790, 480, 300)
CLICK = (1400, 400, 520, 400)

# --- seg1: the 26-tile final grid (prototype_mosaic.build_mosaic_specs) --
TILES = (
    ("face", (720, 160, 1200, 660), "RENDER // elyms.face"),
    ("hair-a1", (480, 0, 780, 160), "RENDER // hair.a1"),
    ("hair-a2", (780, 0, 1140, 160), "RENDER // hair.a2"),
    ("hair-a3", (1140, 0, 1440, 160), "RENDER // hair.a3"),
    ("hair-l1", (480, 160, 720, 410), "RENDER // hair.l1"),
    ("hair-l2", (480, 410, 720, 660), "RENDER // hair.l2"),
    ("hair-r1", (1200, 160, 1440, 410), "RENDER // hair.r1"),
    ("hair-r2", (1200, 410, 1440, 660), "RENDER // hair.r2"),
    ("chest-l", (480, 660, 780, 840), "RENDER // collar.l"),
    ("chest-c", (780, 660, 1140, 840), "RENDER // tie"),
    ("chest-r", (1140, 660, 1440, 840), "RENDER // collar.r"),
    ("arm-l", (480, 840, 780, 1080), "RENDER // sleeve.L"),
    ("arm-c", (780, 840, 1140, 1080), "RENDER // sleeve.C"),
    ("arm-r", (1140, 840, 1440, 1080), "RENDER // sleeve.R"),
    ("L11", (0, 0, 240, 360), "RENDER // mirror.L1"),
    ("L21", (0, 360, 240, 720), "RENDER // mirror.L2"),
    ("L31", (0, 720, 240, 1080), "RENDER // mirror.L3"),
    ("L12", (240, 0, 480, 360), "你不许看她！"),
    ("L22", (240, 360, 480, 720), "RENDER // mirror.L5"),
    ("L32", (240, 720, 480, 1080), "RENDER // mirror.L6"),
    ("R11", (1440, 0, 1680, 360), "RENDER // mirror.R1"),
    ("R21", (1440, 360, 1680, 720), "RENDER // mirror.R2"),
    ("R31", (1440, 720, 1680, 1080), "RENDER // mirror.R3"),
    ("R12", (1680, 0, 1920, 360), "RENDER // mirror.R4"),
    ("R22", (1680, 360, 1920, 720), "RENDER // mirror.R5"),
    ("R32", (1680, 720, 1920, 1080), "你不许看她！"),
)

ECHOES = (
    ("echo-tl", (0, 0, 640, 300), "elyms.exe", 1.93),
    ("echo-tr", (1340, 0, 1920, 320), "gaze.log", 1.40),
    ("echo-bl", (0, 720, 620, 1080), "你不许看她！", 1.44),
    ("echo-br", (1320, 720, 1920, 1080), "RENDER STOPPED", 1.84),
    ("echo-tc", (700, 0, 1100, 80), "你不许看她！", 1.49),
    ("echo-lm", (0, 330, 120, 700), "ps aux", 1.99),
    ("echo-rm", (1840, 330, 1920, 700), "deny.log", 1.10),
    ("echo-bc", (740, 1040, 1200, 1080), "wc -l", 1.66),
)

# --- friendship B2: 30 windows (prototype_friendship_b2.layout_b) --------
B2_WINDOWS = (
    ("friend_dialog", (540, 300, 1380, 800), 0.55, "我们做朋友吧！！！ / 一起玩，好不好？"),
    ("big_friend", (1380, 30, 1900, 600), -0.10, "朋友 / FRIEND"),
    ("portrait_left", (40, 60, 420, 620), -0.05, "portrait · 一起玩（逐帧）"),
    ("dialog_play", (1120, 780, 1620, 1040), 0.77, "一起玩吧！！"),
    ("dialog_you", (680, 820, 1100, 1070), 1.58, "你愿意吗？"),
    ("ok1", (1450, 840, 1850, 1070), 1.70, "好呀"),
    ("ok2", (1430, 820, 1830, 1050), 1.76, "好呀"),
    ("big0", (0, 0, 520, 300), 0.00, "mocha · $ friends --add you"),
    ("big1", (0, 640, 520, 1040), 0.10, "macchiato · $ echo $FRIENDSHIP"),
    ("big2", (1500, 0, 1920, 300), 0.20, "frappe · $ rm -rf 嫉妒"),
    ("big3", (1450, 680, 1920, 1080), 0.30, "mocha · $ open heart.png"),
    ("big4", (-150, 300, 300, 620), 0.40, "macchiato · $ elyms --friendship"),
    ("big5", (1600, 320, 1920, 680), 0.50, "frappe · $ friends --list"),
    ("i0", (420, 60, 720, 300), 0.20, "mocha · $ cat friend.txt"),
    ("i1", (760, 40, 1040, 260), 0.32, "macchiato · $ ./play --together"),
    ("i2", (1080, 80, 1360, 320), 0.43, "frappe · $ friends --add you"),
    ("i3", (400, 360, 700, 620), 0.55, "mocha · $ echo $FRIENDSHIP"),
    ("i4", (120, 600, 420, 860), 0.67, "macchiato · $ rm -rf 嫉妒"),
    ("i5", (1320, 520, 1600, 780), 0.77, "frappe · $ open heart.png"),
    ("i6", (980, 760, 1260, 1000), 0.90, "mocha · $ elyms --friendship"),
    ("i7", (540, 1000, 820, 1220), 1.03, "macchiato · $ friends --list"),
    ("i8", (1050, 1000, 1330, 1220), 1.13, "frappe · $ cat friend.txt"),
    ("i9", (180, 880, 460, 1100), 1.25, "mocha · $ ./play --together"),
    ("i10", (1380, 860, 1660, 1080), 1.36, "macchiato · $ friends --add you"),
    ("i11", (900, 180, 1180, 400), 1.48, "frappe · $ echo $FRIENDSHIP"),
    ("i12", (700, 680, 960, 900), 1.70, "mocha · $ rm -rf 嫉妒"),
    ("e0", (1200, -140, 1560, 60), 0.00, "edge · mocha"),
    ("e1", (300, -120, 660, 80), 0.15, "edge · mocha"),
    ("e2", (1880, 500, 2200, 780), 0.30, "edge · mocha"),
    ("e3", (-200, 700, 160, 980), 0.45, "edge · mocha"),
)

CURSOR_KEYS = [
    (0.50, (1150, 780)), (0.92, (1640, 545)), (1.45, (1640, 545)),
]


def clamp(value, low, high):
    return max(low, min(high, value))


def lerp(a, b, p):
    return a + (b - a) * p


def smoothstep(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def cursor_pos(t):
    if t <= CURSOR_KEYS[0][0]:
        return CURSOR_KEYS[0][1]
    if t >= CURSOR_KEYS[-1][0]:
        return CURSOR_KEYS[-1][1]
    for i in range(len(CURSOR_KEYS) - 1):
        t0, p0 = CURSOR_KEYS[i]
        t1, p1 = CURSOR_KEYS[i + 1]
        if t0 <= t <= t1:
            k = smoothstep((t - t0) / (t1 - t0))
            return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    return CURSOR_KEYS[-1][1]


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
    crop: str  # "fixed" | "region" | "full" | "cursor"
    rect: tuple = (0, 0, 0, 0)
    hero: float = 0.0
    hero_rect: tuple = (0, 0, 0, 0)
    gifs: tuple = field(default_factory=tuple)
    board: bool = True


WINDOWS = (
    Window(
        "warning", "01", "WARNING — 红色诊断条 / 开场",
        "1480×130 @ (220,455)（crop 含 glow 是 1520×170 @ (200,435)）· ⚠ ELYMS DIAGNOSTIC · WARNING // UNRESOLVED · 24 px 正文 · shot3 尾状态，v0.0.4 用 film v1 的 18 帧循环 + 一条移动红线 · build_v0_0_4.py:66",
        "成片 0.00–0.967 s · 18 帧循环拉到 29 帧（约 1.6 次）；正文「等等，你桌面上别的女人是谁？」；点击 0.967",
        (0.00, 0.30, 0.60, 0.93, 0.967), 2, (760, 85), "fixed",
        rect=WARNING, hero=0.60,
        gifs=(("warning-loop", 0.00, 1.00, "warning", 1200, 12),),
    ),
    Window(
        "nanally", "02", "WALLPAPER — Nanally 桌面 / 红底",
        "全屏 1920×1080 · 红底 = shot3b-05.00.png（1080p still）· clean = wallpaper-nanally.jpeg @ 0.84 亮度 · prototype_seg1.py:459 / prototype_stack.py:30",
        "成片 0.00–4.2 s · 0.95–2.10 redp 交叉到 clean；她盖得越多红色越少，4.20 退完",
        (0.00, 0.50, 0.967, 1.70, 2.60, 3.50, 4.20), 3, (480, 270), "full",
        hero=0.50,
    ),
    Window(
        "cursor", "03", "CURSOR — 光标 / 点击",
        "0.50–1.45 s · (1150,780) → (1640,545) 0.42 s smoothstep · 0.96 点击涟漪 · prototype_stack.py:1116",
        "成片 0.50 出现 → 0.92 到点 → 0.96 点击 → 1.45 消失；v0.0.4 开场 0–0.933 是 film 循环，光标不在里面",
        (0.55, 0.80, 0.93, 0.967, 1.05, 1.30, 1.45), 3, (220, 220), "cursor",
        hero=0.967,
        gifs=(("click", 0.85, 1.15, "click", 900, 12),),
    ),
    Window(
        "face", "04", "FACE TILE — 第一块终端 / RENDER // elyms.face",
        "480×500 @ (720,160) 终局；0.96 从 warning 矩形 (220,455,1480,130) 弹出，1.00 落到 (850,70,1330,545) 盖住她的脸 · prototype_seg1.py:163",
        "成片 0.96 出生 → 1.00 盖脸 → 1.95 停留 → 2.21 回槽；sync 4.20 后 clean",
        (0.96, 1.00, 1.10, 1.50, 1.95, 2.21, 2.80, 4.60), 4, (250, 240), "region",
        rect=FACE_REGION, hero=1.10,
        gifs=(("face-grow", 0.95, 2.30, "face", 720, 12),),
    ),
    Window(
        "cover", "05", "COVER CLUSTER — 6 块身体遮挡（overload）",
        "hair-l1 / hair-r1 / chest-c / arm-r / chest-l / hair-r2 · 1.00 起落到她身上，3.42–3.52 才逐块让开 · prototype_seg1.py:256",
        "成片 1.00–3.52 s · 每块 0.96+i*0.04 出生、1.00+i*0.04 落位；z=99，不盖脸块",
        (1.00, 1.10, 1.40, 2.00, 2.80, 3.20, 3.45, 3.60), 4, (300, 235), "region",
        rect=COVER_REGION, hero=2.80,
        gifs=(("cover-hold", 0.95, 3.65, "full", 720, 12),),
    ),
    Window(
        "tile-grid", "06", "SEG1 TILE GRID — 26 块拼图",
        "face + 13 身体块（hair/tie/collar/sleeve）+ 12 镜像条（L1–L6 / R1–R6）· 终局网格 0–1920 × 0–1080 · prototype_mosaic.py:64",
        "成片 1.11–5.20 s · 错片段 1.0–3.5，逐块修 3.21–4.02；4.02–4.20 已全 clean；详细块表见 02/03 tile map",
        (1.30, 1.80, 2.30, 2.80, 3.30, 3.80, 4.30, 4.70), 4, (480, 270), "full",
        hero=4.60,
    ),
    Window(
        "late", "07", "LATE FACE-SLAM — 2 块晚到盖脸",
        "hair-a1 (900,150,1260,400) / hair-a3 (930,210,1290,455) · 3.00 / 3.20 落到她脸上，3.80 / 3.95 让开 · prototype_seg1.py:276",
        "成片 2.82 出生 → 3.00/3.20 落脸 → 3.80/3.95 回槽；z=101",
        (2.90, 3.00, 3.10, 3.20, 3.40, 3.80, 3.95), 4, (280, 280), "region",
        rect=LATE_REGION, hero=3.10,
        gifs=(("late-slam", 2.82, 4.00, "late", 900, 12),),
    ),
    Window(
        "deny", "08", "ACCESS DENIED — 红色对话框",
        "430×320 @ (1440,660) · ACCESS DENIED // 你不许看她！ · 1.68 出生、1.82 落位、3.90–4.05 淡出 · prototype_seg1.py:369",
        "成片 1.68–4.05 s · 压在她胸口下方，4 块遮挡让开后最显眼；z=115",
        (1.68, 1.85, 2.30, 2.90, 3.50, 3.90, 4.05), 3, (260, 210), "fixed",
        rect=DENY, hero=2.30,
        gifs=(("deny", 1.65, 2.30, "deny", 700, 12),),
    ),
    Window(
        "echoes", "09", "EDGE ECHOES — 8 个边缘 echo",
        "echo-tl/tr/bl/br + tc/lm/rm/bc · z=130 · 1.10–1.99 出生，4.02–4.18 淡出 · 其中 4 个大部分在画外 · prototype_mosaic.py:164",
        "成片 1.10–4.18 s · 出生 1.10–1.99（随机）；只有 tl / tr / bl / br 完整；tc/bc 只剩 80 / 40 px 边，lm/rm 只剩 80–120 px",
        (1.10, 1.60, 2.20, 2.80, 3.40, 4.00), 3, (480, 270), "full",
        hero=2.50,
    ),
    Window(
        "sync", "10", "SYNC BLOCK — RENDER // SYNC 100%",
        "640×176 @ (640,36) · 标题 10 px · 正文 6 px / 16 行（最后 1 行贴底）· 4.22–5.20 · prototype_seg1.py:396",
        "成片 4.22–5.20 s · 4.20 sync 闪（0.16 s）后才出现；4.20–5.20 clean 保持并继续 talk",
        (4.22, 4.30, 4.50, 4.80, 5.00, 5.15), 2, (660, 190), "fixed",
        rect=SYNC_BLOCK, hero=4.60,
    ),
    Window(
        "glitch", "11", "SEG1 TAIL GLITCH — 11 帧碎屏",
        "f145–f155 / 4.833–5.166 · 48×27 块散、横向切片、RGB split、1–3 px shake · assemble_shot4_v3.py:59",
        "成片 4.833–5.166 → 5.200 硬切 seg2；seg2 初始帧不动",
        (4.85, 4.95, 5.05, 5.10, 5.15, 5.19), 3, (480, 270), "full",
        hero=5.10,
        gifs=(("tail-glitch", 4.80, 5.20, "full", 900, 12),),
    ),
    Window(
        "nvim", "12", "NVIM — 左上终端 / 4 文件循环",
        "552×600 @ (12,12) · tabline colors.toml / theme.lua / backgrounds.lua / preview.md · 文件树 10 项 · 状态栏 NORMAL · prototype_seg2.py:437",
        "成片 5.26 pop in → 8.80（本地 0–3.60）每 0.72 s 换文件；之后停在 theme.lua 到 12.29",
        (5.40, 6.10, 6.80, 7.50, 8.20, 10.95, 11.60), 2, (300, 333), "fixed",
        rect=NVIM, hero=8.00,
        gifs=(("nvim-cycle", 5.30, 9.00, "nvim", 700, 12),),
    ),
    Window(
        "lazygit", "13", "LAZYGIT — 左下终端 / stage + commit",
        "552×444 @ (12,624) · Status / Files / Commits 焦点切换 · M colors.toml staged · 1.90–2.40 commit message 小窗 · prototype_seg2.py:559",
        "成片 5.36 pop in → 12.29；焦点 status 0–0.35 / files 0.35–1.0 / commits 1.0–1.75 / files 1.75–2.4 / commits 2.4+",
        (5.40, 6.10, 6.90, 7.60, 9.00, 11.60), 2, (300, 241), "fixed",
        rect=LAZYGIT, hero=7.00,
        gifs=(("lazygit", 5.35, 7.65, "lazygit", 700, 12),),
    ),
    Window(
        "pipeline-log", "14", "PIPELINE / LOG — 中列满屏日志",
        "756×1056 @ (564,12) · 40 行可见 / 154 行 scrollback（文档写 150）· 15 行/s 上滚 · 深色玻璃 · prototype_seg2.py:661",
        "成片 5.46 pop in → 12.29；打开即满屏，0.26 s 起滚；顶部 summary、右侧 palette/crop/文件/进度",
        (5.40, 6.00, 6.80, 7.60, 9.00, 11.20), 2, (300, 514), "fixed",
        rect=LOG, hero=8.00,
        gifs=(("log-scroll", 5.30, 7.60, "log", 700, 12),),
    ),
    Window(
        "palette", "15", "PIPELINE / PALETTE+CROP — 右子列",
        "280×950 @ (1040,60) · 8 色 swatch + hex · Elyms1 缩略图 + crop 框 · 文件表 3 项 · pipeline % · prototype_seg2.py:810",
        "成片 5.46–12.29 · 0.28 起 swatch；2.30–2.60 crop 框长出；3.60 pipeline 100%；5.70 后 swatch 才换成 elyms 色",
        (5.40, 6.20, 7.40, 8.60, 10.95), 2, (280, 475), "fixed",
        rect=PALETTE, hero=8.00,
        gifs=(("to-elyms", 10.80, 11.15, "pale", 700, 12),),
    ),
    Window(
        "pose", "16", "POSE PANE — 右列 pose 轮换",
        "576×1056 @ (1332,12) · 576×648 图 @ (0,190) · header elyms // unit · frame n/180 · prototype_seg2.py:940",
        "成片 5.56 pop in → 12.29；pose-01 0–2 / pose-04 2–3.95 / pose-05 3.95–5.70 / pose-04 5.70–7.09 / 7.09 铺开",
        (5.40, 6.50, 7.80, 9.30, 10.70, 11.20, 12.20), 2, (288, 528), "fixed",
        rect=POSE, hero=11.20,
        gifs=(("pose-switch", 9.10, 9.45, "pose", 700, 12),),
    ),
    Window(
        "picker", "17", "PICKER — Omarchy image-picker",
        "768×432 @ (520,250) + 108×432 斜切片 · 4 行 Catppuccin → Nanally → Stellarblade → Elyms · scrim alpha 205 · prototype_seg2.py:107",
        "成片 9.15–10.82 s · 9.55 Nanally、10.15 Stellarblade、10.60 Elyms；10.82 关闭；10.90 切主题",
        (9.15, 9.30, 9.70, 10.20, 10.60, 10.80), 2, (480, 270), "full",
        hero=9.70,
        gifs=(("picker", 9.15, 10.85, "full", 900, 12),),
    ),
    Window(
        "wallpaper2", "18", "WALLPAPER — clean pose → Elyms1",
        "1920×1080 · 5.70 硬切 clean pose（hyprland-pose.png）→ Elyms1.jpg · 5.70–7.09 hold · prototype_seg2.py:982",
        "成片 5.20–12.80 s · 5.70 一帧硬切；7.09–7.59 铺开后露出；12.80 交给 B2",
        (5.20, 7.00, 10.70, 10.90, 11.10, 12.20, 12.80), 3, (480, 270), "full",
        hero=12.78,
    ),
    Window(
        "switch", "19", "THEME SWITCH — 闪 + accent 扫",
        "5.70–5.87 本地 / 10.90–11.07 成片 · 0.17 s 闪 + 5 px accent 竖线扫过 + RGB split · prototype_seg2.py:994",
        "成片 10.90–11.07 · 闪 alpha 0.18→0；accent #6488f0 竖条从 0 扫到全屏；之后玻璃/终端/壁纸全换",
        (10.88, 10.90, 10.92, 10.95, 11.00), 3, (480, 270), "full",
        hero=10.91,
        gifs=(("switch", 10.85, 11.10, "full", 900, 12),),
    ),
    Window(
        "spread", "20", "SPREAD — 四块 pane 向四周铺开",
        "7.09–7.59 本地 / 12.29–12.80 成片 · 0.50 s · 位移按 SPREAD_DIR + 0.06 放大 + 1−p 淡出 · prototype_seg2.py:420",
        "成片 12.29–12.80 · 7.59 定格 Elyms1 干净桌面；12.78–12.80 两帧几乎静止",
        (12.30, 12.38, 12.46, 12.54, 12.62, 12.78), 3, (480, 270), "full",
        hero=12.45,
        gifs=(("spread", 12.28, 12.80, "full", 900, 12),),
    ),
    Window(
        "b2-portrait", "21", "B2 PORTRAIT — 左侧大肖像",
        "400×580 @ (40,60) · title elyms.exe · caption 一起玩 · pose-06-talk 逐帧（animate, offset 30）· prototype_friendship_b2.py:462",
        "成片 12.80–14.767 · 出生 −0.05（开场已在）；每帧换 pose-06；带 26 px shadow pad",
        (12.85, 13.20, 13.60, 14.10, 14.50, 14.70), 3, (200, 290), "fixed",
        rect=B2_PORTRAIT, hero=14.20,
        gifs=(("portrait", 12.80, 14.70, "portrait", 700, 12),),
    ),
    Window(
        "b2-friend", "22", "B2 BIG FRIEND — 朋友 / FRIEND",
        "540×590 @ (1380,30) · pastel 大字 朋友 + FRIEND · z=55 · prototype_friendship_b2.py:464",
        "成片 12.80–14.767 · 出生 −0.10（开场已在）；最亮的 pastel 锚点",
        (12.85, 13.20, 13.80, 14.40, 14.70), 2, (270, 295), "fixed",
        rect=B2_FRIEND, hero=14.20,
    ),
    Window(
        "b2-dialog", "23", "B2 CENTER DIALOG — 我们做朋友吧！！！",
        "840×500 @ (540,300) · 我们做朋友吧！！！ / 一起玩，好不好？ / 3 心 / [ 好 ！] [ 好呀 ] · glow 0.55 · z=200 · prototype_friendship_b2.py:460",
        "成片 13.35 出生 → 14.767；最大窗口，压住中列；10 帧 cubic pop",
        (12.85, 13.36, 13.55, 13.90, 14.30, 14.70), 2, (420, 250), "fixed",
        rect=B2_DIALOG, hero=13.60,
        gifs=(("friend-dialog", 13.30, 14.00, "bdialog", 900, 12),),
    ),
    Window(
        "b2-play", "24", "B2 DIALOG_PLAY — 一起玩吧！！",
        "500×260 @ (1120,780) · 一起玩吧！！ · z=150 · prototype_friendship_b2.py:467",
        "成片 13.57 出生；压住 ok1/ok2 的左侧",
        (13.55, 13.77, 14.00, 14.40, 14.70), 2, (270, 150), "fixed",
        rect=B2_PLAY, hero=14.00,
    ),
    Window(
        "b2-you", "25", "B2 DIALOG_YOU — 你愿意吗？",
        "420×250 @ (680,820) · 你愿意吗？ · z=170 · prototype_friendship_b2.py:468",
        "成片 14.38 出生 → 14.767；最后 0.39 s 才出现",
        (14.36, 14.42, 14.50, 14.62, 14.70), 2, (230, 145), "fixed",
        rect=B2_YOU, hero=14.62,
        gifs=(("you", 14.30, 14.72, "byou", 700, 12),),
    ),
    Window(
        "b2-ok", "26", "B2 OK — 好呀 ×2",
        "ok1 400×230 @ (1450,840) / ok2 400×230 @ (1430,820) · z=140/141 · prototype_friendship_b2.py:469",
        "成片 14.50 / 14.56 出生 → 14.767；被 dialog_play 压住左半，只露出右侧心形",
        (14.48, 14.52, 14.56, 14.62, 14.70), 2, (240, 150), "fixed",
        rect=B2_OK, hero=14.66,
    ),
    Window(
        "b2-rain", "27", "B2 TERMINAL RAIN — 23 个终端",
        "6 big + 13 inner + 4 edge · Catppuccin mocha/macchiato/frappe · 文案 8 组循环 · 出生 12.80–14.50 · prototype_friendship_b2.py:477",
        "成片 12.80–14.767 · 窗口自身不晃；整屏 shake/RGB split 由 29 接管；逐窗表见 05-b2-window-map.png",
        (12.80, 13.00, 13.30, 13.60, 14.00, 14.50), 3, (480, 270), "full",
        hero=14.20,
    ),
    Window(
        "b2-bg", "28", "B2 BACKGROUND — seg2 尾帧 Elyms1",
        "1920×1080 · seg2-tail.png @ 0.90 亮度 / 1.04 饱和 / 0.08 wash (24,20,42) · vignette 0.32 · prototype_friendship_b2.py:694",
        "成片 12.80–14.767 · 1.98 s 缓推 1.028；和 seg2 尾帧比干净区约暗 35%",
        (12.80, 13.40, 14.00, 14.70), 2, (480, 270), "full",
        hero=12.82,
    ),
    Window(
        "b2-impact", "29", "B2 IMPACT — 整屏抖动 / RGB / 闪",
        "9 个 onset：0.201/0.549/0.665/0.770/0.898/1.025/1.130/1.362/1.583（本地）· RGB 4 个 · 闪 2 个 · prototype_friendship_b2.py:719",
        "成片 13.00/13.35/13.47/13.57/13.70/13.83/13.93/14.16/14.38；窗口自身不晃",
        (13.00, 13.35, 13.47, 13.57, 13.70, 14.38), 3, (480, 270), "full",
        hero=13.47,
        gifs=(("impact", 13.44, 13.52, "full", 900, 14),),
    ),
    Window(
        "t-warning", "T1", "TRANSITION — WARNING → TERMINAL",
        "0.933 → 0.967 → 1.05 · 点击闪 + 脸块从 warning 矩形长出 · prototype_stack.py:1152 / prototype_seg1.py:163",
        "成片 0.933–1.05 · 0.967 是 v0.0.4 的缝：之前是 film 循环，之后是 seg1",
        (0.933, 0.967, 1.00, 1.05), 4, (480, 270), "full",
        hero=0.967, board=True,
    ),
    Window(
        "t-sync", "T2", "TRANSITION — SYNC 闪",
        "4.20–4.36 · 0.16 s 淡闪 + RGB 6 px + 全 clean · prototype_seg1.py:583",
        "成片 4.20–4.36 · 错位已 ≤4.05 修完；闪是对已 clean 的画面拍的",
        (4.18, 4.20, 4.24, 4.36), 4, (480, 270), "full",
        hero=4.24, board=True,
    ),
    Window(
        "t-cut1", "T3", "TRANSITION — SEG1 → SEG2 硬切",
        "f155 (5.166) glitch → f156 (5.200) clean seg2 · seg2 初始帧不动 · assemble_shot4_v3.py:142",
        "成片 5.166–5.200 · 帧差 39.87（正常步进 0.005–1.8）",
        (5.15, 5.166, 5.20, 5.30), 4, (480, 270), "full",
        hero=5.20, board=True,
    ),
    Window(
        "t-cut2", "T4", "TRANSITION — SEG2 → B2 硬切",
        "f383 (12.767) → f384 (12.800) · B2 背景 0.90 亮度 + 0.08 wash · prototype_friendship_b2.py:694",
        "成片 12.767–12.800 · 帧差 53.99；背景亮度掉约 30%",
        (12.767, 12.80, 12.82, 12.85), 4, (480, 270), "full",
        hero=12.80, board=True,
    ),
    Window(
        "t-end", "T5", "TRANSITION — B2 尾 hold",
        "1.98 s 末 0.3 s hold（DECISIONS E7）· 14.767 收尾 · 交给 shot5 56.38",
        "成片 14.70–14.767 · 最后一帧几乎静止（f441→f442 MAE 0.171）",
        (14.66, 14.70, 14.72, 14.733), 4, (480, 270), "full",
        hero=14.72, board=True,
    ),
)

BY_KEY = {window.key: window for window in WINDOWS}

SCENE_MAP = (
    ("S0 接缝 / warning", 0.00, "S0 · 0.00s warning"),
    ("S0 接缝 / warning", 0.30, "S0 · 0.30s 循环"),
    ("S0 接缝 / warning", 0.60, "S0 · 0.60s 循环"),
    ("S0 接缝 / warning", 0.93, "S0 · 0.93s 点击前"),
    ("S1 点击 / 第一块", 0.967, "S1 · 0.967s 点击"),
    ("S1 点击 / 第一块", 1.00, "S1 · 1.00s 盖脸"),
    ("S1 点击 / 第一块", 1.10, "S1 · 1.10s 长稳"),
    ("S1 点击 / 第一块", 1.30, "S1 · 1.30s 遮挡块落"),
    ("S2 乱飞 / 遮挡", 1.50, "S2 · 1.50s 乱飞"),
    ("S2 乱飞 / 遮挡", 1.70, "S2 · 1.70s 遮挡"),
    ("S2 乱飞 / 遮挡", 2.00, "S2 · 2.00s 堆叠"),
    ("S2 乱飞 / 遮挡", 2.40, "S2 · 2.40s 错片段"),
    ("S3 错片段", 2.60, "S3 · 2.60s 错片段"),
    ("S3 错片段", 2.90, "S3 · 2.90s 错位"),
    ("S3 错片段", 3.20, "S3 · 3.20s 晚到盖脸"),
    ("S3 错片段", 3.45, "S3 · 3.45s 让开"),
    ("S4 修落位", 3.50, "S4 · 3.50s 修"),
    ("S4 修落位", 3.70, "S4 · 3.70s 修"),
    ("S4 修落位", 3.90, "S4 · 3.90s deny 淡出"),
    ("S4 修落位", 4.08, "S4 · 4.08s 修完"),
    ("S5 同步 / clean 尾", 4.20, "S5 · 4.20s sync"),
    ("S5 同步 / clean 尾", 4.35, "S5 · 4.35s clean"),
    ("S5 同步 / clean 尾", 4.70, "S5 · 4.70s SYNC 100%"),
    ("S5 同步 / clean 尾", 5.00, "S5 · 5.00s 保持"),
    ("S6 glitch", 5.05, "S6 · 5.05s glitch"),
    ("S6 glitch", 5.10, "S6 · 5.10s glitch"),
    ("S6 glitch", 5.15, "S6 · 5.15s glitch"),
    ("S6 glitch", 5.19, "S6 · 5.19s 最后一帧"),
    ("S7 seg2 桌面", 5.20, "S7 · 5.20s 硬切"),
    ("S7 seg2 桌面", 5.60, "S7 · 5.60s pane 进"),
    ("S7 seg2 桌面", 6.50, "S7 · 6.50s 四窗"),
    ("S7 seg2 桌面", 8.00, "S7 · 8.00s 满负荷"),
    ("S8 picker", 9.15, "S8 · 9.15s 开"),
    ("S8 picker", 9.55, "S8 · 9.55s Nanally"),
    ("S8 picker", 10.15, "S8 · 10.15s Stellarblade"),
    ("S8 picker", 10.60, "S8 · 10.60s Elyms"),
    ("S9 切主题 / hold", 10.82, "S9 · 10.82s picker 关"),
    ("S9 切主题 / hold", 10.90, "S9 · 10.90s 闪"),
    ("S9 切主题 / hold", 11.30, "S9 · 11.30s elyms"),
    ("S9 切主题 / hold", 12.20, "S9 · 12.20s hold"),
    ("S10 铺开", 12.30, "S10 · 12.30s 铺开"),
    ("S10 铺开", 12.45, "S10 · 12.45s 铺开"),
    ("S10 铺开", 12.60, "S10 · 12.60s 铺开"),
    ("S10 铺开", 12.78, "S10 · 12.78s 干净桌面"),
    ("S11 B2", 12.80, "S11 · 12.80s B2 起"),
    ("S11 B2", 13.20, "S11 · 13.20s 窗口雨"),
    ("S11 B2", 14.00, "S11 · 14.00s 密"),
    ("S11 B2", 14.70, "S11 · 14.70s hold"),
)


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
    """Snap to the nearest 30 fps frame, then seek 1 ms before its pts.

    ffmpeg ``-ss`` starts output at the first frame with pts >= t, so a
    small negative bias lands exactly on frame n; a positive bias would
    fall between the last frame and EOF and return nothing.
    """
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


def caption(width, height, text, pointsize, color, font=FONT_CJK,
            gravity="west"):
    fd, name = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    path = Path(name)
    run([
        "magick", "-background", PANEL, "-fill", color, "-font", font,
        "-pointsize", str(pointsize), "-size", "%dx%d" % (width, height),
        "-gravity", gravity, "caption:" + esc(text), str(path),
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
        "源 %s · 裁自 %dx%d 成片 · 时间=成片秒 · "
        "生成 tools/shot4/make_window_review.py" % (VIDEO.name, W, H),
        14, OVERLAY,
    )


def crop_for(window, t, extractor):
    if window.crop == "full":
        return None
    if window.crop == "fixed":
        return window.rect
    if window.crop == "region":
        return window.rect
    if window.crop == "cursor":
        x, y = cursor_pos(t)
        half = int(round(110 * SCALE))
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


def build_board(heroes, out_dir, temp_dir):
    tiles = [board_tile(window, heroes[window.key], temp_dir)
             for window in WINDOWS if window.board]
    body = temp_dir / "board-body.png"
    run([
        "montage", *map(str, tiles), "-tile", "4x", "-geometry", "380x520+9+9",
        "-background", BG, str(body),
    ])
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 4 %s · 窗口总览 / WINDOW BOARD" % LABEL, 30,
                LAVENDER),
        caption(width, 26,
                "%d 个内容区域（29 窗 + 5 过渡）· 按首次出现排序 · "
                "每格是该区域的 hero 帧 · 逐窗细看 windows/NN-*.png；"
                "动效看 gifs/" % sum(1 for window in WINDOWS if window.board),
                16, SUBTEXT),
    ]
    out = out_dir / "01-window-board.png"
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
        montage_args += ["-label", esc(label + "  ·  " + phase), str(tile)]
    montage_args += ["-tile", "6x", "-geometry", "480x270+7+7",
                     str(temp_dir / "map-body.png")]
    run(montage_args)
    body = temp_dir / "map-body.png"
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 4 %s · 十二个状态 / SCENE MAP" % LABEL, 30,
                LAVENDER),
        caption(width, 26,
                "12 个状态 × 4 个时刻 · 全帧 %dx%d → 480×270 · "
                "S0 接缝 / S1 点击 / S2 乱飞 / S3 错片段 / S4 修 / S5 sync / "
                "S6 glitch / S7 seg2 / S8 picker / S9 切主题 / S10 铺开 / S11 B2"
                % (W, H),
                16, SUBTEXT),
    ]
    out = out_dir / "00-scene-map.png"
    append_images([*head, body], out)
    for line in head:
        line.unlink(missing_ok=True)
    return out


def map_tile(tag, rect, label, extractor, temp_dir, index, t,
             tile=(300, 200)):
    x0, y0, x1, y1 = rect
    crop = temp_dir / ("tilemap-%02d.png" % index)
    extractor.crop(t, (x0, y0, x1 - x0, y1 - y0), crop,
                   width=tile[0], height=tile[1], letterbox=True)
    border = temp_dir / ("tilemap-%02d-b.png" % index)
    run(["magick", str(crop), "-bordercolor", BORDER, "-border", "1",
         str(border)])
    lines = [
        caption(310, 26, tag + " · " + str((x0, y0, x1 - x0, y1 - y0)),
                15, MAUVE if tag.startswith("face") else TEXT),
        caption(310, 22, label, 13, SUBTEXT),
    ]
    out = temp_dir / ("tilemap-%02d-l.png" % index)
    append_images([border, *lines], out)
    for line in lines:
        line.unlink(missing_ok=True)
    return out


COVER_BODY = {
    "hair-l1": (500, 170, 950, 610),
    "hair-r1": (1120, 70, 1560, 510),
    "chest-c": (740, 370, 1250, 700),
    "arm-r": (940, 540, 1500, 930),
    "chest-l": (680, 390, 1100, 720),
    "hair-r2": (1130, 330, 1530, 730),
}
LATE_RECT = {
    "hair-a1": (900, 150, 1260, 400),
    "hair-a3": (930, 210, 1290, 455),
}


def _scale_rect(rect, scale):
    return tuple(int(round(value * scale)) for value in rect)


def rescale(scale):
    """Switch every screen rect below from 1080p design px to (e.g.) 2K.

    The build doc's 2K suite is the same table x4/3: the review sheets are
    still 1080p-sized montages, only the crops come out of the 2560x1440
    master.  Caption text keeps the 1080p design numbers as the authoring
    reference.
    """
    global W, H, SCALE, TILES, ECHOES, B2_WINDOWS, CURSOR_KEYS, WINDOWS
    global COVER_BODY, LATE_RECT
    SCALE = scale
    W = int(round(1920 * scale))
    H = int(round(1080 * scale))
    for name in ("WARNING", "FACE_REGION", "COVER_REGION", "LATE_REGION",
                 "DENY", "SYNC_BLOCK", "NVIM", "LAZYGIT", "LOG", "PALETTE",
                 "POSE", "B2_PORTRAIT", "B2_FRIEND", "B2_DIALOG", "B2_PLAY",
                 "B2_YOU", "B2_OK", "CLICK"):
        globals()[name] = _scale_rect(globals()[name], scale)
    TILES = tuple((tag, _scale_rect(rect, scale), label)
                  for tag, rect, label in TILES)
    ECHOES = tuple((tag, _scale_rect(rect, scale), label, birth)
                   for tag, rect, label, birth in ECHOES)
    B2_WINDOWS = tuple((tag, _scale_rect(rect, scale), birth, label)
                       for tag, rect, birth, label in B2_WINDOWS)
    COVER_BODY = {tag: _scale_rect(rect, scale)
                  for tag, rect in COVER_BODY.items()}
    LATE_RECT = {tag: _scale_rect(rect, scale)
                 for tag, rect in LATE_RECT.items()}
    CURSOR_KEYS = [(t, (x * scale, y * scale)) for t, (x, y) in CURSOR_KEYS]
    WINDOWS = tuple(replace(window, rect=_scale_rect(window.rect, scale))
                    for window in WINDOWS)


def build_tile_map(out, out_dir, temp_dir, extractor, t, title, note,
                   kind="tile", overrides=None):
    overrides = overrides or {}
    tiles = []
    for i, (tag, rect, label) in enumerate(TILES):
        tiles.append(map_tile(tag, overrides.get(tag, rect), label,
                              extractor, temp_dir, i, t))
    body = temp_dir / ("%s-body.png" % kind)
    run(["montage", *map(str, tiles), "-tile", "5x",
         "-geometry", "310x260+8+8", "-background", BG, str(body)])
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, title, 30, LAVENDER),
        caption(width, 26, note, 16, SUBTEXT),
    ]
    append_images([*head, body], out_dir / out)
    for line in head:
        line.unlink(missing_ok=True)
    print("map", out)


def build_echo_map(out_dir, temp_dir, extractor, t):
    tiles = []
    for i, (tag, rect, label, birth) in enumerate(ECHOES):
        tiles.append(map_tile(tag, rect, "%s · %.2fs" % (label, birth),
                              extractor, temp_dir, i, t))
    body = temp_dir / "echo-body.png"
    run(["montage", *map(str, tiles), "-tile", "4x",
         "-geometry", "310x260+8+8", "-background", BG, str(body)])
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, "SEG1 · 8 个边缘 ECHO（%.2fs）" % t, 30, LAVENDER),
        caption(width, 26,
                "4 个完整（tl/tr/bl/br）+ 4 个只剩边缘（tc/lm/rm/bc）· "
                "z=130 · 4.02–4.18 淡出", 16, SUBTEXT),
    ]
    append_images([*head, body], out_dir / "04-echo-map.png")
    for line in head:
        line.unlink(missing_ok=True)


def build_b2_map(out_dir, temp_dir, extractor, t):
    tiles = []
    for i, (tag, rect, birth, label) in enumerate(B2_WINDOWS):
        tiles.append(map_tile(
            tag, rect, "%.2fs · %s" % (birth, label),
            extractor, temp_dir, i, t))
    body = temp_dir / "b2map-body.png"
    run(["montage", *map(str, tiles), "-tile", "5x",
         "-geometry", "310x260+8+8", "-background", BG, str(body)])
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, "FRIENDSHIP B2 · 30 个窗口（%.2fs）" % t, 30,
                LAVENDER),
        caption(width, 26,
                "7 pastel + 6 big + 13 inner + 4 edge · 出生是 B2 本地秒"
                "（成片 = 12.80 + 本地）· 裁到画外的按画内可见部分取", 16,
                SUBTEXT),
    ]
    append_images([*head, body], out_dir / "05-b2-window-map.png")
    for line in head:
        line.unlink(missing_ok=True)


def gif_rect(kind, t, extractor):
    if kind == "full":
        return None
    rects = {
        "warning": WARNING,
        "click": CLICK,
        "face": FACE_REGION,
        "late": LATE_REGION,
        "deny": DENY,
        "nvim": NVIM,
        "lazygit": LAZYGIT,
        "log": LOG,
        "pale": PALETTE,
        "pose": POSE,
        "portrait": B2_PORTRAIT,
        "bdialog": B2_DIALOG,
        "byou": B2_YOU,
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


def main():
    global VIDEO
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", default=str(VIDEO))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--only", default="", help="comma-separated window keys")
    parser.add_argument("--skip-strips", action="store_true")
    parser.add_argument("--skip-gifs", action="store_true")
    parser.add_argument("--skip-board", action="store_true")
    parser.add_argument("--skip-map", action="store_true")
    parser.add_argument("--keep-temp", action="store_true")
    parser.add_argument("--scale", type=float, default=1.0,
                        help="screen rect scale (2K = 1.3333333333)")
    parser.add_argument("--label", default="v0.0.4")
    args = parser.parse_args()

    global LABEL
    LABEL = args.label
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
    temp_dir = Path(tempfile.mkdtemp(prefix="shot4-review-"))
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
            for window in WINDOWS:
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
            print("board")
            build_board(heroes, out, temp_dir)
        if not args.skip_map:
            print("scene map")
            build_scene_map(out, temp_dir, extractor)
            if len(windows) == len(WINDOWS):
                print("tile maps")
                build_tile_map(
                    "02-seg1-tile-map-clean.png", out, temp_dir, extractor,
                    4.60, "SEG1 · 26 块终局网格（4.60s / clean）",
                    "每个 crop 取该块终局 rect；4.60 已过 4.20 sync，"
                    "全部 clean，只剩 RENDER // SYNC 100% 一块字", kind="tile-clean")
                build_tile_map(
                    "03-seg1-tile-map-wrong.png", out, temp_dir, extractor,
                    3.20, "SEG1 · 26 块在 3.20s（错片段 / 错位）",
                    "3.20 是遮挡块压身的最后一段；cover 6 块按它们当时的 COVER_BODY "
                    "位置取（3.42–3.52 才让开），late 2 块按 LATE_RECT 取",
                    kind="tile-wrong",
                    overrides={**COVER_BODY, **LATE_RECT})
                print("echo map")
                build_echo_map(out, temp_dir, extractor, 2.50)
                print("b2 map")
                build_b2_map(out, temp_dir, extractor, 14.60)

        if not args.skip_gifs:
            for window in windows:
                for name, start, end, kind, width, fps in window.gifs:
                    print("gif", name)
                    build_gif(name, start, end, kind, width, fps, gifs_dir,
                              extractor)

        artifacts = []
        candidates = sorted(windows_dir.glob("*")) + sorted(gifs_dir.glob("*"))
        for name in ("00-scene-map.png", "01-window-board.png",
                     "02-seg1-tile-map-clean.png",
                     "03-seg1-tile-map-wrong.png",
                     "04-echo-map.png", "05-b2-window-map.png"):
            if (out / name).exists():
                candidates.append(out / name)
        for path in candidates:
            if not path.is_file() or path.suffix.lower() not in {".png", ".gif"}:
                continue
            size = path.stat().st_size
            dimensions = run(
                ["magick", "identify", "-format", "%wx%h",
                 str(path) + "[0]"],
                capture=True,
            ).stdout.strip().splitlines()[0]
            artifacts.append({
                "path": str(path.relative_to(out)),
                "bytes": size,
                "dimensions": dimensions,
            })
        manifest = {
            "generated_at": datetime.now(timezone.utc).isoformat(
                timespec="seconds"),
            "generator": "tools/shot4/make_window_review.py",
            "video": str(VIDEO),
            "video_sha256": sha256(VIDEO),
            "scene": {"width": W, "height": H, "fps": FPS,
                      "frames": 443, "duration": 14.766667,
                      "rect_scale": SCALE},
            "clock": "film t; seg1 local = t; seg2 local = t-5.2; "
                     "B2 local = t-12.8",
            "windows": [
                {
                    "number": window.number,
                    "key": window.key,
                    "title": window.title,
                    "subtitle": window.subtitle,
                    "note": window.note,
                    "times": list(window.times),
                    "hero": window.hero,
                    "gifs": [item[0] for item in window.gifs],
                }
                for window in WINDOWS
            ],
            "artifacts": artifacts,
        }
        (out / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        total = sum(item["bytes"] for item in artifacts)
        print("done · %d files · %.1f MiB · %s"
              % (len(artifacts), total / 1048576, out))
    finally:
        if args.keep_temp:
            print("temp kept:", temp_dir)
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
