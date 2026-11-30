#!/usr/bin/env python3
"""Bolder post-treatment presets for the A / U3 phone-call render.

The U3 base (seg1-phone-u3.py) already carries the narrative, the phone,
the face and the hand-off.  This script runs that base and adds one of
three deliberately loud post-treatments:

    P1 / SHOCK    hard camera shake, whole-frame tears, RGB split, small
                  sharp code blocks.  Kinetic, still legible.
    P2 / CODE     data-mosh strips, large hex/garbage tiles, screen
                  corruption, dense character blocks.  The phone is
                  partially eaten by code; the boldest of the three.
    P3 / BLOOM    ghosting, global blur, bloom, chromatic fringes and
                  large soft glyph slabs.  The "blurred character block"
                  version; atmospheric instead of sharp.

All three keep the U3 layout, the six BGM blips, the carrier storm, the
4.10 s live face and the 4.70-4.90 s hand-off into pose-04.

Usage:
    python3 tools/shot1/seg1-phone-u3-bolder.py --preset 1 --all
    python3 tools/shot1/seg1-phone-u3-bolder.py --preset all --all
    python3 tools/shot1/seg1-phone-u3-bolder.py --preset 2 --still 3.3

Outputs:
    work/shot1/phone-dial/u3/bolder/p{1,2,3}/phone-A-u3-P*.mp4
    work/shot1/phone-dial/u3/bolder/p{1,2,3}/stills/
    work/shot1/phone-dial/u3/bolder/phone-A-u3-bolder-3up-compare.mp4
    work/shot1/phone-dial/u3/bolder/phone-A-u3-bolder-board.png
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from phone_common import (  # noqa: E402
    W, H, clamp, draw_text, rgb_split, row_glitch, scanlines,
    screen_blend, vignette,
)

# base renderer
_spec = importlib.util.spec_from_file_location("u3base", HERE / "seg1-phone-u3.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)

OUT = ROOT / "work/shot1/phone-dial/u3/bolder"
F_MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
F_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
GLYPHS = "0123456789ABCDEF"
CODE = "0123456789ABCDEF<>/\\|[]{}*#%&@$"
PALETTE = ((0, 0, 0), (8, 14, 24), (0, 120, 140), (110, 0, 130),
           (0, 180, 120), (180, 0, 80), (20, 60, 120))

PRESETS = {
    "1": {
        "name": "P1 / SHOCK", "cn": "冲击抖动",
        "shake": 15.0, "tear": 34, "tear_bands": 6, "rgb": 8,
        "blocks": 10, "block_alpha": 1.0, "code_scale": 0.9,
        "blur": 0.25, "ghost": 0.18, "noise": 28, "scan": 0.18,
        "glyph": 0.0, "final": 0.40, "mosh": 0,
    },
    "2": {
        "name": "P2 / CODE", "cn": "乱码块",
        "shake": 9.0, "tear": 55, "tear_bands": 8, "rgb": 5,
        "blocks": 42, "block_alpha": 1.5, "code_scale": 1.55,
        "blur": 0.35, "ghost": 0.28, "noise": 32, "scan": 0.20,
        "glyph": 0.45, "final": 0.70, "mosh": 3,
    },
    "3": {
        "name": "P3 / BLOOM", "cn": "模糊重影",
        "shake": 9.0, "tear": 20, "tear_bands": 4, "rgb": 7,
        "blocks": 12, "block_alpha": 0.8, "code_scale": 1.0,
        "blur": 2.6, "ghost": 0.65, "noise": 20, "scan": 0.12,
        "glyph": 1.0, "final": 0.55, "mosh": 0,
    },
}
SCREEN_RECT = (100, 200, 540, 856)
_FONTS = {}


def rnd(*args):
    """Stronger avalanche than phone_common.hash01 for sequential tile ids."""
    h = 0x811C9DC5
    for a in args:
        x = int(a) & 0xFFFFFFFF
        h ^= x
        h = (h * 0x01000193) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * 0x5BD1E995) & 0xFFFFFFFF
        h ^= h >> 15
    return (h & 0xFFFFFF) / 0x1000000


def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


def intensity(frame, t, b, storm):
    env = base._env
    v = 0.18 + 0.55 * env["mid"][frame] + 0.75 * b + 0.55 * storm
    if t >= 4.70:
        v += 0.40
    return float(clamp(v))


def shift_frame(im, dx, dy):
    out = Image.new("RGB", (W, H), (0, 0, 0))
    out.paste(im, (int(dx), int(dy)))
    return out


def data_mosh(im, t, frame, cfg, v):
    if cfg["mosh"] <= 0:
        return im
    a = np.asarray(im).copy()
    n = int(1 + cfg["mosh"] * (0.4 + v))
    for k in range(n):
        y = int(rnd(71, frame, k) * H)
        h = 4 + int(rnd(72, frame, k) * (30 + 70 * v))
        off = int((rnd(73, frame, k) * 2 - 1) * (20 + 110 * v))
        a[y:y + h] = np.roll(a[y:y + h], off, axis=1)
    return Image.fromarray(a)


def tear(im, t, frame, cfg, v):
    amp = int(cfg["tear"] * (0.25 + 0.75 * v))
    bands = int(1 + cfg["tear_bands"] * v)
    return row_glitch(im, frame, bands=bands, amp=amp, min_y=30, max_y=1048)


def screen_corrupt(im, t, frame, cfg, v, face_mul):
    if v < 0.10:
        return im
    x0, y0, x1, y1 = SCREEN_RECT
    scr = im.crop(SCREEN_RECT)
    scr = row_glitch(scr, frame + 7, bands=max(1, int(2 * v * face_mul)),
                     amp=int(10 + 34 * v), min_y=0, max_y=y1 - y0)
    # insert a couple of code tiles inside the glass
    if rnd(81, frame) < 0.55 * v:
        d = ImageDraw.Draw(scr)
        for k in range(1 + int(2 * v * face_mul)):
            bw = 20 + int(rnd(82, frame, k) * 95)
            bh = 10 + int(rnd(83, frame, k) * 50)
            x = int(rnd(84, frame, k) * (x1 - x0 - bw))
            y = int(rnd(85, frame, k) * (y1 - y0 - bh))
            d.rectangle([x, y, x + bw, y + bh], fill=(2, 5, 8, 210))
            tt = font(F_MONO, 8)
            for line in range(max(1, bh // 9)):
                txt = "".join(CODE[int(rnd(86, frame, k, line, c) * len(CODE))]
                              for c in range(max(2, bw // 7)))
                d.text((x + 2, y + 2 + line * 9), txt, font=tt,
                       fill=(120, 255, 190) if line % 2 else (255, 120, 200))
    im.paste(scr, (x0, y0))
    return im


def ghost_blur(im, t, frame, cfg, v):
    if cfg["ghost"] > 0.05:
        ghost = Image.new("RGB", (W, H), (0, 0, 0))
        for k, (dx, dy, a) in enumerate(((10, 0, 0.38), (-8, 4, 0.24), (0, -6, 0.18))):
            tmp = Image.new("RGB", (W, H), (0, 0, 0))
            tmp.paste(im, (dx, dy))
            ghost = Image.blend(ghost, tmp, a * (0.4 + 0.6 * v))
        im = Image.blend(im, ghost, cfg["ghost"] * (0.35 + 0.65 * v))
    if cfg["blur"] > 0.1:
        b = im.filter(ImageFilter.GaussianBlur(cfg["blur"] * (0.4 + 0.8 * v)))
        im = Image.blend(im, b, min(0.65, 0.18 + 0.32 * v))
    if cfg["blur"] > 1.0:
        bright = im.point(lambda p: max(0, p - 150))
        bloom = bright.filter(ImageFilter.GaussianBlur(10)).filter(ImageFilter.GaussianBlur(6))
        im = screen_blend(im, bloom)
    return im


def code_blocks(im, t, frame, cfg, v, face_mul):
    n = int(2 + cfg["blocks"] * v * face_mul)
    if t >= 4.88:
        n = min(2, n)
    if n <= 0:
        return im
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for k in range(n):
        style = rnd(91, frame, k)
        if cfg["glyph"] > 0.5:
            bw = 50 + int(rnd(92, frame, k) * 190)
            bh = 18 + int(rnd(93, frame, k) * 70)
        else:
            bw = 30 + int(rnd(92, frame, k) * (50 + 90 * cfg["code_scale"]))
            bh = 10 + int(rnd(93, frame, k) * (28 + 36 * cfg["code_scale"]))
        if t >= 4.88:
            # keep the final hand-off face clear: small tiles in the outer margins
            bw = min(bw, 84)
            bh = min(bh, 34)
            x = (4 + int(rnd(94, frame, k) * 70)) if rnd(96, frame, k) < 0.5 else (W - bw - 4 - int(rnd(94, frame, k) * 70))
            y = (4 + int(rnd(95, frame, k) * 70)) if rnd(97, frame, k) < 0.5 else (H - bh - 4 - int(rnd(95, frame, k) * 70))
        else:
            x = int(rnd(94, frame, k) * max(1, W - bw))
            y = int(rnd(95, frame, k) * max(1, H - bh))
        tile = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        if style < 0.30:
            col = PALETTE[int(rnd(96, frame, k) * len(PALETTE))]
            alpha = int((60 + 150 * v) * cfg["block_alpha"])
            td.rectangle([0, 0, bw - 1, bh - 1], fill=(*col, min(235, alpha)))
        elif style < 0.78:
            alpha = int((120 + 110 * v) * cfg["block_alpha"])
            td.rectangle([0, 0, bw - 1, bh - 1], fill=(2, 5, 10, min(240, alpha)))
            tt = font(F_MONO, max(7, min(13, bh // 3)))
            lines = max(1, bh // (tt.size + 1))
            for line in range(lines):
                txt = "".join(CODE[int(rnd(97, frame, k, line, c) * len(CODE))]
                              for c in range(max(3, bw // (tt.size // 2 + 2))))
                td.text((2, 1 + line * tt.size), txt, font=tt,
                        fill=(120, 255, 190) if line % 3 else (255, 110, 210))
        else:
            sx = int(rnd(98, frame, k) * (W - bw))
            sy = int(rnd(99, frame, k) * (H - bh))
            src = im.crop((sx, sy, sx + bw, sy + bh))
            off = int((rnd(100, frame, k) * 2 - 1) * 18)
            src = np.roll(np.asarray(src), off, axis=1)
            src = Image.fromarray(src)
            if cfg["blur"] > 1.0:
                src = src.filter(ImageFilter.GaussianBlur(2))
            tile.paste(src, (0, 0))
        layer.alpha_composite(tile, (x, y))
    if cfg["glyph"] > 0.5:
        # large soft glyph slabs
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        m = int(2 + 5 * v)
        for k in range(m):
            fs = 54 + int(rnd(111, frame, k) * 90)
            gx = int(rnd(112, frame, k) * W)
            gy = int(rnd(113, frame, k) * H)
            txt = "".join(GLYPHS[int(rnd(114, frame, k, c) * 16)] for c in range(6))
            col = ((120, 255, 200), (120, 220, 255), (255, 120, 220), (200, 140, 255))[k % 4]
            gd.text((gx, gy), txt, font=font(F_MONO, fs), fill=(*col, 90))
        gl = gl.filter(ImageFilter.GaussianBlur(5 if cfg["blur"] > 1.0 else 1))
        layer.alpha_composite(gl)
    im = im.convert("RGBA")
    im.alpha_composite(layer)
    return im.convert("RGB")


def noise_scan(im, t, frame, cfg, v):
    a = np.asarray(im).astype(np.float32)
    # static
    if cfg["noise"] > 0 and v > 0.12:
        rng = np.random.default_rng(frame * 31 + 7)
        small = rng.integers(0, 255, (H // 4, W // 4), dtype=np.uint8)
        n = Image.fromarray(small).resize((W, H), Image.NEAREST).convert("RGB")
        alpha = (cfg["noise"] * v) / 255.0
        a = a * (1 - alpha) + np.asarray(n).astype(np.float32) * alpha
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return scanlines(im, 3, cfg["scan"] * (0.2 + 0.8 * v))


def corrupt(text, amount, frame, seed=0):
    if amount <= 0:
        return text
    out = []
    for i, ch in enumerate(text):
        if ch != " " and rnd(seed, frame, i) < amount:
            out.append(CODE[int(rnd(seed + 1, frame, i) * len(CODE))])
        else:
            out.append(ch)
    return "".join(out)


def hud_overlay(im, t, frame, cfg, v, connected, storm):
    if t >= 4.85:
        return im
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 30], fill=(4, 6, 12, 235))
    d.line([(0, 30), (W, 30)], fill=(60, 120, 170, 220))
    d.rectangle([0, 1050, W, 1080], fill=(4, 6, 12, 235))
    d.line([(0, 1050), (W, 1050)], fill=(60, 120, 170, 220))
    corrupt_amt = clamp(0.05 + 0.55 * v + 0.3 * storm)
    title = corrupt("ELYMS // LINK", corrupt_amt, frame, 120)
    state = "SIGNAL LOST" if storm > 0.45 else (
        "CONNECTED" if connected else ("CALLING" if t >= base.CALLING else
                                       ("DIAL TONE" if t >= 0.55 else "SEARCHING")))
    state = corrupt(state, corrupt_amt, frame, 130)
    draw_text(im, (10, 8), title, (140, 225, 255, 255), 2, 1)
    draw_text(im, (250, 8), state, (255, 110, 140, 255) if storm > 0.45 else
              ((166, 240, 200, 255) if connected else (249, 226, 175, 255)), 2, 1)
    sig = clamp(0.25 + 0.7 * base._env["high"][frame] + 0.5 * v)
    draw_text(im, (548, 8), "SIG", (150, 180, 200, 255), 1, 1)
    for i in range(5):
        hgt = 3 + int((2 + i * 2) * sig)
        xx = 590 + i * 9
        d.rectangle([xx, 26 - hgt, xx + 5, 26],
                    fill=(120, 240, 190, 255) if i < int(1 + 4 * sig) else (50, 60, 80, 255))
    # hex noise in the bars
    if v > 0.45:
        hx = "".join(CODE[int(rnd(140, frame, i) * len(CODE))] for i in range(18))
        d.text((430, 11), hx, font=font(F_MONO, 11), fill=(255, 120, 200, 190))
    draw_text(im, (10, 1057), corrupt("RX 316651" if t >= 0.55 else "RX ----", corrupt_amt, frame, 150),
              (140, 225, 255, 255), 1, 1)
    pkt = 2 + int(22 * storm + 4 * base._env["rms"][frame] + 5 * (1 - sig))
    draw_text(im, (250, 1057), corrupt("PKT LOSS %02d%%" % pkt, corrupt_amt, frame, 160),
              (249, 226, 175, 255), 1, 1)
    tail = "NO CARRIER" if t < 0.55 else ("CARRIER 316651" if not connected else "LINK ESTABLISHED")
    draw_text(im, (470, 1057), corrupt(tail, corrupt_amt, frame, 170),
              (166, 240, 200, 255) if connected else (200, 210, 230, 255), 1, 1)
    return im


def apply_glitch(im, t, frame, cfg, v, connected, storm):
    face_mul = 0.55 if connected else 1.0
    lim = cfg["final"] if t >= 4.88 else 1.0
    vv = v * lim
    if t < 4.70:
        im = screen_corrupt(im, t, frame, cfg, vv, face_mul)
    if t < 4.88:
        im = data_mosh(im, t, frame, cfg, vv)
    if t < 4.88:
        im = tear(im, t, frame, cfg, vv)
    im = ghost_blur(im, t, frame, cfg, vv)
    rgb = int(cfg["rgb"] * (0.25 + 0.75 * vv) * face_mul)
    if rgb > 0:
        im = rgb_split(im, rgb, 0)
    im = code_blocks(im, t, frame, cfg, vv, face_mul)
    im = noise_scan(im, t, frame, cfg, vv)
    im = hud_overlay(im, t, frame, cfg, vv, connected, storm)
    amp = cfg["shake"] * (0.12 + 0.88 * vv)
    dx = int(round((rnd(181, frame) * 2 - 1) * amp))
    dy = int(round((rnd(182, frame) * 2 - 1) * amp))
    im = shift_frame(im, dx, dy)
    if t >= 4.88:
        im = vignette(im, 0.20, 2.0)
    return im


def render(frame, preset):
    t = frame / base.FPS
    b = base.burst(frame)
    storm = base.storm_at(t)
    connected = 4.10 <= t < 4.70
    v = intensity(frame, t, b, storm)
    im = base.render_frame(frame)
    return apply_glitch(im, t, frame, PRESETS[preset], v, connected, storm)


def encode(preset, args):
    cfg = PRESETS[preset]
    out_dir = OUT / ("p%s" % preset)
    renders = out_dir / "renders"
    renders.mkdir(parents=True, exist_ok=True)
    silent = renders / ("phone-A-u3-P%s-640x1080-30fps-silent.mp4" % preset)
    bgm = renders / ("phone-A-u3-P%s-640x1080-30fps-bgm.mp4" % preset)
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
           "-r", str(base.FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
           "-pix_fmt", "yuv420p", "-g", str(base.FPS), "-movflags", "+faststart",
           str(silent)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for frame in range(base.FRAMES):
        im = render(frame, preset)
        proc.stdin.write(im.tobytes())
        if not args.quiet and frame % 20 == 0:
            print("  %s frame %3d/%d" % (cfg["name"], frame, base.FRAMES), flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed for %s" % preset)
    bgm_mp3 = sorted((ROOT / "assets/audio").glob("*.mp3"))[0]
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(silent),
         "-ss", "0", "-t", "%.4f" % base.DURATION, "-i", str(bgm_mp3),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "192k", "-t", "%.4f" % base.DURATION,
         "-movflags", "+faststart", str(bgm)], check=True,
    )
    preview = renders / ("phone-A-u3-P%s-360x608-preview.mp4" % preset)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(bgm),
         "-vf", "scale=360:608:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", str(preview)], check=True,
    )
    return silent, bgm, preview


def make_stills(preset, args):
    out_dir = OUT / ("p%s" % preset) / "stills"
    out_dir.mkdir(parents=True, exist_ok=True)
    times = (0.55, 1.00, 1.60, 2.20, 3.30, 3.70, 4.20, 4.75, 4.90)
    paths = []
    for tt in times:
        fr = min(base.FRAMES - 1, int(round(tt * base.FPS)))
        im = render(fr, preset)
        p = out_dir / ("P%s-%05.2f.png" % (preset, tt))
        im.save(p)
        paths.append((tt, p))
    return paths


def make_contact(preset, stills):
    tw, th = 240, 405
    gap = 6
    im = Image.new("RGB", (gap + len(stills) * (tw + gap), th + 58), (11, 11, 18))
    d = ImageDraw.Draw(im)
    f = font(F_CJK, 16)
    cfg = PRESETS[preset]
    d.text((gap, 4), "SHOT 1 / 01-CHAR-SEG1 · A / U3 · %s — %s" % (cfg["name"], cfg["cn"]),
           font=font(F_CJK, 22), fill=(203, 166, 247))
    for i, (tt, p) in enumerate(stills):
        tile = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        x = gap + i * (tw + gap)
        im.paste(tile, (x, 50))
        d.text((x + 2, 30), "%.2fs" % tt, font=f, fill=(137, 220, 235))
    out_dir = OUT / ("p%s" % preset) / "contact"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / ("phone-A-u3-P%s-contact.png" % preset)
    im.save(path)
    return path


def make_three_up(bgms):
    flt = []
    for i, p in enumerate(bgms):
        flt.append(
            "[%d:v]scale=480:810:flags=lanczos,pad=488:850:4:40:color=0x0B0B12,"
            "drawtext=fontfile=%s:text='%s':x=12:y=11:fontsize=24:fontcolor=0xCDD6F4[v%d]"
            % (i, F_MONO, PRESETS[str(i + 1)]["name"].replace(" ", "\\ "), i)
        )
    flt.append("[v0][v1][v2]hstack=inputs=3[v]")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in bgms:
        cmd += ["-i", str(p)]
    cmd += ["-filter_complex", ";".join(flt), "-map", "[v]", "-map", "0:a:0",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-t", "%.4f" % base.DURATION, str(OUT / "phone-A-u3-bolder-3up-compare.mp4")]
    subprocess.run(cmd, check=True)
    return OUT / "phone-A-u3-bolder-3up-compare.mp4"


def make_board(still_map):
    times = (0.55, 1.00, 1.60, 2.20, 3.30, 3.70, 4.20, 4.75, 4.90)
    tw, th = 240, 405
    gap, head, label = 8, 104, 30
    im = Image.new("RGB", (gap + len(times) * (tw + gap),
                           head + 3 * (label + th + gap) + 40), (11, 11, 18))
    d = ImageDraw.Draw(im)
    d.text((gap, 8), "SHOT 1 / 01-CHAR-SEG1 · A / U3 — BOLDER PRESETS",
           font=font(F_CJK, 28), fill=(203, 166, 247))
    d.text((gap + 2, 46),
           "P1 SHOCK / P2 CODE / P3 BLOOM · 640×1080 · 30 fps · 148 f · same 316651 + face + hand-off",
           font=font(F_MONO, 15), fill=(166, 173, 200))
    for j, tt in enumerate(times):
        d.text((gap + j * (tw + gap) + 2, head - 24), "%.2fs" % tt,
               font=font(F_MONO, 15), fill=(137, 220, 235))
    y = head
    for pi, preset in enumerate(("1", "2", "3")):
        cfg = PRESETS[preset]
        d.text((gap + 2, y), "%s · %s" % (cfg["name"], cfg["cn"]),
               font=font(F_CJK, 20), fill=(203, 166, 247))
        y += label
        for j, tt in enumerate(times):
            p = still_map[preset][j][1]
            tile = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
            x = gap + j * (tw + gap)
            im.paste(tile, (x, y))
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(49, 50, 68))
        y += th + gap
    out = OUT / "phone-A-u3-bolder-board.png"
    im.save(out)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--preset", default="1", choices=("1", "2", "3", "all"))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--crf", type=int, default=15)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    base._assets = base.ensure_assets(verbose=not args.quiet)
    base.upright._WALL = base.upright.build_wallpaper(base._assets["plate"])
    base._env = base.compute_env()
    presets = ("1", "2", "3") if args.preset == "all" else (args.preset,)
    if args.still is not None:
        if len(presets) != 1:
            raise SystemExit("--still needs one --preset")
        fr = min(base.FRAMES - 1, int(round(args.still * base.FPS)))
        im = render(fr, presets[0])
        p = OUT / ("still-P%s-%05.2f.png" % (presets[0], args.still))
        im.save(p)
        print(p)
        return p
    if not args.all:
        raise SystemExit("nothing to do: pass --all or --still")
    still_map = {}
    bgms = []
    for preset in presets:
        silent, bgm, preview = encode(preset, args)
        print(bgm)
        print(preview)
        stills = make_stills(preset, args)
        still_map[preset] = stills
        print(make_contact(preset, stills))
        bgms.append(bgm)
    if set(still_map) == {"1", "2", "3"}:
        print(make_three_up(bgms))
        print(make_board(still_map))
    manifest = {
        "generated_by": "tools/shot1/seg1-phone-u3-bolder.py",
        "base": "tools/shot1/seg1-phone-u3.py",
        "presets": {k: PRESETS[k] for k in presets},
        "files": {},
    }
    for preset in presets:
        d = OUT / ("p%s" % preset) / "renders"
        for kind, name in (("silent", "phone-A-u3-P%s-640x1080-30fps-silent.mp4" % preset),
                           ("bgm", "phone-A-u3-P%s-640x1080-30fps-bgm.mp4" % preset),
                           ("preview", "phone-A-u3-P%s-360x608-preview.mp4" % preset)):
            p = d / name
            if p.exists():
                manifest["files"]["P%s.%s" % (preset, kind)] = {
                    "path": str(p.relative_to(ROOT)),
                    "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                    "bytes": p.stat().st_size,
                }
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    main()
