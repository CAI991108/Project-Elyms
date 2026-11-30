#!/usr/bin/env python3
"""Upright phone layouts for 01-char-seg1 (A / PIXEL look).

The first A candidate used the reference screenshot's perspective as-is, so
the phone and its glass stayed tilted inside the 640x1080 character pane.
This script repaints the phone face upright and gives three compositions:

    U1  FULL BODY    body fills the window; screen 126x177; camera + heart gem
    U2  FULL SCREEN  screen fills the window; thin frame; camera notch + home bar
    U3  INSET BODY   8 px margin; whole phone visible on a dark backdrop

All three use the same axis-aligned dial UI (316651, six BGM blips) and the
same 160x270 -> 640x1080 pixel grid (4x nearest).  They are stills, not
videos: pick a layout, then the A animation is re-rendered in that layout.

Usage:
    python3 tools/shot1/seg1-phone-upright.py --layout all
    python3 tools/shot1/seg1-phone-upright.py --layout 1 --time 3.3
    python3 tools/shot1/seg1-phone-upright.py --layout all --out /tmp/upright

Outputs (local):
    work/shot1/phone-dial/upright/upright-U{1,2,3}.png
    work/shot1/phone-dial/upright/upright-board.png
    work/shot1/phone-dial/upright/upright-glass-preview.png
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from phone_common import (  # noqa: E402
    CALLING, CONNECTED, DIAL, FPS, KEY_FRAME, SCREEN_QUAD, W, H,
    draw_text, ensure_assets, homography, mix, rgb_split,
)

OUT = ROOT / "work/shot1/phone-dial/upright"
F_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
F_MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
KEY_ORDER = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#")

LAYOUTS = {
    "1": {"label": "U1 / 满幅机身", "note": "机身铺满 / 屏 126×177 / 摄像头 + 心形 home"},
    "2": {"label": "U2 / 满幅屏幕", "note": "屏幕铺满 / 窄边框 / 摄像头刘海 + home 条"},
    "3": {"label": "U3 / 留边机体", "note": "8 px 留边 / 整机可见 / 对照版"},
}

# Rectangles in the 160x270 logical canvas: (x0, y0, x1, y1).
BODY = {"1": (0, 0, 159, 269), "2": (0, 0, 159, 269), "3": (8, 8, 151, 261)}
SCREEN = {"1": (17, 47, 142, 223), "2": (8, 24, 151, 249), "3": (25, 50, 134, 213)}
CAMERA_Y = {"1": 30, "2": 12, "3": 30}
GEM_Y = {"1": 246, "2": 260, "3": 246}

_WALL = None
_FONTS = {}


def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


def build_wallpaper(plate):
    """Rectified screen content, cropped to remove the old bezel edges."""
    target = [(0, 0), (124, 0), (124, 176), (0, 176)]
    h = homography(target, SCREEN_QUAD)
    h = h / h[2, 2]
    raw = plate.transform(
        (124, 176), Image.PERSPECTIVE, tuple(h.flatten()[:8].tolist()),
        resample=Image.BICUBIC, fillcolor=(10, 8, 24),
    )
    return raw.crop((12, 2, 122, 162)).resize((124, 176), Image.LANCZOS)


def typed_count(frame):
    return sum(1 for kf in KEY_FRAME if frame >= kf)


def active_key(frame):
    for i, kf in enumerate(KEY_FRAME):
        if kf - 2 <= frame < kf + 6:
            return i
    return None


def pressed(frame, ch):
    i = active_key(frame)
    return (
        i is not None
        and ch == DIAL[i][0]
        and KEY_FRAME[i] <= frame < KEY_FRAME[i] + 6
    )


def draw_ui(w, h, t, frame):
    big = h >= 210
    small = h < 170
    ui = Image.new("RGBA", (w, h), (11, 8, 28, 186))
    d = ImageDraw.Draw(ui)
    d.rectangle([0, 0, w - 1, h - 1], outline=(74, 112, 196, 255))
    d.rectangle([1, 1, w - 2, h - 2], outline=(28, 24, 56, 255))
    draw_text(ui, (6, 6), "ELYMS//LINK", (150, 225, 255, 255), 1, 1)
    for i in range(4):
        hh = 2 + i
        d.rectangle(
            [w - 16 + i * 3, 11 - hh, w - 15 + i * 3, 11],
            fill=(120, 220, 255, 255) if i < 3 else (48, 44, 80, 255),
        )
    if big:
        box, dig_y, scale, step = (4, 15, w - 5, 54), 19, 3, 18
    elif small:
        box, dig_y, scale, step = (4, 15, w - 5, 39), 20, 2, 12
    else:
        box, dig_y, scale, step = (4, 16, w - 5, 43), 21, 2, 13
    d.rectangle(box, fill=(6, 5, 15, 255), outline=(70, 100, 180, 255))
    n = typed_count(frame)
    x0 = (w - (6 * step - 2)) // 2
    for i in range(6):
        x = x0 + i * step
        if i < n:
            col = (255, 240, 255, 255) if i == n - 1 else (245, 194, 231, 255)
            draw_text(ui, (x, dig_y), DIAL[i][0], col, scale, 1)
        else:
            draw_text(ui, (x, dig_y), "_", (30, 28, 52, 255), scale, 1)
    if t >= CONNECTED:
        status, col = "CONNECTED", (166, 227, 161, 255)
    elif t >= CALLING:
        status, col = "CALLING", (249, 226, 175, 255)
    else:
        status, col = "DIAL TONE", (137, 220, 235, 255)
    sy = 58 if big else (43 if small else 47)
    draw_text(ui, (4, sy), status, col, 1, 1)
    draw_text(ui, (w - 22, sy), "%d/6" % n, (166, 173, 200, 255), 1, 1)
    if big:
        gap, kw, kh, y0 = 5, 40, 30, 68
    elif small:
        gap, kw, kh, y0 = 3, 30, 19, 54
    else:
        gap, kw, kh, y0 = 4, 34, 22, 58
    margin = (w - (3 * kw + 2 * gap)) // 2
    for idx, ch in enumerate(KEY_ORDER):
        c, r = idx % 3, idx // 3
        x = margin + c * (kw + gap)
        y = y0 + r * (kh + gap)
        fill = (28, 24, 56, 255)
        border = (70, 100, 180, 255)
        fg = (190, 215, 255, 255)
        i = active_key(frame)
        if i is not None and ch == DIAL[i][0] and KEY_FRAME[i] - 2 <= frame < KEY_FRAME[i]:
            border = (150, 190, 255, 255)
        if pressed(frame, ch):
            fill = (245, 230, 255, 255)
            border = (255, 255, 255, 255)
            fg = (30, 20, 50, 255)
        d.rectangle([x, y, x + kw, y + kh], fill=fill, outline=border)
        draw_text(ui, (x + (kw - 10) // 2, y + (kh - 14) // 2), ch, fg, 2, 1)
    fy = y0 + 4 * (kh + gap) + 2
    d.rectangle([0, fy - 2, w - 1, h - 1], fill=(8, 6, 20, 235))
    d.line([(0, fy - 2), (w - 1, fy - 2)], fill=(70, 100, 180, 255))
    for i in range(w - 14):
        hh = int(1 + 3 * (0.5 + 0.5 * math.sin(i * 0.7 + t * 9.0)))
        d.line([(7 + i, fy + 8 - hh), (7 + i, fy + 8 + hh)], fill=(120, 200, 255, 140))
    return ui


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return m


def body_gradient(size):
    im = Image.new("RGB", size)
    d = ImageDraw.Draw(im)
    for y in range(size[1]):
        u = y / (size[1] - 1)
        if u < 0.06:
            c = mix((240, 238, 252), (216, 214, 236), u / 0.06)
        elif u < 0.72:
            c = mix((216, 214, 236), (174, 172, 202), (u - 0.06) / 0.66)
        else:
            c = mix((174, 172, 202), (132, 130, 160), (u - 0.72) / 0.28)
        d.line([(0, y), (size[0] - 1, y)], fill=c)
    return im


def flower(d, cx, cy, color, r=3):
    for i in range(5):
        ang = math.radians(90 + i * 72)
        px, py = cx + math.cos(ang) * r, cy + math.sin(ang) * r
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=color)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=(230, 245, 255, 255))


def heart_gem(d, cx, cy, fill, light, outline):
    pts = [(cx, cy + 11), (cx - 12, cy), (cx - 12, cy - 5), (cx - 7, cy - 9),
           (cx, cy - 4), (cx + 7, cy - 9), (cx + 12, cy - 5), (cx + 12, cy)]
    d.polygon(pts, fill=fill, outline=outline)
    d.polygon([(cx, cy + 11), (cx - 12, cy), (cx - 6, cy - 2), (cx, cy + 2)], fill=light)
    d.line([(cx - 7, cy - 9), (cx, cy - 4)], fill=(245, 230, 255, 255), width=1)
    d.line([(cx + 7, cy - 9), (cx, cy - 4)], fill=(245, 230, 255, 255), width=1)


def draw_phone(layout, t, frame, transparent=False, screen_image=None):
    profile = BODY[layout]
    screen = SCREEN[layout]
    cam_y = CAMERA_Y[layout]
    gem_y = GEM_Y[layout]
    im = Image.new("RGBA", (160, 270), (0, 0, 0, 0) if transparent else (6, 8, 16, 255))
    if layout == "3" and not transparent:
        y, x = np.mgrid[0:270, 0:160]
        r = np.sqrt(((x - 80) / 100) ** 2 + ((y - 135) / 190) ** 2)
        g = np.clip(1 - r * 1.1, 0, 1) ** 2
        a = np.asarray(im).astype(np.float32)
        a[..., 0] += g * 24
        a[..., 1] += g * 20
        a[..., 2] += g * 64
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = profile
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    if layout == "3":
        sh = Image.new("RGBA", (160, 270), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x0 + 3, y0 + 7, x1 + 3, y1 + 7], radius=22, fill=(0, 0, 0, 130))
        sh = sh.filter(ImageFilter.GaussianBlur(3))
        im.alpha_composite(sh)
        d = ImageDraw.Draw(im)
    grad = body_gradient((bw, bh)).convert("RGBA")
    mask = rounded_mask((bw, bh), 22)
    body = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    body.paste(grad, (0, 0), mask)
    im.alpha_composite(body, (x0, y0))
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, outline=(30, 28, 46, 255), width=2)
    d.rounded_rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], radius=19, outline=(238, 236, 250, 180), width=1)
    d.line([(x0 + 9, y0 + 24), (x0 + 9, y1 - 24)], fill=(250, 250, 255, 120))
    d.line([(x1 - 9, y0 + 24), (x1 - 9, y1 - 24)], fill=(90, 88, 120, 110))
    d.line([(x0 + 22, y0 + 5), (x1 - 22, y0 + 5)], fill=(255, 255, 255, 90))
    sx0, sy0, sx1, sy1 = screen
    d.rounded_rectangle([sx0 - 6, sy0 - 6, sx1 + 6, sy1 + 6], radius=15, fill=(196, 194, 224, 255), outline=(90, 88, 120, 255), width=1)
    d.rounded_rectangle([sx0 - 5, sy0 - 5, sx1 + 5, sy1 + 5], radius=14, fill=(36, 34, 56, 255), outline=(16, 14, 30, 255), width=2)
    d.rounded_rectangle([sx0 - 3, sy0 - 3, sx1 + 3, sy1 + 3], radius=11, outline=(60, 110, 190, 255), width=1)
    sw, sh = sx1 - sx0 + 1, sy1 - sy0 + 1
    wall = _WALL.resize((sw, sh), Image.LANCZOS)
    wall = Image.eval(wall, lambda v: int(v * 0.98)).convert("RGBA")
    sm = rounded_mask((sw, sh), 8)
    screen_im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    screen_im.paste(wall, (0, 0), sm)
    im.alpha_composite(screen_im, (sx0, sy0))
    ui = draw_ui(sw, sh, t, frame).convert("RGBA")
    ui.putalpha(Image.composite(ui.getchannel("A"), Image.new("L", (sw, sh), 0), sm))
    im.alpha_composite(ui, (sx0, sy0))
    if screen_image is not None:
        im.alpha_composite(screen_image.convert("RGBA").resize((sw, sh), Image.NEAREST), (sx0, sy0))
    d.rounded_rectangle([sx0 - 4, sy0 - 4, sx1 + 4, sy1 + 4], radius=12, outline=(70, 110, 180, 180), width=1)
    cx = 80
    d.ellipse([cx - 17, cam_y - 11, cx + 17, cam_y + 11], fill=(40, 38, 60, 255), outline=(22, 20, 36, 255), width=2)
    d.ellipse([cx - 13, cam_y - 8, cx + 13, cam_y + 8], fill=(30, 60, 110, 255), outline=(210, 208, 230, 255), width=1)
    d.ellipse([cx - 9, cam_y - 5, cx + 9, cam_y + 5], fill=(50, 130, 210, 255))
    d.ellipse([cx - 5, cam_y - 3, cx + 5, cam_y + 3], fill=(120, 220, 255, 255))
    d.ellipse([cx - 2, cam_y - 1, cx + 2, cam_y + 1], fill=(240, 250, 255, 255))
    if layout != "2":
        flower(d, 38, 28, (70, 120, 190, 255), 3)
        flower(d, 122, 28, (70, 120, 190, 255), 3)
        for ccx, ccy, s in ((20, 45, 1), (140, 45, -1), (20, 225, 1), (140, 225, -1)):
            d.arc([ccx - 9, ccy - 9, ccx + 9, ccy + 9],
                  start=20 if s > 0 else 200, end=160 if s > 0 else 340,
                  fill=(90, 150, 220, 255), width=3)
    for px, py in ((3, 90), (153, 90), (3, 175), (153, 175)):
        d.rounded_rectangle([px, py, px + 4, py + 14], radius=2, fill=(80, 150, 220, 255), outline=(40, 80, 140, 255))
    d.ellipse([64, gem_y - 12, 96, gem_y + 12], fill=(40, 38, 60, 255), outline=(210, 208, 230, 255), width=2)
    heart_gem(d, 80, gem_y, (150, 100, 210, 255), (205, 160, 240, 255), (70, 40, 120, 255))
    if layout != "2":
        d.polygon([(52, gem_y - 2), (58, gem_y - 8), (64, gem_y - 2), (58, gem_y + 4)],
                  fill=(180, 130, 230, 255), outline=(70, 40, 120, 255))
    for bx, by, dx, dy in ((sx0 - 9, sy0 - 9, 1, 1), (sx1 + 9, sy0 - 9, -1, 1),
                           (sx0 - 9, sy1 + 9, 1, -1), (sx1 + 9, sy1 + 9, -1, -1)):
        d.line([(bx, by), (bx + dx * 10, by)], fill=(90, 150, 220, 220), width=2)
        d.line([(bx, by), (bx, by + dy * 10)], fill=(90, 150, 220, 220), width=2)
    return im.convert("RGB") if not transparent else im


def finalize(im):
    im = im.resize((W, H), Image.NEAREST)
    a = np.asarray(im).astype(np.float32)
    for y in range(0, H, 4):
        a[y:y + 1] *= 0.90
    return rgb_split(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 1, 0)


BOARD_NOTES = {
    "1": "机身铺满 · 屏 126×177 · 摄像头 + 心形 home",
    "2": "屏幕铺满 · 窄边框 · 摄像头刘海 + home 条",
    "3": "8 px 留边 · 整机可见 · 对照版",
}


def make_board(paths, out_dir):
    tw, th = 420, 709
    gap, head, label, note = 10, 100, 30, 24
    width = gap + 3 * (tw + gap)
    height = head + label + note + th + gap + 30
    im = Image.new("RGB", (width, height), (11, 11, 18))
    d = ImageDraw.Draw(im)
    title = font(F_CJK, 30)
    small = font(F_MONO, 16)
    label_f = font(F_CJK, 20)
    note_f = font(F_CJK, 14)
    d.text((gap + 4, 12), "SHOT 1 / 01-CHAR-SEG1 — UPRIGHT PHONE LAYOUTS", font=title, fill=(203, 166, 247))
    d.text((gap + 6, 54),
           "A / PIXEL · axis-aligned screen · 640×1080 · 3.30 s / 316651 / CALLING",
           font=small, fill=(166, 173, 200))
    y = head
    for i, layout in enumerate(("1", "2", "3")):
        meta = LAYOUTS[layout]
        x = gap + i * (tw + gap)
        d.text((x + 2, y), meta["label"], font=label_f, fill=(203, 166, 247))
        d.text((x + 2, y + label - 2), BOARD_NOTES[layout], font=note_f, fill=(166, 173, 200))
        tile = Image.open(paths[layout]).convert("RGB").resize((tw, th), Image.LANCZOS)
        ty = y + label + note
        im.paste(tile, (x, ty))
        d.rectangle([x, ty, x + tw - 1, ty + th - 1], outline=(49, 50, 68))
    d.text((gap + 4, height - 24),
           "generated by tools/shot1/seg1-phone-upright.py  ·  stills for layout choice, not a base re-record",
           font=small, fill=(108, 112, 134))
    path = out_dir / "upright-board.png"
    im.save(path)
    return path


def make_glass(paths, out_dir):
    bg_path = out_dir / "_glass-bg.png"
    master = ROOT / "work/shot1/renders/shot1-full-1080p-bgm.mp4"
    if master.exists():
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", "6.0", "-i", str(master),
             "-vf", "crop=614:1036:18:10,scale=%d:%d,gblur=sigma=14,"
                    "eq=brightness=-0.08:saturation=1.1" % (W, H),
             "-frames:v", "1", str(bg_path)], check=True,
        )
        bg = Image.open(bg_path).convert("RGB")
    else:
        bg = Image.new("RGB", (W, H), (10, 14, 30))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=18, fill=255)
    glass_mask = mask.point(lambda v: int(v * 0.65))
    out = Image.new("RGB", (3 * 480 + 4 * 12, 810 + 64), (11, 11, 18))
    d = ImageDraw.Draw(out)
    f = font(F_CJK, 18)
    for i, layout in enumerate(("1", "2", "3")):
        im = Image.open(paths[layout]).convert("RGB")
        panel = Image.composite(im, bg, glass_mask).resize((480, 810), Image.LANCZOS)
        x = 12 + i * (480 + 12)
        out.paste(panel, (x, 44))
        d.text((x, 14), "%s  glass .65" % LAYOUTS[layout]["label"], font=f, fill=(205, 214, 244))
        d.rounded_rectangle([x, 44, x + 479, 44 + 809], radius=16, outline=(49, 50, 68), width=1)
    path = out_dir / "upright-glass-preview.png"
    out.save(path)
    bg_path.unlink(missing_ok=True)
    return path


def main(argv=None):
    global _WALL
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--layout", default="all", choices=("1", "2", "3", "all"))
    ap.add_argument("--time", type=float, default=3.30)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    out_dir = args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    assets = ensure_assets(verbose=not args.quiet)
    _WALL = build_wallpaper(assets["plate"])
    frame = min(147, int(round(args.time * FPS)))
    layouts = ("1", "2", "3") if args.layout == "all" else (args.layout,)
    paths = {}
    for layout in layouts:
        im = finalize(draw_phone(layout, args.time, frame))
        path = out_dir / ("upright-U%s.png" % layout)
        im.save(path)
        paths[layout] = path
        if not args.quiet:
            print(path)
    if set(paths) == {"1", "2", "3"}:
        print(make_board(paths, out_dir))
        print(make_glass(paths, out_dir))
    return paths


if __name__ == "__main__":
    main()
