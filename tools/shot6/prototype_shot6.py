#!/usr/bin/env python3
"""Shot 6 · 《今天 / TODAY》 — preview renderer.

One desktop, zero cuts: 14:47 → 23:59, one node per beat, the world dims,
the clock stops, the shutter turns the whole canvas into a 4x4 contact sheet.

Timeline (222 frames @ 30 fps, 7.400 s):
  - 13 node landings on the measured kick transients: 3, 17, 31, 44, 58, 72,
    86, 100, 113, 130, 142, 155, 169 (+ the `No plans` clear on the vocal at 123)
  - 3 fill gestures: 176 (dim) / 186 (clock stops) / 197 (shutter)
  - the last 25 frames are a static contact sheet (the held breath before shot7)

The scene is authored in 1080p design px.  --2k renders 2560x1440 natively
(design coords x4/3, native glyphs, shot1 2560x33 bar, shot5 2K f456 handoff);
without it the renderer still produces the 1920x1080 v0.0.1/candidate proxy.

Run:
    work/shot2/.venv/bin/python tools/shot6/prototype_shot6.py --stills
    ... --sheet          in-film contact sheet still (frame 210)
    ... --preview        1280x720 preview
    ... --master         1920x1080 silent master
    ... --2k --master    2560x1440 silent master (shot6-v0.0.2 base)
    ... --2k --contact   4x4 2K review contact
    ... --gif
    ... --contact        1920x1080 review contact png (16 key frames)
"""

import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import (Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont,
                 ImageOps)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shot4"))
import prototype_stack as ps  # noqa: E402

ROOT = HERE.parents[1]
WORK = ROOT / "work/shot6/prototype"
BUNDLE = ROOT / "assets/bundles/shot0-2026-11-13"
REAL_BAR = ROOT / "work/shot5/assets/real-shell-bar.png"
SHOT5_LAST = ROOT / "work/shot6/assets/shot5-2k-last.png"
BG_CANDIDATES = [
    WORK / "assets/elyms1-bg.png",
    ROOT / "work/shot5/assets/elyms1-bg.png",
    ROOT / "work/shot4/seg2/stills/seg2-07.45.png",
]
SONG = ROOT / "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"

# ---------------------------------------------------------------- space
# The scene is authored in 1080p design px and rendered either at 1920x1080
# (review proxy / v0.0.1) or at 2560x1440 (the 2K master).  At 2K every
# coordinate is multiplied by 4/3 and every glyph is rendered at the device
# size -- the frame is never upscaled wholesale:
#
#     configure(2560)          # device canvas + scale
#     d = SD(base)             # draw with design coords on a device image
#     fn(F(12), True)     # 12 design px -> 16 device px, native
#     TWd(label, 12, True)     # measured width, back in design px
#
# Geometry (STAGE / CELLS / STRIP) stays in design px.  Tiles are allocated
# device-sized but laid out and drawn in design space through SD.

DW, DH = 1920, 1080
W, H = DW, DH
K = 1.0
BAR_H = 26
FPS = 30
NFRAMES = 222
DURATION = NFRAMES / FPS          # 7.400 s; the music ends at 7.382
BEAT = 60.0 / 130.0
BAR_2K = ROOT / "assets/bar/omarchy-shell-bar-2k-1.25x.png"
BG_2K = ROOT / "work/shot5/assets/elyms1-bg-2k.png"


def configure(width=1920):
    global W, H, K, BAR_H
    W = int(width)
    H = int(round(width * 9 / 16.0))
    K = W / float(DW)
    BAR_H = 33 if W >= 2560 else 26


def L(value):
    """Design px -> device px (coordinates and lengths)."""
    return int(round(value * K))


def F(px, floor=0):
    """Design font px -> native device font px (never an upscaled bitmap)."""
    return max(floor, int(round(px * K)))


def TWd(value, px, bold=False):
    """Text width in design px for a design-size font."""
    return ps.text_width(value, F(px), bold) / K


def fn(px, bold=False):
    """Design-size font -> native device font."""
    return ps.font(F(px), bold)


def tw(value, px, bold=False):
    return TWd(value, px, bold)


class SD:
    """Draw with design-space coordinates on a device-sized image.

    Fonts must already be device sized (build them with fn()/F()); text is
    self-advancing in design px so callers keep using design numbers.
    """

    __slots__ = ("im", "ox", "oy", "_d")

    def __init__(self, im, origin=(0, 0)):
        self.im = im
        self.ox, self.oy = origin
        self._d = ImageDraw.Draw(im)

    def _p(self, xy):
        ox, oy = self.ox, self.oy
        if xy and isinstance(xy[0], (tuple, list)):
            return [(int(round((ox + x) * K)), int(round((oy + y) * K)))
                    for x, y in xy]
        return tuple(int(round((ox + value) * K)) for value in xy)

    @staticmethod
    def _w(value):
        return max(1, int(round(value * K)))

    def rectangle(self, xy, fill=None, outline=None, width=1):
        return self._d.rectangle(self._p(xy), fill=fill, outline=outline,
                                 width=self._w(width))

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None,
                          width=1):
        return self._d.rounded_rectangle(
            self._p(xy), radius=self._w(max(radius, 0.1)), fill=fill,
            outline=outline, width=self._w(width))

    def line(self, xy, fill=None, width=1, joint=None):
        return self._d.line(self._p(xy), fill=fill, width=self._w(width),
                            joint=joint)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        return self._d.ellipse(self._p(xy), fill=fill, outline=outline,
                               width=self._w(width))

    def arc(self, xy, start, end, fill=None, width=1):
        return self._d.arc(self._p(xy), start, end, fill=fill,
                           width=self._w(width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        return self._d.polygon(self._p(xy), fill=fill, outline=outline,
                               width=self._w(width))

    def text(self, xy, value, font=None, fill=None, anchor=None, **kw):
        if "stroke_width" in kw:
            kw["stroke_width"] = self._w(kw["stroke_width"])
        return self._d.text(self._p(xy), value, font=font, fill=fill,
                            anchor=anchor, **kw)


def new(mode, size, color=None):
    """Allocate a layer whose logical (design) size is size."""
    return Image.new(mode, (max(1, L(size[0])), max(1, L(size[1]))), color)


def _comp(self, im, dest=(0, 0)):
    """alpha_composite with design-space destination coords."""
    return Image.Image.alpha_composite(
        self, im, (L(dest[0]), L(dest[1])))


def _dpaste(self, im, box=None, mask=None):
    """paste with design-space destination coords."""
    if box is None:
        return Image.Image.paste(self, im, None, mask)
    if len(box) == 2:
        box = (L(box[0]), L(box[1]))
    return Image.Image.paste(self, im, box, mask)


Image.Image.comp = _comp
Image.Image.dpaste = _dpaste

# ---------------------------------------------------------------- palette

def C(hexstr, a=255):
    v = hexstr.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), a)


INK = C("#f4eefc")
DIM = C("#8c84a8")
PURPLE = C("#b879e1")
PERI = C("#6488f0")
PINK = C("#ed91fb")
CYAN = C("#00f9e7")
MINT = C("#8ff0c0")
AMBER = C("#ffb45c")
CORAL = C("#ff6b7a")
GREEN = C("#afff96")
RED = C("#ff5c77")
PAPER = C("#f6f1ec")
PAPER_D = C("#e6ded2")

MONO_B = "#cdd6f4"

# ---------------------------------------------------------------- layout

STAGE = (110, 92, 1010, 940)
REGION = (1040, 92, 1860, 940)
BAR_H = 26
STRIP = (110, 956, 1860, 1044)

CELLS = [
    (1040, 92, 1425, 283),
    (1040, 482, 1230, 733),
    (1474, 482, 1860, 688),
    (1425, 92, 1651, 302),
    (1040, 733, 1248, 940),
    (1474, 688, 1690, 940),
    (1651, 92, 1860, 271),
    (1040, 283, 1425, 482),
    (1230, 482, 1474, 733),
    (1690, 688, 1860, 940),
    (1248, 733, 1474, 940),
    (1425, 302, 1651, 482),
    (1651, 271, 1860, 482),
]

# ---------------------------------------------------------------- timeline

BEAT_FRAMES = [0, 14, 28, 41, 55, 69, 83, 97, 111, 125, 138, 152,
               166, 180, 194, 208]
CLOCKS = ["14:47", "15:24", "16:00", "16:37", "17:14", "17:51", "18:27",
          "19:04", "19:41", "20:18", "20:54", "21:31", "22:08", "22:45",
          "23:59", "23:59"]
# clock jump frames: beat starts, plus the deliberate jump on fill 2
CLOCK_STEPS = [(0, "14:47"), (14, "15:24"), (28, "16:00"), (41, "16:37"),
               (55, "17:14"), (69, "17:51"), (83, "18:27"), (97, "19:04"),
               (111, "19:41"), (125, "20:18"), (138, "20:54"), (152, "21:31"),
               (166, "22:08"), (180, "22:45"), (186, "23:59")]

LAND = [3, 17, 31, 44, 58, 72, 86, 100, 113, 127, 142, 155, 169]
CLEAR = 123
STOP_CLOCK = 186
SHUTTER = 197
DIM_FROM = 176

