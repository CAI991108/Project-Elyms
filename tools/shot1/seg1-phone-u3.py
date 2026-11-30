#!/usr/bin/env python3
"""Shot 1 / 01-char-seg1 — A / PIXEL upright U3 phone call, full render.

Narrative: the user calls Elyms.  The link is unstable: the phone sits in a
terminal void with character rain, line scans, pixel-block displacement,
static and signal HUD.  The six BGM dial blips drive the strongest glitch
bursts; the 3.25-3.87 s carrier is the unstable handshake; at 4.10 s the
video call opens and Elyms' face appears on the phone, then at 4.70-4.90 s
the call window expands out of the phone and lands on the clean pose-04
character for the 4.94 s cut into seg2.

This is the U3 layout (8 px inset, whole phone visible), 640x1080 / 30 fps /
148 frames.  Effects are deterministic and audio-reactive (RMS + low/mid/high
bands computed from the BGM for the same 148 frames).

Usage:
    python3 tools/shot1/seg1-phone-u3.py --still 3.3
    python3 tools/shot1/seg1-phone-u3.py --all
    python3 tools/shot1/seg1-phone-u3.py --all --no-bgm
    python3 tools/shot1/seg1-phone-u3.py --all --crf 16

Outputs:
    work/shot1/phone-dial/u3/phone-A-u3-640x1080-30fps-{silent,bgm}.mp4
    work/shot1/phone-dial/u3/contact/phone-A-u3-contact.png
    work/shot1/phone-dial/u3/stills/
    work/shot1/phone-dial/u3/audio_env.json
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from phone_common import (  # noqa: E402
    CALLING, CONNECTED, DURATION, FPS, FRAMES, KEY_FRAME, W, H,
    block_mask, clamp, draw_text, ensure_assets, hash01, polygon_mask,
    rgb_split, row_glitch, scan_mask, scanlines, screen_blend, smoothstep, vignette,
)

def _load_upright():
    spec = importlib.util.spec_from_file_location("upright", HERE / "seg1-phone-upright.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


upright = _load_upright()

OUT = ROOT / "work/shot1/phone-dial/u3"
RENDERS = OUT / "renders"
STILLS = OUT / "stills"
CONTACT = OUT / "contact"
F_MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
F_MONO_L = "/usr/share/fonts/noto/NotoSansMono-Light.ttf"
F_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
GLYPHS = "0123456789ABCDEF<>/\\|[]{}*#"
RAIN_COLORS = ((120, 255, 180), (120, 220, 255), (200, 160, 255), (255, 150, 220))

# U3 geometry in the 640x1080 window (logical 160x270 * 4).
BODY640 = (32, 32, 608, 1048)
SCREEN640 = (100, 200, 540, 856)
SCREEN_W, SCREEN_H = 440, 656

_assets = None
_env = None
_face_hi = None
_FONTS = {}


def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


# --------------------------------------------------------------------------- #
# audio envelope
# --------------------------------------------------------------------------- #

def compute_env(rebuild=False):
    global _env
    path = OUT / "audio_env.json"
    if not rebuild and path.exists():
        data = json.loads(path.read_text())
        _env = {k: np.asarray(v, dtype=np.float32) for k, v in data.items()}
        return _env
    bgm = sorted((ROOT / "assets/audio").glob("*.mp3"))[0]
    wav = OUT / "_bgm.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "%.4f" % DURATION,
         "-i", str(bgm), "-ac", "1", "-ar", "48000", str(wav)], check=True,
    )
    w = wave.open(str(wav))
    sr, n = w.getframerate(), w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64) / 32768.0
    rms, lo, mid, hi = [], [], [], []
    for f in range(FRAMES):
        a = int(max(0, (f - 1) / FPS) * sr)
        b = min(n, int(((f + 2) / FPS) * sr))
        s = x[a:b]
        if len(s) < 32:
            s = np.pad(s, (0, 32 - len(s)))
        rms.append(float(np.sqrt(np.mean(s * s))))
        sp = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2
        fr = np.fft.rfftfreq(len(s), 1 / sr)
        for arr, (f0, f1) in ((lo, (100, 500)), (mid, (500, 2000)), (hi, (2000, 8000))):
            m = (fr >= f0) & (fr < f1)
            arr.append(float(sp[m].sum()))
    out = {}
    for name, arr in (("rms", rms), ("low", lo), ("mid", mid), ("high", hi)):
        a = np.asarray(arr, dtype=np.float32)
        a /= (a.max() + 1e-12)
        a = np.convolve(a, np.array([0.25, 0.5, 0.25], dtype=np.float32), mode="same")
        out[name] = a
    trans = np.zeros_like(out["rms"])
    trans[1:] = np.maximum(0, out["rms"][1:] - out["rms"][:-1])
    trans /= (trans.max() + 1e-12)
    out["transient"] = trans
    path.write_text(json.dumps({k: v.tolist() for k, v in out.items()}, indent=2) + "\n")
    wav.unlink(missing_ok=True)
    _env = out
    return _env


def burst(frame):
    b = 0.0
    for i, kf in enumerate(KEY_FRAME):
        if kf - 2 <= frame < kf:
            b = max(b, 0.35 + 0.10 * (frame - (kf - 2)))
        if frame >= kf:
            b = max(b, math.exp(-(frame - kf) / 3.2))
    return clamp(b)


def storm_at(t):
    if 3.52 <= t <= 3.72:
        return 0.65 + 0.35 * math.sin((t - 3.52) * 38.0)
    if 3.74 <= t <= 3.92:
        return 0.45 + 0.25 * math.sin((t - 3.74) * 24.0)
    return 0.0


# --------------------------------------------------------------------------- #
# character assets
# --------------------------------------------------------------------------- #

def character_face():
    global _face_hi
    if _face_hi is None:
        char = _assets["char"]
        # face + shoulders, 440x720.  Kept high-res for the screen crop and
        # for the 4.70-4.82 expansion.
        crop = char.crop((100, 40, 540, 760)).convert("RGBA")
        bg = Image.new("RGBA", crop.size, (5, 8, 20, 255))
        bg.alpha_composite(crop)
        _face_hi = bg.convert("RGB")
    return _face_hi


# --------------------------------------------------------------------------- #
# background / rain
# --------------------------------------------------------------------------- #

def rain_layer(t, frame, intensity, *, seed=3, ncols=40, alpha_mul=1.0,
               blur=0.0, foreground=False):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(F_MONO, 12)
    active = int(8 + ncols * clamp(intensity))
    for i in range(active):
        speed = 36 + 110 * hash01(seed, i, 1)
        phase = hash01(seed, i, 2) * (H + 200)
        length = 10 + int(20 * hash01(seed, i, 3))
        head = (phase + speed * t) % (H + length * 23) - length * 23
        base = RAIN_COLORS[i % len(RAIN_COLORS)]
        for j in range(length):
            y = head - j * 23
            if y < -20 or y > H:
                continue
            ch = GLYPHS[int(hash01(seed, i, j, int(t * 4)) * len(GLYPHS))]
            fade = (1 - j / length) ** 1.4
            a = int(fade * (110 if not foreground else 85) * (0.35 + 0.65 * intensity) * alpha_mul)
            if j == 0:
                col, a = (235, 255, 255), min(255, a + 90)
            else:
                col = base
            d.text((i * 16 + 2, y), ch, font=f, fill=(*col, max(0, a)))
    # ambient field: keeps the rain readable even when most heads are off-screen
    amb = int(16 + 44 * intensity)
    for i in range(ncols):
        for j in range(8):
            y = (hash01(seed, i, j, 101) * H + t * (6 + 5 * (i % 3))) % H
            ch = GLYPHS[int(hash01(seed, i, j, 102 + int(t * 3)) * len(GLYPHS))]
            col = RAIN_COLORS[(i + j) % len(RAIN_COLORS)]
            d.text((i * 16 + 2, y), ch, font=f, fill=(*col, amb))
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return layer


def background(t, frame, env, b, storm, transition):
    intensity = clamp(0.16 + 0.55 * env["mid"][frame] + 0.45 * b + 0.30 * storm + 0.35 * transition)
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.48) / (H * 0.62)) ** 2)
    glow = np.clip(1 - r, 0, 1) ** 2
    a = np.zeros((H, W, 3), dtype=np.float32)
    a[..., 0] = 5 + glow * 30
    a[..., 1] = 6 + glow * 20
    a[..., 2] = 14 + glow * 72
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    # soft bokeh blocks
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    for i in range(16):
        cx = (hash01(11, i) * W + t * (8 + 6 * (i % 3))) % W
        cy = (hash01(12, i) * H + t * (4 + 5 * (i % 4))) % H
        s = 3 + int(hash01(13, i) * 18)
        col = ((90, 170, 255), (190, 110, 255), (255, 120, 210), (90, 255, 210))[i % 4]
        bd.rectangle([cx, cy, cx + s, cy + s], fill=(*col, 18 + int(28 * intensity)))
    bok = bok.filter(ImageFilter.GaussianBlur(3))
    bg.alpha_composite(bok)
    # far rain, blurred
    far = rain_layer(t, frame, intensity, seed=3, ncols=40, alpha_mul=0.9,
                     blur=3.2, foreground=False)
    bg.alpha_composite(far)
    # scanline band
    band_y = int((t * 150) % (H + 180)) - 90
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, band_y - 3, W, band_y + 3],
                                   fill=(120, 225, 255, int(30 + 80 * intensity)))
    band = band.filter(ImageFilter.GaussianBlur(5))
    bg.alpha_composite(band)
    # static noise
    if intensity > 0.20:
        rng = np.random.default_rng(frame * 17 + 5)
        small = rng.integers(0, 255, (H // 4, W // 4), dtype=np.uint8)
        nimg = Image.fromarray(small).resize((W, H), Image.NEAREST).convert("RGBA")
        nimg = Image.merge("RGBA", (nimg.getchannel("R").point(lambda v: int(v * 0.25)),
                                    nimg.getchannel("G").point(lambda v: int(v * 0.75)),
                                    nimg.getchannel("B"), Image.new("L", (W, H), int(8 + 28 * intensity))))
        bg.alpha_composite(nimg)
    return bg.convert("RGB")


# --------------------------------------------------------------------------- #
# phone / screen
# --------------------------------------------------------------------------- #

def screen_face(t, frame, env, b, storm):
    """Elyms' face inside the phone glass (4.10-4.70)."""
    face = character_face().resize((110, 164), Image.BOX).convert("RGBA")
    scr = Image.new("RGBA", (110, 164), (5, 8, 20, 255))
    # tint / lower contrast so the pixel UI language stays
    face = ImageEnhance.Color(face.convert("RGB")).enhance(0.85)
    face = ImageEnhance.Brightness(face).enhance(1.12)
    scr.alpha_composite(face.convert("RGBA"))
    # cyan wash + scanlines
    wash = Image.new("RGBA", (110, 164), (20, 80, 120, 26))
    scr.alpha_composite(wash)
    d = ImageDraw.Draw(scr)
    sl_a = 30 if t < 4.45 else 14
    sl = Image.new("RGBA", (110, 164), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sl)
    for yy in range(0, 164, 3):
        sd.line([(0, yy), (109, yy)], fill=(0, 20, 30, sl_a))
    scr.alpha_composite(sl)
    # glitch slices while unstable
    g = clamp(0.55 * b + 0.75 * storm + (0.25 if t < 4.45 else 0.0))
    if g > 0.15:
        for k in range(int(1 + 3 * g)):
            y0 = int(hash01(31, frame, k) * 164)
            hgt = 2 + int(hash01(32, frame, k) * 8)
            off = int((hash01(33, frame, k) * 2 - 1) * 5 * g)
            band = scr.crop((0, y0, 110, y0 + hgt))
            scr.paste(band, (off, y0))
        if g > 0.55:
            scr = rgb_split(scr, 1 + int(2 * g), 0)
    # labels
    d = ImageDraw.Draw(scr)
    d.rectangle([0, 0, 109, 13], fill=(2, 6, 10, 190))
    d.text((3, 2), "LIVE", font=font(F_MONO, 9), fill=(255, 120, 160))
    d.text((64, 2), "ELYMS-01", font=font(F_MONO, 8), fill=(150, 225, 255))
    d.rectangle([0, 151, 109, 163], fill=(2, 6, 10, 190))
    d.text((3, 152), "CONNECTED", font=font(F_MONO, 8), fill=(166, 240, 200))
    d.text((78, 152), "31.2k", font=font(F_MONO, 8), fill=(150, 225, 255))
    # rounded corners (the bezel handles the rest)
    m = Image.new("L", (110, 164), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 109, 163], radius=7, fill=255)
    scr.putalpha(m)
    return scr


