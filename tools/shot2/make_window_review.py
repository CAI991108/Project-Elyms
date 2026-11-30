#!/usr/bin/env python3
"""Build a window-by-window review kit for Shot 2 v0.0.1.

The kit is generated from the canonical BGM-only master, never from a still
dump:

    work/shot2/renders/shot2-first-contact-1440p-bgm-preview.mp4
    (2560x1440 / 6.933 s / 208 f / 30 fps)

Outputs land in ``work/shot2/review-2k/`` (gitignored):

    00-scene-map.png       6 个状态 × 4 个时刻 = 24 格全帧
    01-window-board.png    14 个窗口各一张 hero 的 contact board
    windows/hero-*.png     每个窗口 hero 原尺寸裁切（读字用）
    windows/NN-*.png       每个窗口的时间条（同一窗口的 5–11 个时刻）
    gifs/*.gif             关键窗口的短循环（组装 / 生长 / 嵌入 / 锁字 / 问候）
    manifest.json          产物清单 + 源片 sha256

Why the coordinates look different from ``scene.py``
----------------------------------------------------
The chatbox is authored in 1920x1080 design coordinates at
``BOX = (8, 8, 1912, 1072)``, then the layer is cropped to BOX and scaled to
the growing rect.  At full size the 4/3 output is 2539x1419 at (11,11).
The character card, cursor, clear HUD, builder HUD and toast are drawn in
*screen* coordinates and are not transformed.  ``WINDOWS`` below uses the
measured/actual screen rects; the doc explains the delta.

Usage:
    python3 tools/shot2/make_window_review.py
    python3 tools/shot2/make_window_review.py --only hello,greeting --skip-gifs
    python3 tools/shot2/make_window_review.py --video work/shot2/renders/shot2-first-contact-1080p-voice-bgm.mp4 \
        --out work/shot2/review-voice

The window rects/times are v0.0.1 facts; update ``WINDOWS``, ``SCENE_MAP`` and
the ``char_rect`` constants when the base changes.
"""

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from profile import get_profile

P = get_profile()
VIDEO = P.render("bgm-preview")
if not VIDEO.exists():
    VIDEO = P.render("silent")
DEFAULT_OUT = ROOT / "work/shot2/review-2k"
S = P.scale

W, H = P.out_w, P.out_h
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

# scene.py's character geometry and clocks, in screen px / base seconds.
# 2K output coords: shot1 tail card 800x1350 @ (56,33); float/inset 4/3.
CHAR_START = (56, 33, 856, 1383)
CHAR_FLOAT = (1707, 75, 2507, 1424)
CHAR_INSET = (1764, 160, 2444, 1307)
T_MOVE0, T_MOVE1 = 0.25, 0.65
T_EMBED0, T_EMBED1 = 1.55, 2.05

# Actual on-screen chatbox rect after the layer scale/paste (see docstring).
# 2K on-screen geometry after the F fix (BOX 8,8,1912,1072 * 4/3).
SHELL = (11, 11, 2539, 1419)
TITLE = (11, 11, 2539, 53)
RAIL_SIDEBAR = (11, 64, 442, 1365)
THREAD_HEAD = (460, 73, 1205, 160)
COMPOSER = (475, 1221, 1173, 144)
VIEW = (1696, 85, 816, 1307)
STATUS = (440, 1400, 1240, 29)

CLEAR_HUD = (880, 1179, 603, 80)
HELLO = (552, 291, 1035, 456)
GREETING = (549, 773, 1024, 200)
SECOND = (549, 960, 827, 173)
TOAST = (1013, 189, 547, 51)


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
    crop: str  # "fixed" | "char" | "full"
    rect: tuple = (0, 0, 0, 0)
    hero: float = 0.0
    hero_rect: tuple = (0, 0, 0, 0)  # only when crop == "full"
    gifs: tuple = field(default_factory=tuple)
    board: bool = True


