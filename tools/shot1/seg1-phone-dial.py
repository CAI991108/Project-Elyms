#!/usr/bin/env python3
"""Shot 1 / 01-char-seg1 — phone-dial study, three candidate looks.

The BGM opens with six dial blips (1.584 / 1.854 / 2.146 / 2.560 / 2.888 /
3.252 s).  This script replaces the 0.00-4.94 s character pane with a phone
dialling 316651 to those blips, then hands the pane back to the existing
pose-04-idle character at 4.90 s so the 4.94 s cut into seg2 still works.

Three looks share the same timing and phone asset:

    A  PIXEL       solid pixel repaint of the reference, purple city glass,
                   8-bit keypad, scanline/block glitches.
    B  PRISM       cyan/violet hologram, thin HUD, signal ring, prism fringes.
    C  DIALUP      Catppuccin terminal poster (Bayer dither), TUI dialler,
                   DTMF log, heavy scanline/glitch.

Everything is derived from the reference screenshot in
``assets/shot1/refs/phone-reference-2026-11-21.webp`` and the existing
``shot1-char-v2`` bundle.  Cached assets are in ``work/shot1/phone-dial``.

Usage:
    python3 tools/shot1/seg1-phone-dial.py --variant all
    python3 tools/shot1/seg1-phone-dial.py --variant a --still 2.6
    python3 tools/shot1/seg1-phone-dial.py --variant all --no-reveal
    python3 tools/shot1/seg1-phone-dial.py --variant all --rebuild

Outputs (local):
    work/shot1/phone-dial/renders/phone-{A,B,C}-*-640x1080-30fps-{silent,bgm}.mp4
    work/shot1/phone-dial/renders/phone-dial-3up-compare.mp4
    work/shot1/phone-dial/stills/{variant}-*.png
    work/shot1/phone-dial/contact/phone-dial-board.png
"""

from __future__ import annotations

import argparse
import hashlib
import json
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
    AWAKE, CALLING, CONNECTED, DIAL, DIAL_END, DURATION, FPS, FRAMES,
    KEY_FRAME, REVEAL, SCREEN_QUAD, W, H,
    block_mask, clamp, darken_screen, draw_text, ensure_assets, hash01,
    polygon_mask, rgb_split, row_glitch, scan_mask, scanlines, smoothstep,
    vignette, warp_to_screen,
)

OUT = ROOT / "work/shot1/phone-dial"
RENDERS = OUT / "renders"
STILLS = OUT / "stills"
CONTACT = OUT / "contact"
BGM_DIR = ROOT / "assets/audio"
F_MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
F_BOLD = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf"
F_MONO_L = "/usr/share/fonts/noto/NotoSansMono-Light.ttf"
F_LIGHT = "/usr/share/fonts/noto-cjk/NotoSansCJK-Light.ttc"
F_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"

VARIANTS = {
    "a": {"slug": "phone-A-pixel", "name": "A / PIXEL", "cn": "像素机体"},
    "b": {"slug": "phone-B-prism", "name": "B / PRISM", "cn": "棱镜全息"},
    "c": {"slug": "phone-C-dialup", "name": "C / DIALUP", "cn": "终端拨号"},
}
STILL_TIMES = (0.55, 1.00, 1.60, 2.15, 2.60, 3.30, 4.10, 4.80)
KEY_ORDER = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#")

_FONT_CACHE: dict = {}


def font(path, size):
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def typed_count(frame: int) -> int:
    return sum(1 for kf in KEY_FRAME if frame >= kf)


def active_key(frame: int):
    for i, kf in enumerate(KEY_FRAME):
        if kf - 2 <= frame < kf + 6:
            return i
    return None


def pressed(frame: int, digit: str) -> bool:
    i = active_key(frame)
    return (
        i is not None
        and digit == DIAL[i][0]
        and KEY_FRAME[i] <= frame < KEY_FRAME[i] + 6
    )


def approaching(frame: int, digit: str) -> bool:
    i = active_key(frame)
    return (
        i is not None
        and digit == DIAL[i][0]
        and KEY_FRAME[i] - 2 <= frame < KEY_FRAME[i]
    )


def key_pulse(frame: int) -> float:
    i = active_key(frame)
    if i is None:
        return 0.0
    return max(0.0, 1.0 - abs(frame - KEY_FRAME[i]) / 8.0)


def spaced(d, xy, text, f, fill, sp=2):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + sp


# --------------------------------------------------------------------------- #
# A / PIXEL
# --------------------------------------------------------------------------- #

def precompute_a(assets):
    base = assets["pixel"].copy()
    a = np.asarray(base).astype(np.float32)
    lum = a.mean(axis=2)
    bgm = np.clip((0.34 - lum) / 0.34, 0, 1)[..., None]
    a = a * (1 - 0.55 * bgm) + np.array([6, 8, 22], dtype=np.float32) * (0.55 * bgm)
    base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    base = vignette(base, 0.35)
    base = darken_screen(base, (8, 6, 20), 0.80)
    return base.convert("RGBA")