def screen_default(t, frame):
    """The 110x164 dial UI is drawn inside draw_phone; this is unused."""
    return None


def phone_glitch(phone, frame, b, storm, transition):
    g = clamp(0.75 * b + 0.55 * storm + 0.9 * transition)
    if g < 0.10:
        return phone
    phone = row_glitch(phone, frame, bands=1 + int(3 * g), amp=1 + int(4 * g),
                       min_y=20, max_y=255)
    # block displacement at the logical 160x270 scale
    a = np.asarray(phone).copy()
    for k in range(int(1 + 4 * g)):
        bw = 8 + int(12 * hash01(41, frame, k))
        bh = 8 + int(12 * hash01(42, frame, k))
        x0 = int(hash01(43, frame, k) * (160 - bw))
        y0 = 20 + int(hash01(44, frame, k) * (250 - bh))
        off = int((hash01(45, frame, k) * 2 - 1) * (1 + 4 * g))
        x1 = min(160, x0 + bw)
        a[y0:y0 + bh, x0:x1] = np.roll(a[y0:y0 + bh, x0:x1], off, axis=1)
    phone = Image.fromarray(a)
    if g > 0.35:
        phone = rgb_split(phone, 1 + int(2 * g), 0)
    return phone


def phone_layer(t, frame, env, b, storm, transition, screen_image):
    phone = upright.draw_phone("3", t, frame, transparent=True,
                               screen_image=screen_image)
    phone = phone_glitch(phone, frame, b, storm, transition)
    return phone.resize((W, H), Image.NEAREST)


