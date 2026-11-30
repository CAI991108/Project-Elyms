#!/usr/bin/env python3
"""Build a window-by-window review kit for Shot 1 v0.0.1.

The kit is generated from the canonical full master, never from the dry run:

    work/shot1/renders/shot1-full-1080p-bgm.mp4   (1920x1080 / 19.45 s / 583 f)

Outputs land in ``work/shot1/review/`` (gitignored):

    00-scene-map.png       7 个状态 / 4 个时间段 x 4 个时刻的总览
    01-window-board.png    13 个窗口各一张 hero 的 contact board
    windows/hero-*.png     每个窗口的 hero 原尺寸裁切（读字用）
    windows/NN-*.png       每个窗口的时间条（同一窗口的 4-8 个时刻；06a 是过渡卡）
    gifs/*.gif             关键窗口的短循环
    manifest.json          产物清单 + 源片 sha256

The scene is authored at 2000x1126 and cropped/scaled to 1920x1080 by
seg1.py / seg2.py, so every scene rect is mapped through:

    x_out = x_scene * 1920 / 2000
    y_out = y_scene * 1080 / 1126

Usage:
    python3 tools/shot1/make_window_review.py
    python3 tools/shot1/make_window_review.py --only p1,voice --skip-gifs
    python3 tools/shot1/make_window_review.py --out /tmp/shot1-review

The window rects and times are the v0.0.1 facts; update ``WINDOWS`` and the
two char-slide constants when the base changes.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VIDEO = ROOT / "work/shot1/renders/shot1-full-1080p-bgm.mp4"
DEFAULT_OUT = ROOT / "work/shot1/review"

SCENE_W, SCENE_H = 2000, 1126
OUT_W, OUT_H = 1920, 1080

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

# seg2's two character slides (see tools/shot1/seg2.py).
CHAR_X_LEFT, CHAR_X_RIGHT = 20, 1338
CHAR_MOVE_RIGHT = (5.24, 5.59)
CHAR_MOVE_BACK = (12.84, 13.24)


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
    crop: str  # "rect" | "char" | "full"
    rect: tuple = (0, 0, 0, 0)  # scene px, only when crop == "rect"
    hero: float = 0.0
    gifs: tuple = field(default_factory=tuple)
    board: bool = True


WINDOWS = (
    Window(
        "char-seg1", "01", "CHAR / seg1 — 角色组装",
        "elyms-awake-char · 640×1080 @ (20,12) · alpha 0.65 · shot_play / shot1-char-v2",
        "成片 0.00–4.94 s · 198f awake-loading 逐帧组装 + 4.75 [ AWAKE ] + 4.94 尾帧",
        (0.10, 1.00, 2.20, 3.20, 4.10, 4.90), 3, (440, 742), "char", hero=4.90,
        gifs=(("char-seg1", 0.0, 4.94, "char", 360, 10),),
    ),
    Window(
        "p1", "02", "P1 / PRISM — 宽遥测",
        "elyms-awake-p1 · 1296×528 @ (682,12) · alpha 0.65 · seg1-tui-wide.py",
        "成片 0.00–4.94 s · filmstrip 19 格 / framebuffer 40×24 / pipeline 五段 / composite 进度",
        (0.10, 0.80, 1.60, 2.40, 3.20, 4.00, 4.80), 2, (900, 366), "rect",
        rect=(682, 12, 1296, 528), hero=4.50,
        gifs=(("p1", 0.0, 4.94, "p1", 800, 8),),
    ),
    Window(
        "p2", "03", "P2 / SELF-CHECK — 自检",
        "elyms-awake-p2 · 640×528 @ (682,552) · alpha 0.65 · seg1-tui-wide.py",
        "成片 0.00–4.94 s · POST 进度 / 8 行硬件自检 / [ AWAKE ] 4.75 / 底部引擎链路",
        (0.10, 1.00, 2.00, 3.00, 4.00, 4.80), 3, (600, 494), "rect",
        rect=(682, 552, 640, 528), hero=4.50,
    ),
    Window(
        "p3", "04", "P3 / WEIGHTS — 权重与运行时",
        "elyms-awake-p3 · 640×528 @ (1338,552) · alpha 0.65 · seg1-tui-wide.py",
        "成片 0.00–4.94 s · modem 头 / shard / params / decode-prefill-kv-runtime 四条进度",
        (0.10, 1.00, 2.00, 3.00, 4.00, 4.80), 3, (600, 494), "rect",
        rect=(1338, 552, 640, 528), hero=4.50,
        gifs=(("p3", 0.0, 4.94, "p3", 480, 8),),
    ),
    Window(
        "status", "05", "STATUS — 一条状态条",
        "elyms-awake-status · 1296×24 @ (682,1092) · alpha 0.70 · seg1-tui-wide.py",
        "成片 0.00–4.94 s · 时钟 / 30 格进度 / frame / [ OK ] 4.80 / composite / pose",
        (0.10, 1.00, 2.00, 3.00, 4.00, 4.90), 1, (1244, 23), "rect",
        rect=(682, 1092, 1296, 24), hero=4.90,
    ),
    Window(
        "char-move", "06a", "CHAR / seg2 — 退场 + 右移",
        "全程 1920×1080 → 640×360 · 5.00–5.80 s · 旧 p3/p2/p1/status 右滑出 + 角色左→右",
        "成片 5.00–5.80 s · 只看空间关系，不裁单窗；逐帧窗口位置在 seg2.py 的 Slide 里",
        (5.00, 5.20, 5.40, 5.60, 5.80), 3, (640, 360), "full", hero=5.50,
        gifs=(("char-seg2-move", 4.94, 5.90, "full", 640, 15),),
        board=False,
    ),
    Window(
        "char-seg2", "06b", "CHAR / seg2 — 换卡、回左、姿势",
        "seg2-char · 640×1080 @ 20,12 ↔ 1338,12 · alpha 0.65 · shot_play / seg2-fx-base",
        "成片 4.94–19.45 s · 12.34–12.81 卡面重写 / 12.84–13.24 回左 / pose-05 15.81–18.74 / pose-04 18.74",
        (7.50, 10.00, 12.40, 12.85, 13.30, 13.60, 15.90, 19.00),
        4, (320, 518), "char", hero=16.00,
        gifs=(
            ("char-seg2-card", 12.10, 13.05, "full", 640, 10),
            ("char-seg2-final", 15.50, 18.90, "char", 360, 8),
        ),
    ),
    Window(
        "fetch", "07", "FASTFETCH — 真 fastfetch",
        "seg2-fetch · 162×20 → 80×20 (1296→640 px) @ (20,12) · alpha 0.72 · 真 fastfetch",
        "成片 5.61–7.54 宽版被菜单糊掉；7.54 起收到 80 列才可读；7.76–12.89 常驻左列",
        (7.80, 8.40, 9.20, 10.20, 11.30, 12.60), 3, (600, 450), "rect",
        rect=(20, 12, 640, 480), hero=9.50,
    ),
    Window(
        "top", "08", "BTOP — 真 btop",
        "seg2-top · 162×24 → 80×24 (1296→640 px) @ (20,504) · alpha 0.72 · 真 btop",
        "成片 5.61–7.54 宽版被菜单糊掉；7.54 起收到 80 列；7.76–12.89 常驻左下",
        (7.80, 8.40, 9.20, 10.20, 11.30, 12.60), 3, (600, 540), "rect",
        rect=(20, 504, 640, 576), hero=9.50,
        gifs=(("btop", 7.80, 12.80, "top", 480, 6),),
    ),
    Window(
        "menu", "09", "OMARCHY MENU — 搜索 aether",
        "compositor popup · 约 300×590 px · omarchy-menu · 不是 foot 窗口",
        "成片 5.61–7.54 s · root 菜单 → 输入 aether → Aether 应用；打开时全场景被模糊/压暗",
        (5.80, 6.40, 7.00, 7.40), 2, (640, 360), "full", hero=7.00,
        gifs=(("menu", 5.60, 7.60, "full", 640, 8),),
    ),
    Window(
        "aether", "10", "AETHER — runtime TUI",
        "seg2-aether · 640×1080 @ (676,12) · alpha 0.72 · seg2-aether-tui.py",
        "成片 7.76–12.89 s · 五段 pipeline / 42 templates / palette / runtime log / 7.40 APPLY",
        (7.80, 8.60, 9.60, 10.60, 11.60, 12.35), 4, (440, 742), "rect",
        rect=(676, 12, 640, 1080), hero=10.00,
        gifs=(("aether", 7.76, 12.35, "aether", 360, 10),),
    ),
    Window(
        "voice", "11", "VOICE — voiceStudio",
        "seg2-voice · 640×1080 @ (676,12) · alpha 0.72 · seg2-voice-tui.py",
        "成片 13.29–19.45 s · formant 谱 / 42 phoneme stream / render 13.54–17.84 / p05 15.81 / p04 18.74",
        (13.55, 14.20, 15.20, 16.20, 17.20, 17.90), 4, (440, 742), "rect",
        rect=(676, 12, 640, 1080), hero=16.00,
        gifs=(("voice", 13.40, 18.00, "voice", 360, 8),),
    ),
    Window(
        "audio", "12", "AUDIO — PipeWire 设备扫描",
        "seg2-audio · 640×528 @ (1338,12) · alpha 0.72 · seg2-audio-tui.py",
        "成片 13.39–19.45 s · devices 13.39 / sources 13.59 / sinks 13.76 / clients 13.92 / lock 14.14 / probe 14.24",
        (13.55, 13.75, 14.00, 14.30, 16.00, 19.00), 3, (600, 494), "rect",
        rect=(1338, 12, 640, 528), hero=16.00,
        gifs=(("audio", 13.39, 14.60, "audio", 480, 10),),
    ),
    Window(
        "render", "13", "RENDER — 队列与响度",
        "seg2-render · 640×528 @ (1338,552) · alpha 0.72 · seg2-render-tui.py",
        "成片 13.49–19.45 s · take 01–04 / EBU R128 / 四条频段 / batch 42 / take 03 ok 17.84",
        (13.60, 14.50, 15.80, 17.00, 17.90, 19.00), 3, (600, 494), "rect",
        rect=(1338, 552, 640, 528), hero=16.00,
        gifs=(("render", 13.49, 18.00, "render", 480, 6),),
    ),
)

BY_KEY = {window.key: window for window in WINDOWS}

SCENE_MAP = (
    ("seg1 awake", 0.50, "S0 · 0.50s"),
    ("seg1 awake", 2.00, "S0 · 2.00s"),
    ("seg1 awake", 3.50, "S0 · 3.50s"),
    ("seg1 awake", 4.90, "S0 · 4.90s"),
    ("退场 / 右移", 5.20, "S1 · 5.20s"),
    ("菜单 + 双终端", 5.70, "S2 · 5.70s"),
    ("菜单 + 双终端", 6.50, "S2 · 6.50s"),
    ("菜单 + 双终端", 7.40, "S2 · 7.40s"),
    ("插入 Aether 列", 7.80, "S3 · 7.80s"),
    ("Aether 运行", 9.00, "S4 · 9.00s"),
    ("Aether 运行", 10.50, "S4 · 10.50s"),
    ("Aether 运行", 12.40, "S4 · 12.40s"),
    ("回左 / 换场", 13.30, "S5 · 13.30s"),
    ("终局三列", 14.50, "S6 · 14.50s"),
    ("终局三列", 16.50, "S6 · 16.50s"),
    ("终局三列", 19.00, "S6 · 19.00s"),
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
    """Escape text for ImageMagick caption:/label:."""
    return text.replace("%", "%%")


def even(value):
    return value - value % 2


def out_rect(x, y, w, h):
    """Scene px -> output px, even-aligned for yuv420p crops."""
    return (
        even(round(x * OUT_W / SCENE_W)),
        even(round(y * OUT_H / SCENE_H)),
        even(round(w * OUT_W / SCENE_W)),
        even(round(h * OUT_H / SCENE_H)),
    )


def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def char_x(t):
    """The character window's scene x at full-master time t."""
    if t < CHAR_MOVE_RIGHT[0]:
        return CHAR_X_LEFT
    if t < CHAR_MOVE_RIGHT[1]:
        u = (t - CHAR_MOVE_RIGHT[0]) / (CHAR_MOVE_RIGHT[1] - CHAR_MOVE_RIGHT[0])
        return CHAR_X_LEFT + (CHAR_X_RIGHT - CHAR_X_LEFT) * smoothstep(u)
    if t < CHAR_MOVE_BACK[0]:
        return CHAR_X_RIGHT
    if t < CHAR_MOVE_BACK[1]:
        u = (t - CHAR_MOVE_BACK[0]) / (CHAR_MOVE_BACK[1] - CHAR_MOVE_BACK[0])
        return CHAR_X_RIGHT + (CHAR_X_LEFT - CHAR_X_RIGHT) * smoothstep(u)
    return CHAR_X_LEFT