def draw_ui_a(t, frame):
    ui = Image.new("RGBA", (85, 118), (0, 0, 0, 0))
    d = ImageDraw.Draw(ui)
    d.rectangle([0, 0, 84, 117], fill=(12, 9, 30, 206), outline=(74, 112, 196, 255))
    d.rectangle([1, 1, 83, 116], outline=(28, 24, 56, 255))
    draw_text(ui, (3, 3), "ELYMS//LINK", (150, 225, 255, 255), 1, 1)
    for i in range(4):
        h = 2 + i
        d.rectangle(
            [76 + i * 2, 8 - h, 77 + i * 2, 8],
            fill=(120, 220, 255, 255) if i < 3 else (48, 44, 80, 255),
        )
    d.rectangle([4, 12, 80, 31], fill=(6, 5, 15, 255), outline=(70, 100, 180, 255))
    n = typed_count(frame)
    for i in range(6):
        x = 6 + i * 12
        if i < n:
            col = (255, 240, 255, 255) if i == n - 1 else (245, 194, 231, 255)
            draw_text(ui, (x, 16), DIAL[i][0], col, 2, 1)
        else:
            draw_text(ui, (x, 16), "_", (30, 28, 52, 255), 2, 1)
    if t >= CONNECTED:
        status, col = "CONNECTED", (166, 227, 161, 255)
    elif t >= CALLING:
        status, col = "CALLING", (249, 226, 175, 255)
    else:
        status, col = "DIAL TONE", (137, 220, 235, 255)
    draw_text(ui, (4, 34), status, col, 1, 1)
    draw_text(ui, (64, 34), "%d/6" % n, (166, 173, 200, 255), 1, 1)
    for idx, ch in enumerate(KEY_ORDER):
        cx, cy = idx % 3, idx // 3
        x = 12 + cx * 21
        y = 42 + cy * 15
        fill = (28, 24, 56, 255)
        border = (70, 100, 180, 255)
        fg = (190, 215, 255, 255)
        if approaching(frame, ch):
            border = (150, 190, 255, 255)
        if pressed(frame, ch):
            fill = (245, 230, 255, 255)
            border = (255, 255, 255, 255)
            fg = (30, 20, 50, 255)
        d.rectangle([x, y, x + 19, y + 14], fill=fill, outline=border)
        draw_text(ui, (x + 7, y + 3), ch, fg, 1, 1)
        d.point(
            [(x + 1, y + 1), (x + 18, y + 1), (x + 1, y + 13), (x + 18, y + 13)],
            fill=(90, 160, 230, 255),
        )
    d.rectangle([0, 103, 84, 117], fill=(8, 6, 20, 238))
    d.line([(0, 103), (84, 103)], fill=(70, 100, 180, 255))
    for i in range(52):
        h = int(1 + 3 * (0.5 + 0.5 * math.sin(i * 0.7 + t * 9.0)))
        d.line([(16 + i, 110 - h), (16 + i, 110 + h)], fill=(120, 200, 255, 140))
    return ui


def make_bg_a(t):
    bg = Image.new("RGBA", (W, H), (7, 8, 18, 255))
    y, x = np.mgrid[0:H, 0:W]
    cx, cy = W / 2, H * 0.46
    r = np.sqrt(((x - cx) / W) ** 2 + ((y - cy) / H) ** 2)
    glow = np.clip(1 - r * 2.6, 0, 1) ** 2
    a = np.asarray(bg).astype(np.float32)
    a[..., :3] += glow[..., None] * np.array([38, 30, 92], dtype=np.float32)
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(bg)
    for i in range(90):
        sx = int(hash01(91, i) * W)
        sy = int(hash01(92, i) * H)
        c = 90 + int(hash01(93, i) * 80)
        d.point((sx, sy), fill=(c, c // 2, c))
    return bg


def render_a(t, frame, assets, base, reveal=True):
    base = base.copy()
    ui = draw_ui_a(t, frame)
    base.alpha_composite(warp_to_screen(ui.resize((340, 472), Image.NEAREST), resample=Image.NEAREST))
    glare = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glare)
    gd.polygon([(150, 330), (470, 250), (475, 300), (160, 390)], fill=(200, 230, 255, 16))
    m = polygon_mask((W, H), SCREEN_QUAD, feather=4)
    glare.putalpha(Image.composite(glare.getchannel("A"), Image.new("L", (W, H), 0), m))
    base.alpha_composite(glare)
    base = scanlines(base.convert("RGB"), 4, 0.08).convert("RGBA")
    # print the shell bottom-to-top
    u = clamp(t / 0.90)
    mask = scan_mask((W, H), u, (16, 24), seed=11, jitter=0.04)
    layer = base.copy()
    layer.putalpha(mask)
    bg = make_bg_a(t).convert("RGBA")
    if t < 1.05:
        d = ImageDraw.Draw(bg)
        draw_text(bg, (18, 22), "ELYMS//BOOT", (130, 210, 255, 255), 1, 1)
        draw_text(bg, (18, 34), "LINK  %3.2f" % t, (245, 194, 231, 255), 1, 1)
        prog = int(110 * clamp(t / 0.90))
        d.rectangle([18, 48, 128, 52], outline=(70, 110, 190, 255))
        d.rectangle([19, 49, 18 + max(1, prog), 51], fill=(120, 200, 255, 255))
        if int(t * 12) % 2 == 0:
            d.rectangle([18 + prog + 3, 48, 20 + prog + 3, 52], fill=(245, 194, 231, 255))
    bg.alpha_composite(layer)
    out = bg
    if t < 0.95:
        yy = int(H * (1.0 - u))
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rectangle([0, max(0, yy - 2), W, min(H, yy + 2)], fill=(150, 225, 255, 150))
        gl = gl.filter(ImageFilter.GaussianBlur(3))
        out.alpha_composite(gl)
    out = out.convert("RGB")
    ak = active_key(frame)
    if ak is not None and KEY_FRAME[ak] <= frame <= KEY_FRAME[ak] + 1:
        out = rgb_split(out, 3, 0)
    if frame % 37 in (0, 1, 2):
        out = row_glitch(out, frame, 2, 6, 0, H)
    if 141 <= frame <= 143:
        fl = Image.new("RGB", (W, H), (240, 245, 255))
        out = Image.blend(out, fl, 0.55 if frame == 142 else 0.30)
    if reveal and t >= REVEAL[0]:
        out = reveal_char(out, t, assets["char"], (5, 7, 16), (16, 24), 3)
    return out


# --------------------------------------------------------------------------- #
# B / PRISM
# --------------------------------------------------------------------------- #

def precompute_b(assets):
    plate = assets["plate"]
    a = np.asarray(plate).astype(np.float32) / 255.0
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    stops = np.array([0.0, 0.12, 0.28, 0.46, 0.64, 0.80, 0.92, 1.0])
    cols = np.array(
        [[4, 8, 26], [10, 26, 80], [24, 72, 160], [70, 150, 235],
         [150, 220, 255], [225, 245, 255], [255, 235, 250], [255, 225, 245]],
        dtype=np.float32,
    ) / 255.0
    r = np.interp(lum, stops, cols[:, 0])
    g = np.interp(lum, stops, cols[:, 1])
    b = np.interp(lum, stops, cols[:, 2])
    out = np.stack([r, g, b], axis=-1)
    gy, gx = np.gradient(lum)
    edge = np.clip(np.hypot(gx, gy) * 2.2, 0, 1)
    eg = np.asarray(
        Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0))
    ).astype(np.float32) / 255.0
    out[..., 0] += eg * 0.30
    out[..., 1] += eg * 0.72
    out[..., 2] += eg * 1.00
    body = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    body = darken_screen(body, (3, 8, 28), 0.62)
    return body.convert("RGB")


