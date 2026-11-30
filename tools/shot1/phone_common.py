#!/usr/bin/env python3
"""Shared assets and drawing helpers for the Shot 1 seg1 phone-dial study.

The study replaces the 640x1080 ``01-char-seg1`` character pane (0.00-4.94 s)
with a phone-dial animation keyed to the BGM's six opening dial blips.

Everything is derived from one reference screenshot supplied by the initiator
(``assets/shot1/refs/phone-reference-2026-11-21.webp``):

* the screenshot is levelled, cropped to the lower shell, rotated a quarter
  turn counter-clockwise (portrait) and scaled to 640x1080;
* the same plate is downsampled to 160x270 for the pixel variant;
* the character pose is keyed out of the existing ``shot1-char-v2`` bundle and
  kept for the 4.70-4.93 s hand-off back into the film.

Cached assets live in ``work/shot1/phone-dial/assets`` (gitignored).
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "assets/shot1/refs/phone-reference-2026-11-21.webp"
CHAR = (ROOT / "work/shot1/bundles/shot1-char-v2/units/pose-04-idle/frames/0001.ppm")
CACHE = ROOT / "work/shot1/phone-dial/assets"

W, H = 640, 1080
FPS = 30
FRAMES = 148
DURATION = FRAMES / FPS  # 4.9333 s

# Screen glass quad on the portrait plate.  TL, TR, BR, BL.
SCREEN_QUAD = ((120, 338), (470, 250), (478, 716), (208, 786))
# Slightly larger polygon used to dim the whole glass, including the slivers
# that the warped UI rectangle does not cover.
SCREEN_MASK = ((104, 322), (486, 234), (496, 736), (190, 810))

# BGM dial blips.  Onsets measured from the 130 BPM master (see the doc):
# 1.584 / 1.854 / 2.146 / 2.560 / 2.888 / 3.252 s.
DIAL = (
    ("3", 1.584),
    ("1", 1.854),
    ("6", 2.146),
    ("6", 2.560),
    ("5", 2.888),
    ("1", 3.252),
)
KEY_FRAME = tuple(int(t * FPS + 1e-6) for _, t in DIAL)
DIAL_END = 3.272
CALLING = 3.30
CONNECTED = 4.10
AWAKE = 4.75
REVEAL = (4.70, 4.90)

# Catppuccin Mocha accents used by the terminal / pixel variants.
BASE = (30, 30, 46)
SURFACE0 = (49, 50, 68)
SURFACE2 = (88, 91, 112)
TEXT = (205, 214, 244)
SUBTEXT = (166, 173, 200)
OVERLAY = (108, 112, 134)
BLUE = (137, 180, 250)
SAPPHIRE = (116, 199, 236)
SKY = (137, 220, 235)
TEAL = (148, 226, 213)
GREEN = (166, 227, 161)
YELLOW = (249, 226, 175)
PEACH = (250, 179, 135)
MAUVE = (203, 166, 247)
PINK = (245, 194, 231)
LAVENDER = (180, 190, 254)
WHITE = (245, 247, 255)


# --------------------------------------------------------------------------- #
# small math helpers
# --------------------------------------------------------------------------- #

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def lerp(a, b, u):
    return a + (b - a) * u


def smoothstep(u: float) -> float:
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def ease_out(u: float) -> float:
    u = clamp(u)
    return 1.0 - (1.0 - u) ** 3


def hash01(*args) -> float:
    """Stable cheap hash in [0, 1)."""
    h = 2166136261
    for a in args:
        h ^= int(a) & 0xFFFFFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    return (h & 0xFFFFFF) / 0x1000000


def hexrgb(s: str):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, u):
    return tuple(int(round(lerp(a[i], b[i], u))) for i in range(3))


def block_mask(size, u, block=(16, 24), seed=7):
    """L -> L mask: blocks appear as u grows. u=1 -> all 255."""
    w, h = size
    bw, bh = block
    m = Image.new("L", (max(1, (w + bw - 1) // bw), max(1, (h + bh - 1) // bh)), 0)
    px = m.load()
    for by in range(m.height):
        for bx in range(m.width):
            v = hash01(seed, bx, by)
            if v < u * 1.08:
                px[bx, by] = 255
            elif v < u * 1.08 + 0.08:
                px[bx, by] = 96
    return m.resize((w, h), Image.NEAREST)


def scan_mask(size, u, block=(16, 24), seed=5, jitter=0.08, top_down=False):
    """L mask built by a noisy scan front. u=0 -> empty, u=1 -> full."""
    w, h = size
    bw, bh = block
    m = Image.new("L", (max(1, (w + bw - 1) // bw), max(1, (h + bh - 1) // bh)), 0)
    px = m.load()
    rows = m.height
    for by in range(rows):
        pos = (by + 0.5) / rows
        if top_down:
            edge = pos
        else:
            edge = 1.0 - pos
        for bx in range(m.width):
            n = hash01(seed, bx, by) - 0.5
            if u * (1.0 + jitter) > edge + n * jitter:
                px[bx, by] = 255
    return m.resize((w, h), Image.NEAREST)


# --------------------------------------------------------------------------- #
# pixel font (5x7, one pixel = one character cell)
# --------------------------------------------------------------------------- #

PIXEL_FONT = {
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "=": ("00000", "11111", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
}

PIXEL_FONT.update({c: PIXEL_FONT["?"] for c in "áéíóúñ"})


def text_w(text: str, scale=1, spacing=1) -> int:
    if not text:
        return 0
    sx = scale if isinstance(scale, int) else scale[0]
    step = spacing * max(1, sx // 2)
    return len(text) * 5 * sx + (len(text) - 1) * step


def draw_text(im, xy, text: str, color, scale=1, spacing=1):
    """Draw 5x7 pixel text.  ``scale`` may be an int or (sx, sy)."""
    d = ImageDraw.Draw(im)
    sx, sy = (scale, scale) if isinstance(scale, int) else scale
    x0, y0 = xy
    x = x0
    for ch in text.upper():
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT["?"])
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    d.rectangle(
                        [x + col * sx, y0 + row * sy,
                         x + col * sx + sx - 1, y0 + row * sy + sy - 1],
                        fill=color,
                    )
        x += 5 * sx + spacing * max(1, sx // 2)
    return x


def center_text(im, y, text, color, scale=1, spacing=1):
    w = text_w(text, scale, spacing)
    draw_text(im, ((im.width - w) // 2, y), text, color, scale, spacing)


# --------------------------------------------------------------------------- #
# geometry / warping
# --------------------------------------------------------------------------- #

def homography(src, dst):
    a, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    h = np.linalg.solve(np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64))
    return np.append(h, 1.0).reshape(3, 3)


def warp_to_screen(ui, size=(W, H), quad=SCREEN_QUAD, resample=Image.BICUBIC):
    """Map a rectangular UI canvas onto the phone glass quad."""
    uw, uh = ui.size
    h = homography(quad, [(0, 0), (uw, 0), (uw, uh), (0, uh)])
    h = h / h[2, 2]
    coeffs = tuple(h.flatten()[:8].tolist())
    return ui.convert("RGBA").transform(
        size, Image.PERSPECTIVE, coeffs, resample=resample, fillcolor=(0, 0, 0, 0)
    )


def polygon_mask(size, pts, feather=0.0, grow=0) -> Image.Image:
    ss = 2 if feather else 1
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    d = ImageDraw.Draw(m)
    if grow:
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        pts = [(cx + (x - cx) * (1 + grow), cy + (y - cy) * (1 + grow)) for x, y in pts]
    d.polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    if ss > 1:
        m = m.resize(size, Image.LANCZOS)
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return m


def darken_screen(im, color=(6, 5, 16), amount=0.6, quad=SCREEN_MASK):
    mask = polygon_mask(im.size, quad, feather=2.0)
    level = mask.point(lambda v: int(v * amount))
    dark = Image.new("RGB", im.size, color)
    return Image.composite(dark, im, level)


# --------------------------------------------------------------------------- #
# post effects
# --------------------------------------------------------------------------- #

def vignette(im, strength=0.45, power=2.2):
    w, h = im.size
    y, x = np.mgrid[0:h, 0:w]
    nx = (x - w / 2) / (w / 2)
    ny = (y - h / 2) / (h / 2)
    r = np.sqrt(nx * nx + ny * ny) / math.sqrt(2)
    v = 1.0 - strength * np.power(np.clip(r, 0, 1), power)
    a = np.asarray(im).astype(np.float32) * v[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def scanlines(im, period=4, alpha=0.12, phase=0):
    a = np.asarray(im).astype(np.float32)
    y = np.arange(a.shape[0])
    m = (1.0 - alpha) + alpha * (0.5 + 0.5 * np.cos(2 * math.pi * (y + phase) / period))
    a *= m[:, None, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def rgb_split(im, dx=2, dy=0):
    if not dx and not dy:
        return im
    a = np.asarray(im)
    r = np.roll(a[..., 0], (dy, dx), axis=(0, 1))
    b = np.roll(a[..., 2], (-dy, -dx), axis=(0, 1))
    out = a.copy()
    out[..., 0] = r
    out[..., 2] = b
    return Image.fromarray(out)


def row_glitch(im, seed, bands=3, amp=10, min_y=0, max_y=None):
    a = np.asarray(im).copy()
    h = a.shape[0]
    max_y = h if max_y is None else max_y
    for i in range(bands):
        y0 = int(lerp(min_y, max_y, hash01(seed, i, 1)))
        hgt = 2 + int(hash01(seed, i, 2) * 18)
        off = int((hash01(seed, i, 3) * 2 - 1) * amp)
        y1 = min(h, y0 + hgt)
        a[y0:y1] = np.roll(a[y0:y1], off, axis=1)
    return Image.fromarray(a)


def noisy(im, seed, amount=10):
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(np.int16)
    n = rng.integers(-amount, amount + 1, size=a.shape, dtype=np.int16)
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def screen_blend(base, layer):
    a = np.asarray(base).astype(np.float32) / 255.0
    b = np.asarray(layer).astype(np.float32) / 255.0
    return Image.fromarray(
        np.clip((1 - (1 - a) * (1 - b)) * 255, 0, 255).astype(np.uint8)
    )


def glow(im, radius=8, gain=0.9):
    g = im.filter(ImageFilter.GaussianBlur(radius))
    return screen_blend(im, Image.eval(g, lambda v: int(min(255, v * gain * 2))))


# --------------------------------------------------------------------------- #
# asset build
# --------------------------------------------------------------------------- #

def build_plate(ref: Path = REF) -> Image.Image:
    im = Image.open(ref).convert("RGB")
    # level the shell, crop to it, then turn 90 deg CCW so the oval gem is the
    # camera at the top and the heart gem is the home button at the bottom.
    rot = im.rotate(9.0, resample=Image.BICUBIC, center=(700, 460), expand=True)
    crop = rot.crop((168, 172, 1288, 837))  # 1120x665, ~9:16 portrait
    port = crop.rotate(90, expand=True)
    return port.resize((W, H), Image.LANCZOS)


def build_pixel_plate(plate: Image.Image) -> Image.Image:
    small = plate.resize((160, 270), Image.LANCZOS)
    small = ImageEnhance.Color(small).enhance(1.18)
    small = ImageEnhance.Contrast(small).enhance(1.08)
    small = ImageEnhance.Brightness(small).enhance(1.05)
    small = small.quantize(colors=40, method=Image.MEDIANCUT).convert("RGB")
    return small.resize((W, H), Image.NEAREST), small


def key_character(path: Path = CHAR) -> Image.Image:
    im = Image.open(path).convert("RGB")
    a = np.asarray(im)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    key = (r > 180) & (b > 180) & (g < 120)
    # only remove magenta that touches the frame border; keeps pink clothing
    lab, n = ndimage.label(key)
    edge = set(lab[0].tolist()) | set(lab[-1].tolist())
    edge |= set(lab[:, 0].tolist()) | set(lab[:, -1].tolist())
    edge.discard(0)
    m = np.isin(lab, list(edge))
    alpha = Image.fromarray(np.where(m, 0, 255).astype(np.uint8))
    alpha = alpha.resize((W, H), Image.NEAREST)
    out = im.resize((W, H), Image.NEAREST).convert("RGBA")
    out.putalpha(alpha)
    return out


def ensure_assets(rebuild=False, verbose=True):
    CACHE.mkdir(parents=True, exist_ok=True)
    plate_p = CACHE / "plate-640x1080.png"
    pixel_p = CACHE / "plate-pixel-640x1080.png"
    pixel_small_p = CACHE / "plate-pixel-160x270.png"
    char_p = CACHE / "char-pose04-rgba-640x1080.png"
    if rebuild or not plate_p.exists():
        plate = build_plate()
        plate.save(plate_p)
        if verbose:
            print("built", plate_p)
    else:
        plate = Image.open(plate_p).convert("RGB")
    if rebuild or not pixel_p.exists():
        pixel, small = build_pixel_plate(plate)
        pixel.save(pixel_p)
        small.save(pixel_small_p)
        if verbose:
            print("built", pixel_p)
    if rebuild or not char_p.exists():
        key_character().save(char_p)
        if verbose:
            print("built", char_p)
    return {
        "plate": plate,
        "pixel": Image.open(pixel_p).convert("RGB"),
        "char": Image.open(char_p).convert("RGBA"),
    }