def screen_effects(im, t, frame, env, b, storm):
    """Linescan / glare / static clipped to the phone screen."""
    m = polygon_mask((W, H), ((116, 216), (524, 216), (524, 840), (116, 840)),
                     feather=5)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # scanlines
    y0 = 200
    base_a = 8 if 4.10 <= t < 4.70 else 30
    for yy in range(y0, 860, 3):
        a = base_a + int(40 * clamp(env["high"][frame] + b + storm))
        d.line([(100, yy), (540, yy)], fill=(0, 10, 20, a))
    # moving band
    by = int((t * 180) % 700) + 180
    d.rectangle([100, by - 2, 540, by + 2], fill=(160, 240, 255, int(50 + 90 * b)))
    # glass glare
    d.polygon([(130, 210), (500, 210), (470, 300), (110, 330)], fill=(200, 235, 255, 18))
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), m))
    im = im.convert("RGBA")
    im.alpha_composite(layer)
    return im.convert("RGB")


def key_flash(im, t, frame, b):
    if b < 0.25:
        return im
    m = polygon_mask((W, H), ((100, 200), (540, 200), (540, 856), (100, 856)),
                     feather=6)
    layer = Image.new("RGBA", (W, H), (255, 245, 255, int(70 * b)))
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), m))
    im = im.convert("RGBA")
    im.alpha_composite(layer)
    return im.convert("RGB")