def draw_ui_b(t, frame):
    s = 680
    im = Image.new("RGBA", (s, 940), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, s - 1, 939], fill=(6, 12, 36, 168))
    for x in range(24, s, 34):
        d.line([(x, 24), (x, 916)], fill=(40, 90, 150, 34))
    for y in range(24, 940, 34):
        d.line([(24, y), (s - 24, y)], fill=(40, 90, 150, 30))
    d.rectangle([18, 18, s - 19, 921], outline=(96, 215, 255, 210), width=2)
    for (x, y, sx, sy) in ((18, 18, 1, 1), (s - 19, 18, -1, 1), (18, 921, 1, -1), (s - 19, 921, -1, -1)):
        d.line([(x, y), (x + sx * 46, y)], fill=(220, 250, 255, 230), width=3)
        d.line([(x, y), (x, y + sy * 46)], fill=(220, 250, 255, 230), width=3)
    fm = font(F_MONO_L, 22)
    fs = font(F_MONO_L, 20)
    fl = font(F_LIGHT, 104)
    fk = font(F_LIGHT, 48)
    spaced(d, (42, 38), "ELYMS // PRISM", fm, (190, 240, 255, 235), 2)
    spaced(d, (s - 190, 40), "LINK 01", fs, (245, 194, 231, 220), 2)
    d.line([(42, 78), (s - 42, 78)], fill=(70, 150, 210, 120), width=1)
    mode = "CONNECTED" if t >= CONNECTED else ("CALLING" if t >= CALLING else "DIAL TONE")
    mc = (166, 240, 200, 255) if t >= CONNECTED else ((250, 220, 160, 255) if t >= CALLING else (137, 220, 235, 255))
    spaced(d, (42, 96), mode, fs, mc, 3)
    dot = (137, 220, 235, 255) if int(t * 3) % 2 == 0 else (60, 100, 150, 255)
    d.ellipse([s - 70, 100, s - 58, 112], fill=dot)
    n = typed_count(frame)
    for i in range(6):
        cx = 70 + i * 90 + 45
        if i < n:
            col = (255, 255, 255, 255) if i == n - 1 else (205, 240, 255, 235)
            d.text((cx, 130), DIAL[i][0], font=fl, fill=col, anchor="mt")
        else:
            d.text((cx, 158), "\u00b7", font=fl, fill=(60, 100, 150, 180), anchor="mt")
    cx, cy, rad = 340, 400, 112
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        r1 = rad - (12 if i % 5 == 0 else 7)
        r2 = rad + 2
        col = (180, 240, 255, 150) if i % 5 == 0 else (70, 140, 200, 90)
        d.line(
            [(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1),
             (cx + math.cos(ang) * r2, cy + math.sin(ang) * r2)],
            fill=col, width=2,
        )
    spin = t * 70
    d.arc([cx - rad - 8, cy - rad - 8, cx + rad + 8, cy + rad + 8],
          start=spin, end=spin + 130, fill=(120, 230, 255, 200), width=4)
    d.arc([cx - rad - 18, cy - rad - 18, cx + rad + 18, cy + rad + 18],
          start=-spin * 1.3 + 40, end=-spin * 1.3 + 100, fill=(245, 194, 231, 150), width=2)
    pulse = key_pulse(frame)
    for i in range(56):
        x = cx - 140 + i * 5
        env = math.sin(i * 0.28 + t * 7.5) * 0.5 + 0.5
        amp = 4 + 10 * env + 34 * pulse * max(0.0, 1.0 - abs(i - 28) / 28)
        col = (180, 245, 255, 170) if i % 2 == 0 else (245, 194, 231, 130)
        d.line([(x, cy - amp), (x, cy + amp)], fill=col, width=2)
    keys = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#")
    kw, kh, gx, gy = 150, 72, 12, 10
    x0 = (s - (3 * kw + 2 * gx)) // 2
    y0 = 548
    for idx, ch in enumerate(keys):
        c, r = idx % 3, idx // 3
        x, y = x0 + c * (kw + gx), y0 + r * (kh + gy)
        pr = pressed(frame, ch)
        ap = approaching(frame, ch)
        fill = (10, 26, 58, 190)
        border = (80, 180, 230, 170)
        fg = (210, 245, 255, 240)
        if ap:
            border = (170, 235, 255, 230)
            fill = (16, 40, 80, 210)
        if pr:
            fill = (225, 250, 255, 235)
            border = (255, 255, 255, 255)
            fg = (8, 20, 44, 255)
        d.rounded_rectangle([x, y, x + kw, y + kh], radius=10, fill=fill, outline=border, width=2)
        d.text((x + kw / 2, y + kh / 2 - 2), ch, font=fk, fill=fg, anchor="mm")
        if pr:
            d.rounded_rectangle([x - 4, y - 4, x + kw + 4, y + kh + 4],
                                radius=13, outline=(180, 245, 255, 120), width=2)
    return im