NODES = [
    # (land frame, cell index, kind, title, clock label)
    (3,   0,  "still",   "still here",            "14:47"),
    (17,  3,  "fastfetch", "fastfetch",           "15:24"),
    (31,  7,  "reminder", "reminder",             "16:00"),
    (44,  11, "cliamp",   "cliamp",               "16:37"),
    (58,  12, "photos2",  "17:14",                "17:14"),
    (72,  1,  "nvim",     "nvim · today.md",      "17:51"),
    (86,  6,  "sunset",   "nightlight",           "18:27"),
    (100, 2,  "decks",    "notices",              "19:04"),
    (113, 8,  "btop",     "btop",                 "19:41"),
    (113, 9,  "cmatrix",  "cmatrix",              "19:41"),
    (123, 7,  "empty",    "",                     "20:18"),
    (127, 7,  "live",     "● LIVE",               "20:18"),
    (142, 5,  "ascii",    "transcode ascii",      "20:54"),
    (155, 4,  "cava",     "cava",                 "21:31"),
    (169, 10, "photos3",  "22:08",                "22:08"),
]

# per-beat stage pose: (unit key, frame offset)
POSES = [
    (0, "idle", (0, 90)), (14, "close", (0, 90)), (28, "wand", (0, 70)),
    (41, "idle", (0, 90)), (55, "wand", (0, 70)), (69, "side", (0, 90)),
    (83, "close", (0, 90)), (97, "full", (0, 90)), (111, "shut", (0, 90)),
    (125, "side", (0, 90)), (138, "close", (0, 90)), (152, "real", (0, 23)),
    (166, "side", (0, 90)), (180, "wand", (0, 70)), (194, "close", (0, 90)),
    (208, "close", (0, 90)),
]

TOASTS = [
    (31, 96, "reminder", "20:30 出门 · 4h 30m", CORAL),
    (CLEAR, 172, "reminders cleared", "no plans", MINT),
    (155, 190, "notifications silenced", "do not disturb", DIM),
]

CHIPS = [
    (31, 74, 7, "SUPER+CTRL+R"),
    (CLEAR, 152, 7, "SUPER+CTRL+SHIFT+R"),
    (155, 200, 4, "SUPER+CTRL+ALT+,"),
]

CAPTURE = [11, 25, 39, 52, 66, 80, 94, 108, 119, 135, 150, 163, 177, 190, 196]
# Q6: the 13th capture lands on the 13th beat (f169), before DIM_FROM=176.
CAPTURE_P1 = [11, 25, 39, 52, 66, 80, 94, 108, 119, 135, 150, 163, 169, 190, 196]

CURSOR = [
    (3, 1390, 196), (17, 1610, 232), (31, 1380, 380), (44, 1612, 452),
    (58, 1830, 452), (72, 1214, 700), (86, 1830, 252), (100, 1826, 664),
    (113, 1452, 700), (CLEAR, 1380, 380), (142, 1676, 916), (155, 1238, 916),
    (169, 1452, 916), (STOP_CLOCK, 960, 560),
]

UNITS = {
    "idle": "c02-pose-01-idle", "real": "c02-pose-02-real",
    "wand": "c02-pose-04-real", "magic": "c02-pose-05-real",
    "close": "c02-pose-06-idle", "shut": "c02-pose-07-idle",
    "side": "c02-pose-08-idle", "full": "c02-pose-09-idle",
}

# shot1-4 pose set (clean illustration, no console grid)
P0_UNITS = {
    "p01-idle": "pose-01-idle", "p01-talk": "pose-01-talk",
    "p02-idle": "pose-02-idle", "p03-idle": "pose-03-idle",
    "p04-idle": "pose-04-idle", "p04-talk": "pose-04-talk",
    "p05-boil": "pose-05-boil", "p05-idle": "pose-05-idle",
    "p06-idle": "pose-06-idle", "p06-talk": "pose-06-talk",
}

# Which art set each on-screen Elyms comes from.  live = the small ● LIVE slot,
# ascii = the transcode node, photos = the polaroids.
LOOKS = {
    "v1": {  # all c2 — one continuous console look
        "still": ("c2", "close", 14),
        "photos2": [("c2", "side", 30, "17:14"), ("c2", "magic", 6, "17:14")],
        "photos3": [("c2", "wand", 8, "17:14"), ("c2", "full", 20, "18:02"),
                    ("c2", "shut", 12, "22:08")],
        "live": [(127, "c2", "close", 0), (142, "c2", "real", 0),
                 (155, "c2", "side", 0), (169, "c2", "wand", 0),
                 (176, "c2", "close", 2)],
        "ascii": ("c2", "close", 40),
    },
    "v2": {  # photos = shot1-4 set, everything else c2  (recommended)
        "still": ("p0", "p06-talk", 40),
        "photos2": [("p0", "p05-boil", 10, "17:14"),
                    ("p0", "p01-talk", 30, "17:14")],
        "photos3": [("p0", "p04-talk", 20, "17:14"),
                    ("p0", "p02-idle", 10, "18:02"),
                    ("p0", "p06-idle", 30, "22:08")],
        "live": [(127, "c2", "close", 0), (142, "c2", "real", 0),
                 (155, "c2", "side", 0), (169, "c2", "wand", 0),
                 (176, "c2", "close", 2)],
        "ascii": ("c2", "close", 40),
    },
    "v3": {  # photos + live cam + ascii from the shot1-4 set
        "still": ("p0", "p06-talk", 40),
        "photos2": [("p0", "p05-boil", 10, "17:14"),
                    ("p0", "p01-talk", 30, "17:14")],
        "photos3": [("p0", "p04-talk", 20, "17:14"),
                    ("p0", "p02-idle", 10, "18:02"),
                    ("p0", "p06-idle", 30, "22:08")],
        "live": [(127, "p0", "p06-talk", 0), (142, "p0", "p01-talk", 0),
                 (155, "p0", "p05-boil", 0), (169, "p0", "p04-talk", 0),
                 (176, "p0", "p06-idle", 0)],
        "ascii": ("p0", "p06-talk", 40),
    },
}


# ---------------------------------------------------------------- helpers

def load_unit(name):
    files = sorted((BUNDLE / "units" / name / "frames").glob("*.ppm"))
    return [Image.open(f).convert("RGB") for f in files]


def fit_cover(im, box):
    """box is a design-size box; returns the device-sized cover crop."""
    bw, bh = max(1, L(box[0])), max(1, L(box[1]))
    sc = max(bw / im.width, bh / im.height)
    nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    im = im.resize((nw, nh), Image.BILINEAR)
    return im.crop(((nw - bw) // 2, (nh - bh) // 2,
                    (nw - bw) // 2 + bw, (nh - bh) // 2 + bh))


def fit_contain(im, box):
    """box is a design-size box; NEAREST keeps the c2 pixel feel at 2K."""
    bw, bh = max(1, L(box[0])), max(1, L(box[1]))
    sc = min(bw / im.width, bh / im.height)
    nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    return im.resize((nw, nh), Image.NEAREST)


def t(d, x, y, s, px, color, bold=False, anchor="ls"):
    """Draw a design-size string; glyphs are native, advance stays design px."""
    if not s:
        return
    if anchor[0] == "r":
        x -= tw(s, px, bold)
        anchor = "l" + anchor[1]
    elif anchor[0] == "m":
        x -= tw(s, px, bold) / 2.0
        anchor = "l" + anchor[1]
    for ch in s:
        fnt = ps.font(F(px), bold, ps.is_cjk(ch))
        d.text((x, y), ch, font=fnt, fill=color, anchor=anchor)
        x += fnt.getlength(ch) / K


def smooth(v):
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def ease_out(v):
    v = max(0.0, min(1.0, v))
    return 1 - (1 - v) ** 3


def lerp(a, b, k):
    return a + (b - a) * k


def shadow_box(size, rect, radius=14, blur=16, alpha=120, off=(0, 8)):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = SD(layer)
    x0, y0, x1, y1 = rect
    d.rounded_rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]),
                        radius=radius, fill=(0, 0, 0, alpha))
    return layer.filter(ImageFilter.GaussianBlur(F(blur)))


def glass(rect, radius=12, alpha=236, title_h=22, title="", dot=None):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    layer = new("RGBA", (w, h), (0, 0, 0, 0))
    d = SD(layer)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius,
                        fill=(17, 17, 27, alpha), outline=(69, 71, 90, 225))
    if title_h:
        d.rounded_rectangle((0, 0, w - 1, title_h), radius=radius,
                            fill=(24, 24, 37, 246))
        d.rectangle((0, title_h - radius, w - 1, title_h),
                    fill=(24, 24, 37, 246))
        d.line((0, title_h, w - 1, title_h), fill=(69, 71, 90, 170))
        if dot:
            d.ellipse((7, title_h // 2 - 2, 11, title_h // 2 + 2), fill=dot)
            tx = 16
        else:
            tx = 10
        t(d, tx, title_h - 6, title, 10, C("#cdd6f4"), bold=True)
    return layer


def frame_ring(layer, radius=14):
    """Dark seam so adjacent dwindle cells read as separate windows."""
    w, h = layer.width / K, layer.height / K
    d = SD(layer)
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=radius,
                        outline=(6, 5, 10, 235), width=4)


def paper_card(size, border=7, cap=15):
    w, h = size
    card = new("RGBA", (w, h), (0, 0, 0, 0))
    d = SD(card)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=4, fill=PAPER)
    d.rectangle((0, h - cap - 2, w - 1, h - 1), fill=PAPER)
    d.rounded_rectangle((0, h - cap - 2, w - 1, h - 1), radius=4, fill=PAPER)
    return card