# --------------------------------------------------------------------------- #
# HUD
# --------------------------------------------------------------------------- #

def hud(im, t, frame, env, b, storm, transition, connected):
    d = ImageDraw.Draw(im)
    sig = clamp(0.25 + 0.7 * env["high"][frame] + 0.5 * b - 0.5 * storm)
    # top bar
    d.rectangle([0, 0, W, 30], fill=(4, 6, 12, 228))
    d.line([(0, 30), (W, 30)], fill=(60, 120, 170, 220))
    draw_text(im, (10, 8), "ELYMS // LINK", (140, 225, 255, 255), 2, 1)
    state = "SIGNAL LOST" if storm > 0.45 else ("CONNECTED" if connected else
            ("CALLING" if t >= CALLING else ("DIAL TONE" if t >= 0.55 else "SEARCHING")))
    col = (255, 110, 140, 255) if storm > 0.45 else (
        (166, 240, 200, 255) if connected else (249, 226, 175, 255) if t >= CALLING else (137, 220, 235, 255))
    draw_text(im, (250, 8), state, col, 2, 1)
    draw_text(im, (548, 8), "SIG", (150, 180, 200, 255), 1, 1)
    for i in range(5):
        hgt = 3 + int((2 + i * 2) * sig)
        x = 590 + i * 9
        d.rectangle([x, 26 - hgt, x + 5, 26],
                    fill=(120, 240, 190, 255) if i < int(1 + 4 * sig) else (50, 60, 80, 255))
    # bottom bar
    d.rectangle([0, 1050, W, 1080], fill=(4, 6, 12, 228))
    d.line([(0, 1050), (W, 1050)], fill=(60, 120, 170, 220))
    draw_text(im, (10, 1057), "RX 316651" if t >= 0.55 else "RX ----", (140, 225, 255, 255), 1, 1)
    pkt = 2 + int(18 * storm + 3 * env["rms"][frame] + 4 * (1 - sig))
    if transition:
        pkt = 0
    draw_text(im, (250, 1057), "PKT LOSS %02d%%" % pkt, (249, 226, 175, 255), 1, 1)
    draw_text(im, (470, 1057),
              "NO CARRIER" if t < 0.55 else ("CARRIER 316651" if not connected else "LINK ESTABLISHED"),
              (166, 240, 200, 255) if connected else (200, 210, 230, 255), 1, 1)