def shards(im, t):
    d = ImageDraw.Draw(im)
    for i in range(14):
        cx = (hash01(5, i) * W + t * 14 * (1 if i % 2 else -1)) % W
        cy = (hash01(6, i) * H + t * 9 * (1 if i % 3 else -1)) % H
        sh = 4 + hash01(7, i) * 14
        col = (120 + int(hash01(8, i) * 120), 210, 255, 50 + int(hash01(9, i) * 60))
        d.polygon([(cx, cy - sh), (cx + sh * 0.6, cy), (cx, cy + sh), (cx - sh * 0.6, cy)], outline=col)
    return im


def render_b(t, frame, assets, base, reveal=True):
    base = base.copy()
    a = np.asarray(base).astype(np.float32) / 255.0
    x = np.arange(W)[None, :]
    bx = W * 0.30 + W * 0.35 * math.sin(t * 0.9 + 0.7)
    beam = np.exp(-((x - bx) ** 2) / (2 * (55 ** 2)))
    a[..., 0] += beam * 0.10
    a[..., 1] += beam * 0.17
    a[..., 2] += beam * 0.22
    a = np.clip(a * 0.78 + np.array([0.0, 0.012, 0.05], dtype=np.float32), 0, 1)
    base = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    ui = draw_ui_b(t, frame)
    base.alpha_composite(warp_to_screen(ui, resample=Image.BICUBIC))
    glare = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glare)
    gd.polygon([(150, 330), (470, 250), (475, 300), (160, 390)], fill=(190, 240, 255, 14))
    m = polygon_mask((W, H), SCREEN_QUAD, feather=4)
    glare.putalpha(Image.composite(glare.getchannel("A"), Image.new("L", (W, H), 0), m))
    base.alpha_composite(glare)
    out = scanlines(base.convert("RGB"), 3, 0.06)
    out = shards(out.convert("RGBA"), t).convert("RGB")
    ak = active_key(frame)
    if ak is not None and KEY_FRAME[ak] <= frame <= KEY_FRAME[ak] + 1:
        out = rgb_split(out, 3, 0)
    u = clamp(t / 0.95)
    mask = scan_mask((W, H), u, (8, 16), seed=21, jitter=0.05, top_down=True)
    layer = out.convert("RGBA")
    layer.putalpha(mask)
    bg = Image.new("RGBA", (W, H), (3, 5, 16, 255))
    bb = ImageDraw.Draw(bg)
    for yy in range(0, H, 6):
        bb.line([(0, yy), (W, yy)], fill=(6, 10, 28, 255))
    bg.alpha_composite(layer)
    out = bg.convert("RGB")
    if t < 0.95:
        yy = int(H * u)
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rectangle([0, yy - 2, W, yy + 2], fill=(160, 240, 255, 170))
        gl = gl.filter(ImageFilter.GaussianBlur(4))
        out = out.convert("RGBA")
        out.alpha_composite(gl)
        out = out.convert("RGB")
    if 141 <= frame <= 143:
        fl = Image.new("RGB", (W, H), (230, 245, 255))
        out = Image.blend(out, fl, 0.65 if frame == 142 else 0.35)
    if reveal and t >= REVEAL[0]:
        out = reveal_char(out, t, assets["char"], (3, 5, 16), (32, 32), 13)
    return out