WINDOWS = (
    Window(
        "char", "01", "CHAR — 角色卡",
        "characters.draw_card · 起点 800×1350 @ (56,33) · 浮起 800×1349 @ (1707,75) · 嵌入 680×1147 @ (1764,160)",
        "成片 0.00–6.93 s · 左→右 0.25–0.65 · 悬浮 0.65–1.55 · 嵌入 1.55–2.05 · 3.35 起 pose-04 + 3% push-in",
        (0.00, 0.30, 0.55, 0.90, 1.45, 1.70, 2.10, 2.95, 4.20, 6.80), 5, (320, 540), "char",
        hero=4.20,
        gifs=(
            ("char-move", 0.15, 0.70, "full", 640, 12),
            ("char-embed", 1.45, 2.15, "full", 640, 12),
            ("char-final", 3.30, 6.90, "char", 360, 8),
        ),
    ),
    Window(
        "old-panes", "02", "OLD PANES — shot1 四块退场",
        "旧 VOICE / AUDIO / RENDER / STATUS · (884,33,1620,660) / (884,708,800,660) / (1704,708,800,660) / (884,1383,1620,30)",
        "成片 0.00–0.72 s · 0.12–0.46 暗色 slab 自上而下覆盖；0.34 起旧角色位打成 // char detached",
        (0.00, 0.12, 0.24, 0.36, 0.50, 0.65), 3, (640, 360), "full",
        hero=0.24, board=False,
        gifs=(("clear-old-panes", 0.00, 0.72, "full", 640, 12),),
    ),
    Window(
        "clear", "03", "CLEAR HUD — clear --all",
        "浮动命令窗 · 603×80 @ (880,1179)（2K 屏幕坐标）· scene.py:218",
        "成片 0.03–0.62 s · 逐字打 elyms@prism:~$ clear --all · 0.18 后 [ ok ] · 会与右移中的角色卡交叠",
        (0.05, 0.10, 0.18, 0.30, 0.45, 0.58), 3, (460, 70), "fixed",
        rect=CLEAR_HUD, hero=0.40,
    ),
    Window(
        "builder", "04", "BUILDER HUD — aether://build",
        "浮动构建日志 · 747×315 · 位置跟随生长中的 chatbox（x0=max(rect.x+18,360)）· scene.py:239",
        "成片 0.70–1.42 s · 7 行 log / 进度条 1.10 到 100% 停 0.18 s / 1.28–1.42 淡出",
        (0.80, 0.95, 1.10, 1.25, 1.40), 3, (640, 360), "full",
        hero=1.10, hero_rect=(356, 175, 568, 244),
        gifs=(("builder-grow", 0.70, 1.45, "full", 800, 10),),
    ),
    Window(
        "shell", "05", "CHATBOX — 整窗 / 成形",
        "aether://chat · 实际外壳 2539×1419 @ (11,11)（F 修复后，BOX 8,8,1912,1072 × 4/3）· scene.py:320",
        "成片 0.72–6.93 s · 0.72 从 680×380 长到全画布；0.88–1.06 玻璃淡入；1.45 窗口按钮；1.55 全尺寸",
        (0.72, 0.90, 1.10, 1.30, 1.55, 1.70, 2.05, 3.40, 6.80), 3, (640, 360), "full",
        hero=1.70,
        gifs=(("shell-grow", 0.72, 1.60, "full", 800, 10),),
    ),
    Window(
        "title", "06", "TITLE — 标题栏 / 窗口按钮",
        "标题栏 2539×53 @ (11,11) · aether://chat/#first-contact · LIVE 42 ms 19:45/19:46 · 右上红绿黄",
        "成片 1.45–6.93 s · 窗口按钮 1.45–1.65 淡入；时钟 3.0 起 19:46；右上 traffic lights 在 layout 角上",
        (1.50, 1.70, 2.05, 3.50, 6.80), 1, (1888, 40), "fixed",
        rect=TITLE, hero=3.50,
    ),
    Window(
        "sidebar", "07", "RAIL + SIDEBAR — 导航与频道",
        "rail 68 + sidebar 264 · 实际 442×1365 @ (11,64) · ELYMS PRISM v0.0.1 / 4 频道 / 3 DM / 3 文件",
        "成片 1.50–6.93 s · 2.05 起可读；DM 状态 online / host / idle 完整可见；badge 0 · scene.py:355/379",
        (1.50, 1.70, 2.05, 3.50, 6.80), 3, (260, 795), "fixed",
        rect=RAIL_SIDEBAR, hero=3.50,
    ),
    Window(
        "thread", "08", "THREAD HEAD — 频道头 / pinned",
        "# first-contact 1205×160 @ (460,73) · 2 members · 1 online · pinned first contact protocol v0.1",
        "成片 1.50–6.93 s · 19:44:12 channel created；6.10 toast 在 pinned 下方",
        (1.50, 1.70, 2.05, 3.50, 6.10, 6.80), 1, (904, 120), "fixed",
        rect=THREAD_HEAD, hero=6.10,
    ),
    Window(
        "composer", "09", "COMPOSER — 输入框",
        "输入框 1173×144 @ (475,1221) · > hello → SEND → placeholder → waiting for you… · scene.py:540",
        "成片 1.50–6.93 s · 1.30–2.00 逐字 hello；2.02 SEND 闪；2.05 回 placeholder；6.05 变 waiting",
        (1.50, 1.70, 1.90, 2.05, 2.10, 3.40, 5.80, 6.10, 6.80), 1, (875, 109), "fixed",
        rect=COMPOSER, hero=6.10,
        gifs=(("composer-type", 1.25, 2.10, "composer", 875, 10),),
    ),
    Window(
        "view", "10", "CHAR VIEW — 内嵌 foot 面板",
        "816×1307 @ (1696,85) · ELYMS / ONLINE / FOOT // 160×90 / LIVE",
        "成片 1.70–6.93 s · 1.96–2.12 chrome 淡入；名字条 / 波形 / MIC / CAM 在底部；speaking 2.28–2.98 + 3.36–5.63",
        (1.70, 1.85, 1.96, 2.10, 3.40, 4.20, 6.80), 3, (380, 604), "fixed",
        rect=VIEW, hero=4.20,
        gifs=(("view-embed", 1.50, 2.15, "view", 500, 12),),
    ),
    Window(
        "capture", "11", "CAPTURE — 嵌入框 / 扫描线",
        "dashed rect 跟随角色卡 + CAPTURE 160×90 pill · scene.py:481",
        "成片 1.53–2.07 s · 悬浮时框在 view 外（上 20 px / 下 43 px）；1.96 起和 view chrome 重叠",
        (1.55, 1.70, 1.85, 1.96, 2.05), 3, (640, 360), "full",
        hero=1.70, board=False,
        gifs=(("capture", 1.50, 2.10, "full", 640, 12),),
    ),
    Window(
        "hello", "12", "HELLO — 第一条消息 / 特效字",
        "消息泡 1038×459 @ (552,291) · 大字 139 px · hello_hello.wav / 0.8 s / play / transcript / read / reactions",
        "成片 2.02–6.93 s · 2.10–2.95 乱码锁字；2.70 play/transcript；2.95 可读；voice 2.28–3.03",
        (2.05, 2.30, 2.50, 2.70, 2.85, 2.95, 3.10), 2, (600, 264), "fixed",
        rect=HELLO, hero=2.95,
        gifs=(
            ("hello-lock", 2.00, 3.10, "hello", 900, 12),
            ("hello-player", 2.70, 3.60, "hello", 900, 10),
        ),
    ),
    Window(
        "greeting", "13", "GREETING — 第一条中文问候",
        "消息泡 1024×200 @ (549,773) + header/seen · 镜头对面的人，你好呀。· 语音 chip 00:03",
        "成片 3.35–6.93 s · 3.35 乱码；3.73 锁字 + chip + seen；4.90 ♥ first 在泡内；3.36 问候语音 2.31 s",
        (3.35, 3.45, 3.55, 3.75, 4.20, 5.10), 2, (700, 150), "fixed",
        rect=GREETING, hero=4.20,
        gifs=(("greeting-lock", 3.30, 4.10, "greeting", 768, 12),),
    ),
    Window(
        "second", "14", "SECOND — 你叫什么名字？",
        "消息泡 827×173 @ (549,960) + typing · 你叫什么名字？· ✓✓",
        "成片 5.72–6.93 s · 5.72 乱码；6.06 锁字；5.72 起 ELYMS is waiting for you；6.05 composer waiting",
        (5.72, 5.80, 5.90, 6.10, 6.80), 2, (620, 130), "fixed",
        rect=SECOND, hero=6.10,
        gifs=(("bubble2", 5.68, 6.25, "bubble2", 620, 10),),
    ),
    Window(
        "toast", "15", "TOAST — first contact established",
        "浮层 547×51 @ (1013,189) · ✓ first contact established · 19:46 · scene.py:768",
        "成片 5.96–6.68 s · 5.96–6.12 淡入，6.48–6.68 淡出；在 pinned 下方",
        (5.96, 6.05, 6.20, 6.40, 6.60), 1, (420, 50), "fixed",
        rect=TOAST, hero=6.10,
        gifs=(("toast", 5.90, 6.70, "full", 800, 10),),
    ),
    Window(
        "status", "16", "STATUS — 一条状态栏",
        "状态栏 1240×29 @ (440,1400)；CONNECTED · 42 ms · TLS 1.3 · 19:45:57 起走秒 · aether 4.32",
        "成片 1.50–6.93 s · 8 px 设计字（2K 10.7 px）；时钟走秒；文字只在左段",
        (1.70, 2.05, 3.50, 6.10, 6.80), 1, (1860, 44), "fixed",
        rect=STATUS, hero=3.50,
    ),
)