def crop_for(window, t):
    """Return (scene_x, scene_y, scene_w, scene_h) for one timestamp."""
    if window.crop == "full":
        return None
    if window.crop == "char":
        x = char_x(t)
        # During a slide, include a 40 px margin on each side; the actual
        # window is 640 wide. Outside a slide the crop is exactly the window.
        moving = (CHAR_MOVE_RIGHT[0] <= t < CHAR_MOVE_RIGHT[1]) or (
            CHAR_MOVE_BACK[0] <= t < CHAR_MOVE_BACK[1]
        )
        if moving:
            x = max(0, x - 40)
            return (x, 12, 720, 1080)
        return (x, 12, 640, 1080)
    return window.rect


def extract_frame(t, rect, out, width=None):
    """Extract one frame, optionally cropped and scaled to width."""
    out.parent.mkdir(parents=True, exist_ok=True)
    filters = []
    if rect is not None:
        x, y, w, h = out_rect(*rect)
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
    lines = [
        caption(width, 50, window.number + " · " + window.title, 32, MAUVE),
        caption(width, 30, window.subtitle, 18, SUBTEXT),
        caption(width, 30, window.note, 18, TEXT),
    ]
    return lines


def footer(width):
    return caption(
        width, 26,
        "源 shot1-full-1080p-bgm.mp4 · 裁自 1920×1080 成片 · 时间=成片秒 · "
        "生成 tools/shot1/make_window_review.py",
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
    head = header(width, window)
    foot = footer(width)
    out = out_dir / ("%s-%s.png" % (window.number, window.key))
    append_images([*head, body, foot], out)
    for path in head + [foot]:
        path.unlink(missing_ok=True)
    return out


def build_hero(window, out_dir):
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
        "montage", *map(str, tiles), "-tile", "5x", "-geometry", "380x520+9+9",
        "-background", BG, str(body),
    ])
    width = int(run(["magick", "identify", "-format", "%w", str(body)], capture=True).stdout)
    head = [
        caption(width, 48, "SHOT 1 v0.0.1 · 窗口总览 / WINDOW BOARD", 30, LAVENDER),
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
        caption(width, 48, "SHOT 1 v0.0.1 · 七个状态 / SCENE MAP", 30, LAVENDER),
        caption(width, 26,
                "4 个时间段 × 4 个时刻 · 全帧 1920×1080 → 480×270 · "
                "S0 seg1 / S1 退场 / S2 菜单 / S3 插入 / S4 Aether / S5 换场 / S6 终局",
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
        return crop_for(BY_KEY["char-seg2"], t)
    return BY_KEY[kind].rect


def build_gif(name, start, end, kind, width, fps, out_dir):
    rect = gif_rect(kind, start)
    filters = []
    if rect is not None:
        x, y, w, h = out_rect(*rect)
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
    temp_dir = Path(tempfile.mkdtemp(prefix="shot1-review-"))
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
                ["magick", "identify", "-format", "%wx%h", str(path)],
                capture=True,
            ).stdout.strip().splitlines()[0]
            artifacts.append({
                "path": str(path.relative_to(out)),
                "bytes": size,
                "dimensions": dimensions,
            })
        manifest = {
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "generator": "tools/shot1/make_window_review.py",
            "video": str(VIDEO),
            "video_sha256": sha256(VIDEO),
            "scene": {"width": SCENE_W, "height": SCENE_H,
                      "out_width": OUT_W, "out_height": OUT_H},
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