# --------------------------------------------------------------------------- #
# C / DIALUP
# --------------------------------------------------------------------------- #

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]],
                 dtype=np.float32) / 16.0 - 0.5
FAM_NEUTRAL = [(11, 11, 18), (22, 34, 34), (38, 70, 62), (70, 130, 108), (140, 200, 170), (220, 250, 235)]
FAM_MAUVE = [(11, 11, 18), (30, 20, 42), (60, 40, 86), (110, 70, 160), (190, 140, 230), (245, 215, 255)]
FAM_PEACH = [(11, 11, 18), (38, 24, 14), (90, 50, 26), (160, 90, 45), (235, 150, 90), (255, 220, 180)]


def precompute_c(assets):
    a = np.asarray(assets["plate"]).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = mx - mn
    fam = np.zeros(lum.shape, dtype=np.int8)
    fam[(b > r * 1.08) & (b > g * 1.03) & (sat > 0.22)] = 1
    fam[(r > b * 1.18) & (sat > 0.18)] = 2
    h, w = lum.shape
    tile = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    val = np.clip(lum + tile * 0.055, 0, 1)
    idx = np.clip((val * 5.999).astype(np.int16), 0, 5)
    out = np.zeros_like(a)
    for f, pal in ((0, FAM_NEUTRAL), (1, FAM_MAUVE), (2, FAM_PEACH)):
        m = fam == f
        for k, c in enumerate(pal):
            out[m & (idx == k)] = np.array(c, dtype=np.float32) / 255.0
    out[lum < 0.19] = np.array([11, 11, 18], dtype=np.float32) / 255.0
    gy, gx = np.gradient(lum)
    edge = np.clip(np.hypot(gx, gy) * 2.5, 0, 1)
    eg = np.asarray(
        Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    ).astype(np.float32) / 255.0
    out[..., 0] += eg * 0.08
    out[..., 1] += eg * 0.75
    out[..., 2] += eg * 0.85
    body = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    body = darken_screen(body, (0, 0, 0), 0.92)
    return body.convert("RGB")