def polaroid(im, size, label="", stamp="", tilt=0.0):
    w, h = size
    border, cap = max(6, w // 26), max(16, h // 9)
    card = paper_card((w, h), border, cap)
    inner = (w - border * 2, h - border * 2 - cap)
    card.dpaste(fit_cover(im, inner), (border, border))
    d = SD(card)
    if label:
        t(d, border + 1, h - 5, label, max(9, w // 34), (38, 34, 46), bold=True)
    if stamp:
        t(d, w - border - 1, h - 5, stamp, max(8, w // 40), (110, 100, 120),
          anchor="rs")
    if tilt:
        card = card.rotate(tilt, expand=True, resample=Image.BICUBIC)
    return card


# ---------------------------------------------------------------- renderer

class Shot6:
    def __init__(self, look="v2", pass1=False):
        self.look = look
        self.pass1 = pass1
        self.spec = LOOKS[look]
        self.frames = {k: load_unit(v) for k, v in UNITS.items()}
        self.p0 = {k: load_unit(v) for k, v in P0_UNITS.items()}
        candidates = ([BG_2K] if K > 1 else []) + BG_CANDIDATES
        bg_path = next((p for p in candidates if p.exists()), None)
        if bg_path is None:
            raise SystemExit("elyms1 background not found; tried %s" %
                             ", ".join(str(p) for p in candidates))
        self.bg = Image.open(bg_path).convert("RGB")
        if self.bg.size != (W, H):
            self.bg = self.bg.resize((W, H), Image.LANCZOS)
        self.cover = {}
        for k, frames in self.frames.items():
            src = frames[0]
            cov = fit_cover(src, (STAGE[2] - STAGE[0] - 4,
                                  STAGE[3] - STAGE[1] - 36))
            cov = cov.filter(ImageFilter.GaussianBlur(F(16)))
            cov = ImageEnhance.Brightness(cov).enhance(0.5)
            cov = ImageEnhance.Color(cov).enhance(1.05)
            self.cover[k] = cov
        self.cava_v = [self.build_cava(v) for v in range(8)]
        self.cliamp_v = [self.build_cliamp(v) for v in range(8)]
        self.matrix_v = self.build_matrix()
        self.tiles = {}
        for land, cell, kind, title, clock in NODES:
            if kind == "live":
                continue
            self.tiles[(land, cell)] = self.build_node(kind, CELLS[cell],
                                                       title, clock)
        self.bar_base = self.build_bar_base()
        self.thumbs = {}
        self.strip_cache = {}
        self.captured = set()
        self.capture = CAPTURE_P1 if pass1 else CAPTURE
        self.sheet = None
        self.seam = None
        if pass1:
            if SHOT5_LAST.exists():
                seam = Image.open(SHOT5_LAST).convert("RGB")
                if seam.size != (W, H):
                    seam = seam.resize((W, H), Image.LANCZOS)
                self.seam = seam
            else:
                print("warning: missing %s; pass1 seam disabled" % SHOT5_LAST)

    # ------------------------------------------------------------ nodes
    WINDOW_KINDS = {"fastfetch", "nvim", "btop", "cmatrix", "cliamp", "cava"}

    def build_node(self, kind, rect, title, clock):
        layer = self._build_node(kind, rect, title, clock)
        if kind in self.WINDOW_KINDS:
            frame_ring(layer)
        return layer

    def build_reminder(self, rect, f):
        """Q8: relative time follows the story clock."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        layer = new("RGBA", (w, h), (0, 0, 0, 0))
        d = SD(layer)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=12,
                            fill=(26, 16, 24, 244),
                            outline=(255, 107, 122, 235), width=2)
        d.rectangle((0, 16, 4, h - 16), fill=CORAL)
        t(d, 16, 24, "▲ reminder", 11, CORAL, bold=True)
        t(d, 16, 64, "20:30", 34, INK, bold=True)
        t(d, 16, 92, "出门", 20, C("#ffd9dd"), bold=True)
        hh, mm = [int(v) for v in self.clock_at(f).split(":")]
        remain = max(0, 20 * 60 + 30 - (hh * 60 + mm))
        if remain >= 60:
            rel = "in %dh %02dm" % (remain // 60, remain % 60)
        else:
            rel = "in %dm" % remain
        t(d, 16, h - 30, rel + " · omarchy reminder", 9, DIM)
        t(d, w - 14, 24, "16:00", 9, DIM, anchor="rs")
        return layer

    def build_nvim(self, rect, f):
        """Q9: type `no plans` after the window lands."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        layer = glass((0, 0, w, h), 12, 240, 20, "nvim · today.md", dot=GREEN)
        d = SD(layer)
        age = max(0, f - 72)
        typed = "no plans"[:min(8, max(0, int(age / 1.1)))]
        for i, line in enumerate(["~", "~", "-- today", "", "~"]):
            y = 40 + i * 17
            t(d, 8, y, str(i + 1), 9, (110, 104, 130))
            if i == 3:
                t(d, 34, y, typed, 10, GREEN, bold=True)
                cx = 34 + int(tw(typed, 10, True)) + 2
                d.rectangle((cx, y - 10, cx + 6, y + 2), fill=GREEN)
            else:
                col = DIM if line == "~" else (200, 190, 220)
                t(d, 34, y, line, 10, col, bold=(line == "no plans"))
        t(d, 8, h - 8, "-- NORMAL --", 8, (120, 230, 200))
        t(d, w - 8, h - 8, "ln 4", 8, DIM, anchor="rs")
        frame_ring(layer)
        return layer

    def build_btop(self, rect, f):
        """C2: bars breathe by ±1%; the window stays a monitor, not a graph."""
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        layer = glass((0, 0, w, h), 12, 242, 20, "btop", dot=GREEN)
        d = SD(layer)
        rows = [("cpu", 0.62, PERI), ("mem", 0.48, PINK),
                ("gpu", 0.71, CYAN), ("net", 0.36, GREEN)]
        for i, (name, base, col) in enumerate(rows):
            v = max(0.0, min(1.0, base + 0.012 *
                              math.sin(f * 0.35 + i * 1.7)))
            y = 38 + i * 26
            t(d, 10, y, name, 9, DIM)
            d.rounded_rectangle((40, y - 7, w - 46, y), radius=3,
                                fill=(38, 34, 52))
            d.rounded_rectangle((40, y - 7, 40 + int((w - 86) * v), y),
                                radius=3, fill=col)
            t(d, w - 8, y, "%d%%" % round(v * 100), 8, INK, anchor="rs")
        pts = []
        for i in range(40):
            yy = h - 16 - int(16 * (0.5 + 0.5 * math.sin(i * 0.7)))
            pts.append((10 + i * ((w - 20) / 39), yy))
        d.line(pts, fill=(120, 230, 200, 200), width=1)
        frame_ring(layer)
        return layer

    def _build_node(self, kind, rect, title, clock):
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        layer = new("RGBA", (w, h), (0, 0, 0, 0))
        if kind == "still":
            card = polaroid(self.img(self.spec["still"]), (w, h), "14:47",
                            "01", tilt=-2.0)
            layer.comp(card, ((w - int(card.width / K)) // 2,
                              (h - int(card.height / K)) // 2))
            return layer
        if kind == "photos2":
            cw, ch = (w - 14) // 2, h - 10
            for i, (which, key, fr, lab) in enumerate(self.spec["photos2"]):
                card = polaroid(self.img((which, key, fr)), (cw, ch), lab,
                                "0%d" % (2 + i), tilt=-3 + i * 6)
                layer.comp(card, (4 + i * (cw + 6) - 4,
                                  (h - int(card.height / K)) // 2))
            return layer
        if kind == "photos3":
            cw, ch = int(w * 0.5), int(h * 0.86)
            for i, (which, key, fr, lab) in enumerate(self.spec["photos3"]):
                tl = [-4, 3, -1][i]
                card = polaroid(self.img((which, key, fr)), (cw, ch),
                                "" if self.pass1 else lab, "", tilt=tl)
                layer.comp(card, (8 + i * int(w * 0.16),
                                  (h - int(card.height / K)) // 2 + i * 4))
            if self.pass1:
                d = SD(layer)
                d.rounded_rectangle((8, h - 17, w - 8, h - 3), radius=4,
                                    fill=(20, 16, 28, 205))
                t(d, w // 2, h - 9, "17:14 · 18:02 · 22:08", 7,
                  (235, 228, 248), anchor="ms")
            return layer
        if kind == "ascii":
            layer = glass((0, 0, w, h), 12, 240, 20, "transcode ascii",
                          dot=GREEN)
            src = self.img(self.spec["ascii"])
            # head crop: the transcode is a portrait, not the whole frame
            hw, hh = src.size
            side = int(min(hw * 0.78, hh * 0.72))
            cx, cy = hw // 2, int(hh * 0.34)
            box = (max(0, cx - side // 2), max(0, cy - side // 2),
                   min(hw, cx + side // 2), min(hh, cy + side // 2))
            src = src.crop(box)
            cols, rows = 30, 24
            gw, gh = w - 12, h - 42
            cw, ch = gw / cols, gh / rows
            small = src.convert("L").resize((cols, rows), Image.BILINEAR)
            px = small.load()
            ramp = " .:-=+*#%@"
            d = SD(layer)
            d.rectangle((4, 21, w - 5, h - 17), fill=(4, 8, 7, 255))
            for yy in range(rows):
                for xx in range(cols):
                    v = px[xx, yy]
                    if v < 22:
                        continue
                    g = ramp[min(len(ramp) - 1, int(v / 255 * (len(ramp) - 1)))]
                    if g == " ":
                        continue
                    col = (int(140 + 115 * v / 255), 255,
                           int(170 + 60 * v / 255), 235)
                    d.text((6 + xx * cw, 23 + yy * ch), g, font=fn(8),
                           fill=col)
            caption = ("cells 30x24 · 720" if self.pass1
                       else "cells 160x90 · 14,400")
            d.text((5, h - 6), caption, font=fn(7),
                   fill=(120, 230, 200))
            frame_ring(layer)
            return layer
        if kind == "reminder":
            d = SD(layer)
            d.rounded_rectangle((0, 0, w - 1, h - 1), radius=12,
                                fill=(26, 16, 24, 244),
                                outline=(255, 107, 122, 235), width=2)
            d.rectangle((0, 16, 4, h - 16), fill=CORAL)
            t(d, 16, 24, "▲ reminder", 11, CORAL, bold=True)
            t(d, 16, 64, "20:30", 34, INK, bold=True)
            t(d, 16, 92, "出门", 20, C("#ffd9dd"), bold=True)
            t(d, 16, h - 30, "in 4h 30m · omarchy reminder", 9, DIM)
            t(d, w - 14, 24, "16:00", 9, DIM, anchor="rs")
            return layer
        if kind == "empty":
            d = SD(layer)
            d.rounded_rectangle((2, 2, w - 3, h - 3), radius=12,
                                fill=(10, 9, 15, 120),
                                outline=(120, 112, 140, 150), width=1)
            for x in range(10, w - 10, 12):
                d.line((x, 8, min(x + 6, w - 10), 8), fill=(110, 104, 128, 110))
                d.line((x, h - 9, min(x + 6, w - 10), h - 9),
                       fill=(110, 104, 128, 110))
            t(d, w // 2, h // 2 + 8, "—", 30, (150, 142, 168), anchor="ms")
            t(d, w // 2, h - 14, "no plans", 9, (150, 142, 168), anchor="ms")
            return layer
        if kind == "live":
            layer = glass((0, 0, w, h), 12, 240, 20, "● LIVE", dot=RED)
            return layer
        # window kinds
        titles = {"fastfetch": ("fastfetch", None), "nvim": ("nvim · today.md", GREEN),
                  "btop": ("btop", None), "cmatrix": ("cmatrix", GREEN),
                  "decks": ("notices", CORAL), "cliamp": ("cliamp", PINK),
                  "numeric": ("", None)}
        if kind in ("cliamp",):
            layer = glass((0, 0, w, h), 12, 238, 20, "cliamp", dot=PINK)
            body = (w, h - 20)
            layer.comp(self.cliamp_v[0], (0, 20))
            return layer
        if kind == "cava":
            layer = glass((0, 0, w, h), 12, 238, 20, "cava // Here we are again",
                          dot=PINK)
            layer.comp(self.cava_v[0], (0, 20))
            return layer
        if kind == "decks":
            return self.build_decks(w, h)
        if kind == "btop":
            layer = glass((0, 0, w, h), 12, 242, 20, "btop", dot=GREEN)
            d = SD(layer)
            rows = [("cpu", 0.62, PERI), ("mem", 0.48, PINK),
                    ("gpu", 0.71, CYAN), ("net", 0.36, GREEN)]
            for i, (name, v, col) in enumerate(rows):
                y = 38 + i * 26
                t(d, 10, y, name, 9, DIM)
                d.rounded_rectangle((40, y - 7, w - 46, y), radius=3,
                                    fill=(38, 34, 52))
                d.rounded_rectangle((40, y - 7, 40 + int((w - 86) * v), y),
                                    radius=3, fill=col)
                t(d, w - 8, y, "%d%%" % int(v * 100), 8, INK, anchor="rs")
            # sparkline
            pts = []
            for i in range(40):
                yy = h - 16 - int(16 * (0.5 + 0.5 * math.sin(i * 0.7)))
                pts.append((10 + i * ((w - 20) / 39), yy))
            d.line(pts, fill=(120, 230, 200, 200), width=1)
            return layer
        if kind == "cmatrix":
            layer = glass((0, 0, w, h), 12, 232, 20, "cmatrix", dot=GREEN)
            mat = self.matrix_v
            layer.comp(mat.crop((0, L(40), L(w - 2), L(h - 20))), (1, 20))
            return layer
        if kind == "nvim":
            layer = glass((0, 0, w, h), 12, 240, 20, "nvim · today.md", dot=GREEN)
            d = SD(layer)
            lines = ["~", "~", "-- today", "no plans", "~"]
            for i, line in enumerate(lines):
                y = 40 + i * 17
                t(d, 8, y, str(i + 1), 9, (110, 104, 130))
                col = GREEN if line == "no plans" else (
                    DIM if line == "~" else (200, 190, 220))
                t(d, 34, y, line, 10, col, bold=(line == "no plans"))
            d.rectangle((34 + 66, 40 + 3 * 17 - 10, 34 + 72, 40 + 4 * 17 - 2),
                        fill=GREEN)
            t(d, 8, h - 8, "-- NORMAL --", 8, (120, 230, 200))
            t(d, w - 8, h - 8, "ln 4", 8, DIM, anchor="rs")
            return layer
        if kind == "fastfetch":
            layer = glass((0, 0, w, h), 12, 238, 20, "fastfetch", dot=PERI)
            d = SD(layer)
            px = self.frames["close"][6].resize((L(34), L(40)), Image.NEAREST)
            layer.comp(px.convert("RGBA"), (8, 30))
            rows = [("OS", "Omarchy 3.5"), ("Kernel", "6.16.1"),
                    ("Uptime", "1 day, 3 hrs"), ("Theme", "elyms"),
                    ("WM", "Hyprland"), ("Shell", "quickshell")]
            for i, (k, v) in enumerate(rows):
                y = 38 + i * 19
                t(d, 50, y, k, 8, DIM)
                t(d, 50, y + 9, v, 9, INK)
            t(d, w - 8, h - 8, "boot 14:47" if self.pass1 else "14:47",
              8, DIM, anchor="rs")
            return layer
        if kind == "sunset":
            layer = new("RGBA", (w, h), (0, 0, 0, 0))
            grad = Image.new("RGB", (1, L(h)))
            for yy in range(L(h)):
                k = yy / max(1, L(h) - 1)
                grad.putpixel((0, yy), (int(lerp(255, 92, k)),
                                        int(lerp(168, 54, k)),
                                        int(lerp(92, 84, k))))
            layer.dpaste(grad.resize((L(w), L(h)), Image.BILINEAR), (0, 0))
            d = SD(layer)
            cx, cy, r = w // 2, int(h * 0.52), int(w * 0.15)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 226, 160, 230))
            for i in range(6):
                yy = cy + r + 8 + i * 9
                d.rectangle((0, yy, w, yy + 4), fill=(255, 190, 120, 60 - i * 8))
            t(d, 12, 20, "18:27", 20, (46, 24, 30), bold=True)
            t(d, 12, 38, "nightlight · 4000K", 9, (60, 34, 40))
            if self.pass1:
                t(d, 12, h - 12, "sunset 18:31", 9, (34, 16, 22), bold=True)
            else:
                t(d, 12, h - 12, "sunset 18:31", 8, (60, 34, 40))
            d.rounded_rectangle((0, 0, w - 1, h - 1), radius=12,
                                outline=(255, 200, 140, 160), width=1)
            return layer
        return layer

    def build_decks(self, w, h, f=None):
        layer = new("RGBA", (w, h), (0, 0, 0, 0))
        items = [("chat", "3 unread", PINK), ("calendar", "19:30 会议", CORAL),
                 ("battery", "12%", AMBER)]
        late = f is not None and self.clock_at(f) >= "19:30"
        for i, (app, msg, col) in enumerate(items):
            card = new("RGBA", (w - 34, 52), (0, 0, 0, 0))
            d = SD(card)
            d.rounded_rectangle((0, 0, w - 34 - 1, 51), radius=10,
                                fill=(22, 20, 32, 244),
                                outline=col[:3] + (200,))
            d.rounded_rectangle((0, 0, 4, 51), radius=2, fill=col)
            t(d, 12, 18, app, 10, col, bold=True)
            t(d, 12, 36, msg, 11, INK)
            stamp = "missed" if (app == "calendar" and late) else "now"
            t(d, w - 34 - 10, 16, stamp, 8, DIM, anchor="rs")
            x = 10 + i * 12
            y = 8 + i * 56
            layer.comp(card, (x, y))
        return layer

    def build_cliamp(self, v):
        w, h = CELLS[11][2] - CELLS[11][0], CELLS[11][3] - CELLS[11][1] - 20
        layer = new("RGBA", (w, h), (0, 0, 0, 0))
        d = SD(layer)
        d.rectangle((0, 0, w, 26), fill=(28, 18, 34, 220))
        t(d, 8, 18, "▶ Here we are again", 10, PINK, bold=True)
        t(d, 8, 42, "CielA" if self.pass1 else "CielA · 01:12", 9, DIM)
        base = h - 34 if self.pass1 else h - 26
        n = 15
        for i in range(n):
            bh = int(10 + 34 * abs(math.sin((i * 0.9 + v * 0.7))))
            x = 8 + i * ((w - 16) / n)
            d.rectangle((x, base - bh, x + (w - 16) / n - 3, base),
                        fill=(PINK if i % 3 else CYAN)[:3] + (210,))
        bar0 = h - 16 if self.pass1 else h - 20
        bar1 = h - 6 if self.pass1 else h - 8
        d.rectangle((8, bar0, w - 8, bar1), fill=(38, 30, 46))
        d.rectangle((8, bar0, 8 + int((w - 16) * 0.32), bar1), fill=PINK)
        t(d, 8, h - 22, "01:12 / 03:44", 8, DIM)
        return layer

    def build_cava(self, v):
        w, h = CELLS[4][2] - CELLS[4][0], CELLS[4][3] - CELLS[4][1] - 20
        layer = new("RGBA", (w, h), (0, 0, 0, 0))
        d = SD(layer)
        n = 18
        for i in range(n):
            bh = int(6 + (h - 26) * abs(math.sin(i * 0.55 + v * 0.8))
                     * (0.6 + 0.4 * math.sin(i * 0.2)))
            x = 6 + i * ((w - 12) / n)
            y1 = h - 8
            d.rectangle((x, y1 - bh, x + (w - 12) / n - 3, y1),
                        fill=(CYAN if i % 2 else MINT)[:3] + (200,))
            d.rectangle((x, min(y1 - bh - 6, y1 - 2),
                         x + (w - 12) / n - 3, min(y1 - bh - 2, y1 - 1)),
                        fill=(255, 255, 255, 170))
        t(d, 8, h - 8, "128 kbps", 7, DIM)
        return layer

    def build_matrix(self):
        x0, y0, x1, y1 = CELLS[9]
        w, h = x1 - x0, y1 - y0
        tall = new("RGBA", (w, h * 2), (0, 0, 0, 0))
        d = SD(tall)
        rng = np.random.default_rng(6)
        step = 9
        for col in range(2, w - 6, step):
            for row in range(0, h * 2, 11):
                if rng.random() < 0.55:
                    ch = "01"[int(rng.random() > 0.5)]
                    a = int(40 + 150 * rng.random())
                    d.text((col, row), ch, font=fn(8),
                           fill=(110, 255, 170, a))
        return tall

    def img(self, spec):
        """(set, key, frame) -> PIL image from the c2 or shot1-4 pose bank."""
        which, key, fr = spec
        bank = self.frames if which == "c2" else self.p0
        frames = bank[key]
        return frames[int(fr) % len(frames)]

    def live_pose(self, f):
        cur = self.spec["live"][0]
        for entry in self.spec["live"]:
            if f >= entry[0]:
                cur = entry
        return cur

    def build_bar_base(self):
        """Real Omarchy shell bar, baked clock/date patched out.

        2K: the shot1 capture (2560x33) used natively, exactly like shot5's
        2K master -- only the baked '周六 21 11月 16:01' glyph box
        (x 1206-1352) is covered with a clean slice of the same blur; the
        coffee cup (1180-1195) and the weather icons (1364-1465) stay, so the
        bar keeps reading as a real capture.

        1080p: the legacy 1920x26 capture with the right cluster patched.
        """
        if K > 1:
            if not BAR_2K.exists():
                return None
            bar = Image.open(BAR_2K).convert("RGBA")
            if bar.size != (W, BAR_H):
                bar = bar.resize((W, BAR_H), Image.LANCZOS)
            left, right = 1206, 1352
            clean = bar.crop((1100, 0, 1178, BAR_H)).resize(
                (right - left, BAR_H), Image.LANCZOS)
            mask = Image.new("L", (right - left, BAR_H), 255)
            dm = ImageDraw.Draw(mask)
            feather = 10
            for i in range(feather):
                alpha = int(255 * i / feather)
                dm.line((i, 0, i, BAR_H), fill=alpha)
                dm.line((right - left - 1 - i, 0,
                         right - left - 1 - i, BAR_H), fill=alpha)
            bar.paste(clean, (left, 0), mask)
            return bar
        if not REAL_BAR.exists():
            return None
        bar = Image.open(REAL_BAR).convert("RGBA")
        if bar.size != (W, BAR_H):
            bar = ImageOps.fit(bar, (W, BAR_H), Image.LANCZOS)
        clean = bar.crop((1490, 0, 1620, BAR_H)).resize((295, BAR_H),
                                                        Image.LANCZOS)
        mask = Image.new("L", (295, BAR_H), 255)
        dm = ImageDraw.Draw(mask)
        for i in range(44):
            dm.line((i, 0, i, BAR_H), fill=int(255 * i / 44))
        bar.paste(clean, (1625, 0), mask)
        grad = Image.new("RGBA", (W, BAR_H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(grad)
        for x in range(1500, W):
            k = (x - 1500) / (W - 1500)
            dg.line((x, 0, x, BAR_H), fill=(10, 8, 16, int(70 * k)))
        bar.alpha_composite(grad)
        return bar

    # ------------------------------------------------------------ stage
    def draw_stage(self, base, f):
        t0 = f / FPS
        key, off = self.pose_at(f)
        x0, y0, x1, y1 = STAGE
        base.comp(shadow_box((W, H), STAGE, 16, 22, 140, (0, 12)))
        panel = glass(STAGE, 16, 242, 32, "stage://elyms", dot=RED)
        base.comp(panel, (x0, y0))
        d = SD(base)
        t(d, x0 + STAGE[2] - x0 - 14, y0 + 21, "● REC", 11, RED, bold=True,
          anchor="rm")
        fmt = "1440p // 30fps" if K > 1 else "1080p // 30fps"
        if self.pass1:
            title_w = int(tw("stage://elyms", 10, True))
            t(d, x0 + 16 + title_w + 18, y0 + 16, fmt, 9,
              (150, 140, 170))
        else:
            t(d, x0 + 14, y0 + 21, fmt, 9, (150, 140, 170))
        top = y0 + 32
        cw, ch = x1 - x0 - 4, y1 - top - 4
        cov = self.cover[key]
        base.dpaste(cov, (x0 + 2, top + 2))
        frames = self.frames[key]
        src = frames[(int(t0 * 30) + off[1]) % len(frames)]
        pose = fit_contain(src, (cw, ch))
        pose = ImageEnhance.Brightness(pose).enhance(0.95)
        base.comp(pose.convert("RGBA"),
                  (x0 + 2 + (cw - int(pose.width / K)) // 2,
                   top + 2 + (ch - int(pose.height / K)) // 2))
        d = SD(base)
        for yy in range(top, y1, 6):
            d.line((x0 + 2, yy, x1 - 2, yy), fill=(0, 0, 0, 8))
        d.rounded_rectangle((x0 + 1, top + 1, x1 - 1, y1 - 1), radius=12,
                            outline=(120, 90, 160, 90))
        if self.pass1:
            take = max(1, self.landed(f))
            t(d, x0 + 16, y1 - 14, "TAKE %02d / 13" % take, 9,
              (180, 170, 200), bold=True)
        else:
            t(d, x0 + 16, y1 - 14, "TAKE %02d / 16" %
              max(1, self.landed(f) + 1), 9, (180, 170, 200), bold=True)
        t(d, x1 - 16, y1 - 14, "frame %04d" % f, 9, (150, 140, 170), anchor="rs")

    def pose_at(self, f):
        key, off = "idle", (0, 90)
        for fr, k, o in POSES:
            if f >= fr:
                key, off = k, o
        return key, off

    # ------------------------------------------------------------ bar
    def draw_bar(self, base, f):
        d = SD(base)
        if self.bar_base is not None:
            base.comp(self.bar_base, (0, 0))
        else:
            d.rectangle((0, 0, W, BAR_H), fill=(11, 9, 18, 208))
            d.line((0, BAR_H - 1, W, BAR_H - 1), fill=(120, 105, 150, 130))
        # centre label
        label = "desktop://today"
        scr = self.clock_scramble(f)
        clock = self.clock_at(f)
        date = "周六 21 11月" if self.pass1 else "周五 20 11月"
        if K > 1:
            # 2K bar: same cluster as shot5's 2K master (native 2560x33).
            # design y 12.75 -> device 17 = the bar's optical centre.
            t(d, 330, 12.75, label, 11, (214, 228, 255), bold=True,
              anchor="lm")
            sx = 330 + tw(label, 11, True) + 12
            # P2-16: the old "✓ saved" branch was unreachable (the bar is
            # replaced by the contact sheet from f197); dropped for 2K.
            if f < SHUTTER:
                t(d, sx, 12.75, "● REC", 9, RED, bold=True, anchor="lm")
            # her little widget (shot5's 顶栏小部件), in the empty right third
            wx = 1392
            d.rounded_rectangle((wx, 3, wx + 92, 23), radius=9,
                                fill=(18, 14, 26, 220),
                                outline=(210, 170, 240, 90))
            face = self.frames["close"][(f // 4) % len(self.frames["close"])]
            base.comp(face.resize((L(15), L(18)), Image.NEAREST).convert("RGBA"),
                      (wx + 4, 3))
            t(d, wx + 24, 12.75, "elyms", 9, INK, bold=True, anchor="lm")
            # story date/clock, where the baked 16:01 was (2K px / 1.3333)
            date_px = 9
            clock_px = 12
            t(d, 966, 12.75, date, date_px, (245, 245, 250), anchor="rm")
            t(d, 1017, 12.75, scr or clock, clock_px,
              (245, 245, 250) if not scr else MINT, bold=True, anchor="rm")
            # status glyphs after the baked weather icons (2K x 1480-1520)
            if 31 <= f < CLEAR:
                t(d, 1110, 12.75, "▲", 8, CORAL, bold=True, anchor="lm")
            if f >= 86:
                t(d, 1125, 12.75, "◔", 8, AMBER, bold=True, anchor="lm")
            if f >= 155:
                t(d, 1140, 12.75, "×", 8, (235, 235, 240), bold=True,
                  anchor="lm")
            return
        t(d, 330, 18, label, 10, (214, 228, 255), bold=True)
        sx = 330 + int(tw(label, 10, True)) + 12
        # P2-16: the "✓ saved" branch is unreachable (bar ends at f197).
        if f < SHUTTER:
            t(d, sx, 18, "● REC", 9, RED, bold=True)
        # her little widget (shot5's 顶栏小部件), on the clean left blur
        wx = 1392
        d.rounded_rectangle((wx, 3, wx + 92, 23), radius=9,
                            fill=(18, 14, 26, 220),
                            outline=(210, 170, 240, 90))
        face = self.frames["close"][(f // 4) % len(self.frames["close"])]
        base.comp(face.resize((L(15), L(18)), Image.NEAREST).convert("RGBA"),
                  (wx + 4, 3))
        t(d, wx + 24, 18, "elyms", 9, INK, bold=True)
        # dynamic right cluster (the baked one is patched out)
        date_px = 9 if self.pass1 else 8
        clock_px = 12 if self.pass1 else 10
        t(d, 1667, 18, date, date_px, (245, 245, 250))
        t(d, 1824, 18, scr or clock, clock_px,
          (245, 245, 250) if not scr else MINT, bold=True, anchor="rs")
        if 31 <= f < CLEAR:
            t(d, 1840, 18, "▲", 9, CORAL, bold=True, anchor="ls")
        if f >= 86:
            t(d, 1850, 18, "◔", 9, AMBER, bold=True, anchor="ls")
        if f >= 155:
            t(d, 1860, 18, "×", 9, (235, 235, 240), bold=True, anchor="ls")

    def clock_at(self, f):
        val = CLOCK_STEPS[0][1]
        for fr, s in CLOCK_STEPS:
            if f >= fr:
                val = s
        return val

    def clock_scramble(self, f):
        if not self.pass1:
            for fr, _ in CLOCK_STEPS:
                if 0 < f - fr <= 1:
                    i = (f * 7) % 4
                    base = list(self.clock_at(fr))
                    base[i] = "#"
                    return "".join(base)
            return None
        # pass1: scramble on the jump frame, not one frame after it; never
        # scramble the stopped 23:59 (that would make "the clock stops" read
        # as a bug).
        for fr, _ in CLOCK_STEPS:
            if fr in (0, STOP_CLOCK):
                continue
            if f == fr:
                i = [0, 1, 3, 4][(f * 7) % 4]
                base = list(self.clock_at(fr))
                base[i] = "#"
                return "".join(base)
        return None

    # ------------------------------------------------------------ strip
    def draw_strip(self, base, f):
        x0, y0, x1, y1 = STRIP
        panel = new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        d = SD(panel)
        d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=12,
                            fill=(12, 10, 20, 200), outline=(69, 71, 90, 150))
        if self.pass1:
            d.text((14, 18), "today", font=fn(8, True), fill=INK,
                   anchor="lm")
            d.text((14, 40), self.clock_at(f), font=fn(14, True),
                   fill=MINT, anchor="lm")
            d.text((14, 57), "14:47 → 23:59", font=fn(7), fill=DIM,
                   anchor="lm")
        else:
            d.text((14, 22), "today", font=fn(10, True), fill=INK,
                   anchor="lm")
            d.text((14, 40), "14:47 →", font=fn(8), fill=DIM,
                   anchor="lm")
        lit = sum(1 for fr in self.capture if f >= fr)
        d.text((x1 - x0 - 14, 22), "%02d / 16" % lit, font=fn(11, True),
               fill=MINT if lit >= 13 else INK, anchor="rm")
        cellw, cellh, gap = 87, 58, 6
        gx = 66
        slots = 16 if self.pass1 else len(self.capture)
        for k in range(slots):
            fr = self.capture[k] if k < len(self.capture) else None
            x = gx + k * (cellw + gap)
            yy = 15
            if fr is not None and k < lit and k in self.strip_cache:
                panel.comp(self.strip_cache[k], (x, yy))
                d.rounded_rectangle((x, yy, x + cellw - 1, yy + cellh - 1),
                                    radius=4, outline=(150, 130, 190, 160))
            else:
                d.rounded_rectangle((x, yy, x + cellw - 1, yy + cellh - 1),
                                    radius=4, fill=(24, 21, 34, 180),
                                    outline=(60, 55, 78, 160))
            if fr is not None and f >= fr:
                d.text((x + 4, yy + cellh - 4), "%02d" % (k + 1),
                       font=fn(7, True), fill=(230, 222, 250), anchor="ls")
            if fr is not None and fr <= f < fr + 14:
                d.rounded_rectangle((x, yy, x + cellw - 1, yy + cellh - 1),
                                    radius=4, outline=(255, 220, 120, 230),
                                    width=2)
        base.comp(panel, (x0, y0))

    # ------------------------------------------------------------ overlays
    def landed(self, f):
        return sum(1 for l in LAND
                   if f >= (130 if (self.pass1 and l == 127) else l))

    def draw_toasts(self, base, f):
        active = [(a, b, ti, su, co) for a, b, ti, su, co in TOASTS
                  if a <= f < b]
        if self.pass1 and active:
            active = [active[-1]]  # one slot: newest replaces the old toast
        for i, (a, b, ti, su, co) in enumerate(reversed(active)):
            k = ease_out((f - a) / 5.0)
            alpha = int(255 * min(1.0, k * 1.5))
            if b - f < 8:
                alpha = int(alpha * max(0.0, (b - f) / 8))
            if f >= DIM_FROM:
                alpha = int(alpha * (1 - 0.55 * smooth((f - DIM_FROM) / 8.0)))
            if alpha <= 4:
                continue
            w, h = 430, 48
            x = DW - w - 30 + int((1 - k) * 26)
            y = 36 + i * 54
            layer = new("RGBA", (w, h), (0, 0, 0, 0))
            d = SD(layer)
            d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10,
                                fill=(18, 16, 28, int(alpha * 0.94)),
                                outline=co[:3] + (min(255, alpha),))
            d.text((14, 24), "●", font=fn(14, True),
                   fill=co[:3] + (alpha,), anchor="lm")
            t(d, 34, 21, ti, 10, C("#f0eefa"), bold=True)
            t(d, 34, 37, su, 9, DIM)
            base.comp(layer, (x, y))

    def draw_chips(self, base, f):
        for a, b, ci, label in CHIPS:
            if not (a <= f < b):
                continue
            k = ease_out((f - a) / 4.0)
            alpha = int(255 * k)
            if b - f < 6:
                alpha = int(alpha * max(0.0, (b - f) / 6))
            x0, y0, x1, y1 = CELLS[ci]
            w = int(tw(label, 9, True)) + 18
            x = (x0 + x1) // 2 - w // 2
            y = y1 - 34
            layer = new("RGBA", (w, 24), (0, 0, 0, 0))
            d = SD(layer)
            pressed = self.pass1 and (f - a) < 4
            edge = (255, 190, 230, alpha) if pressed else (170, 150, 210, alpha)
            d.rounded_rectangle((0, 0, w - 1, 23), radius=6,
                                fill=(28, 22, 42, int(alpha * 0.92)),
                                outline=edge, width=2 if pressed else 1)
            d.text((w // 2, 12), label, font=fn(9, True),
                   fill=(238, 230, 255, alpha), anchor="mm")
            base.comp(layer, (x, y))

    def cursor_at(self, f):
        if not self.pass1:
            pts = sorted(CURSOR)
            pos = (pts[0][1], pts[0][2])
            for i, (fr, x, y) in enumerate(pts):
                if f >= fr:
                    if i == 0:
                        pos = (x, y)
                        continue
                    pf, px, py = pts[i - 1]
                    k = ease_out((f - fr) / 6.0)
                    pos = (int(lerp(px, x, k)), int(lerp(py, y, k)))
            return pos
        # pass1 D1: arrive on the keyframe's landing frame, not 6 frames later.
        pts = sorted(CURSOR)
        prev = (pts[0][1], pts[0][2])
        for i, (fr, x, y) in enumerate(pts):
            if f < fr:
                if i == 0:
                    return (x, y)
                k = ease_out(max(0.0, min(1.0, (f - (fr - 6)) / 6.0)))
                return (int(lerp(prev[0], x, k)),
                        int(lerp(prev[1], y, k)))
            prev = (x, y)
            if f == fr:
                return (x, y)
        return prev

    def draw_cursor(self, base, f):
        if f >= SHUTTER or (self.pass1 and f >= STOP_CLOCK):
            return
        x, y = self.cursor_at(f)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        b = 15
        for dx, dy, sx, sy in [(-b, -b, 1, 1), (b, -b, -1, 1),
                               (-b, b, 1, -1), (b, b, -1, -1)]:
            d.line((x + dx, y + dy - sy * 5, x + dx, y + dy),
                   fill=(255, 255, 255, 190), width=2)
            d.line((x + dx - sx * 5, y + dy, x + dx, y + dy),
                   fill=(255, 255, 255, 190), width=2)
        pts = [(x, y), (x + 11, y + 27), (x + 15, y + 17), (x + 25, y + 15)]
        d.polygon(pts, fill=(20, 16, 30, 255), outline=(255, 255, 255, 240))
        base.comp(layer, (0, 0))
        for land in LAND + [CLEAR]:
            land_at = 130 if (self.pass1 and land == 127) else land
            age = f - land_at
            if 0 <= age < 7:
                k = age / 7.0
                r = 8 + 26 * ease_out(k)
                ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                SD(ring).ellipse((x - r, y - r, x + r, y + r),
                                             outline=(255, 236, 190,
                                                      int(150 * (1 - k))), width=2)
                base.comp(ring, (0, 0))

    # ------------------------------------------------------------ composite
    def frame(self, f):
        f = max(0, min(NFRAMES - 1, int(f)))
        base = self.bg.copy().convert("RGBA")
        self.draw_photo_wall(base)
        # nodes (draw only landed ones)
        if self.sheet is not None and f >= SHUTTER:
            base.comp(self.sheet, (0, 0))
        else:
            for land, ci, kind, title, clock in NODES:
                land_at = 130 if (self.pass1 and land == 127) else land
                if f < land_at:
                    continue
                if land == 31 and f >= CLEAR:
                    # the reminder is replaced by the empty/live state
                    continue
                rect = CELLS[ci]
                if kind == "live":
                    self.draw_live(base, f, rect)
                    continue
                tile = self.tiles.get((land, ci))
                if tile is None:
                    continue
                if self.pass1 and kind == "nvim":
                    tile = self.build_nvim(rect, f)
                elif self.pass1 and kind == "reminder":
                    tile = self.build_reminder(rect, f)
                elif self.pass1 and kind == "decks":
                    tile = self.build_decks(rect[2] - rect[0],
                                            rect[3] - rect[1], f)
                elif self.pass1 and kind == "btop":
                    tile = self.build_btop(rect, f)
                if kind == "cliamp":
                    tile = glass((0, 0, rect[2] - rect[0], rect[3] - rect[1]),
                                 12, 242, 20, "cliamp", dot=PINK)
                    tile.comp(self.cliamp_v[(f // 3) % 8], (0, 20))
                    frame_ring(tile)
                if kind == "cava":
                    tile = glass((0, 0, rect[2] - rect[0], rect[3] - rect[1]),
                                 12, 242, 20, "cava // Here we are again",
                                 dot=PINK)
                    tile.comp(self.cava_v[(f // 3) % 8], (0, 20))
                    frame_ring(tile)
                if land == CLEAR:
                    # the reminder cell dissolves into the dashed empty state
                    k = smooth((f - CLEAR) / 6.0)
                    old_tile = (self.build_reminder(rect, f)
                                if self.pass1 else self.tiles[(31, 7)])
                    base.comp(
                        Image.blend(old_tile, tile, k),
                        (rect[0], rect[1]))
                    continue
                if kind == "cmatrix":
                    mat = self.matrix_v
                    tile2 = glass((0, 0, rect[2] - rect[0], rect[3] - rect[1]),
                                  12, 232, 20, "cmatrix", dot=GREEN)
                    hh = rect[3] - rect[1]
                    scroll_f = (STOP_CLOCK if (self.pass1 and f >= STOP_CLOCK)
                                else f)
                    yy = int((scroll_f * 3) % (hh - 10))
                    tile2.comp(mat.crop((0, L(yy), L(rect[2] - rect[0] - 2),
                                         L(yy + hh - 22))), (1, 20))
                    frame_ring(tile2)
                    tile = tile2
                # pop: drop in, then a short flash on the cell
                age = f - land_at
                if age < 5:
                    sc = 1.06 - 0.06 * ease_out(age / 5.0)
                    nw = max(1, int(tile.width * sc))
                    nh = max(1, int(tile.height * sc))
                    tile2 = tile.resize((nw, nh), Image.BILINEAR)
                    xx = rect[0] + (rect[2] - rect[0] - int(nw / K)) // 2
                    yy = rect[1] + (rect[3] - rect[1] - int(nh / K)) // 2
                    base.comp(tile2, (xx, yy))
                else:
                    base.comp(tile, (rect[0], rect[1]))
                if age < 5:
                    a = int(70 * (1 - age / 5.0))
                    flash = new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]),
                                      (255, 250, 240, a))
                    base.comp(flash, (rect[0], rect[1]))
        # dim the world (stage / strip stay lit)
        dimk = smooth((f - DIM_FROM) / 8.0)
        if dimk > 0:
            base = ImageEnhance.Brightness(base).enhance(1 - 0.76 * dimk)
        if self.sheet is None or f < SHUTTER:
            self.draw_stage(base, f)
            bar_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            self.draw_bar(bar_layer, f)
            if dimk > 0:
                bar_layer = ImageEnhance.Brightness(bar_layer).enhance(
                    1 - 0.25 * dimk)
            base.comp(bar_layer, (0, 0))
            self.draw_strip(base, f)
            self.draw_toasts(base, f)
            self.draw_chips(base, f)
            self.draw_cursor(base, f)
        # nightlight
        warmk = smooth((f - 86) / 10.0)
        if warmk > 0:
            base = self.warm(base, warmk)
        # capture thumbs for the strip + contact sheet
        if f not in self.captured:
            for k, fr in enumerate(self.capture):
                if fr == f:
                    small = base.resize((L(400), L(225)), Image.LANCZOS)
                    self.thumbs[k] = small
                    if self.pass1:
                        self.strip_cache[k] = ImageOps.fit(
                            small, (L(87), L(58)), Image.LANCZOS)
                    else:
                        self.strip_cache[k] = small.resize(
                            (L(87), L(58)), Image.LANCZOS)
                    self.captured.add(f)
        if f >= SHUTTER:
            if self.sheet is None:
                self.sheet = self.build_sheet(base)
            age = f - SHUTTER
            if self.pass1 and age < 4:
                k = ease_out(age / 4.0)
                sc = 0.90 + 0.10 * k
                sw, sh = int(W * sc), int(H * sc)
                canvas = Image.new("RGBA", (W, H), PAPER)
                canvas.alpha_composite(
                    self.sheet.resize((sw, sh), Image.LANCZOS),
                    ((W - sw) // 2, (H - sh) // 2))
                base = canvas
            else:
                base.comp(self.sheet, (0, 0))
            if (f // 7) % 2 == 0:
                d = SD(base)
                d.rectangle((418, 1002, 424, 1024), fill=(60, 50, 66, 230))
            if f - SHUTTER < 3:
                a = [255, 170, 60][f - SHUTTER]
                flash = Image.new("RGBA", (W, H), (255, 255, 255, a))
                base.comp(flash, (0, 0))
        # Q1 A: f0 is shot5's 2K tail; a 3-frame scanline wipe turns the
        # desktop into shot6's f0.  The tail is bright (no fade), so this is a
        # content handoff, not a luma jump.
        if self.pass1 and self.seam is not None and f < 3:
            base = self.seam_frame(base, f)
        return base.convert("RGB")

    def seam_frame(self, base, f):
        """Top-to-bottom scanline wipe: shot5 tail -> shot6 f0 in 3 frames."""
        k = smooth(f / 3.0)
        edge = int(DH * k)
        feather = 48
        mask = Image.new("L", (W, H), 0)
        d = SD(mask)
        for y in range(DH):
            if y < edge - feather:
                value = 255
            elif y >= edge:
                value = 0
            else:
                value = int(255 * (edge - y) / feather)
            d.line((0, y, DW, y), fill=value)
        return Image.composite(base, self.seam.convert("RGBA"), mask)

    def draw_photo_wall(self, base):
        cards = [((1150, 620), 150, 116, -4), ((1310, 780), 138, 106, 3),
                 ((1690, 330), 128, 100, -2), ((1480, 120), 120, 92, 5)]
        for i, ((x, y), w, h, tl) in enumerate(cards):
            im = self.frames[["close", "side", "wand", "full"][i]][i * 9]
            card = polaroid(im, (w, h), "", "", tilt=tl)
            base.comp(card, (x, y))

    def draw_live(self, base, f, rect):
        inset = 12 if rect == CELLS[7] else 0
        x0, y0, x1, y1 = (rect[0] + inset, rect[1] + inset,
                          rect[2] - inset, rect[3] - inset)
        w, h = x1 - x0, y1 - y0
        tile = glass((0, 0, w, h), 12, 240, 20, "● LIVE", dot=RED)
        cw, ch = w - 4, h - 24
        _, which, key, off = self.live_pose(f)
        bank = self.frames if which == "c2" else self.p0
        frames = bank[key]
        src = frames[(f + off) % len(frames)]
        cov = fit_cover(src, (cw, ch)).filter(ImageFilter.GaussianBlur(10))
        cov = ImageEnhance.Brightness(cov).enhance(0.5)
        tile.dpaste(cov, (2, 22))
        pose = fit_contain(src, (cw, ch))
        tile.comp(pose.convert("RGBA"),
                             (2 + (cw - pose.width) // 2,
                              22 + (ch - pose.height) // 2))
        frame_ring(tile)
        base.comp(tile, (x0, y0))

    def warm(self, im, k):
        a = np.asarray(im).astype(np.float32)
        a[..., 0] = a[..., 0] * (1 + 0.07 * k) + 6 * k
        a[..., 1] = a[..., 1] * (1 + 0.00 * k) + 2 * k
        a[..., 2] = a[..., 2] * (1 - 0.14 * k)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    # ------------------------------------------------------------ contact sheet
    def build_sheet(self, last_frame):
        sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dim = Image.new("RGBA", (W, H), (8, 6, 12, 210))
        sheet.alpha_composite(dim, (0, 0))
        card = (16, 16, 1904, 1064)
        d = SD(sheet)
        d.rectangle(card, fill=PAPER)
        x0, y0, tw, th, gap = 44, 44, 449, 218, 10
        for k in range(16):
            cx = x0 + (k % 4) * (tw + gap)
            cy = y0 + (k // 4) * (th + gap)
            if k < 15 and k in self.thumbs:
                if self.pass1:
                    im = ImageOps.contain(self.thumbs[k],
                                          (L(tw), L(th)), Image.LANCZOS)
                    sheet.dpaste(im, (cx + (tw - int(im.width / K)) // 2,
                                     cy + (th - int(im.height / K)) // 2))
                else:
                    im = self.thumbs[k].resize((L(tw), L(th)), Image.LANCZOS)
                    sheet.dpaste(im, (cx, cy))
                d.rectangle((cx, cy + th - 15, cx + tw - 1, cy + th - 1),
                            fill=(12, 10, 18, 160))
                d.text((cx + 5, cy + th - 4), CLOCKS[k], font=fn(9, True),
                       fill=(240, 235, 250), anchor="ls")
                d.text((cx + tw - 5, cy + th - 4), "%02d" % (k + 1),
                       font=fn(8), fill=(220, 214, 235), anchor="rs")
                d.rectangle((cx, cy, cx + tw - 1, cy + th - 1),
                            outline=(60, 52, 70, 200))
            else:
                d.rectangle((cx, cy, cx + tw - 1, cy + th - 1), fill=(228, 220, 208))
                d.text((cx + tw // 2, cy + th // 2 + 4), "23:59",
                       font=fn(17, True), fill=(140, 128, 132), anchor="ms")
                d.text((cx + tw // 2, cy + th // 2 + 22), "—",
                       font=fn(12), fill=(160, 148, 152), anchor="ms")
                if self.pass1:
                    d.text((cx + tw - 5, cy + th - 4), "16", font=fn(8),
                           fill=(150, 138, 142), anchor="rs")
                d.rectangle((cx, cy, cx + tw - 1, cy + th - 1),
                            outline=(190, 178, 186, 200))
        t(d, 44, 1022, "23:59", 38, (44, 36, 50), bold=True)
        t(d, 178, 1014, "day 001 · one day in one screen", 13, (110, 98, 112))
        t(d, 1866, 1014, "16 frames · 13 beats", 12, (110, 98, 112), anchor="rs")
        return sheet

    # ------------------------------------------------------------ modes
    def tag(self):
        base = "" if self.look == "v0" else "-" + self.look
        return base + ("-p1" if self.pass1 else "") + (
            "-2k" if K > 1 else "")


def render_stills(r):
    dest = WORK / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    picks = [0, 6, 20, 35, 47, 62, 76, 90, 104, 118, 130, 146, 160, 174,
             182, 186]
    for f in picks:
        p = dest / ("shot6%s-%03d.png" % (r.tag(), f))
        r.frame(f).save(p)
        print(p)


def render_sheet_still(r):
    for f in range(0, 201):
        r.frame(f)
    im = r.frame(215)
    out = WORK / ("shot6%s-sheet.png" % r.tag())
    im.save(out)
    print(out)


def render_contact(r):
    r.sheet = None
    # prime the strip / contact-sheet thumbnails first (cheap: 15 frames)
    for fr in r.capture:
        r.frame(fr)
    frames = [0, 3, 17, 31, 44, 58, 72, 86, 100, 113, 123, 130, 142, 155,
              169, 210]
    labels = ["00 handoff", "01 still here", "02 fastfetch", "03 reminder",
              "04 cliamp", "05 photos", "06 nvim", "07 nightlight",
              "08 notices", "09 btop+matrix", "10 clear", "10b live",
              "11 ascii", "12 cava", "13 full", "16 sheet"]
    tw = 640 if K > 1 else 460
    th = int(tw * 9 / 16)
    label = 30 if K > 1 else 26
    cols, gap = 4, 8
    rows = 4
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (16, 14, 24))
    d = ImageDraw.Draw(sheet)
    fnt = ps.font(max(13, int(round(13 * tw / 460))), True)
    for i, (f, lab) in enumerate(zip(frames, labels)):
        im = r.frame(f).resize((tw, th), Image.LANCZOS)
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im, (x, y))
        d.text((x + 4, y + th + 4), "%s   f%03d  %.2fs" % (lab, f, f / FPS),
               font=fnt, fill=(232, 224, 248))
    out = WORK / ("shot6%s-contact.png" % r.tag())
    sheet.save(out)
    print(out)


def render_video(r, out, width=1920, height=1080, crf=17):
    level = "5.1" if W >= 2560 else "4.2"
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (width, height), "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", level,
         "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for f in range(NFRAMES):
        im = r.frame(f)
        if (width, height) != (W, H):
            im = im.resize((width, height), Image.LANCZOS)
        proc.stdin.write(im.tobytes())
        if f % 30 == 0:
            print("  frame %03d" % f, flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed: %s" % out)
    if r.sheet is not None:
        still = WORK / ("shot6%s-sheet.png" % r.tag())
        r.frame(NFRAMES - 1).save(still)
        print(still)
    print(out)


def render_gif(r, width=880, fps=15):
    tmp = WORK / "_gif"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    n = int(DURATION * fps)
    for i in range(n):
        r.frame(int(i * FPS / fps)).resize(
            (width, int(width * 9 / 16)), Image.LANCZOS).save(
            tmp / ("f%04d.png" % i))
    out = WORK / ("shot6%s-preview.gif" % r.tag())
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
         "-i", str(tmp / "f%04d.png"),
         "-vf", "split[a][b];[a]palettegen=max_colors=200[p];"
                "[b][p]paletteuse=dither=bayer:bayer_scale=3",
         "-loop", "0", str(out)], check=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    tmp.rmdir()
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--master", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--frame", type=int, default=None)
    ap.add_argument("--look", choices=sorted(LOOKS), default="v2")
    ap.add_argument("--pass1", action="store_true",
                    help="A-batch candidate: shot5 2K seam / readable clock")
    ap.add_argument("--2k", action="store_true",
                    help="native 2560x1440 (design coords x4/3, native glyphs)")
    args = ap.parse_args()
    configure(2560 if args.__dict__.get("2k") else 1920)
    WORK.mkdir(parents=True, exist_ok=True)
    r = Shot6(args.look, pass1=args.pass1)
    if args.frame is not None:
        out = WORK / ("shot6%s-frame-%03d.png" % (r.tag(), args.frame))
        r.frame(args.frame).save(out)
        print(out)
    if args.stills:
        render_stills(r)
    if args.sheet:
        render_sheet_still(r)
    if args.contact:
        render_contact(r)
    if args.preview:
        render_video(r, WORK / ("shot6%s-preview-720p-silent.mp4" % r.tag()),
                     1280, 720, 19)
    if args.master:
        suffix = "1440p" if K > 1 else "1080p"
        render_video(r, WORK / ("shot6%s-%s-silent.mp4" % (r.tag(), suffix)),
                     W, H)
    if args.gif:
        render_gif(r)


if __name__ == "__main__":
    main()