# Review tiles/GIFs were sized for 1080p; scale them with the frame.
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
    ("S0 接缝/清场", 0.00, "S0 · 0.00s 接缝"),
    ("S0 接缝/清场", 0.18, "S0 · 0.18s 清场"),
    ("S0 接缝/清场", 0.36, "S0 · 0.36s 右移"),
    ("S0 接缝/清场", 0.60, "S0 · 0.60s 空位"),
    ("S1 生长", 0.80, "S1 · 0.80s builder"),
    ("S1 生长", 1.05, "S1 · 1.05s 生长"),
    ("S1 生长", 1.30, "S1 · 1.30s 侧栏"),
    ("S1 生长", 1.52, "S1 · 1.52s 近全"),
    ("S2 嵌入", 1.62, "S2 · 1.62s 悬浮"),
    ("S2 嵌入", 1.80, "S2 · 1.80s 下嵌"),
    ("S2 嵌入", 1.96, "S2 · 1.96s capture"),
    ("S2 嵌入", 2.05, "S2 · 2.05s 就位"),
    ("S3 hello", 2.12, "S3 · 2.12s 乱码"),
    ("S3 hello", 2.40, "S3 · 2.40s 乱码"),
    ("S3 hello", 2.70, "S3 · 2.70s 将锁"),
    ("S3 hello", 2.95, "S3 · 2.95s 锁字"),
    ("S4 问候", 3.36, "S4 · 3.36s 问候"),
    ("S4 问候", 3.55, "S4 · 3.55s 乱码"),
    ("S4 问候", 4.20, "S4 · 4.20s 可读"),
    ("S4 问候", 5.30, "S4 · 5.30s 第二问前"),
    ("S5 第二问/收尾", 5.74, "S5 · 5.74s 第二问"),
    ("S5 第二问/收尾", 5.98, "S5 · 5.98s toast"),
    ("S5 第二问/收尾", 6.20, "S5 · 6.20s 等待"),
    ("S5 第二问/收尾", 6.85, "S5 · 6.85s 尾帧"),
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