def draw_ui_c(t, frame):
    wc, hc = 340, 470
    im = Image.new("RGBA", (wc, hc), (4, 8, 8, 232))
    d = ImageDraw.Draw(im)
    fm = font(F_MONO, 13)
    fmb = font(F_BOLD, 13)
    fnum = font(F_BOLD, 34)
    fkey = font(F_BOLD, 20)
    G = (166, 227, 161, 255)
    T = (148, 226, 213, 255)
    C = (137, 220, 235, 255)
    A = (249, 226, 175, 255)
    O = (108, 112, 134, 255)
    P = (245, 194, 231, 255)
    n = typed_count(frame)
    d.rectangle([4, 4, wc - 5, hc - 5], outline=(60, 120, 100, 255))
    d.text((10, 8), "ELYMS // DIALUP", font=fmb, fill=G)
    d.text((wc - 92, 8), "LINK 01", font=fm, fill=P)
    d.line([(8, 24), (wc - 8, 24)], fill=(40, 80, 70, 255))
    mode = "CONNECTED" if t >= CONNECTED else ("CALLING..." if t >= CALLING else "DIAL TONE")
    d.text((10, 25), mode, font=fmb, fill=(G if t >= CONNECTED else (A if t >= CALLING else C)))
    d.text((wc - 52, 25), "%d/6" % n, font=fm, fill=T)
    d.rectangle([9, 42, wc - 10, 84], outline=(40, 80, 70, 255), fill=(2, 6, 6, 255))
    num = "".join(DIAL[i][0] for i in range(n))
    d.text((16, 44), num, font=fnum, fill=A)
    if int(t * 6) % 2 == 0:
        d.text((20 + len(num) * 21, 44), "_", font=fnum, fill=G)
    kx, ky = 14, 96
    kw, kh, gx, gy = 100, 44, 6, 5
    for idx, ch in enumerate(KEY_ORDER):
        c, r = idx % 3, idx // 3
        x, y = kx + c * (kw + gx), ky + r * (kh + gy)
        pr = pressed(frame, ch)
        ap = approaching(frame, ch)
        fill = (8, 18, 18, 255)
        border = (50, 110, 90, 255)
        fg = G
        if ap:
            border = (120, 220, 170, 255)
            fill = (10, 30, 24, 255)
        if pr:
            fill = (220, 250, 230, 255)
            border = (255, 255, 255, 255)
            fg = (4, 14, 10, 255)
        d.rectangle([x, y, x + kw, y + kh], fill=fill, outline=border, width=1)
        d.text((x + kw // 2, y + kh // 2), ch, font=fkey, fill=fg, anchor="mm")
        if pr:
            d.rectangle([x - 2, y - 2, x + kw + 2, y + kh + 2], outline=(166, 227, 161, 180))
    ly = ky + 4 * (kh + gy) + 6
    d.line([(10, ly - 4), (wc - 10, ly - 4)], fill=(40, 80, 70, 255))
    lines = []
    for i, (ch, tt) in enumerate(DIAL):
        if frame >= KEY_FRAME[i]:
            lines.append("%5.3f  DTMF %s  697/%d" % (tt, ch, 1209 if ch == "1" else 1477))
    for j, line in enumerate(lines[-4:]):
        d.text((12, ly + j * 14), line, font=fm, fill=(T if j < len(lines) - 1 else A))
    if not lines:
        d.text((12, ly), "waiting for dial tone...", font=fm, fill=O)
    wy = hc - 86
    d.line([(10, wy - 4), (wc - 10, wy - 4)], fill=(40, 80, 70, 255))
    pulse = key_pulse(frame)
    for i in range(54):
        x = 14 + i * 6
        env = math.sin(i * 0.35 + t * 8) * 0.5 + 0.5
        h = int(2 + 6 * env + 16 * pulse * max(0, 1 - abs(i - 27) / 27))
        d.line([(x, wy + 14 - h), (x, wy + 14 + h)], fill=(120, 220, 190, 180), width=1)
    d.text((12, hc - 46), "316651  " + ("OK" if n == 6 else ".."), font=fm, fill=(G if n == 6 else O))
    return im


def bg_terminal(frame):
    im = Image.new("RGB", (W, H), (11, 11, 18))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 20):
        d.line([(x, 0), (x, H)], fill=(18, 22, 24))
    for y in range(0, H, 20):
        d.line([(0, y), (W, y)], fill=(18, 22, 24))
    fm = font(F_MONO, 13)
    logs = ["ELYMS BIOS 3.0", "MODEM 316651 READY", "DIAL TONE 350+440 Hz", "ATD316651", "WAIT CARRIER"]
    for i, line in enumerate(logs):
        d.text((18, 18 + i * 18), line, font=fm, fill=(60, 110, 90) if i < 3 else (50, 80, 70))
    return im


def render_c(t, frame, assets, base, reveal=True):
    base = base.copy().convert("RGBA")
    ui = draw_ui_c(t, frame)
    base.alpha_composite(warp_to_screen(ui, resample=Image.BICUBIC))
    out = scanlines(base.convert("RGB"), 3, 0.10)
    u = clamp(t / 0.95)
    mask = block_mask((W, H), u, (32, 32), seed=31)
    layer = out.convert("RGBA")
    layer.putalpha(mask)
    bg = bg_terminal(frame).convert("RGBA")
    bg.alpha_composite(layer)
    out = bg.convert("RGB")
    if t < 0.95:
        out = row_glitch(out, frame, 2, 12, 0, H)
    ak = active_key(frame)
    if ak is not None and KEY_FRAME[ak] <= frame <= KEY_FRAME[ak] + 1:
        out = rgb_split(out, 3, 0)
    if 141 <= frame <= 143:
        fl = Image.new("RGB", (W, H), (220, 255, 235))
        out = Image.blend(out, fl, 0.60 if frame == 142 else 0.30)
    if reveal and t >= REVEAL[0]:
        out = reveal_char(out, t, assets["char"], (7, 10, 10), (32, 32), 17)
    return out


# --------------------------------------------------------------------------- #
# shared reveal
# --------------------------------------------------------------------------- #

def reveal_char(out, t, char, backdrop_rgb, block, seed):
    ur = clamp((t - REVEAL[0]) / (REVEAL[1] - REVEAL[0]))
    backdrop = Image.new("RGBA", (W, H), (*backdrop_rgb, 255))
    bd = ImageDraw.Draw(backdrop)
    for yy in range(0, H, 6):
        bd.line([(0, yy), (W, yy)], fill=(max(0, backdrop_rgb[0] + 2),
                                           max(0, backdrop_rgb[1] + 3),
                                           max(0, backdrop_rgb[2] + 4), 255))
    out = Image.composite(
        backdrop.convert("RGB"), out,
        Image.new("L", (W, H), int(255 * smoothstep(ur * 2))),
    )
    cm = block_mask((W, H), smoothstep(clamp(ur * 1.15)), block, seed=seed)
    ch = char.copy()
    ch.putalpha(Image.composite(ch.getchannel("A"), Image.new("L", (W, H), 0), cm))
    out = out.convert("RGBA")
    out.alpha_composite(ch)
    out = out.convert("RGB")
    if 0 < ur < 1:
        out = rgb_split(out, int(7 * (1 - ur)), 0)
    return out


# --------------------------------------------------------------------------- #
# render / encode
# --------------------------------------------------------------------------- #

RENDERERS = {"a": render_a, "b": render_b, "c": render_c}
PRECOMPUTE = {"a": precompute_a, "b": precompute_b, "c": precompute_c}


def render_frame(variant, frame, assets, pre_img, reveal=True):
    t = frame / FPS
    return RENDERERS[variant](t, frame, assets, pre_img, reveal=reveal)


def encode_variant(variant, assets, pre, args):
    meta = VARIANTS[variant]
    slug = meta["slug"]
    silent = RENDERS / ("%s-%dx%d-%dfps-silent.mp4" % (slug, W, H, FPS))
    bgm_out = RENDERS / ("%s-%dx%d-%dfps-bgm.mp4" % (slug, W, H, FPS))
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
        "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-g", str(FPS), "-movflags", "+faststart",
        str(silent),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for frame in range(FRAMES):
        img = render_frame(variant, frame, assets, pre, reveal=not args.no_reveal)
        proc.stdin.write(img.convert("RGB").tobytes())
        if not args.quiet and frame % 24 == 0:
            print("  %s frame %3d/%d" % (meta["name"], frame, FRAMES), flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed for %s" % slug)
    bgm = sorted(BGM_DIR.glob("*.mp3"))[0]
    mux = [
        "ffmpeg", "-y", "-v", "error", "-i", str(silent),
        "-ss", "0", "-t", "%.4f" % DURATION, "-i", str(bgm),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-t", "%.4f" % DURATION,
        "-movflags", "+faststart",
        str(bgm_out),
    ]
    subprocess.run(mux, check=True)
    return silent, bgm_out


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,width,height,r_frame_rate,nb_frames",
         "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    return json.loads(out.stdout)


def make_stills(variant, assets, pre, times=STILL_TIMES, reveal=True):
    meta = VARIANTS[variant]
    STILLS.mkdir(parents=True, exist_ok=True)
    paths = []
    for tt in times:
        frame = min(FRAMES - 1, int(round(tt * FPS)))
        img = render_frame(variant, frame, assets, pre, reveal=reveal)
        p = STILLS / ("%s-%05.2f.png" % (variant, tt))
        img.save(p)
        paths.append((tt, p))
    return paths


def build_board(still_map):
    times = STILL_TIMES
    tw, th = 240, 405
    gap = 6
    head = 104
    label = 26
    width = gap + len(times) * (tw + gap)
    height = head + len(VARIANTS) * (label + th + gap) + 34
    bg = (11, 11, 18)
    im = Image.new("RGB", (width, height), bg)
    d = ImageDraw.Draw(im)
    title = font(F_CJK, 28)
    small = font(F_MONO, 15)
    label_f = font(F_CJK, 20)
    d.text((gap + 4, 10), "SHOT 1 / 01-CHAR-SEG1 — PHONE DIAL STUDY", font=title, fill=(203, 166, 247))
    d.text((gap + 6, 44),
           "BGM dial blips 1.584 / 1.854 / 2.146 / 2.560 / 2.888 / 3.252 s  →  316651  ·  "
           "640×1080 / 30 fps / 148 f  ·  reference + pose-04 hand-off",
           font=small, fill=(166, 173, 200))
    for j, tt in enumerate(times):
        x = gap + j * (tw + gap)
        d.text((x + 4, head - 24), "%.2fs" % tt, font=small, fill=(137, 220, 235))
    y = head
    for variant in ("a", "b", "c"):
        meta = VARIANTS[variant]
        d.text((gap + 4, y), "%s  %s  ·  %s" % (meta["name"], meta["cn"], meta["slug"]),
               font=label_f, fill=(203, 166, 247))
        y += label
        for j, (tt, path) in enumerate(still_map[variant]):
            tile = Image.open(path).convert("RGB").resize((tw, th), Image.LANCZOS)
            x = gap + j * (tw + gap)
            im.paste(tile, (x, y))
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(49, 50, 68))
        y += th + gap
    d.text((gap + 4, height - 26),
           "generated by tools/shot1/seg1-phone-dial.py  ·  candidates only; no base re-record",
           font=small, fill=(108, 112, 134))
    CONTACT.mkdir(parents=True, exist_ok=True)
    path = CONTACT / "phone-dial-board.png"
    im.save(path)
    return path


def make_glass_preview(still_map, out):
    """65% glass preview: the real char pane is alpha .65 over the desktop.

    Uses the v0.0.1 master at 6.0 s (menu-open, already blurred) as the
    wallpaper plate; falls back to a dark gradient when the master is absent.
    """
    bg_path = CONTACT / "_glass-bg.png"
    master = ROOT / "work/shot1/renders/shot1-full-1080p-bgm.mp4"
    if master.exists():
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", "6.0", "-i", str(master),
             "-vf", "crop=614:1036:18:10,scale=640:1080,gblur=sigma=14,"
                    "eq=brightness=-0.08:saturation=1.1",
             "-frames:v", "1", str(bg_path)],
            check=True,
        )
        bg = Image.open(bg_path).convert("RGB")
    else:
        bg = Image.new("RGB", (W, H), (10, 14, 30))
    base_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(base_mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=18, fill=255)
    glass_mask = base_mask.point(lambda v: int(v * 0.65))
    out_im = Image.new("RGB", (W * 3 + 40, H + 70), (11, 11, 18))
    d = ImageDraw.Draw(out_im)
    f = font(F_MONO, 24)
    for i, variant in enumerate(("a", "b", "c")):
        still = still_map[variant][4][1]  # 2.60 s
        im = Image.open(still).convert("RGB")
        panel = Image.composite(im, bg, glass_mask)
        x = 20 + i * (W + 20)
        out_im.paste(panel, (x, 50))
        d.text((x, 14), "%s  glass .65" % VARIANTS[variant]["name"], font=f, fill=(205, 214, 244))
        d.rounded_rectangle([x, 50, x + W - 1, 50 + H - 1], radius=18, outline=(49, 50, 68), width=1)
    out_im.save(out)
    bg_path.unlink(missing_ok=True)
    return out