# --------------------------------------------------------------------------- #
# character transition
# --------------------------------------------------------------------------- #

def draw_face_rect(im, t, u, b, storm, dissolve=0.0):
    """4.70-4.82: the call window expands; face fills more of the frame."""
    e = smoothstep(clamp(u))
    x0 = int(SCREEN640[0] + (20 - SCREEN640[0]) * e)
    y0 = int(SCREEN640[1] + (10 - SCREEN640[1]) * e)
    x1 = int(SCREEN640[2] + (620 - SCREEN640[2]) * e)
    y1 = int(SCREEN640[3] + (1070 - SCREEN640[3]) * e)
    face = character_face()
    fw, fh = max(1, x1 - x0), max(1, y1 - y0)
    panel = face.resize((fw, fh), Image.LANCZOS)
    # dark backing / border
    back = Image.new("RGBA", (fw + 16, fh + 16), (2, 5, 12, 255))
    back.alpha_composite(panel.convert("RGBA"), (8, 8))
    bd = ImageDraw.Draw(back)
    bd.rectangle([0, 0, fw + 15, fh + 15], outline=(10, 18, 30, 255), width=2)
    bd.rectangle([3, 3, fw + 12, fh + 12], outline=(70, 160, 220, 230), width=1)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(back, (max(0, x0 - 8), max(0, y0 - 8)))
    if dissolve > 0:
        mask = block_mask((W, H), dissolve, (24, 32), seed=23)
        layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), mask))
    # glitch slices
    if b + storm > 0.2:
        a = np.asarray(layer)
        for k in range(2):
            yy = int(hash01(51, int(t * 30), k) * H)
            hh = 4 + int(hash01(52, int(t * 30), k) * 18)
            off = int((hash01(53, int(t * 30), k) * 2 - 1) * 8 * (b + storm))
            a[yy:yy + hh] = np.roll(a[yy:yy + hh], off, axis=1)
        layer = Image.fromarray(a)
    im = im.convert("RGBA")
    im.alpha_composite(layer)
    return im