def clamp(value, low, high):
    return max(low, min(high, value))


def smoothstep(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, p):
    return a + (b - a) * p


def lerp_rect(a, b, p):
    return tuple(lerp(a[i], b[i], p) for i in range(4))


def char_rect(t):
    """scene.py's char_rect(t), in screen px (the card is not layer-scaled)."""
    if t <= T_MOVE0:
        rect = CHAR_START
    elif t < T_MOVE1:
        p = smoothstep((t - T_MOVE0) / (T_MOVE1 - T_MOVE0))
        rect = lerp_rect(CHAR_START, CHAR_FLOAT, p)
        lift = int(10 * math.sin(math.pi * p))
        rect = (rect[0], rect[1] - lift, rect[2], rect[3] - lift)
    else:
        rect = CHAR_FLOAT
    if t >= T_EMBED0:
        p = smoothstep((t - T_EMBED0) / (T_EMBED1 - T_EMBED0))
        rect = lerp_rect(CHAR_FLOAT, CHAR_INSET, p)
    return tuple(int(round(v)) for v in rect)


def crop_for(window, t):
    """Return (x, y, w, h) in screen px, or None for the full frame."""
    if window.crop == "full":
        return None
    if window.crop == "char":
        x0, y0, x1, y1 = char_rect(t)
        margin = int(round((28 if T_MOVE0 <= t < T_MOVE1 else 14) * S))
        x = max(0, x0 - margin)
        y = max(0, y0 - margin)
        x2 = min(W, x1 + margin)
        y2 = min(H, y1 + margin)
        return (x, y, x2 - x, y2 - y)
    return window.rect