def make_compare(bgm_paths, out):
    flt = []
    for i, p in enumerate(bgm_paths):
        flt.append(
            "[%d:v]scale=480:810:flags=lanczos,pad=488:850:4:40:color=0x0B0B12,"
            "drawtext=fontfile=%s:text='%s':x=12:y=11:fontsize=24:fontcolor=0xCDD6F4[v%d]"
            % (i, F_MONO, VARIANTS["abc"[i]]["name"].replace(" ", "\\ "), i)
        )
    flt.append("[v0][v1][v2]hstack=inputs=3[v]")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in bgm_paths:
        cmd += ["-i", str(p)]
    cmd += [
        "-filter_complex", ";".join(flt), "-map", "[v]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", "%.4f" % DURATION, str(out),
    ]
    subprocess.run(cmd, check=True)
    return out


def write_timing(assets, bgm, outs):
    data = {
        "shot": 1,
        "window": "01-char-seg1 / ELYMS // AWAKE",
        "scene_rect": [20, 12, 640, 1080],
        "glass_alpha": 0.65,
        "duration_s": round(DURATION, 4),
        "fps": FPS,
        "frames": FRAMES,
        "video": {"width": W, "height": H},
        "reference": str(REF_REL),
        "bgm": str(bgm.relative_to(ROOT)),
        "dial": [
            {"digit": d, "onset_s": tt, "frame": kf, "note": "BGM dial blip %d" % (i + 1)}
            for i, ((d, tt), kf) in enumerate(zip(DIAL, KEY_FRAME))
        ],
        "beats": {
            "dial_end_s": DIAL_END,
            "calling_s": CALLING,
            "connected_s": CONNECTED,
            "awake_s": AWAKE,
            "reveal_s": list(REVEAL),
        },
        "renders": {
            k: {"silent": str(v[0].relative_to(ROOT)), "bgm": str(v[1].relative_to(ROOT))}
            for k, v in outs.items()
        },
    }
    out = OUT / "timing.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return out