def draw_full_character(im, t, b, storm):
    char = _assets["char"]
    mask = block_mask((W, H), clamp((t - 4.80) / 0.08), (24, 32), seed=17)
    ch = char.copy()
    ch.putalpha(Image.composite(ch.getchannel("A"), Image.new("L", (W, H), 0), mask))
    if t < 4.88:
        ch = row_glitch(ch, int(t * 30), bands=2, amp=10, min_y=0, max_y=H)
        ch = rgb_split(ch, 3, 0)
    im = im.convert("RGBA")
    im.alpha_composite(ch)
    return im


# --------------------------------------------------------------------------- #
# frame
# --------------------------------------------------------------------------- #

def render_frame(frame, reveal=True):
    t = frame / FPS
    env = _env
    b = burst(frame)
    storm = storm_at(t)
    transition = 1.0 if t >= 4.70 else 0.0
    connected = t >= CONNECTED
    im = background(t, frame, env, b, storm, transition).convert("RGBA")
    # phone screen override: face at 4.10-4.70
    screen_image = None
    if 4.10 <= t < 4.70:
        screen_image = screen_face(t, frame, env, b, storm)
    # phone
    if t < 4.72:
        phone = phone_layer(t, frame, env, b, storm, transition, screen_image)
        # shadow
        sh = phone.getchannel("A").filter(ImageFilter.GaussianBlur(14))
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow.paste(Image.new("RGBA", (W, H), (0, 0, 0, 150)), (0, 0), sh)
        im.alpha_composite(shadow, (0, 14))
        if t < 0.55:
            u = clamp(t / 0.55)
            bm = scan_mask((W, H), u, (16, 24), seed=5, jitter=0.04)
            phone.putalpha(Image.composite(phone.getchannel("A"), Image.new("L", (W, H), 0), bm))
        im.alpha_composite(phone)
        if t < 0.55:
            yy = int(H * (1 - clamp(t / 0.55)))
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(gl).rectangle([0, max(0, yy - 2), W, min(H, yy + 2)],
                                         fill=(150, 225, 255, 160))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(3)))
        # screen scanlines / glare / flash
        im = screen_effects(im.convert("RGB"), t, frame, env, b, storm).convert("RGBA")
        if storm > 0.25 or b > 0.65:
            srain = rain_layer(t, frame, 0.65, seed=15, ncols=28, alpha_mul=0.9, foreground=True)
            sm = polygon_mask((W, H), ((100, 200), (540, 200), (540, 856), (100, 856)), feather=6)
            srain.putalpha(Image.composite(srain.getchannel("A"), Image.new("L", (W, H), 0), sm))
            im.alpha_composite(srain)
        im = key_flash(im.convert("RGB"), t, frame, b).convert("RGBA")
        # a few near rain glyphs over the phone
        if 4.10 <= t < 4.70:
            near_i = clamp(0.10 + 0.25 * b)
        else:
            near_i = clamp(0.46 + env["mid"][frame] * 0.5 + 0.6 * b + 0.3 * storm)
        near = rain_layer(t, frame, near_i, seed=9, ncols=40, alpha_mul=2.8, foreground=True)
        glow = near.filter(ImageFilter.GaussianBlur(2.0))
        rain_rgb = Image.new("RGB", (W, H), (0, 0, 0))
        rain_rgb.paste(glow, (0, 0), glow)
        im = screen_blend(im.convert("RGB"), rain_rgb).convert("RGBA")
        im.alpha_composite(near)
    # phone body ghost while the call window grows (behind the face panel)
    if 4.70 <= t < 4.74:
        phone = phone_layer(t, frame, env, b, storm, 1.0, None)
        phone.putalpha(phone.getchannel("A").point(lambda v: int(v * (1 - (t - 4.70) / 0.04))))
        im.alpha_composite(phone)
    # video-call window expansion
    if 4.70 <= t < 4.84:
        u = (t - 4.70) / 0.14
        im = draw_face_rect(im, t, u, b, storm, clamp((t - 4.80) / 0.05))
    # full character
    if reveal and t >= 4.80:
        im = draw_full_character(im, t, b, storm)
    # glitch scan wipe at the hand-off
    if 145 <= frame <= 146:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(layer)
        for k in range(3):
            yy = (frame * 137 + k * 260) % H
            dd.rectangle([0, yy, W, yy + 4], fill=(190, 240, 255, 110))
        layer = layer.filter(ImageFilter.GaussianBlur(2))
        im.alpha_composite(layer)
    # hero flash at 4.75
    if 141 <= frame <= 143:
        fl = Image.new("RGBA", (W, H), (240, 248, 255, 255))
        a = (0.25 if frame == 142 else 0.12)
        fl.putalpha(int(255 * a))
        im.alpha_composite(fl)
    # global scanlines / vignette
    out = im.convert("RGB")
    if t >= 4.86:
        out = scanlines(out, 3, 0.04)
        out = vignette(out, 0.18, 2.0)
        out = ImageEnhance.Brightness(out).enhance(1.16)
        out = ImageEnhance.Contrast(out).enhance(1.03)
    else:
        out = scanlines(out, 3, 0.07)
        out = vignette(out, 0.32, 2.0)
    # HUD fades out after the transition
    if t < 4.85:
        hud(out, t, frame, env, b, storm, transition, connected)
    else:
        d = ImageDraw.Draw(out)
        d.rectangle([0, 0, W, 30], fill=(4, 6, 12, int(228 * clamp((4.93 - t) / 0.08))))
    return out


