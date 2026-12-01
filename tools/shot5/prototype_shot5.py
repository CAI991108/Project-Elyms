#!/usr/bin/env python3
"""Shot 5 preview — 《街角演出 / 截图日记》.

Elyms performs Omarchy features as a street-corner magic show; the user
photographs her with screenshots, catches a bad candid, and keeps it as
ASCII screensaver + collage wallpaper + a tiny top-bar widget.

The layout is **authored in 1080p design px** and rendered either at
1920x1080 (review proxy) or 2560x1440 (master).  At 2K every coordinate is
multiplied by 4/3 and every glyph is rendered at the device size — the frame
is never upscaled wholesale (docs/film/shots/shot-05/2K-BUILD-2026-11-22.md s2):

    configure(2560)          # device canvas + scale
    d = SD(base)             # draw with design coords on a device image
    ps.font(F(12), True)     # 12 design px -> 16 device px, native
    TWd(label, 12, True)     # measured width, back in design px

The real Omarchy bar is the shot1 2K capture (2560x33) used natively at 2K
(and 0.75x for the 1080p proxy); the baked '周六 21 11月 16:01' is patched
out and the story clock is drawn per frame (D2).

Run:
    work/shot2/.venv/bin/python tools/shot5/prototype_shot5.py --stills
    ... --contact
    ... --gif
    ... --video
    ... --2k --master          # 2560x1440 / 457 f silent master
"""

import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import (Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter,
                 ImageFont, ImageOps)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shot4"))
import prototype_stack as ps  # noqa: E402

ROOT = HERE.parents[1]
BUNDLE = ROOT / "assets/bundles/shot0-2026-11-13"
WORK = ROOT / "work/shot5/build"
ASSETS = ROOT / "work/shot5/assets"
ELYMS_WALL = ASSETS / "Elyms1.jpg"
ELYMS_BG = ASSETS / "elyms1-bg.png"
ELYMS_BG_2K = ASSETS / "elyms1-bg-2k.png"
BAR_2K = ROOT / "assets/bar/omarchy-shell-bar-2k-1.25x.png"
BAR_2K_W = 2560
WIDGET_1080 = ASSETS / "elyms-widget/elyms-widget-96.png"
WIDGET_2K = ASSETS / "elyms-widget/elyms-widget-144.png"
SHOT4_LAST = ASSETS / "shot4-last.png"
SHOT4_LAST_2K = ASSETS / "shot4-last-2k.png"
# centre of [ 好呀 ] in shot4's tail (design px; 2K = x4/3 -> 1136, 1015)
SHOT4_BTN = (852, 761)
DURATION = 15.230
FPS = 30
NFRAMES = 457
DW, DH = 1920, 1080

# ---------------------------------------------------------------- space
# Device canvas (W, H) and the design -> device scale K.  All layout below
# stays in design px; L()/R()/F() convert at the drawing boundary.

W, H = 1920, 1080
K = 1.0
BAR_H = 26
BK = 1.0                      # bar px per 2K px (1.0 at 2560, 0.75 at 1920)


def configure(width=1920):
    global W, H, K, BAR_H, BK
    W = int(width)
    H = int(round(width * 9 / 16.0))
    K = W / float(DW)
    BAR_H = 33 if W >= 2560 else 26
    BK = W / float(BAR_2K_W)


def L(value):
    """Design px -> device px (coordinates and lengths)."""
    return int(round(value * K))


def R(rect):
    """Design rect -> device rect (x,y,w,h or x0,y0,x1,y1)."""
    return tuple(int(round(value * K)) for value in rect)


def F(px, floor=0):
    """Design font px -> native device font px (never an upscaled bitmap)."""
    return max(floor, int(round(px * K)))


def TWd(value, px, bold=False):
    """Text width in design px for a design-size font."""
    return ps.text_width(value, F(px), bold) / K