REF_REL = Path("assets/shot1/refs/phone-reference-2026-11-21.webp")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", default="all", choices=("a", "b", "c", "all"))
    ap.add_argument("--still", type=float, default=None, help="render one still at this t")
    ap.add_argument("--all-stills", action="store_true", help="render the 8 review stills")
    ap.add_argument("--no-reveal", action="store_true", help="end on the phone, no character")
    ap.add_argument("--rebuild", action="store_true", help="rebuild cached assets")
    ap.add_argument("--crf", type=int, default=15)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    variants = ("a", "b", "c") if args.variant == "all" else (args.variant,)
    assets = ensure_assets(rebuild=args.rebuild, verbose=not args.quiet)
    pre = {}
    for v in variants:
        pre[v] = PRECOMPUTE[v](assets)
    if args.still is not None:
        if args.variant == "all":
            raise SystemExit("--still needs one --variant (a/b/c)")
        frame = min(FRAMES - 1, int(round(args.still * FPS)))
        img = render_frame(variants[0], frame, assets, pre[variants[0]],
                           reveal=not args.no_reveal)
        STILLS.mkdir(parents=True, exist_ok=True)
        p = STILLS / ("%s-still-%05.2f.png" % (variants[0], args.still))
        img.save(p)
        print(p)
        return p

    RENDERS.mkdir(parents=True, exist_ok=True)
    still_map = {}
    outs = {}
    for v in variants:
        if not args.quiet:
            print("[%s] rendering %d frames" % (VARIANTS[v]["name"], FRAMES), flush=True)
        outs[v] = encode_variant(v, assets, pre[v], args)
        still_map[v] = make_stills(v, assets, pre[v], reveal=not args.no_reveal)
        if not args.quiet:
            print("  ->", outs[v][1], flush=True)
    board = build_board(still_map) if set(still_map) == {"a", "b", "c"} else None
    glass = make_glass_preview(still_map, CONTACT / "phone-dial-glass-preview.png") if set(still_map) == {"a", "b", "c"} else None
    if set(outs) == {"a", "b", "c"}:
        compare = RENDERS / "phone-dial-3up-compare.mp4"
        make_compare([outs[v][1] for v in ("a", "b", "c")], compare)
        if not args.quiet:
            print("  ->", compare)
    timing = write_timing(assets, sorted(BGM_DIR.glob("*.mp3"))[0], outs) if set(outs) == {"a", "b", "c"} else None
    manifest = {"generated_by": "tools/shot1/seg1-phone-dial.py", "variants": {}, "board": None}
    for v, (silent, bgm) in outs.items():
        manifest["variants"][v] = {
            "silent": {"path": str(silent.relative_to(ROOT)), "sha256": hashlib.sha256(silent.read_bytes()).hexdigest(), "bytes": silent.stat().st_size, "probe": probe(silent)},
            "bgm": {"path": str(bgm.relative_to(ROOT)), "sha256": hashlib.sha256(bgm.read_bytes()).hexdigest(), "bytes": bgm.stat().st_size, "probe": probe(bgm)},
        }
    if board:
        manifest["board"] = {"path": str(board.relative_to(ROOT)), "sha256": hashlib.sha256(board.read_bytes()).hexdigest()}
    if glass:
        manifest["glass_preview"] = {"path": str(glass.relative_to(ROOT)), "sha256": hashlib.sha256(glass.read_bytes()).hexdigest()}
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    if not args.quiet:
        print("done:", OUT)
    return outs


if __name__ == "__main__":
    main()