def encode(args):
    RENDERS.mkdir(parents=True, exist_ok=True)
    out_size = args.size or "%dx%d" % (W, H)
    silent = RENDERS / ("phone-A-u3-%s-30fps-silent.mp4" % out_size)
    bgm_out = RENDERS / ("phone-A-u3-%s-30fps-bgm.mp4" % out_size)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
        "-r", str(FPS), "-i", "-", "-an",
    ]
    if args.size:
        # The 1440p window is 800x1350: exactly 5x the 160x270 phone grid.
        # Nearest keeps the pixel art 1:1; no second H.264 generation.
        cmd += ["-vf", "scale=%s:flags=neighbor" % out_size.replace("x", ":")]
    cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-g", str(FPS), "-movflags", "+faststart",
        str(silent),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for frame in range(FRAMES):
        img = render_frame(frame, reveal=not args.no_reveal)
        proc.stdin.write(img.tobytes())
        if not args.quiet and frame % 20 == 0:
            print("  frame %3d/%d" % (frame, FRAMES), flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    if args.no_bgm:
        return silent, None
    bgm = sorted((ROOT / "assets/audio").glob("*.mp3"))[0]
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(silent),
         "-ss", "0", "-t", "%.4f" % DURATION, "-i", str(bgm),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-t", "%.4f" % DURATION,
         "-movflags", "+faststart", str(bgm_out)], check=True,
    )
    return silent, bgm_out


def make_stills(count=8):
    STILLS.mkdir(parents=True, exist_ok=True)
    times = [0.2, 1.0, 1.6, 2.2, 3.3, 3.7, 4.2, 4.75, 4.9]
    paths = []
    for tt in times:
        fr = min(FRAMES - 1, int(round(tt * FPS)))
        im = render_frame(fr)
        p = STILLS / ("u3-%05.2f.png" % tt)
        im.save(p)
        paths.append((tt, p))
    return paths


