#!/usr/bin/env python3
"""Build a window-by-window review kit for Shot 3 v0.0.2.

The kit comes from the canonical 15.233 s 2K base, never from a still dump:

    work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4
    (2560x1440 / 15.233 s / 457 f / 30 fps)

Outputs land in ``work/shot3/review/`` (gitignored):

    00-scene-map.png       8 个状态 × 4 个时刻 = 32 格全帧
    01-window-board.png    15 个窗口各一张 hero 的 contact board
    windows/hero-*.png     每个窗口 hero 原尺寸裁切（读字用）
    windows/NN-*.png       每个窗口的时间条（同一窗口的 5–11 个时刻）
    gifs/*.gif             关键动效（拖入 / 假关闭 / X / Q / 表情包 / Y /
                           吃醋句 / 撕卡 / 坍塌 / warning / glitch）
    manifest.json          产物清单 + 源片 sha256

Why this is 1080p only
----------------------
Shot 3 v0.0.1 was authored directly in 1920x1080 screen coordinates
(``BOX=(8,8,1912,1072)``; no layer scale).  A 2K version is a re-author, not an
upscale.  ``WINDOWS`` below is the 1080p geometry; the doc explains the 2K gap.

Thread windows move
-------------------
The chat thread scrolls (``SCROLL_KEYS`` in ``scene.py``; B has its own
``scroll_b``).  A message window is therefore a *fixed-size crop that follows
the message's content y*: ``y = content_y - scroll(t) - pad``, clamped to
``THREAD_VIEW``.  This keeps every tile the same size while still centering the
window under review.  If the message is taller than the crop, the crop is
clamped to the bottom of the thread view; the label says which seconds.

Usage:
    python3 tools/shot3/make_window_review.py
    python3 tools/shot3/make_window_review.py --only q,sticker --skip-gifs
    python3 tools/shot3/make_window_review.py \
        --video work/shot3/renders/shot3-fake-close-1080p-bgm.mp4 \
        --out work/shot3/review-a

The window rects/times are v0.0.1 facts; update ``WINDOWS``, ``SCENE_MAP`` and
the message constants when the base changes.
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from profile import get_profile  # noqa: E402

PROFILE = get_profile()
VIDEO = PROFILE.render("silent")
DEFAULT_OUT = ROOT / "work/shot3/review-2k"

W, H = PROFILE.out_w, PROFILE.out_h
S = PROFILE.scale
FPS = 30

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

# --- scene.py / scene_b.py geometry (screen px) -------------------------
BOX = (8, 8, 1912, 1072)
THREAD_VIEW = (340, 172, 1252, 900)
VIEW = (1272, 64, 1884, 1044)
TITLE = (8, 8, 1904, 70)
SIDEBAR = (8, 48, 332, 1024)
THREAD_HEAD = (340, 48, 912, 160)
COMPOSER = (356, 916, 880, 108)
STATUS = (340, 1044, 960, 36)
WARNING = (200, 435, 1520, 170)

Q_CROP = (380, 580, 500, 340)
STICKER_CROP = (380, 600, 300, 310)
Y_CROP = (380, 700, 500, 200)
BMSG_CROP = (380, 700, 500, 220)

# scene.py clocks / scroll keys
SCROLL_KEYS = [(0.00, 0.0), (1.84, 0.0), (1.96, 66), (2.28, 110),
               (2.84, 154), (3.26, 198), (3.66, 242), (3.98, 426),
               (5.90, 686), (7.24, 722), (7.54, 842)]

CURSOR_KEYS = [
    (0.35, (905, 948)), (0.55, (905, 948)), (1.55, (1816, 28)),
    (1.75, (1816, 28)), (2.10, (1818, 28)), (2.45, (1814, 28)),
    (3.10, (1818, 28)), (3.50, (1814, 28)), (3.90, (1816, 28)),
    (4.10, (1816, 28)), (4.40, (1782, 78)), (5.30, (1782, 78)),
    (6.20, (1762, 100)), (7.50, (1772, 100)), (10.00, (1770, 116)),
]

B_CURSOR_KEYS = [(0.00, (1770, 116)), (2.40, (1770, 116)),
                 (2.70, (1816, 28)), (2.85, (1816, 28)),
                 (3.10, (1780, 70)), (3.60, (1600, 300)),
                 (4.20, (1450, 520)), (5.20, (1480, 820))]

CHAR_CENTER = (1578, 550)
CARD_W, CARD_H = 510, 860


def clamp(value, low, high):
    return max(low, min(high, value))


def lerp(a, b, p):
    return a + (b - a) * p


def smoothstep(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def span(t, start, end):
    if t <= start:
        return 0.0
    if t >= end:
        return 1.0
    return (t - start) / (end - start)


def ease_in_out(u):
    u = clamp(u, 0.0, 1.0)
    return 0.5 * (1.0 - math.cos(math.pi * u))


def scroll_a(t):
    if t <= SCROLL_KEYS[0][0]:
        return SCROLL_KEYS[0][1]
    for i in range(len(SCROLL_KEYS) - 1):
        t0, v0 = SCROLL_KEYS[i]
        t1, v1 = SCROLL_KEYS[i + 1]
        if t0 <= t <= t1:
            return lerp(v0, v1, ease_in_out((t - t0) / (t1 - t0)))
    return SCROLL_KEYS[-1][1]


def scroll_b(t):
    if t <= 0.50:
        return 842.0
    if t >= 0.70:
        return 982.0
    return lerp(842.0, 982.0, ease_in_out((t - 0.50) / 0.20))


def card_rect(t):
    zoom = 1.03 + 0.015 * span(t, 5.30, 5.65)
    w, h = CARD_W * zoom, CARD_H * zoom
    cx, cy = CHAR_CENTER
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def cursor_pos_a(t):
    if t <= CURSOR_KEYS[0][0]:
        return CURSOR_KEYS[0][1]
    if t >= CURSOR_KEYS[-1][0]:
        return CURSOR_KEYS[-1][1]
    for i in range(len(CURSOR_KEYS) - 1):
        t0, p0 = CURSOR_KEYS[i]
        t1, p1 = CURSOR_KEYS[i + 1]
        if t0 <= t <= t1:
            k = ease_in_out((t - t0) / (t1 - t0))
            return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    return CURSOR_KEYS[-1][1]


def cursor_pos_b(t):
    if t <= B_CURSOR_KEYS[0][0]:
        return B_CURSOR_KEYS[0][1]
    if t >= B_CURSOR_KEYS[-1][0]:
        return B_CURSOR_KEYS[-1][1]
    for i in range(len(B_CURSOR_KEYS) - 1):
        t0, p0 = B_CURSOR_KEYS[i]
        t1, p1 = B_CURSOR_KEYS[i + 1]
        if t0 <= t <= t1:
            k = ease_in_out((t - t0) / (t1 - t0))
            return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    return B_CURSOR_KEYS[-1][1]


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
    crop: str  # "fixed" | "thread" | "view" | "full" | "cursor"
    rect: tuple = (0, 0, 0, 0)
    hero: float = 0.0
    hero_rect: tuple = (0, 0, 0, 0)
    gifs: tuple = field(default_factory=tuple)
    board: bool = True
    # thread crop (crop == "thread")
    content_y: int = 0
    height: int = 0
    x: int = 0
    width: int = 0
    pad: int = 0
    scroll: str = "a"  # "a" | "b"


WINDOWS = (
    Window(
        "char", "01", "CHAR — 角色卡 / VIEW 内",
        "VIEW 612×980 @ (1272,64) · 卡 510×860 @ (1323,120)，zoom 1.03 → 525×886 @ (1315,107) · characters.draw_card / scene.py:828",
        "A: pose-06 0–1.75 → pose-02 → pose-03 → pose-04 3.95 → pose-05 5.30 → pose-06 7.50；B: pose-01 0.45–1.85 + 18 条横撕 1.85–2.60",
        (0.60, 1.75, 2.80, 3.95, 5.30, 7.50, 8.30, 10.60, 11.60, 11.85, 12.30), 4, (306, 490), "view",
        hero=4.85,
        gifs=(("char-tear", 11.80, 12.65, "view", 500, 12),),
    ),
    Window(
        "title", "02", "TITLE — 标题栏 / 窗口按钮",
        "1904×40 @ (8,8) · aether://chat/#first-contact · LIVE 42 ms 19:46 · 红绿黄 @1816/1834/1852 + tooltip @(1672,44,1808,68) · scene.py:291 / scene_b.py:198",
        "A: 2.45–2.77 closing…；tooltip close 1.55–2.72 → not implemented 2.72–4.40；B: 1.85 OFFLINE → 2.85 closing… → KILLED；tooltip close",
        (0.60, 2.45, 2.80, 3.95, 10.60, 12.60, 12.85, 12.95), 2, (952, 35), "fixed",
        rect=TITLE, hero=10.60,
        gifs=(("close-fake", 2.40, 2.90, "title", 1200, 12),),
    ),
    Window(
        "sidebar", "03", "RAIL + SIDEBAR — 导航与频道",
        "rail 68 + sidebar 264 @ (8,48) · ELYMS PRISM v0.0.1 / 4 频道 / badge 0 / 3 DM / 3 文件 / connected / aether 4.32 · scene.py:336/366",
        "成片 0.60–12.85 s · DM 状态 online / host / idle；online x 300 不再裁；B 随坍塌一起碎",
        (0.60, 3.95, 10.00, 11.85, 12.60), 2, (280, 864), "fixed",
        rect=SIDEBAR, hero=10.00,
    ),
    Window(
        "thread-head", "04", "THREAD HEAD — 频道头 / pinned",
        "912×124 @ (340,48) · # first-contact 20 px · 2 members · 1 online · pinned first contact protocol v0.1 · created 19:44:12 · scene.py:477",
        "成片 0.60–12.95 s · 19:44:12 channel created；滚到 426/842/982 时 pinned 不动；B 随整窗坍塌",
        (0.60, 3.95, 10.60, 11.85, 12.85), 1, (912, 160), "fixed",
        rect=THREAD_HEAD, hero=10.60,
    ),
    Window(
        "hello", "05", "HELLO — 第一条消息（继承 shot2）",
        "消息泡 778×344 @ (412,216) · 大字 104 px @ (801,288) · hello_hello.wav / terminal-native · 0.8 s / replay / 00:00.7 / 00:00.8 / transcript / ✓✓ read / ♥1 ◆2 · scene.py:522",
        "成片 0.00–1.84 s 可见（scroll 0）· 继承 shot2 v0.0.2 尾帧；2K 版逐像素复制该尾帧",
        (0.00, 0.20, 1.00, 1.70), 2, (456, 230), "thread",
        content_y=180, height=420, x=340, width=912, hero=0.20,
    ),
    Window(
        "greeting", "06", "GREETING — 第一条中文问候（继承 shot2）",
        "消息泡 678×80 @ (412,620) · 镜头对面的人，你好呀。16 px · ▸ 00:03 / seen · scene.py:550",
        "成片 0.00–2.4 s 可见 · 继承 shot2 v0.0.2；chip 00:03",
        (0.00, 0.20, 1.90, 2.10, 3.30), 2, (456, 100), "thread",
        content_y=584, height=200, x=340, width=912, hero=0.20,
    ),
    Window(
        "name", "07", "NAME — 你叫什么名字？（继承 shot2）",
        "消息泡 588×76 @ (412,736) · 16 px · `♥ first` @(1010,664) 泡内、全程可见；thread 的重复 waiting 已删 · scene.py:565",
        "成片 0.00–2.9 s 可见 · 2K 版 ♥ first 固定在 greeting 泡内；不再 1.9/3.4 弹入/消失",
        (0.00, 0.20, 1.90, 2.10, 2.80), 2, (456, 90), "thread",
        content_y=736, height=160, x=340, width=912, hero=1.90,
    ),
    Window(
        "x-group", "08", "X GROUP — 六次 X",
        "user 头 1192×40 @ (1192,840) + 6 个 44×38 气泡 @ (1132,888+i*44) · 19:46 · scene.py:575",
        "成片 1.89 / 2.24 / 2.80 / 3.22 / 3.62 / 3.96 六次出现；滚动 0→426；第 6 个和全屏 glitch 同一拍",
        (2.28, 2.90, 3.30, 3.70, 4.10, 4.50, 4.85), 3, (180, 360), "thread",
        content_y=840, height=360, x=1080, width=180, pad=12, hero=4.85,
        gifs=(("x-clicks", 1.70, 4.10, "thread", 700, 12),),
    ),
    Window(
        "q", "09", "Q — 名字陷阱",
        "消息泡 372×80 @ (412,1206) · `你是想说你叫 X 吗？` 16 px，X 蓝色 · 4.15 出现，5.05 锁 · scene.py:592",
        "成片 4.15–6.9 s · 4.15 在 glitch（3.90–4.62）里；4.62 干净；5.05 锁；5.30 笑",
        (4.15, 4.30, 4.62, 4.85, 5.05, 5.30), 2, (500, 160), "thread",
        content_y=1166, height=160, x=380, width=500, hero=4.85,
        gifs=(("q-lock", 3.90, 4.90, "q", 700, 12),
              ("glitch", 3.88, 4.65, "full", 800, 12)),
    ),
    Window(
        "sticker", "10", "STICKER — 表情包",
        "216×216 泡 @ (412,1346) · 图 200×200 @ (420,1354) · 5.90 占位、6.05–6.35 像素重组、扫描线 · scene.py:620",
        "成片 5.90–10.0 s · 图是 sticker-elyms.jpg；5.90 先出虚线框 + `▣ sticker`；6.35 完全锁",
        (5.90, 6.05, 6.20, 6.35, 7.20), 2, (280, 300), "thread",
        content_y=1306, height=300, x=380, width=280, hero=6.35,
        gifs=(("sticker-reveal", 5.85, 6.40, "sticker", 500, 12),),
    ),
    Window(
        "y", "11", "Y — 那你可以叫我 Y！",
        "消息泡 352×80 @ (412,1622) · 16 px，Y 紫色 · 7.50 出现，8.30 锁 · scene.py:606",
        "成片 7.20–10.0 s · 7.20 起 typing（`ELYMS is typing`），7.50 起 Y 逐字，8.30 锁；之后保持 1.7 s",
        (7.20, 7.50, 7.80, 8.30, 9.90), 2, (500, 140), "thread",
        content_y=1582, height=140, x=380, width=500, hero=8.30,
        gifs=(("y-lock", 7.45, 8.35, "y", 700, 12),),
    ),
    Window(
        "composer", "12", "COMPOSER — 输入框",
        "880×108 @ (356,916) · > / typed X / placeholder waiting for you… / caret / SEND / @ :) + / ENTER 提示 · scene.py:665",
        "成片 0.60–12.85 s · 1.77–3.98 六次 typed X + SEND 闪；placeholder 时 caret x394 / text x400",
        (0.60, 1.85, 2.15, 2.80, 3.20, 7.20, 9.90), 1, (880, 108), "fixed",
        rect=COMPOSER, hero=2.15,
    ),
    Window(
        "view", "13", "VIEW — foot 面板 chrome",
        "612×980 @ (1272,64) · 上：ELYMS ● ONLINE / FOOT // 160×90 / ● LIVE；下：ELYMS / first contact / ● typing-idle-offline / elyms-01 / 波形 / MIC CAM ● · scene.py:432 / scene_b.py:222",
        "成片 0.60–12.60 s · A 全 ONLINE；B 1.85 起 OFFLINE / STOPPED / RENDER STOPPED / signal lost / render stopped；2.60 后卡空",
        (0.60, 3.95, 10.60, 11.60, 11.85, 12.30, 12.60), 2, (306, 490), "view",
        hero=11.85,
    ),
    Window(
        "status", "14", "STATUS — 状态栏",
        "960×20 @ (356,1058) · CONNECTED · 42 ms · TLS 1.3 · 19:46:03 起走秒 · aether 4.32 · scene.py:465 / scene_b.py:273",
        "成片 0.60–12.95 s · A/B 同一条走秒时钟；B OFFLINE 起 DISCONNECTED，CLOSING/KILLED → CLOSED",
        (0.60, 3.95, 10.60, 11.85, 12.60, 12.85, 12.95), 1, (1440, 54), "fixed",
        rect=STATUS, hero=10.60,
    ),
    Window(
        "b-message", "15", "B MESSAGE — 吃醋句",
        "消息泡 400×80 @ (412,1762) · `等等，你桌面上别的女人是谁？` 16 px · scroll 842→982 · scene_b.py:135",
        "成片 10.00–12.85 s · 0.45 typing、0.45 pose-01、scroll 0.50–0.70、0.70–1.70 逐字锁（1.0 s）、1.70–1.85 停留；19:46",
        (10.50, 10.70, 10.90, 11.20, 11.70, 12.00), 2, (500, 160), "thread",
        content_y=1722, height=160, x=380, width=500, scroll="b", hero=11.60,
        gifs=(("b-message", 10.35, 11.65, "bmsg", 700, 12),),
    ),
    Window(
        "wallpaper", "16", "WALLPAPER — Nanally 桌面",
        "2560×1440 · wallpaper-nanally.jpeg（ImageOps.fit）· 12.85 起露出 · scene_b.py:85/427",
        "成片 12.85–15.233 s · 2.85 点击时硬切（窗口还全在）；尾段 1.7 s；很亮，和 Catppuccin 调色冲突",
        (12.60, 12.85, 13.00, 13.20, 13.55, 15.20), 2, (640, 360), "full",
        hero=15.20,
    ),
    Window(
        "warning", "17", "WARNING — 红色诊断条",
        "1480×150 @ (220,450) · 红框 + glow + 扫描线 + `⚠ ELYMS DIAGNOSTIC` / `WARNING // UNRESOLVED` · 句 36 px + 右半第二行 11 px · scene_b.py:308",
        "成片 13.35–15.233 s · 13.35 淡入、13.50–14.15 逐字、14.15 后保持；光标块闪烁；抖动 ±2/1.5 px",
        (13.36, 13.42, 13.50, 13.60, 14.20, 15.20), 2, (760, 85), "fixed",
        rect=WARNING, hero=15.20,
        gifs=(("warning-lock", 13.33, 14.25, "warning", 1200, 12),),
    ),
    Window(
        "cursor", "T1", "CURSOR — 光标 / 点击",
        "箭头 + 拖影 + 点击涟漪 · 0.35–4.40 在聊天框；10.00–12.90 在 B；12.90 消失 · scene.py:693 / scene_b.py:347",
        "A: 0.35 从 (905,948) 拖到红点 1.55；六次点击 1.75–3.90；4.40 移到 view；B: 2.60–2.70 到红点，2.85 点击，2.90 消失",
        (0.35, 0.80, 1.55, 2.45, 3.10, 3.90, 10.60, 12.60, 12.85), 3, (240, 240), "cursor",
        hero=2.45, board=False,
        gifs=(("cursor-drag", 0.30, 1.60, "full", 720, 12),),
    ),
    Window(
        "tear", "T2", "PANEL TEAR — 角色卡横撕",
        "18 条横带 · 位移 ±(4+36p) / ±(3+24p) · 透明度 1−p · 1.85–2.60 · scene_b.py:165",
        "成片 11.85–12.60 s · 卡向左 80 px / 下 12 px；view 同时 OFFLINE；角色离开音效 1.85 s",
        (11.85, 11.95, 12.10, 12.25, 12.45, 12.60), 2, (306, 490), "view",
        hero=11.95, board=False,
    ),
    Window(
        "collapse", "T3", "WINDOW COLLAPSE — 整窗坍塌",
        "36 条横带 · 向中线 (y=540) 收拢 · 0.55 s · 2.85–3.40 · scene_b.py:432",
        "成片 12.85–13.40 s · 壁纸 2.85 露出；warning 3.35 起；KILLED 2.95；全程静音",
        (12.85, 12.95, 13.05, 13.15, 13.25, 13.40), 2, (640, 360), "full",
        hero=12.95, board=False,
        gifs=(("collapse", 12.82, 13.45, "full", 800, 12),),
    ),
)

# Review tiles/GIFs were authored for 1080p; scale them with the profile.
WINDOWS = tuple(
    replace(
        window,
        tile=(max(2, int(round(window.tile[0] * S))),
              max(2, int(round(window.tile[1] * S)))),
        hero_rect=tuple(int(round(v * S)) for v in window.hero_rect),
        gifs=tuple(
            (g[0], g[1], g[2], g[3], max(2, int(round(g[4] * S))), g[5])
            for g in window.gifs),
    )
    for window in WINDOWS
)

BY_KEY = {window.key: window for window in WINDOWS}

SCENE_MAP = (
    ("S0 接缝/拖入", 0.00, "S0 · 0.00s 接缝"),
    ("S0 接缝/拖入", 0.60, "S0 · 0.60s 拖入"),
    ("S0 接缝/拖入", 1.20, "S0 · 1.20s 接近红点"),
    ("S0 接缝/拖入", 1.55, "S0 · 1.55s 悬停"),
    ("S1 六次 X/假关闭", 1.75, "S1 · 1.75s X1"),
    ("S1 六次 X/假关闭", 2.10, "S1 · 2.10s X2"),
    ("S1 六次 X/假关闭", 2.45, "S1 · 2.45s fake close"),
    ("S1 六次 X/假关闭", 2.80, "S1 · 2.80s 回色"),
    ("S2 Q/名字陷阱", 3.90, "S2 · 3.90s X6 + glitch"),
    ("S2 Q/名字陷阱", 4.15, "S2 · 4.15s Q"),
    ("S2 Q/名字陷阱", 4.30, "S2 · 4.30s glitch"),
    ("S2 Q/名字陷阱", 5.05, "S2 · 5.05s Q 锁"),
    ("S3 笑/表情包", 5.30, "S3 · 5.30s 笑"),
    ("S3 笑/表情包", 5.90, "S3 · 5.90s 占位"),
    ("S3 笑/表情包", 6.05, "S3 · 6.05s 像素重组"),
    ("S3 笑/表情包", 6.35, "S3 · 6.35s 锁"),
    ("S4 Y", 7.20, "S4 · 7.20s typing"),
    ("S4 Y", 7.50, "S4 · 7.50s Y"),
    ("S4 Y", 7.90, "S4 · 7.90s 锁一半"),
    ("S4 Y", 8.30, "S4 · 8.30s Y 锁"),
    ("S5 吃醋/撕卡", 10.00, "S5 · 10.00s 吃醋前"),
    ("S5 吃醋/撕卡", 10.70, "S5 · 10.70s 逐字"),
    ("S5 吃醋/撕卡", 11.20, "S5 · 11.20s 可读"),
    ("S5 吃醋/撕卡", 11.85, "S5 · 11.85s 撕卡"),
    ("S6 KILLED/坍塌", 12.60, "S6 · 12.60s 卡空"),
    ("S6 KILLED/坍塌", 12.85, "S6 · 12.85s 点击"),
    ("S6 KILLED/坍塌", 12.95, "S6 · 12.95s 坍塌"),
    ("S6 KILLED/坍塌", 13.20, "S6 · 13.20s 壁纸"),
    ("S7 warning", 13.35, "S7 · 13.35s warning 起"),
    ("S7 warning", 13.55, "S7 · 13.55s 框"),
    ("S7 warning", 14.15, "S7 · 14.15s 锁"),
    ("S7 warning", 15.20, "S7 · 15.20s 尾帧"),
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


def crop_for(window, t):
    """Return (x, y, w, h) in screen px, or None for the full frame."""
    if window.crop == "full":
        return None
    if window.crop == "view":
        return tuple(int(round(v * S)) for v in VIEW)
    if window.crop == "fixed":
        return tuple(int(round(v * S)) for v in window.rect)
    if window.crop == "thread":
        local = t - 10.0 if window.scroll == "b" else t
        scroll = scroll_b(local) if window.scroll == "b" else scroll_a(t)
        y = window.content_y - scroll - window.pad
        y = clamp(y, THREAD_VIEW[1], THREAD_VIEW[3] - window.height)
        return tuple(int(round(v * S)) for v in
                     (window.x, y, window.width, window.height))
    if window.crop == "cursor":
        x, y = cursor_pos_b(t - 10.0) if t >= 10.0 else cursor_pos_a(t)
        half = 130
        x = clamp(x - half, 0, 1920 - 2 * half)
        y = clamp(y - half, 0, 1080 - 2 * half)
        return tuple(int(round(v * S)) for v in
                     (x, y, 2 * half, 2 * half))
    raise ValueError("unknown crop %r" % window.crop)


def extract_frame(t, rect, out, width=None):
    out.parent.mkdir(parents=True, exist_ok=True)
    filters = []
    if rect is not None:
        x, y, w, h = output_rect(rect)
        filters.append("crop=%d:%d:%d:%d" % (w, h, x, y))
    if width is not None:
        filters.append("scale=%d:-2:flags=lanczos" % width)
    args = ["ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % t, "-i", str(VIDEO)]
    if filters:
        args += ["-vf", ",".join(filters)]
    args += ["-frames:v", "1", "-update", "1", str(out)]
    run(args)


def caption(width, height, text, pointsize, color, font=FONT_CJK, gravity="west"):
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
    # 1080p 坐标的 subtitle/note 很长；18 pt 在 1200–1280 px 宽里会被裁掉。
    # 15 pt + 34 px 高可以放进一行；再长就让它自然换行到第二行。
    return [
        caption(width, 46, window.number + " · " + window.title, 30, MAUVE),
        caption(width, 38, window.subtitle, 15, SUBTEXT),
        caption(width, 38, window.note, 15, TEXT),
    ]


def footer(width):
    return caption(
        width, 26,
        "源 %s · 裁自 %dx%d 成片 · 时间=成片秒 · "
        "生成 tools/shot3/make_window_review.py" % (VIDEO.name, W, H),
        14, OVERLAY,
    )


def build_strip(window, out_dir, temp_dir):
    tiles = []
    for index, t in enumerate(window.times):
        rect = crop_for(window, t)
        tile = temp_dir / ("%s-%02d.png" % (window.key, index))
        extract_frame(t, rect, tile)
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


def build_hero(window, out_dir):
    if window.hero_rect != (0, 0, 0, 0):
        rect = window.hero_rect
    else:
        rect = crop_for(window, window.hero)
    out = out_dir / ("hero-%s-%s.png" % (window.number, window.key))
    extract_frame(window.hero, rect, out)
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
        caption(width, 48, "SHOT 3 v0.0.2 · 窗口总览 / WINDOW BOARD", 30,
                LAVENDER),
        caption(width, 26,
                "%d 个内容区域（15 个窗口 + WALLPAPER / WARNING）· "
                "按首次出现排序 · 每格是该区域的 hero 帧 · "
                "逐窗细看 windows/NN-*.png；动效看 gifs/"
                % sum(1 for window in WINDOWS if window.board),
                16, SUBTEXT),
    ]
    out = out_dir / "01-window-board.png"
    append_images([*head, body], out)
    for line in head:
        line.unlink(missing_ok=True)
    return out


def build_scene_map(out_dir, temp_dir):
    tiles = []
    for index, (phase, t, label) in enumerate(SCENE_MAP):
        tile = temp_dir / ("map-%02d.png" % index)
        extract_frame(t, None, tile, width=480)
        tiles.append((tile, label, phase))
    montage_args = [
        "montage", "-background", BG, "-fill", TEXT, "-font", FONT_CJK,
        "-pointsize", "17",
    ]
    for tile, label, phase in tiles:
        montage_args += ["-label", esc(label + "  ·  " + phase), str(tile)]
    montage_args += ["-tile", "4x", "-geometry", "480x270+7+7",
                     str(temp_dir / "map-body.png")]
    run(montage_args)
    body = temp_dir / "map-body.png"
    width = int(run(["magick", "identify", "-format", "%w", str(body)],
                    capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 3 v0.0.2 · 八个状态 / SCENE MAP", 30,
                LAVENDER),
        caption(width, 26,
                "8 个状态 × 4 个时刻 · 全帧 %dx%d → 480×270 · " % (W, H) +
                "S0 接缝 / S1 六次 X / S2 Q / S3 表情包 / "
                "S4 Y / S5 吃醋 / S6 KILLED / S7 warning",
                16, SUBTEXT),
    ]
    out = out_dir / "00-scene-map.png"
    append_images([*head, body], out)
    for line in head:
        line.unlink(missing_ok=True)
    return out


def gif_rect(kind, t):
    if kind == "full":
        return None
    rects = {
        "view": VIEW,
        "title": TITLE,
        "thread": THREAD_VIEW,
        "q": Q_CROP,
        "sticker": STICKER_CROP,
        "y": Y_CROP,
        "bmsg": BMSG_CROP,
        "warning": WARNING,
    }
    if kind not in rects:
        raise ValueError("unknown gif kind %r" % kind)
    return tuple(int(round(v * S)) for v in rects[kind])


def build_gif(name, start, end, kind, width, fps, out_dir):
    rect = gif_rect(kind, start)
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
    parser.add_argument("--skip-gifs", action="store_true")
    parser.add_argument("--skip-board", action="store_true")
    parser.add_argument("--skip-map", action="store_true")
    parser.add_argument("--keep-temp", action="store_true")
    args = parser.parse_args()

    VIDEO = Path(args.video)
    if not VIDEO.exists():
        raise SystemExit("missing video: %s" % VIDEO)

    out = Path(args.out)
    windows_dir = out / "windows"
    gifs_dir = out / "gifs"
    for directory in (out, windows_dir, gifs_dir):
        directory.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="shot3-review-"))
    try:
        windows = list(WINDOWS)
        if args.only:
            wanted = {item.strip() for item in args.only.split(",") if item.strip()}
            unknown = wanted - set(BY_KEY)
            if unknown:
                raise SystemExit("unknown window keys: %s" % ", ".join(sorted(unknown)))
            windows = [window for window in WINDOWS if window.key in wanted]

        heroes = {}
        for window in windows:
            print("strip", window.number, window.key)
            build_strip(window, windows_dir, temp_dir)
            heroes[window.key] = build_hero(window, windows_dir)

        if not args.skip_board and len(windows) == len(WINDOWS):
            print("board")
            build_board(heroes, out, temp_dir)
        if not args.skip_map:
            print("scene map")
            build_scene_map(out, temp_dir)

        if not args.skip_gifs:
            for window in windows:
                for name, start, end, kind, width, fps in window.gifs:
                    print("gif", name)
                    build_gif(name, start, end, kind, width, fps, gifs_dir)

        artifacts = []
        candidates = sorted(windows_dir.glob("*")) + sorted(gifs_dir.glob("*"))
        for name in ("00-scene-map.png", "01-window-board.png"):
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
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "generator": "tools/shot3/make_window_review.py",
            "video": str(VIDEO),
            "video_sha256": sha256(VIDEO),
            "scene": {"width": W, "height": H, "fps": FPS},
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
        print("done · %d files · %.1f MiB · %s" % (len(artifacts), total / 1048576, out))
    finally:
        if args.keep_temp:
            print("temp kept:", temp_dir)
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