class SD:
    """Draw with design-space coordinates on a device-sized image.

    Fonts must already be device sized (build them with F()); text is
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
            return [((ox + x) * K, (oy + y) * K) for x, y in xy]
        return tuple((ox + value) * K for value in xy)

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

    def alpha_composite(self, im, dest=(0, 0)):
        self.im.alpha_composite(im, (L(dest[0]), L(dest[1])))


def dt(d, xy, value, px, color, bold=False, anchor="ls"):
    """Draw a design-size string, advancing in design px (CJK aware)."""
    x, y = xy
    for ch in value:
        fnt = ps.font(F(px), bold, ps.is_cjk(ch))
        d.text((x, y), ch, font=fnt, fill=color, anchor=anchor)
        x += fnt.getlength(ch) / K
    return x


# ---------------------------------------------------------------- palette

def C(hexstr, a=255):
    v = hexstr.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), a)


BG0 = C("#07040e")
BG1 = C("#1a0f2a")
INK = C("#f4eefc")
DIM = C("#8c84a8")
PURPLE = C("#b879e1")
PERI = C("#6488f0")
PINK = C("#ed91fb")
CYAN = C("#00f9e7")
GREEN = C("#afff96")
GOLD = C("#a1e574")
RED = C("#ff5c77")
GLASS = C("#11111b", 232)
TITLE = C("#181825", 245)
BORDER = C("#45475a", 220)

# ---------------------------------------------------------------- assets

def load_unit(name):
    files = sorted((BUNDLE / "units" / name / "frames").glob("*.ppm"))
    return [Image.open(f).convert("RGB") for f in files]


UNITS = {
    "idle": "c02-pose-01-idle",
    "real": "c02-pose-02-real",
    "wand": "c02-pose-04-real",
    "magic": "c02-pose-05-real",
    "close": "c02-pose-06-idle",
    "shut": "c02-pose-07-idle",
    "side": "c02-pose-08-idle",
    "full": "c02-pose-09-idle",
}
FRAMES = {k: load_unit(v) for k, v in UNITS.items()}


def unit_frame(key, t, offset=0):
    frames = FRAMES[key]
    return frames[(int(t * 30) + offset) % len(frames)]


def fit_contain(im, box):
    """Device box; NEAREST keeps the c2 pixel feel at 2K."""
    box_w, box_h = max(1, int(box[0])), max(1, int(box[1]))
    scale = min(box_w / im.width, box_h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    return im.resize((nw, nh), Image.NEAREST)


def fit_cover(im, box):
    box_w, box_h = max(1, int(box[0])), max(1, int(box[1]))
    scale = max(box_w / im.width, box_h / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.BILINEAR)
    x = (nw - box_w) // 2
    y = (nh - box_h) // 2
    return im.crop((x, y, x + box_w, y + box_h))


def rr(d, rect, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(rect, radius=radius, fill=fill, outline=outline,
                        width=width)


def shadow_layer(size, rect, radius=18, blur=18, alpha=120, offset=(0, 10)):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = SD(layer)
    x0, y0, x1, y1 = rect
    d.rounded_rectangle((x0 + offset[0], y0 + offset[1],
                         x1 + offset[0], y1 + offset[1]),
                        radius=radius, fill=(0, 0, 0, alpha))
    return layer.filter(ImageFilter.GaussianBlur(F(blur)))


def text(d, xy, value, px, color, bold=False, cjk=False, anchor="ls"):
    return dt(d, xy, value, px, color, bold, anchor)


def text_c(d, xy, value, px, color, bold=False, cjk=False):
    return dt(d, xy, value, px, color, bold, anchor="ms")


def glass(rect, radius=16, alpha=232, title_h=30, title=""):
    x0, y0, x1, y1 = rect
    w, h = max(1, L(x1 - x0)), max(1, L(y1 - y0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = SD(layer)
    d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1),
                        radius=radius, fill=(17, 17, 27, alpha),
                        outline=(69, 71, 90, 230), width=1)
    if title:
        d.rounded_rectangle((0, 0, x1 - x0 - 1, title_h),
                            radius=radius, fill=(24, 24, 37, 245))
        d.rectangle((0, title_h - radius, x1 - x0 - 1, title_h),
                    fill=(24, 24, 37, 245))
        d.line((0, title_h, x1 - x0 - 1, title_h),
               fill=(69, 71, 90, 180))
        d.text((14, title_h // 2), title, font=ps.font(F(15), True),
               fill=(205, 214, 244, 235), anchor="lm")
    return layer


# ---------------------------------------------------------------- background

class Renderer:
    def __init__(self, width=1920):
        configure(width)
        self.bg = self.make_bg()
        self.shot4_last = self.load_shot4_last()
        self.real_bar = self.build_bar_base()
        self.widget = self.load_widget()
        self.boot_offset = 0.30 if self.shot4_last is not None else 0.0
        self.glow = self.make_glow()
        self.particles = self.make_particles()
        self.theme_previews = self.load_themes()
        self.ascii_full, self.ascii_small = self.make_ascii()
        self.collage = self.make_collage()

    def make_bg(self):
        """Full-bright Elyms1 canvas, native at the target size.

        At 2K this is shot4 v0.0.5's seg2 tail (the same wallpaper the
        friendship cut hands over from), so the 0.30 reveal matches the
        previous shot instead of upscaling a 1080p copy.
        """
        src = ELYMS_BG_2K if K > 1.2 else ELYMS_BG
        if src.exists():
            im = Image.open(src).convert("RGB")
            if im.size != (W, H):
                im = ImageOps.fit(im, (W, H), Image.LANCZOS)
            return im.convert("RGBA")
        wall = Image.open(ELYMS_WALL).convert("RGB")
        wall = ImageOps.fit(wall, (W, H), Image.LANCZOS)
        return wall.convert("RGBA")

    def load_shot4_last(self):
        src = SHOT4_LAST_2K if K > 1.2 else SHOT4_LAST
        if not src.exists():
            return None
        return ImageOps.fit(Image.open(src).convert("RGB"),
                            (W, H), Image.LANCZOS)

    def build_bar_base(self):
        """The shot1 2K real bar: native 2560x33 at 2K, 0.75x proxy at 1080p.

        Only the baked '周六 21 11月 16:01' glyph box is patched out
        (2K x 1206-1352); the coffee cup (1180-1195) and the four weather
        icons (1364-1465) stay, so the bar keeps reading as a real capture.
        """
        if not BAR_2K.exists():
            return None

        def B(value):
            return int(round(value * BK))

        bar = Image.open(BAR_2K).convert("RGBA")
        if bar.size != (W, BAR_H):
            bar = bar.resize((W, BAR_H), Image.LANCZOS)
        left, right = B(1206), B(1352)
        clean = bar.crop((B(1100), 0, B(1178), BAR_H)).resize(
            (right - left, BAR_H), Image.LANCZOS)
        mask = Image.new("L", (right - left, BAR_H), 255)
        dm = ImageDraw.Draw(mask)
        feather = max(2, B(10))
        for i in range(feather):
            alpha = int(255 * i / feather)
            dm.line((i, 0, i, BAR_H), fill=alpha)
            dm.line((right - left - 1 - i, 0, right - left - 1 - i, BAR_H),
                    fill=alpha)
        bar.paste(clean, (left, 0), mask)
        return bar

    def load_widget(self):
        src = WIDGET_2K if K > 1.2 else WIDGET_1080
        if src.exists():
            return Image.open(src).convert("RGBA")
        if WIDGET_1080.exists():
            return Image.open(WIDGET_1080).convert("RGBA")
        return None

    def make_glow(self):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        d.ellipse((40, 120, 1020, 1040), fill=(40, 20, 60, 12))
        d.ellipse((220, 260, 840, 880), fill=(120, 50, 140, 8))
        return layer.filter(ImageFilter.GaussianBlur(F(90)))

    def make_particles(self):
        rng = np.random.default_rng(5)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        for _ in range(20):
            x = int(rng.integers(0, DW))
            y = int(rng.integers(60, 1000))
            s = int(rng.integers(1, 3))
            a = int(rng.integers(24, 80))
            col = [(200, 160, 255, a), (120, 220, 255, a),
                   (255, 160, 220, a)][int(rng.integers(0, 3))]
            d.rectangle((x, y, x + s, y + s), fill=col)
        return layer

    def load_themes(self):
        paths = [
            ("catppuccin", Path("/usr/share/omarchy/themes/catppuccin/preview.png")),
            ("tokyo-night", Path("/usr/share/omarchy/themes/tokyo-night/preview.png")),
            ("nord", Path("/usr/share/omarchy/themes/nord/preview.png")),
            ("latte", Path("/usr/share/omarchy/themes/catppuccin-latte/preview.png")),
            ("elyms", Path.home() / ".config/omarchy/themes/elyms/preview.jpg"),
            ("nanally", Path.home() / ".config/omarchy/themes/nanally/preview.jpeg"),
            ("stellar", Path.home() / ".config/omarchy/themes/stellarblade/preview.jpg"),
        ]
        out = []
        for name, p in paths:
            im = Image.open(p).convert("RGB")
            out.append((name, ImageOps.fit(im, (L(116), L(66)), Image.LANCZOS)))
        return out

    def make_ascii(self):
        # centered close-up: the face fills the screensaver
        src = FRAMES["close"][45]
        cols, rows = 160, 90
        small = ImageOps.fit(src, (cols, rows), Image.LANCZOS)
        ramp = " .:-=+*#%@"
        cell = L(12)
        full = Image.new("RGBA", (cols * cell, rows * cell), (7, 4, 14, 255))
        d = ImageDraw.Draw(full)
        fnt = ps.font(cell, True)
        for yy in range(rows):
            for xx in range(cols):
                r, g, b = small.getpixel((xx, yy))
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
                ch = ramp[min(len(ramp) - 1, int(lum * len(ramp)))]
                if ch == " ":
                    continue
                col = (min(255, r + 24), min(255, g + 18), min(255, b + 34),
                       int(100 + 150 * lum))
                d.text((xx * cell, yy * cell), ch, font=fnt, fill=col)
        full = full.resize((W, H), Image.NEAREST)
        # soften the grid a touch so the title reads
        full = Image.blend(full, full.filter(ImageFilter.GaussianBlur(1.2)), 0.35)
        small = full.resize((L(960), L(540)), Image.LANCZOS)
        return full, small

    def make_collage(self):
        # transparent photo wall over the real Elyms1 wallpaper
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cards = [
            ("wand", 20, 100, -5), ("magic", 310, 78, 3),
            ("close", 600, 122, -2), ("shut", 890, 84, 4),
            ("side", 1180, 130, -3), ("full", 1470, 96, 2),
            ("close", 120, 520, 3), ("magic", 520, 560, -2),
            ("wand", 920, 520, 4), ("shut", 1320, 560, -3),
            ("close", 1460, 700, 3), ("magic", 1620, 760, -3),
            ("wand", 1180, 770, 2), ("shut", 860, 780, -2),
        ]
        for i, (key, x, y, ang) in enumerate(cards):
            im = unit_frame(key, 1.0, offset=i * 7)
            card = self.photo_card(im, "kept-%02d.png" % (i + 1),
                                   "14:%02d:%02d" % (32 + i, 7 + i * 3),
                                   (270, 168), tilt=ang, border=5)
            layer.alpha_composite(card, (L(x), L(y)))
        # push the wallpaper back so foreground text/poses read
        overlay = Image.new("RGBA", (W, H), (8, 5, 14, 58))
        layer.alpha_composite(overlay, (0, 0))
        return layer

    def photo_card(self, im, title, stamp, size, tilt=0, border=8, osd=None):
        cw, ch = size
        bw, bh = max(1, L(cw)), max(1, L(ch))
        inner = (max(1, bw - 2 * L(border)),
                 max(1, bh - 2 * L(border) - L(18)))
        img = fit_cover(im, inner)
        card = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = SD(card)
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=6,
                            fill=(246, 241, 236, 255))
        card.paste(img, (L(border), L(border)))
        d = SD(card)
        if osd:
            fs = max(8, min(16, cw // 30))
            tw = TWd(osd, fs, True)
            x = border + 6
            y = ch - border - 24
            d.rectangle((x - 3, y - fs - 3, x + tw + 3, y + 3),
                        fill=(0, 0, 0, 150))
            d.text((x, y), osd, font=ps.font(F(fs), True),
                   fill=(160, 255, 230), anchor="ls")
        d.text((border, ch - 9), title, font=ps.font(F(11), True),
               fill=(38, 34, 46, 255), anchor="ls")
        d.text((cw - border, ch - 9), stamp, font=ps.font(F(10)),
               fill=(90, 82, 104, 255), anchor="rs")
        if tilt:
            card = card.rotate(tilt, expand=True, resample=Image.BICUBIC)
        return card

    def draw_topbar(self, base, t):
        if t < 7.382:
            label, status, sc = "stage://elyms", "● REC", RED
        elif t < 10.15:
            label, status, sc = "keeps://shot_003.png", "● KEPT", GREEN
        else:
            label, status, sc = "desktop://first-day", "● KEPT", GREEN
        clock = "14:32" if t < 10.15 else "14:47"
        if self.real_bar is not None:
            # real Omarchy shell bar: native 2560x33 at 2K
            base.alpha_composite(self.real_bar, (0, 0))
            d = SD(base)
            lx = 330
            d.text((lx, 13), label, font=ps.font(F(12), True),
                   fill=(190, 215, 255), anchor="lm")
            sx = lx + TWd(label, 12, True) + 14
            d.text((sx, 13), status, font=ps.font(F(11), True),
                   fill=sc, anchor="lm")
            # story clock, in the bar's own 2K px: right-align the date at
            # 1300 and the time at 1347 (where the baked 16:01 ended).
            def B(value):
                return int(round(value * BK))

            bd = ImageDraw.Draw(base)
            y = B(17)
            fs_date = max(6, B(14))
            fs_time = max(6, B(12))
            date = "周六 21 11月"
            ps.draw_text(bd, (B(1300) - ps.text_width(date, fs_date, False), y),
                         date, fs_date, (245, 245, 250), False, anchor="lm")
            ps.draw_text(bd, (B(1347) - ps.text_width(clock, fs_time, True), y),
                         clock, fs_time, (245, 245, 250), True, anchor="lm")
            return
        # fallback: stylised 30 px bar if the real crop is missing
        bar = Image.new("RGBA", (W, 30), (12, 9, 20, 196))
        d = SD(bar)
        d.line((0, 29, DW, 29), fill=(120, 105, 150, 150), width=1)
        d.text((16, 15), "◢", font=ps.font(F(18), True), fill=PURPLE, anchor="lm")
        d.text((40, 15), "omarchy", font=ps.font(F(13), True), fill=INK,
               anchor="lm")
        for i in range(1, 6):
            x = 145 + (i - 1) * 27
            active = i == 2
            d.rounded_rectangle((x, 8, x + 20, 23), radius=5,
                                fill=(60, 48, 92, 210) if active else
                                (30, 26, 44, 140),
                                outline=(180, 140, 240, 140) if active else None)
            d.text((x + 10, 15), str(i), font=ps.font(F(10), True),
                   fill=INK if active else DIM, anchor="mm")
        d.text((330, 15), label, font=ps.font(F(12), True),
               fill=(190, 215, 255), anchor="lm")
        sx = 330 + TWd(label, 12, True) + 14
        d.text((sx, 15), status, font=ps.font(F(11), True), fill=sc,
               anchor="lm")
        d.text((DW - 150, 15), clock, font=ps.font(F(12), True), fill=INK,
               anchor="rm")
        d.text((DW - 78, 15), "▮▮▮▯ 87%", font=ps.font(F(9)), fill=DIM,
               anchor="rm")
        if t >= 10.15:
            k = ps.smooth((t - 10.15) / 0.25)
            wx = DW - 252 + (1 - k) * 30
            w = 96
            d.rounded_rectangle((wx, 5, wx + w, 25), radius=10,
                                fill=(48, 30, 62, int(230 * k)),
                                outline=(237, 145, 251, int(180 * k)), width=1)
            face = unit_frame("close", t, 4).resize((L(18), L(22)),
                                                    Image.NEAREST)
            bar.alpha_composite(face.convert("RGBA"), (L(wx + 4), L(4)))
            d.text((wx + 28, 15), "elyms", font=ps.font(F(10), True),
                   fill=INK, anchor="lm")
            if t >= 13.5:
                pulse = 0.5 + 0.5 * math.sin((t - 13.5) * 12)
                d.ellipse((wx + 80, 12, wx + 86, 18),
                          fill=(255, 120, 190, int(120 + 120 * pulse)))
        base.alpha_composite(bar, (0, 0))

    def draw_cursor(self, base, t, pos, hot=False, bracket=True):
        x, y = int(pos[0]), int(pos[1])
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        # focus bracket
        if bracket:
            b = 16 + (3 if hot else 0)
            for dx, dy, sx, sy in [(-b, -b, 1, 1), (b, -b, -1, 1),
                                   (-b, b, 1, -1), (b, b, -1, -1)]:
                d.line((x + dx, y + dy - sy * 5, x + dx, y + dy),
                       fill=(255, 255, 255, 210), width=2)
                d.line((x + dx - sx * 5, y + dy, x + dx, y + dy),
                       fill=(255, 255, 255, 210), width=2)
        # arrow
        pts = [(x, y), (x + 12, y + 30), (x + 17, y + 19),
               (x + 28, y + 17)]
        d.polygon(pts, fill=(20, 16, 30, 255), outline=(255, 255, 255, 240))
        d.line((x + 15, y + 20, x + 25, y + 32), fill=(255, 255, 255, 230),
               width=3)
        if hot:
            d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(255, 120, 190, 220),
                      width=2)
        base.alpha_composite(layer, (0, 0))

    def draw_keycap(self, base, t, label, xy, active=False, alpha=1.0):
        if alpha <= 0:
            return
        fnt = ps.font(F(14), True)
        tw = TWd(label, 14, True)
        w = int(tw + 30)
        x, y = xy
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        d.rounded_rectangle((x, y, x + w, y + 30), radius=7,
                            fill=(30, 24, 46, int(235 * alpha)),
                            outline=(150, 130, 200, int(200 * alpha)), width=1)
        d.text((x + w // 2, y + 15), label, font=fnt,
               fill=(235, 228, 255, int(255 * alpha)), anchor="mm")
        if active:
            d.rounded_rectangle((x, y, x + w, y + 30), radius=7,
                                outline=(255, 160, 220, 240), width=2)
        base.alpha_composite(layer, (0, 0))

    def bubble(self, base, t, xy, text_value, alpha=1.0, w=430):
        fnt = ps.font(F(22), True, True)
        lines = ps.wrap(text_value, (w - 42) * K, F(22), True)
        h = 28 + len(lines) * 34
        x, y = xy
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        d.rounded_rectangle((x, y, x + w, y + h), radius=18,
                            fill=(24, 18, 38, int(242 * alpha)),
                            outline=(237, 145, 251, int(190 * alpha)), width=2)
        d.polygon([(x + 30, y + h), (x + 52, y + h), (x + 36, y + h + 18)],
                  fill=(24, 18, 38, int(242 * alpha)))
        yy = y + 22
        for line in lines:
            d.text((x + 21, yy), line, font=fnt,
                   fill=(250, 244, 255, int(255 * alpha)), anchor="la")
            yy += 34
        base.alpha_composite(layer, (0, 0))

    def toast(self, base, xy, title, sub="", color=GREEN, alpha=1.0):
        x, y = xy
        w, h = 360, 64
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        d.rounded_rectangle((x, y, x + w, y + h), radius=12,
                            fill=(18, 16, 28, int(238 * alpha)),
                            outline=color[:3] + (int(170 * alpha),), width=1)
        d.text((x + 16, y + 24), "✓", font=ps.font(F(24), True),
               fill=color[:3] + (int(255 * alpha),), anchor="lm")
        d.text((x + 48, y + 22), title, font=ps.font(F(15), True),
               fill=(240, 238, 250, int(255 * alpha)), anchor="lm")
        if sub:
            d.text((x + 48, y + 44), sub, font=ps.font(F(12)),
                   fill=(170, 164, 190, int(255 * alpha)), anchor="lm")
        base.alpha_composite(layer, (0, 0))

    def elyms_widget_toast(self, base, t, alpha=1.0):
        """The Elyms desktop widget: pixel chibi + 'Elyms is here'.

        At 2K the toast is 533x139 @ (1907,93) (D3) and uses the 144x113
        sprite natively; at 1080p it is 400x104 @ (1430,70) with the 96x76
        sprite.  Both are the same crop, so the pixel feel matches.
        """
        if alpha <= 0:
            return
        x, y, w, h = 1430, 70, 400, 104
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(layer)
        d.rounded_rectangle((x, y, x + w, y + h), radius=14,
                            fill=(18, 16, 28, int(240 * alpha)),
                            outline=(237, 145, 251, int(210 * alpha)), width=2)
        d.rounded_rectangle((x + 10, y + 6, x + 122, y + 98), radius=11,
                            fill=(10, 8, 18, int(255 * alpha)),
                            outline=(237, 145, 251, int(120 * alpha)), width=1)
        if self.widget is not None:
            sprite = self.widget
            if alpha < 1.0:
                sprite = sprite.copy()
                a = sprite.getchannel("A").point(lambda v: int(v * alpha))
                sprite.putalpha(a)
            layer.alpha_composite(sprite, (L(x + 18), L(y + 14)))
        d.text((x + 134, y + 38), "Elyms is here", font=ps.font(F(15), True),
               fill=(245, 238, 255, int(255 * alpha)), anchor="lm")
        d.text((x + 134, y + 64), "she kept the photo",
               font=ps.font(F(12)),
               fill=(180, 170, 200, int(255 * alpha)), anchor="lm")
        d.text((x + w - 14, y + 18), "● here", font=ps.font(F(9), True),
               fill=(255, 120, 190, int(220 * alpha)), anchor="rm")
        if 13.55 <= t < 13.75:
            d.rounded_rectangle((x - 2, y - 2, x + w + 2, y + h + 2),
                                radius=16,
                                outline=(255, 255, 255, int(230 * alpha)),
                                width=2)
        if 13.60 <= t < 13.95:
            k = 0.5 + 0.5 * math.sin((t - 13.60) * 16)
            d.text((x + w - 38, y + h - 32), "♥", font=ps.font(F(16), True),
                   fill=(255, 120, 190, int(160 + 80 * k)))
        base.alpha_composite(layer, (0, 0))

    # ------------------------------------------------------------ stage

    def stage(self, base, t, rect, key, title="stage://elyms",
              chrome=True, live=True, frame_offset=0, focus=None, cam=False):
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        if w <= 2 or h <= 2:
            return
        base.alpha_composite(shadow_layer((W, H), rect, 18, 26, 150, (0, 14)))
        title_h = 34 if chrome else 0
        panel = glass(rect, 18, 242, title_h, title if chrome else "")
        base.alpha_composite(panel, (L(x0), L(y0)))
        content_top = y0 + title_h
        cw, ch = max(1, L(w - 4)), max(1, L(y1 - content_top - 4))
        if cw < 4 or ch < 4:
            return
        # blurred cover fill
        src = unit_frame(key, t, frame_offset)
        if focus:
            src = src.crop(focus)
        cover = fit_cover(src, (cw, ch)).filter(ImageFilter.GaussianBlur(F(18)))
        cover = ImageEnhance.Brightness(cover).enhance(0.55)
        cover = ImageEnhance.Color(cover).enhance(1.1)
        base.paste(cover, (L(x0 + 2), L(content_top + 2)))
        # contained crisp pose (NEAREST: 2K keeps the c2 pixel grid)
        pose = fit_contain(src, (cw, ch))
        pose = ImageEnhance.Brightness(pose).enhance(0.94)
        px = L(x0 + 2) + (cw - pose.width) // 2
        py = L(content_top + 2) + (ch - pose.height) // 2
        base.alpha_composite(pose.convert("RGBA"), (px, py))
        # scanlines + inner border
        d = SD(base)
        raw = ImageDraw.Draw(base)
        for yy in range(L(content_top), L(y1), max(1, L(4))):
            raw.line((L(x0 + 2), yy, L(x1 - 2), yy), fill=(0, 0, 0, 9), width=1)
        d.rounded_rectangle((x0 + 1, content_top + 1, x1 - 1, y1 - 1),
                            radius=12, outline=(120, 90, 160, 90), width=1)
        if chrome:
            d.text((x0 + w - 18, y0 + title_h / 2.0),
                   "● LIVE" if live else "● IDLE",
                   font=ps.font(F(13), True), fill=RED if live else DIM,
                   anchor="rm")
            # the format line used to sit on top of the glass title and
            # overprint it (cam://elyms / stage://elyms unreadable); keep it
            # after the title with a 18 px gap instead.
            fmt = "cam 01 // 30fps" if cam else "1080p // 30fps"
            d.text((x0 + 14 + TWd(title, 15, True) + 18, y0 + title_h / 2.0),
                   fmt, font=ps.font(F(11)), fill=(150, 140, 170),
                   anchor="lm")
        # bottom status: the stage has TAKE/frame; the host cam does not.
        if chrome and not cam:
            d.text((x0 + 16, y1 - 16), "TAKE %02d / 04" % (1 + int(t // 3.69)),
                   font=ps.font(F(10), True), fill=(180, 170, 200),
                   anchor="ls")
            d.text((x1 - 16, y1 - 16), "frame %04d" % int(t * 30),
                   font=ps.font(F(10)), fill=(150, 140, 170), anchor="rs")
        elif chrome and cam:
            d.text((x0 + 16, y1 - 16), "CAM 01", font=ps.font(F(10), True),
                   fill=(180, 170, 200), anchor="ls")
            d.text((x1 - 16, y1 - 16), "c02-02", font=ps.font(F(10)),
                   fill=(150, 140, 170), anchor="rs")

    def stall_theme(self, base, t):
        rect = (1040, 92, 1480, 420)
        base.alpha_composite(shadow_layer((W, H), rect, 14, 18, 100, (0, 8)))
        base.alpha_composite(glass(rect, 14, 238, 30, "omarchy theme"),
                             (L(rect[0]), L(rect[1])))
        d = SD(base)
        x0, y0 = rect[0] + 14, rect[1] + 42
        for i, (name, im) in enumerate(self.theme_previews):
            col, row = i % 4, i // 4
            x = x0 + col * 104
            y = y0 + row * 132
            hi = (name == "elyms" and t >= 2.3) or (i == int(t * 2) % 7 and t < 2.3)
            card = Image.new("RGBA", (max(1, L(92)), max(1, L(86))),
                             (0, 0, 0, 0))
            cd = SD(card)
            cd.rounded_rectangle((0, 0, 91, 85), radius=5,
                                 fill=(28, 24, 40, 240),
                                 outline=(237, 145, 251, 220) if hi else
                                 (70, 64, 90, 200), width=2 if hi else 1)
            card.paste(im.resize((max(1, L(84)), max(1, L(50))), Image.LANCZOS),
                       (L(4), L(4)))
            cd.text((46, 66), name, font=ps.font(F(10), True),
                    fill=(245, 238, 255) if hi else (170, 164, 190),
                    anchor="mm")
            base.alpha_composite(card, (L(x), L(y)))
        d.text((rect[0] + 14, rect[3] - 14), "SUPER + CTRL + T",
               font=ps.font(F(11)), fill=(140, 132, 160), anchor="ls")

    def stall_btop(self, base, t):
        rect = (1500, 92, 1860, 420)
        base.alpha_composite(shadow_layer((W, H), rect, 14, 18, 100, (0, 8)))
        base.alpha_composite(glass(rect, 14, 238, 30, "btop // nvim"),
                             (L(rect[0]), L(rect[1])))
        d = SD(base)
        x0, y0 = rect[0] + 14, rect[1] + 44
        labels = [("cpu", 0.62, PERI), ("mem", 0.48, PINK),
                  ("gpu", 0.71, CYAN), ("net", 0.36, GREEN)]
        for i, (name, v, col) in enumerate(labels):
            y = y0 + i * 24
            d.text((x0, y), name, font=ps.font(F(10), True), fill=DIM,
                   anchor="ls")
            bw = 230 * (v + 0.05 * math.sin(t * 2 + i))
            d.rectangle((x0 + 38, y - 9, x0 + 38 + bw, y - 1),
                        fill=col[:3] + (180,))
        # nvim code
        y = y0 + 116
        lines = [
            ('colors.toml', (237, 145, 251)),
            ('mode = "dark"', (180, 210, 255)),
            ('accent = "#6488f0"', (160, 255, 230)),
            ('background = "#1e1e2e"', (200, 200, 220)),
            ('foreground = "#FAF6F8"', (200, 200, 220)),
            ('-- first day with you', (140, 130, 160)),
        ]
        for i, (line, col) in enumerate(lines):
            d.text((x0, y + i * 20), line, font=ps.font(F(11)), fill=col,
                   anchor="ls")
        if int(t * 2) % 2 == 0:
            d.rectangle((x0 + 180, y + 4 * 20 - 12, x0 + 188,
                         y + 4 * 20 + 2), fill=(160, 255, 230, 200))
        d.text((rect[0] + 14, rect[3] - 14), "git: first-day",
               font=ps.font(F(11)), fill=(140, 132, 160), anchor="ls")

    def stall_clip(self, base, t):
        rect = (1040, 440, 1480, 740)
        base.alpha_composite(shadow_layer((W, H), rect, 14, 18, 100, (0, 8)))
        base.alpha_composite(glass(rect, 14, 238, 30, "clipboard history"),
                             (L(rect[0]), L(rect[1])))
        d = SD(base)
        x0, y0 = rect[0] + 16, rect[1] + 46
        if t >= 3.45:
            d.text((x0, y0), "> bored", font=ps.font(F(13), True),
                   fill=GREEN, anchor="ls")
        # The stall fills in step with the filmstrip: no phantom shot_004.
        shots = [
            ("wand", "shot_001.png", "14:32:07", 1.85),
            ("magic", "shot_002.png", "14:32:11", 2.77),
            ("side", "shot_003.png", "14:32:19", 3.45),
        ]
        for i, (key, name, stamp, birth) in enumerate(shots):
            if t < birth:
                continue
            im = unit_frame(key, t, i * 5)
            card = self.photo_card(
                im, name, stamp, (96, 58), tilt=0, border=3,
                osd="I look so bored" if i == 2 else None)
            base.alpha_composite(card, (L(x0 + i * 96), L(y0 + 26 + i * 4)))
        d.text((rect[0] + 14, rect[3] - 14), "SUPER + CTRL + V",
               font=ps.font(F(11)), fill=(140, 132, 160), anchor="ls")

    def stall_sign(self, base, t):
        rect = (1500, 440, 1860, 740)
        base.alpha_composite(shadow_layer((W, H), rect, 14, 18, 100, (0, 8)))
        base.alpha_composite(glass(rect, 14, 238, 30, "branding // screensaver"),
                             (L(rect[0]), L(rect[1])))
        d = SD(base)
        use_elyms = t >= 9.2
        lines = (["I USE", "ELYMS", "BTW"] if use_elyms
                 else ["I USE", "ARCH", "BTW"])
        cx = (rect[0] + rect[2]) // 2
        # center the block inside the terminal content, below the title bar
        top = rect[1] + 30
        bottom = rect[3]
        line_h = 42
        block_h = len(lines) * line_h + 34
        y = top + max(10, (bottom - top - block_h) // 2) + 20
        for i, line in enumerate(lines):
            d.text((cx, y + i * line_h), line, font=ps.font(F(32), True),
                   fill=(237, 145, 251) if use_elyms else (160, 150, 190),
                   anchor="mm")
        d.text((cx, y + len(lines) * line_h + 6),
               "(doge" if not use_elyms else "♥",
               font=ps.font(F(16), True),
               fill=(160, 150, 190) if not use_elyms else PINK, anchor="mm")
        if int(t * 2) % 2 == 0:
            d.rectangle((cx - 5, y + len(lines) * line_h + 26,
                         cx + 5, y + len(lines) * line_h + 38),
                        fill=(200, 255, 230, 200))

    def draw_filmstrip(self, base, t, cards):
        rect = (110, 956, 1860, 1044)
        base.alpha_composite(glass(rect, 14, 220, 0, ""),
                             (L(rect[0]), L(rect[1])))
        d = SD(base)
        d.text((rect[0] + 14, rect[1] + 18), "SHOTS",
               font=ps.font(F(11), True), fill=DIM, anchor="ls")
        d.text((rect[0] + 14, rect[1] + 44), "%02d" % len(cards),
               font=ps.font(F(22), True), fill=INK, anchor="ls")
        for i, card in enumerate(cards):
            x = rect[0] + 76 + i * 300
            y = rect[1] + 8
            base.alpha_composite(card.resize((max(1, L(286)), max(1, L(72))),
                                             Image.LANCZOS), (L(x), L(y)))
        d.text((rect[2] - 14, rect[1] + 18), "PRINT SCREEN",
               font=ps.font(F(11)), fill=(140, 132, 160), anchor="rs")

    # ------------------------------------------------------------ scenes

    def opening(self, base, t):
        """shot4 tail -> click [ 好呀 ] -> collapse -> Elyms1 desktop."""
        frame = self.shot4_last
        if frame is None:
            return
        bx, by = SHOT4_BTN
        # cursor path: bottom-right -> button
        k = ps.smooth(t / 0.08)
        pos = (ps.lerp(1250, bx, k), ps.lerp(940, by, k))
        if t < 0.08:
            base.alpha_composite(frame.convert("RGBA"), (0, 0))
            self.draw_cursor(base, t, pos, hot=False, bracket=False)
            return
        # click ring + collapse toward the button
        p = ps.smooth((t - 0.08) / 0.22)
        scale = 1.0 - 0.92 * p
        alpha = 1.0 - ps.smooth(min(1.0, p * 1.15))
        small = frame.resize((max(1, int(W * scale)), max(1, int(H * scale))),
                             Image.LANCZOS).convert("RGBA")
        small.putalpha(int(255 * alpha))
        # scale around the button, so [ 好呀 ] stays under the click ring
        x = int(bx - bx * scale)
        y = int(by - by * scale)
        base.alpha_composite(small, (L(x), L(y)))
        d = SD(base)
        rr = 18 + 58 * min(1.0, (t - 0.08) / 0.12)
        aa = int(230 * (1 - min(1.0, (t - 0.08) / 0.14)))
        d.ellipse((bx - rr, by - rr, bx + rr, by + rr),
                  outline=(255, 255, 255, aa), width=3)
        # click flash
        if t < 0.14:
            a = 0.30 * (1 - (t - 0.08) / 0.06)
            base.alpha_composite(Image.new("RGBA", (W, H),
                                           (255, 255, 255, int(255 * a))))
        self.draw_cursor(base, t, (bx, by), hot=True, bracket=False)

    def frame(self, t):
        base = self.bg.copy()
        base.alpha_composite(self.glow, (0, 0))
        # particles drift
        p = self.particles.copy()
        base.alpha_composite(p, (0, L(4 * math.sin(t * 0.8))))
        if t < 0.30 and self.shot4_last is not None:
            self.opening(base, t)
        else:
            if t < 7.382:
                self.scene_stage(base, t)
            elif t < 10.15:
                self.scene_keep(base, t)
            else:
                self.scene_desktop(base, t)
            if not (9.23 <= t < 10.15):
                self.draw_topbar(base, t)
        # global scanlines + vignette
        arr = np.asarray(base.convert("RGB"), np.float32)
        arr[::max(1, L(3))] *= 0.965
        arr = arr * 0.98 + 2
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        return out

    def scene_stage(self, base, t, real=False):
        if t < 1.38:
            key = "idle"
        elif t < 2.31:
            key = "wand"
        elif t < 3.23:
            key = "magic"
        elif t < 3.45:
            key = "side"
        elif t < 3.68:
            key = "real"
        elif t < 3.95:
            key = "side"
        elif t < 5.08:
            key = "shut"
        else:
            key = "close"
        self.stall_theme(base, t)
        if not real:
            self.stall_btop(base, t)
            self.stall_clip(base, t)
        self.stall_sign(base, t)
        if not real:
            # stage boot scale
            k = ps.smooth((t - self.boot_offset) / 0.45)
            x0, y0, x1, y1 = 110, 92, 1010, 940
            if k < 1:
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                x0 = int(cx + (x0 - cx) * k)
                x1 = int(cx + (x1 - cx) * k)
                y0 = int(cy + (y0 - cy) * k)
                y1 = int(cy + (y1 - cy) * k)
            self.stage(base, t, (x0, y0, x1, y1), key)
        # filmstrip cards
        cards = []
        if t >= 1.85:
            cards.append(self.photo_card(unit_frame("wand", 1.85),
                                         "shot_001.png", "14:32:07",
                                         (300, 86), tilt=-2, border=4))
        if t >= 2.77:
            cards.append(self.photo_card(unit_frame("magic", 2.77),
                                         "shot_002.png", "14:32:11",
                                         (300, 86), tilt=1, border=4))
        if t >= 3.45:
            cards.append(self.photo_card(unit_frame("side", 3.45),
                                         "shot_003.png", "14:32:19",
                                         (300, 86), tilt=3, border=4,
                                         osd="I look so bored"))
        self.draw_filmstrip(base, t, cards)
        # cursor path
        pos = self.cursor_pos(t)
        self.draw_cursor(base, t, pos, hot=(1.8 < t < 1.95 or 2.75 < t < 2.85))
        # keycaps
        if 1.35 < t < 2.05:
            self.draw_keycap(base, t, "PRINT SCREEN", (1500, 900),
                             active=1.8 < t < 1.95,
                             alpha=ps.smooth((t - 1.35) / 0.2))
        if 4.28 < t < 4.72:
            self.draw_keycap(base, t, "SUPER + CTRL + V", (1440, 900),
                             active=4.42 < t < 4.55,
                             alpha=ps.smooth((t - 4.28) / 0.15))
        # screenshot flash
        for ft, dur in [(1.85, 0.08), (2.77, 0.08), (3.45, 0.10)]:
            if ft <= t < ft + dur:
                a = 0.22 * (1 - (t - ft) / dur)
                flash = Image.new("RGBA", (W, H),
                                  (255, 255, 255, int(255 * a)))
                base.alpha_composite(flash)
        # candid card
        if 3.45 <= t < 4.62:
            k = ps.smooth((t - 3.45) / 0.22)
            cw, ch = 760, 500
            cx = int(960 - cw / 2 + (1 - k) * 40)
            cy = int(250 - (1 - k) * 30)
            card = self.photo_card(unit_frame("side", 3.45), "shot_003.png",
                                   "14:32:19", (cw, ch), tilt=-3, border=12,
                                   osd="I look so bored")
            if t > 3.9:
                card = card.rotate(2, expand=True, resample=Image.BICUBIC)
            base.alpha_composite(card, (L(cx), L(cy)))
            d = SD(base)
            d.text((cx + 30, cy + ch - 44), "frame 0x1A // eyes closed",
                   font=ps.font(F(16), True), fill=(255, 120, 150),
                   anchor="ls")
            if t > 3.8:
                self.bubble(base, t, (cx + cw - 360, cy - 120),
                            "别发那张！我看起来好无聊", alpha=k)
        # clipboard fan
        if 4.28 <= t < 4.64:
            k = ps.smooth((t - 4.28) / 0.18)
            cx, cy = 700, 330
            for i, key in enumerate(["side", "magic", "wand"]):
                card = self.photo_card(
                    unit_frame(key, t), "shot_%03d.png" % (3 - i),
                    "14:32:%02d" % (19 - i * 4), (300, 185),
                    tilt=-10 + i * 9, border=6,
                    osd="I look so bored" if key == "side" else None)
                base.alpha_composite(card, (L(cx + i * 46), L(cy + i * 16)))
            d = SD(base)
            d.rounded_rectangle((cx - 20, cy - 58, cx + 620, cy - 14),
                                radius=10, fill=(18, 16, 28, 235),
                                outline=(237, 145, 251, 180), width=1)
            d.text((cx, cy - 36), "> bored", font=ps.font(F(18), True),
                   fill=GREEN, anchor="lm")
        # annotation editor
        if 4.62 <= t < 6.42:
            dx, dy = self.drag_offset(t)
            self.annotation(base, t, dx, dy)
            if dx or dy:
                d = SD(base)
                d.text((1210 + dx, 278 + dy), "✥",
                       font=ps.font(F(18), True),
                       fill=(255, 230, 250), anchor="mm")
        # save toast
        if 6.32 <= t < 7.12:
            a = ps.smooth((t - 6.32) / 0.18) * (1 - ps.smooth((t - 7.0) / 0.12))
            self.toast(base, (1470, 820), "saved to ~/Pictures/Screenshots",
                       "shot_003.png  ·  3.4 MB", GREEN, a)
        # ending smile bubble
        if 6.75 <= t < 7.38:
            a = ps.smooth((t - 6.75) / 0.2)
            self.bubble(base, t, (720, 760), "……这张，真的留着？", a, w=360)

    def drag_offset(self, t):
        if not (5.55 <= t < 5.95):
            return 0, 0
        if t < 5.75:
            k = ps.smooth((t - 5.55) / 0.20)
        else:
            k = 1.0 - ps.ease_out_back((t - 5.75) / 0.20)
        return int(-70 * k), int(-18 * k)

    def annotation(self, base, t, dx=0, dy=0):
        rect = (760 + dx, 248 + dy, 1640 + dx, 812 + dy)
        base.alpha_composite(shadow_layer((W, H), rect, 16, 24, 160, (0, 12)))
        base.alpha_composite(glass(rect, 16, 242, 34, "omasnap // annotate"),
                             (L(rect[0]), L(rect[1])))
        d = SD(base)
        x0, y0 = rect[0] + 18, rect[1] + 52
        img = fit_cover(unit_frame("side", 3.45),
                        (max(1, L(560)), max(1, L(350))))
        idraw = SD(img)
        idraw.rectangle((10, 318, 210, 344), fill=(0, 0, 0, 170))
        idraw.text((16, 338), "I look so bored", font=ps.font(F(14), True),
                   fill=(160, 255, 230), anchor="ls")
        base.paste(img, (L(x0), L(y0)))
        d.rectangle((x0, y0, x0 + 560, y0 + 350), outline=(90, 84, 110),
                    width=1)
        # right panel
        px = x0 + 590
        d.text((px, y0 + 8), "MARKUP", font=ps.font(F(11), True), fill=DIM,
               anchor="ls")
        tools = ["↖", "□", "T", "♥", "✂"]
        for i, tool in enumerate(tools):
            tx = px + (i % 3) * 54
            ty = y0 + 28 + (i // 3) * 50
            hi = (tool == "♥" and t > 5.0)
            d.rounded_rectangle((tx, ty, tx + 44, ty + 40), radius=7,
                                fill=(44, 32, 62, 230) if hi else
                                (28, 24, 40, 220),
                                outline=(237, 145, 251, 210) if hi else
                                (80, 72, 100, 180))
            d.text((tx + 22, ty + 20), tool, font=ps.font(F(17), True),
                   fill=PINK if hi else INK, anchor="mm")
        d.text((px, y0 + 150), "OCR", font=ps.font(F(11), True), fill=DIM,
               anchor="ls")
        d.rounded_rectangle((px, y0 + 162, px + 244, y0 + 212), radius=7,
                            fill=(18, 16, 28, 230),
                            outline=CYAN if t > 5.15 else (80, 72, 100, 160),
                            width=1)
        d.text((px + 10, y0 + 180), "I look so bored",
               font=ps.font(F(14), True),
               fill=(230, 255, 250) if t > 5.15 else DIM, anchor="ls")
        if t > 5.35:
            d.text((px + 10, y0 + 202), "→ clipboard",
                   font=ps.font(F(11)), fill=CYAN, anchor="ls")
        # heart drawn on cheek
        if t > 5.02:
            k = ps.smooth((t - 5.02) / 0.22)
            hx, hy = x0 + 300, y0 + 160
            d.arc((hx - 16, hy - 12, hx, hy + 6), 180, 360, fill=PINK, width=4)
            d.arc((hx, hy - 12, hx + 16, hy + 6), 180, 360, fill=PINK, width=4)
            d.line((hx - 16, hy + 2, hx, hy + 20, hx + 16, hy + 2),
                   fill=PINK, width=4)
        # OCR selection: select the line that is actually in the screenshot.
        if t > 5.15:
            sx, sy, sw, sh = x0 + 8, y0 + 316, 206, 30
            d.rectangle((sx, sy, sx + sw, sy + sh), outline=CYAN, width=2)
            d.text((sx + 8, sy + 15), "I look so bored",
                   font=ps.font(F(14), True), fill=(230, 255, 250),
                   anchor="lm")
        # keep / delete
        bx, by = px, y0 + 430
        d.rounded_rectangle((bx, by, bx + 118, by + 40), radius=8,
                            fill=(36, 60, 42, 235), outline=GREEN, width=1)
        d.text((bx + 59, by + 20), "KEEP", font=ps.font(F(15), True),
               fill=GREEN, anchor="mm")
        d.rounded_rectangle((bx + 130, by, bx + 252, by + 40), radius=8,
                            fill=(60, 28, 34, 235), outline=RED, width=1)
        d.text((bx + 191, by + 20), "DELETE", font=ps.font(F(15), True),
               fill=RED, anchor="mm")
        if 6.2 <= t < 6.5:
            d.rounded_rectangle((bx, by, bx + 118, by + 40), radius=8,
                                outline=(255, 255, 255), width=2)

    def cursor_pos(self, t):
        keys = [
            (0.00, (1660, 980)), (0.35, (1500, 900)), (1.20, (1080, 520)),
            (1.85, (980, 540)), (2.20, (1300, 300)), (2.77, (1260, 290)),
            (3.10, (980, 560)), (3.45, (900, 560)), (3.90, (760, 600)),
            (4.28, (1240, 600)), (4.56, (980, 460)), (4.90, (1320, 420)),
            (5.20, (1420, 380)), (5.55, (1200, 270)), (5.75, (1130, 252)),
            (5.95, (1200, 270)), (6.30, (1427, 750)),
            (6.80, (1080, 700)), (7.38, (1200, 680)), (8.20, (1600, 600)),
            (9.20, (1300, 600)), (10.15, (1500, 300)), (11.20, (1400, 400)),
            (12.00, (1200, 520)), (12.40, (1200, 520)),
            (13.60, (1780, 145)), (14.20, (1500, 700)),
        ]
        if 5.55 <= t < 5.95:
            dx, dy = self.drag_offset(t)
            return (1200 + dx, 270 + dy)
        if t <= keys[0][0]:
            return keys[0][1]
        for i in range(len(keys) - 1):
            t0, p0 = keys[i]
            t1, p1 = keys[i + 1]
            if t0 <= t <= t1:
                k = ps.smooth((t - t0) / max(1e-6, t1 - t0))
                return (ps.lerp(p0[0], p1[0], k), ps.lerp(p0[1], p1[1], k))
        return keys[-1][1]

    def scene_keep(self, base, t, real_host=None):
        # scrapbook wall
        board = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = SD(board)
        for yy in range(60, 960, 36):
            d.line((0, yy, DW, yy), fill=(120, 96, 160, 14), width=1)
        for xx in range(0, DW, 36):
            d.line((xx, 60, xx, 960), fill=(120, 96, 160, 10), width=1)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = SD(glow)
        gd.ellipse((440, 120, 1400, 900), fill=(120, 70, 190, 34))
        board.alpha_composite(glow.filter(ImageFilter.GaussianBlur(F(80))),
                              (0, 0))
        board.alpha_composite(Image.new("RGBA", (W, H), (6, 3, 12, 78)), (0, 0))
        base.alpha_composite(board, (0, 0))
        # small keepsakes pinned around the edges
        for key, x, y, ang in [("wand", 40, 82, -5), ("close", 1690, 96, 4),
                               ("magic", 1580, 760, -3)]:
            card = self.photo_card(unit_frame(key, t, 3), "kept.png",
                                   "14:32", (220, 140), tilt=ang, border=4)
            base.alpha_composite(card, (L(x), L(y)))
        # candid card center
        card = self.photo_card(unit_frame("side", 3.45), "shot_003.png",
                               "14:32:19", (620, 400), tilt=-2, border=10,
                               osd="I look so bored")
        base.alpha_composite(card, (L(700), L(220)))
        tape = Image.new("RGBA", (max(1, L(120)), max(1, L(26))),
                         (237, 145, 251, 120))
        base.alpha_composite(tape, (L(760), L(206)))
        base.alpha_composite(tape, (L(1190), L(600)))
        # host cam (2K: 880x576 @ 80,400)
        self.stage(base, t, (60, 300, 720, 732), "real", chrome=True,
                   cam=True, title="cam://elyms")
        # transcode terminal
        trect = (1360, 300, 1840, 800)
        base.alpha_composite(shadow_layer((W, H), trect, 12, 18, 110, (0, 8)))
        base.alpha_composite(glass(trect, 12, 240, 28,
                                   "omarchy transcode ascii"),
                             (L(trect[0]), L(trect[1])))
        d = SD(base)
        x0, y0 = trect[0] + 16, trect[1] + 46
        lines = [
            ("$ omarchy transcode ascii shot_003.png --cols 160",
             (180, 210, 255)),
            ("reading  shot_003.png ... 880x620", (160, 150, 190)),
            ("cells  160 x 90  ·  14,400", (160, 255, 230)),
            ("ramp   ' .:-=+*#%@'", (160, 255, 230)),
            ("writing ~/.config/omarchy/branding/screensaver.txt",
             (180, 210, 255)),
        ]
        for i, (line, col) in enumerate(lines):
            if t < 7.45 + i * 0.14:
                break
            d.text((x0, y0 + i * 22), line, font=ps.font(F(11)), fill=col,
                   anchor="ls")
        if t > 8.15:
            k = ps.smooth((t - 8.15) / 0.25)
            ascii_im = self.ascii_small.resize(
                (max(1, L(440)), max(1, L(248))), Image.LANCZOS)
            base.alpha_composite(ascii_im.convert("RGBA"),
                                 (L(x0), L(y0 + 120)))
            d.rectangle((x0, y0 + 120, x0 + 440, y0 + 368),
                        outline=(160, 255, 230, int(160 * k)), width=1)
        # bottom shell strip
        if t > 7.50:
            strip = (60, 846, 1320, 908)
            base.alpha_composite(glass(strip, 10, 232, 0, ""),
                                 (L(strip[0]), L(strip[1])))
            d = SD(base)
            d.text((strip[0] + 18, strip[1] + 32), "$ ",
                   font=ps.font(F(15), True), fill=DIM, anchor="ls")
            d.text((strip[0] + 42, strip[1] + 32),
                   "cp shot_003.png ~/Pictures/keeps/",
                   font=ps.font(F(15), True), fill=(160, 255, 230),
                   anchor="ls")
            if int(t * 2) % 2 == 0:
                tw = TWd("cp shot_003.png ~/Pictures/keeps/", 15, True)
                d.rectangle((strip[0] + 48 + tw, strip[1] + 22,
                             strip[0] + 56 + tw, strip[1] + 40),
                            fill=(160, 255, 230, 200))
        # ASCII screensaver
        if t >= 9.23:
            self.screensaver(base, t, real_host=real_host)

    def screensaver(self, base, t, real_host=None):
        k = ps.smooth((t - 9.23) / 0.16) * (1 - ps.smooth((t - 10.03) / 0.12))
        if k <= 0.01:
            return
        # opaque RGB layer, then one global fade: drawing RGBA scanlines
        # directly on a transparent layer punches holes through it.
        layer = Image.new("RGB", (W, H), (3, 2, 8))
        layer.paste(self.ascii_full.convert("RGB"), (0, 0))
        d = SD(layer)
        d.rectangle((0, 0, DW, 150), fill=(3, 2, 8))
        d.rectangle((0, DH - 92, DW, DH), fill=(3, 2, 8))
        d.text((DW // 2, 64), "I LIKE ELYMS BTW",
               font=ps.font(F(48), True),
               fill=(237, 145, 251), anchor="mm")
        d.text((DW // 2, 112), "branding // screensaver",
               font=ps.font(F(16)), fill=(190, 180, 210), anchor="mm")
        d.text((DW // 2, DH - 44), "[ any key to wake ]",
               font=ps.font(F(18), True), fill=(220, 210, 240),
               anchor="mm")
        # live cam
        cam = (1500, 760, 1820, 980)
        d.rounded_rectangle(cam, radius=12, fill=(16, 12, 24),
                            outline=(237, 145, 251), width=1)
        box = (max(1, L(cam[2] - cam[0] - 8)),
               max(1, L(cam[3] - cam[1] - 28)))
        if real_host is not None:
            pose = fit_cover(real_host, box)
        else:
            pose = fit_cover(unit_frame("real", t), box)
        layer.paste(pose, (L(cam[0] + 4), L(cam[1] + 4)))
        d = SD(layer)
        d.text((cam[0] + 12, cam[1] + 16), "● live",
               font=ps.font(F(11), True), fill=RED, anchor="lm")
        # scanlines: opaque dark, then global fade
        raw = ImageDraw.Draw(layer)
        for yy in range(0, H, max(1, L(4))):
            raw.line((0, yy, W, yy), fill=(2, 1, 5), width=1)
        rgba = layer.convert("RGBA")
        rgba.putalpha(int(255 * k))
        base.alpha_composite(rgba, (0, 0))

    def scene_desktop(self, base, t, real_host=None):
        base.alpha_composite(self.collage, (0, 0))
        # soft floor gradient
        grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = SD(grad)
        for yy in range(760, DH):
            a = int(110 * (yy - 760) / 320)
            gd.line((0, yy, DW, yy), fill=(7, 4, 14, a), width=1)
        base.alpha_composite(grad, (0, 0))
        # character window
        crect = (60, 380, 660, 900)
        self.stage(base, t, crect, "real", chrome=False)
        d = SD(base)
        d.rounded_rectangle((crect[0], crect[1], crect[2], crect[3]),
                            radius=12, outline=(150, 120, 210, 120), width=1)
        d.rounded_rectangle((crect[0] + 14, crect[1] + 14,
                             crect[0] + 86, crect[1] + 42), radius=9,
                            fill=(20, 14, 30, 210))
        d.text((crect[0] + 28, crect[1] + 28), "● LIVE",
               font=ps.font(F(12), True), fill=RED, anchor="lm")
        # speech bubble
        if 11.45 <= t < 12.35:
            a = ps.smooth((t - 11.45) / 0.2) * (1 - ps.smooth((t - 12.25) / 0.1))
            self.bubble(base, t, (700, 700), "……嗯，我也喜欢有你在这里。", a,
                        w=460)
        # selfie
        if t >= 12.35:
            k = ps.smooth((t - 12.35) / 0.22)
            card = self.photo_card(unit_frame("wand", t), "shot_006.png",
                                   "14:47:03", (600, 390), tilt=2, border=10)
            base.alpha_composite(card, (L(860), L(260)))
            # heart sticker + tiny cursor on the print
            d = SD(base)
            hx, hy = 930, 330
            d.arc((hx - 12, hy - 9, hx, hy + 5), 180, 360, fill=PINK, width=3)
            d.arc((hx, hy - 9, hx + 12, hy + 5), 180, 360, fill=PINK, width=3)
            d.line((hx - 12, hy + 2, hx, hy + 16, hx + 12, hy + 2),
                   fill=PINK, width=3)
            # (card already carries the filename and timestamp)
            if t < 12.45:
                a = 70 * (1 - (t - 12.35) / 0.10)
                flash = Image.new("RGBA", (W, H), (255, 255, 255, int(a)))
                base.alpha_composite(flash)
        # final notification: appears just before the 13.60 click so the
        # cursor has a visible target when it lands.  D3 says 13.40 淡入 and
        # the acceptance list says 13.40 已可见, so the 0.14 s ramp starts at
        # 13.34: 42% at 13.40, fully in by 13.48, 13.55 完整.
        if t >= 13.34:
            a = ps.smooth((t - 13.34) / 0.14)
            self.elyms_widget_toast(base, t, a)
        # bottom caption
        d = SD(base)
        d.text((70, 1030), "first day // kept",
               font=ps.font(F(16), True), fill=(200, 180, 230), anchor="ls")
        d.text((DW - 70, 1030), "~/Pictures/keeps",
               font=ps.font(F(13)), fill=(140, 130, 160), anchor="rs")
        # cursor
        self.draw_cursor(base, t, self.cursor_pos(t),
                         hot=(12.3 < t < 12.5 or 13.55 < t < 13.7))
        # keycap
        if 10.1 < t < 10.8:
            self.draw_keycap(base, t, "SUPER + CTRL + W", (1440, 900),
                             active=10.15 < t < 10.3,
                             alpha=ps.smooth((t - 10.1) / 0.2))


STILL_TIMES = [0.05, 0.20, 0.32, 0.60, 1.20, 2.00, 2.40, 2.90,
               3.60, 4.00, 4.50, 5.20, 5.70, 5.90, 6.40, 7.00,
               7.60, 8.60, 9.50, 10.40, 11.70, 12.60, 13.70, 14.80]


def _suffix():
    return "-2k" if K > 1.2 else ""


def render_stills(r):
    dest = WORK / ("stills" + _suffix())
    dest.mkdir(parents=True, exist_ok=True)
    for t in STILL_TIMES:
        p = dest / ("shot5-%05.2f.png" % t)
        r.frame(t).save(p)
        print(p)


def render_contact():
    dest = WORK / ("stills" + _suffix())
    paths = [dest / ("shot5-%05.2f.png" % t) for t in STILL_TIMES]
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = 384, 216
    label = 22
    cols = 4
    rows = (len(paths) + cols - 1) // cols
    gap = 10
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    fnt = ps.font(14, True)
    for i, (im, t) in enumerate(zip(thumbs, STILL_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 4), "%.2f  /  %.2f" % (t, 56.38 + t),
               font=fnt, fill=(235, 225, 250))
    out = WORK / ("shot5-contact%s.jpg" % _suffix())
    sheet.save(out, quality=92)
    print(out)


def render_gif(r, width=880, fps=15):
    tmp = WORK / "_gif"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(DURATION * fps)
    for i in range(count):
        im = r.frame(i / fps).resize((width, int(width * 9 / 16)),
                                     Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
    out = WORK / ("shot5-preview%s.gif" % _suffix())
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


def render_video(r, fps=30):
    out = WORK / "shot5-v0.0.2-720p-preview.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps),
         "-i", "-", "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264",
         "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        proc.stdin.write(r.frame(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def render_master(r, fps=30):
    """Silent master at the configured size: 457 f / 15.2333 s, no fade."""
    out = WORK / ("shot5-v0.0.2-%dp-silent.mp4" % H)
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps),
         "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
         "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        proc.stdin.write(r.frame(i / fps).tobytes())
        if i % 30 == 0:
            print("frame %d / %d" % (i, NFRAMES), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--master", action="store_true")
    ap.add_argument("--2k", dest="two_k", action="store_true",
                    help="render at 2560x1440 (design px x4/3, native type)")
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    r = Renderer(2560 if args.two_k else 1920)
    if args.stills:
        render_stills(r)
    if args.contact:
        render_contact()
    if args.gif:
        render_gif(r)
    if args.video:
        render_video(r)
    if args.master:
        render_master(r)


if __name__ == "__main__":
    main()