def output_rect(rect):
    x, y, w, h = rect
    x = even(clamp(round(x), 0, W - 2))
    y = even(clamp(round(y), 0, H - 2))
    w = even(clamp(round(w), 2, W - x))
    h = even(clamp(round(h), 2, H - y))
    return x, y, w, h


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
    return [
        caption(width, 50, window.number + " · " + window.title, 32, MAUVE),
        caption(width, 30, window.subtitle, 18, SUBTEXT),
        caption(width, 30, window.note, 18, TEXT),
    ]


def footer(width):
    return caption(
        width, 26,
        "源 %s · 裁自 %dx%d 成片 · 时间=成片秒 · "
        "生成 tools/shot2/make_window_review.py" % (VIDEO.name, W, H),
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
    width = int(run(["magick", "identify", "-format", "%w", str(body)], capture=True).stdout)
    # Narrow windows (toast/status/thread/composer) would wrap the long header
    # lines into a 20–50 px tall box and clip them.  Pad the body to a 1200 px
    # canvas so the header always fits; the body stays centered at native size.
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
    width = int(run(["magick", "identify", "-format", "%w", str(body)], capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 2 v0.0.2 · 窗口总览 / WINDOW BOARD", 30, LAVENDER),
        caption(width, 26,
                f"{sum(1 for window in WINDOWS if window.board)} 个窗口 · 按首次出现排序 · 每格是该窗口的 hero 帧 · "
                "逐窗细看 windows/NN-*.png；动效看 gifs/",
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
    width = int(run(["magick", "identify", "-format", "%w", str(body)], capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 2 v0.0.2 · 六个状态 / SCENE MAP", 30, LAVENDER),
        caption(width, 26,
                "6 个状态 × 4 个时刻 · 全帧 %dx%d → 480×270 · " % (W, H) +
                "S0 接缝/清场 / S1 生长 / S2 嵌入 / S3 hello / S4 问候 / S5 第二问",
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
    if kind == "char":
        return crop_for(BY_KEY["char"], t)
    if kind == "bubble2":
        return BY_KEY["second"].rect
    return BY_KEY[kind].rect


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
    temp_dir = Path(tempfile.mkdtemp(prefix="shot2-review-"))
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
            "generator": "tools/shot2/make_window_review.py",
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