def make_contact(stills):
    tw, th = 240, 405
    gap = 6
    im = Image.new("RGB", (gap + len(stills) * (tw + gap), th + 58), (11, 11, 18))
    d = ImageDraw.Draw(im)
    f = font(F_CJK, 16)
    d.text((gap, 4), "SHOT 1 / 01-CHAR-SEG1 · A / U3 — CALL ELYMS (glitch study)", font=font(F_CJK, 22), fill=(203, 166, 247))
    for i, (tt, p) in enumerate(stills):
        tile = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        x = gap + i * (tw + gap)
        im.paste(tile, (x, 50))
        d.text((x + 2, 30), "%.2fs" % tt, font=f, fill=(137, 220, 235))
    CONTACT.mkdir(parents=True, exist_ok=True)
    path = CONTACT / "phone-A-u3-contact.png"
    im.save(path)
    return path


def make_preview(bgm):
    out = RENDERS / "phone-A-u3-360x608-preview.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(bgm),
         "-vf", "scale=360:608:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", str(out)], check=True,
    )
    return out


def main(argv=None):
    global _assets, _env
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--size", default=None,
                    help="output size (e.g. 800x1350); default 640x1080")
    ap.add_argument("--silent-only", action="store_true",
                    help="encode the picture only and stop")
    ap.add_argument("--no-bgm", action="store_true")
    ap.add_argument("--no-reveal", action="store_true")
    ap.add_argument("--rebuild-env", action="store_true")
    ap.add_argument("--crf", type=int, default=15)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    _assets = ensure_assets(verbose=not args.quiet)
    upright._WALL = upright.build_wallpaper(_assets["plate"])
    _env = compute_env(rebuild=args.rebuild_env)
    if args.still is not None:
        fr = min(FRAMES - 1, int(round(args.still * FPS)))
        im = render_frame(fr)
        STILLS.mkdir(parents=True, exist_ok=True)
        p = STILLS / ("u3-still-%05.2f.png" % args.still)
        im.save(p)
        print(p)
        return p
    if args.all or args.silent_only:
        silent, bgm = encode(args)
        print(silent)
        if bgm:
            print(bgm)
        if args.silent_only:
            return silent
        stills = make_stills()
        contact = make_contact(stills)
        print(contact)
        preview = make_preview(bgm)
        print(preview)
        hero = STILLS / "u3-03.30.png"
        manifest = {
            "generated_by": "tools/shot1/seg1-phone-u3.py",
            "variant": "A / PIXEL / U3 inset",
            "frames": FRAMES, "fps": FPS, "duration_s": round(DURATION, 4),
            "video": {"width": W, "height": H},
            "files": {
                "silent": {"path": str(silent.relative_to(ROOT)),
                           "sha256": hashlib.sha256(silent.read_bytes()).hexdigest(),
                           "bytes": silent.stat().st_size},
                "bgm": {"path": str(bgm.relative_to(ROOT)),
                        "sha256": hashlib.sha256(bgm.read_bytes()).hexdigest(),
                        "bytes": bgm.stat().st_size},
                "preview": {"path": str(preview.relative_to(ROOT)),
                            "sha256": hashlib.sha256(preview.read_bytes()).hexdigest(),
                            "bytes": preview.stat().st_size},
                "contact": {"path": str(contact.relative_to(ROOT)),
                            "sha256": hashlib.sha256(contact.read_bytes()).hexdigest(),
                            "bytes": contact.stat().st_size},
                "hero": {"path": str(hero.relative_to(ROOT)),
                         "sha256": hashlib.sha256(hero.read_bytes()).hexdigest(),
                         "bytes": hero.stat().st_size},
                "audio_env": {"path": str((OUT / "audio_env.json").relative_to(ROOT)),
                              "sha256": hashlib.sha256((OUT / "audio_env.json").read_bytes()).hexdigest()},
            },
        }
        (OUT / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        return silent, bgm


if __name__ == "__main__":
    main()
