#!/usr/bin/env python3
"""Shot 4 seg2 v2 — fake Hyprland tiling, glass terminals, pose column.

    0.00  clean pose is the Hyprland wallpaper; glass terminals tile in.
          left   : nvim (opens colors.toml -> theme.lua) / lazygit
          middle : merged matugen + wallpaper crop pipeline (one glass pane)
          right  : a standalone pose-01-talk column at 160:180 (576x648)
    ~3.95  real-form Omarchy image picker (768x432 selected preview +
          108x432 skewed slices) over the dimmed desktop.
    5.70   theme switch flash + accent sweep; all terminals switch to the
           elyms palette/syntax; the wallpaper hard-cuts pose -> Elyms1.
    5.70-7.59  no dialogue; the glass desktop holds.

Run:
    work/shot2/.venv/bin/python tools/shot4/prototype_seg2.py --stills --contact
    ... --gif
    ... --video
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
sys.path.insert(0, str(HERE))

import prototype_mosaic as pm  # noqa: E402
import prototype_stack as ps  # noqa: E402
from render_scale import ScaledDraw  # noqa: E402

ROOT = ps.ROOT
WORK = ROOT / "work/shot4/seg2"
THEME = Path.home() / ".config/omarchy/themes"
STOCK = Path("/usr/share/omarchy/themes")
ELYMS = THEME / "elyms"
WALL_SRC = ELYMS / "backgrounds/Elyms1.jpg"
POSE_WALL = WORK / "hyprland-pose.png"
POSE_WALL_2K = WORK / "hyprland-pose-2k.png"
POSE_UNIT = ROOT / ("assets/bundles/shot0-2026-11-13/units/"
                    "pose-01-talk/frames/0020.ppm")
DESIGN_W, DESIGN_H = 1920, 1080
DURATION = 7.590
SWITCH_T = 5.700
PICKER_OPEN = 3.950
PICKER_CLOSE = 5.620
FPS = 24
SPREAD_START = 7.090
SPREAD_DUR = 0.500
SPREAD_DIR = {
    "nvim": (-1100, -560),
    "lazygit": (-1100, 560),
    "pipeline": (0, 1100),
    "pose": (1100, -420),
}

# --------------------------------------------------------------- palettes


def pal(**kw):
    return {k: ps.rgb(v) for k, v in kw.items()}


MOCHA = pal(
    bg="#1e1e2e", fg="#cdd6f4", dim="#6c7086", accent="#cba6f7",
    title="#181825", border="#45475a", warn="#f38ba8", ok="#a6e3a1",
    gold="#f9e2af", blue="#89b4fa", cyan="#89dceb", green="#a6e3a1",
    yellow="#f9e2af", magenta="#f5c2e7", red="#f38ba8", selection="#313244",
    orange="#fab387")
ELYMS_PAL = pal(
    bg="#1e1e2e", fg="#FAF6F8", dim="#69656b", accent="#6488f0",
    title="#0f0711", border="#45475a", warn="#b879e1", ok="#afff96",
    gold="#a1e574", blue="#6488f0", cyan="#00f9e7", green="#afff96",
    yellow="#a1e574", magenta="#ed91fb", red="#b879e1", selection="#45475a",
    orange="#c38de6")


def mono(px, bold=False):
    return ps.font(px, bold)


def sans(px, bold=False):
    path = ("/usr/share/fonts/noto/NotoSans-Regular.ttf" if not bold
            else "/usr/share/fonts/noto/NotoSans-Bold.ttf")
    return ImageFont.truetype(path, px)


def txt(d, x, y, value, px, color, bold=False):
    d.text((x, y), value, font=mono(px, bold), fill=color, anchor="ls")


def ctext(d, x, y, value, px, color, bold=False):
    ps.draw_text(d, (x, y), value, px, color, bold)


def segs(d, x, y, parts, px):
    for value, color, *rest in parts:
        bold = bool(rest and rest[0])
        f = mono(px, bold)
        d.text((x, y), value, font=f, fill=color, anchor="ls")
        x += d.textlength(value, font=f)
    return x


def _dev_rect(rect, k):
    return tuple(int(round(value * k)) for value in rect)


def clean_pose_wallpaper(width, height):
    """Clean pose wallpaper at the target size.

    1080p keeps the approved ``hyprland-pose.png``.  For 2K the same recipe
    is re-rendered natively (2K-BUILD §5.4): pose-01-talk frame 0020 at
    height x NEAREST in the centre, blurred stretch behind it, then
    0.84 brightness / 1.04 saturation.  Cached as ``hyprland-pose-2k.png``.
    """
    if width == DESIGN_W:
        return Image.open(POSE_WALL).convert("RGB")
    if POSE_WALL_2K.exists():
        cached = Image.open(POSE_WALL_2K).convert("RGB")
        if cached.size == (width, height):
            return cached
    s = height / float(DESIGN_H)
    src = Image.open(POSE_UNIT).convert("RGB")
    center = src.resize(
        (int(round(src.width * height / src.height)), height), Image.NEAREST)
    bg = src.resize((width, height), Image.LANCZOS).filter(
        ImageFilter.GaussianBlur(int(round(60 * s))))
    bg.paste(center, ((width - center.width) // 2, 0))
    bg = ImageEnhance.Brightness(bg).enhance(0.84)
    bg = ImageEnhance.Color(bg).enhance(1.04)
    bg.save(POSE_WALL_2K)
    return bg


# ---------------------------------------------------------------- picker


class Picker:
    NAMES = ["catppuccin", "everforest", "tokyo-night", "nanally",
             "stellarblade", "elyms"]

    def __init__(self, scale=1.0):
        self.k = scale
        paths = {
            "catppuccin": STOCK / "catppuccin/preview.png",
            "everforest": STOCK / "everforest/preview.png",
            "tokyo-night": STOCK / "tokyo-night/preview.png",
            "nanally": THEME / "nanally/preview.jpeg",
            "stellarblade": THEME / "stellarblade/preview.jpg",
            "elyms": ELYMS / "preview.jpg",
        }
        self.full, self.slice = {}, {}
        full_size = (int(round(768 * scale)), int(round(432 * scale)))
        slice_size = (int(round(108 * scale)), int(round(432 * scale)))
        for name in self.NAMES:
            im = Image.open(paths[name]).convert("RGB")
            self.full[name] = ImageOps.fit(im, full_size, Image.LANCZOS)
            self.slice[name] = ImageOps.fit(im, slice_size, Image.LANCZOS)
        self.label_font = sans(38)

    @staticmethod
    def display(name):
        return {"catppuccin": "Catppuccin", "everforest": "Everforest",
                "tokyo-night": "Tokyo Night", "nanally": "Nanally",
                "stellarblade": "Stellarblade", "elyms": "Elyms"}[name]

    def selected(self, t):
        if t < 4.35:
            return 0
        if t < 4.80:
            return 3
        if t < 5.05:
            return 4
        return 5

    def draw(self, base, t):
        op = ps.smooth((t - PICKER_OPEN) / 0.15) * (
            1 - ps.smooth((t - (PICKER_CLOSE - 0.14)) / 0.14))
        if op <= 0.01:
            return
        k = self.k
        base.alpha_composite(Image.new("RGBA", base.size,
                                       (6, 5, 10, int(190 * op))))
        sel = self.selected(t)
        sx, sy, sw, sh = 520, 250, 768, 432
        order = sorted([i for i in range(len(self.NAMES)) if i != sel],
                       key=lambda i: -abs(i - sel))
        for i in order:
            if i < sel:
                x = sx - 78 + (i - sel) * 78
            else:
                x = sx + sw - 30 + (i - sel - 1) * 78
            self._slice(base, self.NAMES[i], x, sy, op)
        layer = self.full[self.NAMES[sel]].convert("RGBA")
        if op < 1:
            layer.putalpha(int(255 * op))
        base.alpha_composite(layer, (int(round(sx * k)),
                                     int(round(sy * k))))
        d = ScaledDraw(base, k)
        d.rectangle((sx, sy, sx + sw, sy + sh), outline=(220, 220, 230),
                    width=2)
        name = self.display(self.NAMES[sel])
        d.text((sx + sw // 2, sy + sh + 64), name,
               font=self.label_font, fill=(255, 255, 255), anchor="ms")
        d.text((960, 1010), "←   →        ⏎        esc",
               font=mono(15), fill=(200, 200, 210), anchor="ms")

    def _slice(self, base, name, x, y, op):
        k = self.k
        cw, ch = int(round(136 * k)), int(round(432 * k))
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        canvas.paste(self.slice[name], (int(round(28 * k)), 0))
        mask = Image.new("L", (cw, ch), 0)
        md = ScaledDraw(mask, k)
        md.polygon([(28, 0), (136, 0), (108, 432), (0, 432)], fill=255)
        canvas.putalpha(ImageChops.multiply(canvas.getchannel("A"), mask))
        if op < 1:
            canvas.putalpha(canvas.getchannel("A").point(
                lambda v: int(v * op)))
        base.alpha_composite(canvas, (int(round((x - 28) * k)),
                                      int(round(y * k))))
        d = ScaledDraw(base, k)
        d.line([(x + 28, y), (x + 136, y), (x + 108, y + 432),
                (x, y + 432), (x + 28, y)], fill=(150, 150, 160, 200),
               width=1)


# ---------------------------------------------------------------- content


COLORS_TOML = [
    ("# Generated by Aether for Omarchy v4.", "comment"),
    ('mode = "dark"', "kv"),
    ("", "blank"),
    ('accent = "#6488f0"', "kv"),
    ('selection = "#45475a"', "kv"),
    ('selection_foreground = "#cdd6f4"', "kv"),
    ('muted = "#69656b"', "kv"),
    ("", "blank"),
    ('background = "#1e1e2e"', "kv"),
    ('dark_background = "#0f0711"', "kv"),
    ('darker_background = "#0a050c"', "kv"),
    ('lighter_background = "#2c222e"', "kv"),
    ("", "blank"),
    ('foreground = "#FAF6F8"', "kv"),
    ('dark_foreground = "#bcb9ba"', "kv"),
    ('light_foreground = "#fbf7f9"', "kv"),
    ('bright_foreground = "#fbf8fa"', "kv"),
    ("", "blank"),
    ('red = "#b879e1"', "kv"),
    ('yellow = "#a1e574"', "kv"),
    ('orange = "#c38de6"', "kv"),
    ('green = "#afff96"', "kv"),
    ('cyan = "#00f9e7"', "kv"),
    ('blue = "#6488f0"', "kv"),
    ('magenta = "#ed91fb"', "kv"),
    ('brown = "#75558a"', "kv"),
]

BACKGROUNDS_LUA = [
    ("-- backgrounds registry", "comment"),
    ("-- generated from ~/.config/omarchy/themes/elyms", "comment"),
    ("local backgrounds = {", "kw"),
    ('  { name = "Elyms1", size = "2208x1404" },', "kv"),
    ('  { name = "Elyms2", size = "4495x2860" },', "kv"),
    ('  { name = "Elyms7", size = "4568x2560" },', "kv"),
    ("}", "kw"),
    ("", "blank"),
    ("local function pick(name)", "kw"),
    ("  for _, bg in ipairs(backgrounds) do", "kw"),
    ("    if bg.name == name then", "kw"),
    ("      return bg", "kw"),
    ("    end", "kw"),
    ("  end", "kw"),
    ("end", "kw"),
    ("", "blank"),
    ("return {", "kw"),
    ('  pick = pick,', "kv"),
    ('  default = "Elyms1",', "kv"),
    ("  crop = { width = 1920, height = 1080 },", "kv"),
    ("}", "kw"),
]

PREVIEW_MD = [
    ("# elyms / preview", "h1"),
    ("", "blank"),
    ("- source: backgrounds/Elyms1.jpg", "li"),
    ("- size: 2208x1404", "li"),
    ("- crop: 1920x1080", "li"),
    ("- gravity: center", "li"),
    ("- format: png", "li"),
    ("- theme: elyms", "li"),
    ("", "blank"),
    ("## paths", "h2"),
    ("", "blank"),
    ("~/.config/omarchy/themes/elyms/backgrounds/", "dim"),
    ("~/.config/omarchy/themes/elyms/colors.toml", "dim"),
    ("~/.config/omarchy/themes/elyms/preview.jpg", "dim"),
    ("", "blank"),
    ("## render", "h2"),
    ("", "blank"),
    ("$ magick Elyms1.jpg -resize 1920x1080^ \\", "cmd"),
    ("    -gravity center -extent 1920x1080 elyms.png", "cmd"),
    ("", "blank"),
    ("ready for picker.", "ok"),
]

THEME_LUA = [
    ("-- elyms / omarchy theme", "comment"),
    ("-- generated from the wallpaper palette", "comment"),
    ("local palette = {", "kw"),
    ('  accent = "#6488f0",', "kv"),
    ('  selection = "#45475a",', "kv"),
    ('  background = "#1e1e2e",', "kv"),
    ('  foreground = "#FAF6F8",', "kv"),
    ('  muted = "#69656b",', "kv"),
    ("", "blank"),
    ('  red = "#b879e1",', "kv"),
    ('  yellow = "#a1e574",', "kv"),
    ('  orange = "#c38de6",', "kv"),
    ('  green = "#afff96",', "kv"),
    ('  cyan = "#00f9e7",', "kv"),
    ('  blue = "#6488f0",', "kv"),
    ('  magenta = "#ed91fb",', "kv"),
    ("}", "kw"),
    ("", "blank"),
    ("local function theme()", "kw"),
    ("  return {", "kw"),
    ("    bg = palette.background,", "kv"),
    ("    fg = palette.foreground,", "kv"),
    ("    accent = palette.accent,", "kv"),
    ("    ui = {", "kw"),
    ('      border = "#45475a",', "kv"),
    ("      selection = palette.selection,", "kv"),
    ("      cursor = palette.accent,", "kv"),
    ("    },", "kw"),
    ("    syntax = {", "kw"),
    ("      comment = palette.muted,", "kv"),
    ("      string = palette.green,", "kv"),
    ("      keyword = palette.blue,", "kv"),
    ("    },", "kw"),
    ("  }", "kw"),
    ("end", "kw"),
    ("", "blank"),
    ("return theme()", "kw"),
]


# ------------------------------------------------------------------ panes


PANES = [
    ("nvim", (12, 12, 552, 612), 0.06),
    ("lazygit", (12, 624, 552, 1068), 0.16),
    ("pipeline", (564, 12, 1320, 1068), 0.26),
    ("pose", (1332, 12, 1908, 1068), 0.36),
]


class Seg2Stage:
    def __init__(self, width=DESIGN_W):
        self.W = int(width)
        self.H = int(round(DESIGN_H * width / DESIGN_W))
        self.s = self.W / float(DESIGN_W)
        k = self.s
        self.target = "%dx%d" % (self.W, self.H)
        self.pose_wall = clean_pose_wallpaper(self.W, self.H)
        wall = Image.open(WALL_SRC).convert("RGB")
        sw, sh = wall.size
        fit = max(self.W / sw, self.H / sh)
        self.crop_offset = int(round((sh * fit - self.H) / 2))
        self.wall = ImageOps.fit(wall, (self.W, self.H), Image.LANCZOS)
        self.wall_thumb = ImageOps.fit(
            wall, (int(round(254 * k)), int(round(143 * k))),
            Image.LANCZOS)
        units = ROOT / "assets/bundles/shot0-2026-11-13/units"
        self.pose_units = {}
        for slug in ("pose-01-talk", "pose-04-talk", "pose-05-boil"):
            files = sorted((units / slug / "frames").glob("*.ppm"))
            self.pose_units[slug] = [
                Image.open(f).convert("RGB") for f in files
            ]
        self.masks, self.shadows = {}, {}
        radius = int(round(12 * k))
        pad = int(round(18 * k))
        for name, rect, _ in PANES:
            x0, y0, x1, y1 = _dev_rect(rect, k)
            w, h = x1 - x0, y1 - y0
            mask = Image.new("L", (w, h), 0)
            ImageDraw.Draw(mask).rounded_rectangle(
                (0, 0, w - 1, h - 1), radius=radius, fill=255)
            self.masks[name] = mask
            shadow = Image.new("RGBA", (w + 2 * pad, h + 2 * pad),
                               (0, 0, 0, 0))
            sd = ImageDraw.Draw(shadow)
            sd.rounded_rectangle(
                (pad, pad + int(round(4 * k)), pad + w, pad + h +
                 int(round(4 * k))),
                radius=int(round(14 * k)), fill=(0, 0, 0, 100))
            self.shadows[name] = shadow.filter(
                ImageFilter.GaussianBlur(int(round(12 * k))))
        self.glass = {}
        for key, wall_img in (("pose", self.pose_wall), ("wall", self.wall)):
            blur = wall_img.filter(
                ImageFilter.GaussianBlur(int(round(140 * k))))
            self.glass[key] = {}
            for name, rect, _ in PANES:
                x0, y0, x1, y1 = _dev_rect(rect, k)
                w, h = x1 - x0, y1 - y0
                dw, dh = rect[2] - rect[0], rect[3] - rect[1]
                crop = blur.crop((x0, y0, x1, y1)).convert("RGBA")
                alpha = 195 if name == "pose" else 232
                over = Image.new("RGBA", (w, h), (12, 12, 18, alpha))
                glass = Image.alpha_composite(crop, over)
                grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                gd = ScaledDraw(grad, k)
                for yy in range(dh):
                    gd.line((0, yy, dw, yy),
                            fill=(0, 0, 0, int(26 * yy / dh)))
                glass = Image.alpha_composite(glass, grad)
                sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                sd = ScaledDraw(sheen, k)
                for y in range(70):
                    a = int(22 * (1 - y / 70))
                    sd.line((0, y, dw, y), fill=(255, 255, 255, a))
                glass = Image.alpha_composite(glass, sheen)
                d = ScaledDraw(glass, k)
                d.rounded_rectangle((0, 0, dw - 1, dh - 1), radius=12,
                                    outline=(255, 255, 255, 30), width=1)
                glass.putalpha(ImageChops.multiply(
                    glass.getchannel("A"), self.masks[name]))
                self.glass[key][name] = glass
        self.picker = Picker(k)
        self.scan = self._scan()
        self.vignette = self._vignette()

    def _scan(self):
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        step = max(2, int(round(4 * self.s)))
        for y in range(0, self.H, step):
            d.line((0, y, self.W, y), fill=(0, 0, 0, 10))
        return layer

    def _vignette(self):
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        nx = (xx - self.W / 2) / (self.W / 2)
        ny = (yy - self.H / 2) / (self.H / 2)
        v = 1.0 - 0.16 * np.clip((nx ** 2 + ny ** 2) ** 0.9, 0, 1)
        arr = np.repeat((v * 255).astype(np.uint8)[:, :, None], 3, axis=2)
        return Image.fromarray(arr, "RGB")

    # ------------------------------------------------------------- panes
    def _draw_pane(self, base, name, rect, birth, th, t, wall_key):
        p = ps.smooth((t - birth) / 0.22)
        if p <= 0.001:
            return
        k = self.s
        x0, y0, x1, y1 = _dev_rect(rect, k)
        w, h = x1 - x0, y1 - y0
        dw, dh = rect[2] - rect[0], rect[3] - rect[1]
        img = self.glass[wall_key][name].copy()
        ui = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        if name == "nvim":
            self._nvim(ui, th, t, dw, dh)
        elif name == "lazygit":
            self._lazygit(ui, th, t, dw, dh)
        elif name == "pipeline":
            self._pipeline(ui, th, t, dw, dh)
        elif name == "pose":
            self._pose(ui, th, t, dw, dh)
        img = Image.alpha_composite(img, ui)
        active = name == "nvim"
        d = ScaledDraw(img, k)
        d.rounded_rectangle((0, 0, dw - 1, dh - 1), radius=12,
                            outline=(th["accent"] if active
                                     else th["border"]) + (255,),
                            width=2)
        img.putalpha(ImageChops.multiply(img.getchannel("A"),
                                         self.masks[name]))
        sp = (ps.smooth((t - SPREAD_START) / SPREAD_DUR)
              if t > SPREAD_START else 0.0)
        dx, dy = SPREAD_DIR[name]
        dx, dy = int(dx * sp * k), int(dy * sp * k)
        fade = 1.0 - sp
        sh = self.shadows[name].copy()
        sh.putalpha(sh.getchannel("A").point(
            lambda v: int(v * p * fade)))
        pad = int(round(18 * k))
        base.alpha_composite(sh, (x0 - pad + dx, y0 - pad + dy))
        sc = (0.965 + 0.035 * ps.ease_out(p)) * (1.0 + 0.06 * sp)
        nw, nh = int(w * sc), int(h * sc)
        img = img.resize((nw, nh), Image.BILINEAR)
        a = max(0, min(255, int(255 * p * fade)))
        img.putalpha(img.getchannel("A").point(
            lambda v: int(v * a / 255)))
        base.alpha_composite(img, (x0 + dx + (w - nw) // 2,
                                   y0 + dy + (h - nh) // 2))

    # -------------------------------------------------------------- nvim
    def _nvim(self, img, th, t, w, h):
        d = ScaledDraw(img, self.s)
        d.rectangle((0, 0, w, h), fill=th["bg"] + (130,))
        files = {
            "colors.toml": (COLORS_TOML, "toml"),
            "theme.lua": (THEME_LUA, "lua"),
            "backgrounds.lua": (BACKGROUNDS_LUA, "lua"),
            "preview.md": (PREVIEW_MD, "md"),
        }
        # loop the 4 files for the whole seg2 (docs used to stop at 3.60,
        # leaving the pane frozen for the last 4 s)
        order = ["colors.toml", "theme.lua", "backgrounds.lua", "preview.md"]
        step = 0.72
        idx = int(t / step)
        file = order[idx % len(order)]
        switched = idx * step
        lines, ftype = files[file]
        cmd = ":e %s" % file if 0 <= t - switched < 0.18 else ""
        # tabline
        d.rectangle((0, 0, w, 30), fill=th["title"] + (150,))
        x = 8
        for label in files:
            active = label == file
            tw = int(d.textlength(label, font=mono(12, True))) + 18
            if active:
                d.rectangle((x, 4, x + tw, 28), fill=th["bg"] + (120,))
                txt(d, x + 8, 21, label, 12, th["fg"], True)
            else:
                txt(d, x + 8, 21, label, 12, th["dim"])
            x += tw + 3
        # tree
        tree_w = 150
        d.rectangle((0, 30, tree_w, h - 26), fill=th["title"] + (120,))
        txt(d, 8, 48, "elyms", 11, th["accent"], True)
        tree = [("▾ backgrounds/", "dir"), ("Elyms1.jpg", "img"),
                ("Elyms2.jpg", "img"), ("Elyms7.jpg", "img"),
                ("colors.toml", "toml"), ("theme.lua", "lua"),
                ("backgrounds.lua", "lua"), ("preview.md", "md"),
                ("preview.jpg", "img"), ("icons.theme", "dim")]
        y = 70
        for name, kind in tree:
            color = {"dir": th["blue"], "img": th["magenta"],
                     "toml": th["yellow"], "lua": th["blue"],
                     "md": th["cyan"], "dim": th["dim"]}[kind]
            if name == file:
                d.rectangle((4, y - 14, tree_w - 4, y + 4),
                            fill=th["selection"] + (110,))
                color = th["fg"]
            indent = 14 if kind == "img" else 0
            txt(d, 10 + indent, y, name, 11, color)
            y += 19
        # buffer
        buf_x = tree_w + 6
        d.rectangle((tree_w, 30, buf_x, h - 26), fill=th["border"] + (90,))
        d.rectangle((buf_x, 30, w, h - 26), fill=th["bg"] + (185,))
        visible = 24
        cursor_line = 2 + int((t * 20) % max(1, len(lines) - 2))
        offset = max(0, min(len(lines) - visible, cursor_line - 14))
        y0, lh = 46, 19
        for row in range(visible):
            i = offset + row
            if i >= len(lines):
                break
            line, kind = lines[i]
            line = line.replace("1920x1080", self.target)
            if "width = 1920" in line:
                line = "  crop = { width = %d, height = %d }," % (
                    self.W, self.H)
            y = y0 + row * lh
            txt(d, buf_x + 8, y, str(i + 1).rjust(2), 10, th["dim"])
            if i == cursor_line:
                d.rectangle((buf_x + 30, y - 13, w - 6, y + 4),
                            fill=th["selection"] + (70,))
            if not line:
                continue
            x = buf_x + 34
            if kind == "comment":
                txt(d, x, y, line, 12, th["dim"])
            elif kind == "kw":
                segs(d, x, y, [(line, th["accent"], True)], 12)
            elif kind in ("h1", "h2"):
                txt(d, x, y, line, 12, th["accent"], True)
            elif kind == "li":
                txt(d, x, y, line, 12, th["fg"])
            elif kind == "cmd":
                txt(d, x, y, line, 12, th["green"])
            elif kind == "ok":
                txt(d, x, y, line, 12, th["ok"], True)
            elif kind == "dim":
                txt(d, x, y, line, 12, th["dim"])
            else:
                if " = " in line:
                    key, value = line.split(" = ", 1)
                    x2 = segs(d, x, y, [(key, th["blue"]),
                                        (" = ", th["dim"]),
                                        (value, th["green"])], 12)
                    if value.strip().startswith('"#') and len(value.strip()) >= 9:
                        try:
                            c = ps.rgb(value.strip().strip('"'))
                            d.rectangle((x2 + 4, y - 10, x2 + 16, y + 2),
                                        fill=c, outline=th["border"])
                        except ValueError:
                            pass
                else:
                    txt(d, x, y, line, 12, th["fg"])
        if (t * 3) % 2 < 1:
            d.rectangle((buf_x + 34, y0 + (cursor_line - offset) * lh - 12,
                         buf_x + 41, y0 + (cursor_line - offset) * lh + 3),
                        fill=th["accent"] + (170,))
        # statusline
        d.rectangle((0, h - 26, w, h), fill=th["title"] + (180,))
        d.rectangle((0, h - 26, 76, h), fill=th["accent"])
        txt(d, 11, h - 8, "NORMAL", 11, th["bg"], True)
        txt(d, 88, h - 8, file, 11, th["fg"], True)
        txt(d, 88 + int(d.textlength(file, font=mono(11, True))) + 10,
            h - 8, ftype, 11, th["dim"])
        txt(d, w - 116, h - 8, "%d,%d" % (cursor_line + 1, 1), 11, th["dim"])
        txt(d, w - 54, h - 8, "elyms", 11, th["accent"])
        if cmd:
            d.rectangle((0, h - 52, w, h - 26), fill=th["bg"] + (200,))
            txt(d, 10, h - 34, cmd, 12, th["fg"])
            d.rectangle((10 + int(d.textlength(cmd, font=mono(12))), h - 48,
                         18 + int(d.textlength(cmd, font=mono(12))), h - 29),
                        fill=th["accent"] + (170,))

    # ----------------------------------------------------------- lazygit
    def _lazygit(self, img, th, t, w, h):
        d = ScaledDraw(img, self.s)
        d.rectangle((0, 0, w, h), fill=th["bg"] + (140,))
        if t < 0.35:
            focus = "status"
        elif t < 1.00:
            focus = "files"
        elif t < 1.75:
            focus = "commits"
        elif t < 2.40:
            focus = "files"
        else:
            focus = "commits"
        file_i = int((t - 0.35) * 6) % 10 if focus == "files" else 0
        commit_i = int((t - 1.0) * 8) % 16 if focus == "commits" else 0
        staged = t > 0.60
        new_commit = t > 1.30
        popup = 1.90 <= t < 2.40
        files = [("M", "colors.toml"), ("??", "backgrounds/Elyms1.jpg"),
                 ("??", "backgrounds/Elyms2.jpg"), ("??", "backgrounds/Elyms7.jpg"),
                 ("M", "preview.jpg"), ("??", "theme.lock"),
                 ("M", "icons.theme"), ("??", ".aether-managed"),
                 ("M", "theme.lua"), ("??", "backgrounds.lua")]
        commits = [
            ("a1f0c3e", "feat: elyms theme"), ("b7d2a90", "chore: crop Elyms1"),
            ("c3e81f2", "fix: accent from image"), ("d9a04b7", "wip: matugen pipeline"),
            ("e5c76d1", "chore: theme dirs"), ("f0b2a44", "feat: picker hook"),
            ("0a7c9e3", "chore: preview"), ("1b8d0f4", "wip: glass terminals"),
            ("2c9e1a5", "feat: pose pane"), ("3d0f2b6", "chore: tiling layout"),
            ("5e2b4d8", "chore: picker rows"), ("6f3c5e9", "fix: syntax map"),
            ("7a4d6f0", "feat: matugen pane"), ("8b5e7a1", "chore: crops"),
            ("9c6f8b2", "wip: nvim cycle"), ("ad7a9c3", "chore: lazygit focus"),
        ]
        if new_commit:
            commits.insert(0, ("4e1a3c7", "wip: stage colors.toml"))

        def panel(xy, title, active):
            x0, y0, x1, y1 = xy
            d.rectangle((x0, y0, x1, y1), fill=th["bg"] + (70,),
                        outline=(th["accent"] if active else th["border"]) + (255,))
            txt(d, x0 + 8, y0 + 14, title, 11,
                th["accent"] if active else th["dim"], True)

        panel((8, 8, 190, 116), "Status", focus == "status")
        panel((198, 8, w - 8, 116), "Files", focus == "files")
        panel((8, 124, w - 8, h - 30), "Commits", focus == "commits")
        txt(d, 16, 38, "main", 12, th["green"], True)
        txt(d, 16, 58, "✓ up to date", 10, th["dim"])
        txt(d, 16, 78, "origin/main", 10, th["blue"])
        vis = 4
        off = max(0, min(len(files) - vis, file_i - 1))
        y = 36
        for i in range(off, min(len(files), off + vis)):
            st, name = files[i]
            if i == file_i and focus == "files":
                d.rectangle((204, y - 13, w - 14, y + 3),
                            fill=th["selection"] + (140,))
            color = th["green"] if (i == 0 and staged) else (
                th["yellow"] if st == "M" else th["red"])
            txt(d, 210, y, st, 11, color, True)
            txt(d, 236, y, name, 11, th["fg"])
            if i == 0 and staged:
                txt(d, w - 66, y, "staged", 9, th["green"])
            y += 19
        cvis = 10
        coff = max(0, min(len(commits) - cvis, commit_i - 2))
        y = 150
        for i in range(coff, min(len(commits), coff + cvis)):
            hsh, msg = commits[i]
            if i == commit_i and focus == "commits":
                d.rectangle((12, y - 13, w - 12, y + 3),
                            fill=th["selection"] + (140,))
            txt(d, 16, y, hsh, 10, th["dim"])
            txt(d, 82, y, msg, 10, th["fg"])
            y += 20
        d.rectangle((0, h - 26, w, h), fill=th["title"] + (180,))
        hint = {"status": "q quit", "files": "space stage   c commit   P push",
                "commits": "c commit   P push   q quit"}[focus]
        txt(d, 10, h - 8, hint, 10, th["dim"])
        txt(d, w - 54, h - 8, "main", 10, th["green"])
        # keycap
        key = "space" if focus == "files" else ("c" if popup else "↑↓")
        kx, ky = w - 74, h - 52
        d.rounded_rectangle((kx, ky, kx + 58, ky + 20), radius=4,
                            fill=th["bg"] + (180,),
                            outline=th["accent"] + (200,))
        txt(d, kx + 8, ky + 14, key, 10, th["accent"], True)
        if popup:
            px0, py0, px1, py1 = 50, 150, w - 50, 286
            d.rounded_rectangle((px0, py0, px1, py1), radius=8,
                                fill=th["bg"] + (235,),
                                outline=th["accent"] + (255,), width=2)
            txt(d, px0 + 14, py0 + 28, "commit message", 12,
                th["accent"], True)
            txt(d, px0 + 14, py0 + 56, "wip: glass + pose column", 12,
                th["fg"])
            txt(d, px0 + 14, py0 + 84, "c commit   esc cancel", 10,
                th["dim"])
            d.rectangle((px0 + 14, py0 + 100, px1 - 14, py0 + 104),
                        fill=th["accent"] + (180,))

    # ---------------------------------------------------------- pipeline
    def _pipeline(self, img, th, t, w, h):
        target = self.target
        off = self.crop_offset
        d = ScaledDraw(img, self.s)
        d.rectangle((0, 0, w, h), fill=th["bg"] + (130,))
        d.rectangle((0, 0, w, 56), fill=th["title"] + (215,))
        txt(d, 14, 26, "matugen", 16, th["accent"], True)
        txt(d, 104, 26, "// wallpaper build", 12, th["dim"])
        txt(d, w - 92, 26, "elyms", 11, th["dim"])
        txt(d, w - 92, 46, "RUNNING" if t < 3.6 else "OK",
            10, th["gold"] if t < 3.6 else th["ok"], True)
        log = [
            (0.55, "$ omarchy-theme-list", "accent"),
            (0.62, "elyms   nanally   stellarblade", "fg"),
            (0.70, "$ ls ~/.config/omarchy/themes/elyms", "accent"),
            (0.78, "backgrounds/  colors.toml  preview.jpg", "dim"),
            (0.86, "$ cat elyms/colors.toml", "accent"),
            (0.94, 'mode = "dark"', "fg"),
            (1.02, 'accent = "#6488f0"', "fg"),
            (1.10, 'background = "#1e1e2e"', "fg"),
            (1.18, "$ matugen image backgrounds/Elyms1.jpg", "accent"),
            (1.26, "[INFO] loading Elyms1.jpg 2208x1404", "blue"),
            (1.34, "[INFO] quantize: 8 colors / kmeans", "blue"),
            (1.42, "[INFO] hue cluster: cyan / blue / violet", "blue"),
            (1.50, "[OK] palette extracted", "ok"),
            (1.58, "[INFO] writing elyms/colors.toml", "blue"),
            (1.66, "[OK] theme staged: elyms", "ok"),
            (1.74, "$ ls -lh backgrounds/", "accent"),
            (1.82, "Elyms1.jpg  3.3M  2208x1404", "fg"),
            (1.90, "Elyms2.jpg  8.1M  4495x2860", "dim"),
            (1.98, "Elyms7.jpg  7.9M  4568x2560", "dim"),
            (2.06, "$ magick Elyms1.jpg -resize %s^" % target, "accent"),
            (2.14, "    -gravity center -extent %s" % target, "fg"),
            (2.22, "    elyms.png", "fg"),
            (2.30, "[INFO] crop %s+0+%d" % (target, off), "blue"),
            (2.38, "[INFO] writing elyms.png", "blue"),
            (2.46, "[OK] elyms.png written", "ok"),
            (2.54, "$ swww img elyms.png", "accent"),
            (2.62, "[OK] wallpaper staged", "ok"),
            (2.70, "$ hyprctl activewindow", "accent"),
            (2.78, "alacritty: matugen", "dim"),
            (2.86, "$ identify -format '%wx%h' elyms.png", "accent"),
            (2.94, target, "fg"),
            (3.02, "$ omarchy-theme-set elyms", "accent"),
            (3.10, "[WAIT] waiting for theme picker", "gold"),
            (3.18, "[INFO] theme.lock acquired", "dim"),
            (3.26, "[INFO] preview ready: elyms", "blue"),
            (3.34, "[OK] pipeline complete", "ok"),
            (3.42, "$ grep -R background ~/.config/omarchy | head", "accent"),
            (3.50, "omarchy/theme-set: background_link", "dim"),
            (3.58, "omarchy/image-picker: source=themes", "dim"),
            (3.66, "$ find ~/.config/omarchy/themes/elyms -type f", "accent"),
            (3.74, "backgrounds/Elyms1.jpg", "dim"),
            (3.82, "backgrounds/Elyms2.jpg", "dim"),
            (3.90, "backgrounds/Elyms7.jpg", "dim"),
            (3.98, "colors.toml  icons.theme  preview.jpg", "dim"),
            (4.06, "$ swww query", "accent"),
            (4.14, "output DP-2: %s" % target, "dim"),
            (4.22, "$ hyprctl monitors -j | jq '.[0].width'", "accent"),
            (4.30, "%d" % self.W, "fg"),
            (4.38, "[INFO] preview cached", "blue"),
            (4.46, "$ omarchy-theme-list --all", "accent"),
            (4.54, "catppuccin  elyms  nanally  stellarblade", "dim"),
            (4.62, "[OK] picker rows refreshed", "ok"),
            (4.70, '$ echo "theme staged"', "accent"),
            (4.78, "theme staged", "fg"),
            (4.86, "[INFO] waiting for input", "blue"),
            (4.94, "[OK] ready", "ok"),
        ]
        # first pass is faster/denser; the second pass keeps printing through
        # the picker and after the theme switch.
        log = [(round(0.55 + (tm - 0.55) * 2.65 / 4.39, 2), text, key)
               for tm, text, key in log]
        log += [
            (3.25, "$ hyprctl clients -j | jq 'length'", "accent"),
            (3.32, "%d" % len(PANES), "fg"),
            (3.40, "$ btop --utf-force --low-color", "accent"),
            (3.47, "cpu 41%  mem 12.4G  tasks 137", "dim"),
            (3.54, "$ journalctl --user -f -n 3", "accent"),
            (3.61, "omarchy-shell: theme rows refreshed", "dim"),
            (3.68, "[INFO] picker opened", "blue"),
            (3.75, "[INFO] row: catppuccin", "dim"),
            (3.82, "[INFO] row: everforest", "dim"),
            (3.90, "[INFO] row: tokyo-night", "dim"),
            (3.98, "[INFO] row: nanally", "dim"),
            (4.05, "[INFO] row: stellarblade", "dim"),
            (4.12, "[INFO] row: elyms", "ok"),
            (4.20, "[INFO] preview decode: elyms", "blue"),
            (4.28, "[INFO] preview cache hit", "dim"),
            (4.36, "[OK] picker ready", "ok"),
            (4.44, "$ xdotool key Right", "accent"),
            (4.52, "[INFO] selection: nanally", "dim"),
            (4.60, "$ xdotool key Right", "accent"),
            (4.68, "[INFO] selection: stellarblade", "dim"),
            (4.76, "$ xdotool key Right", "accent"),
            (4.84, "[INFO] selection: elyms", "ok"),
            (4.92, "[INFO] confirm: Return", "blue"),
            (5.00, "$ omarchy-theme-set elyms", "accent"),
            (5.08, "[OK] theme set: elyms", "ok"),
            (5.16, "[INFO] reload terminal colors", "blue"),
            (5.24, "[INFO] glass v2: alpha 232 / blur 140", "dim"),
            (5.32, "[OK] colors.toml applied", "ok"),
            (5.40, "[INFO] hyprland reload", "blue"),
            (5.48, "[OK] wallpaper: Elyms1", "ok"),
            (5.56, "[INFO] preview: elyms", "dim"),
            (5.64, "[OK] desktop updated", "ok"),
            (5.72, "$ hyprctl reload", "accent"),
            (5.80, "[OK] reloaded", "ok"),
            (5.88, "$ foot --version", "accent"),
            (5.96, "foot 1.21.0", "dim"),
            (6.04, "$ ls -l current/theme", "accent"),
            (6.12, "current/theme -> elyms", "dim"),
            (6.20, "[INFO] glass: alpha 232", "blue"),
            (6.28, "[INFO] blur: yes", "dim"),
            (6.36, "$ swww query", "accent"),
            (6.44, "output DP-2: Elyms1", "dim"),
            (6.52, "[OK] desktop stable", "ok"),
            (6.60, "$ echo done", "accent"),
            (6.68, "done.", "fg"),
            (6.76, "[INFO] nvim cycle running", "blue"),
            (6.84, "[INFO] lazygit focus: commits", "dim"),
            (6.92, "[OK] idle frame 090/180", "ok"),
            (7.00, "$ _", "accent"),
            (7.08, "[INFO] hold", "blue"),
            (7.16, "[OK] ready", "ok"),
            (7.24, "$ ", "accent"),
            (7.30, "$ hyprctl clients -j | jq '.[].class'", "accent"),
            (7.36, "Alacritty", "dim"),
            (7.42, "$ journalctl --user -f -n 5", "accent"),
            (7.48, "omarchy-shell: theme applied", "dim"),
            (7.54, "[INFO] glass: alpha 232", "blue"),
            (7.60, "[INFO] wallpaper: Elyms1", "dim"),
            (7.66, "$ swww query", "accent"),
            (7.72, "output DP-2: %s" % target, "dim"),
            (7.78, "$ hyprctl reload", "accent"),
            (7.84, "[OK] reloaded", "ok"),
            (7.90, "$ foot --version", "accent"),
            (7.96, "foot 1.21.0", "dim"),
            (8.02, "[INFO] frame 090/180", "blue"),
            (8.08, "[OK] idle stop", "ok"),
            (8.14, "$ btop --utf-force --low-color", "accent"),
            (8.20, "cpu 38%  mem 12.1G  tasks 134", "dim"),
            (8.26, "$ journalctl --user -n 2", "accent"),
            (8.32, "omarchy-shell: picker closed", "dim"),
            (8.38, "[INFO] hold: 2.0s", "blue"),
            (8.44, "[OK] desktop stable", "ok"),
            (8.50, "$ echo glass", "accent"),
            (8.56, "[OK] glass stable", "fg"),
            (8.62, "[INFO] theme.lock released", "dim"),
            (8.68, "$ ls -l ~/.config/omarchy/current", "accent"),
            (8.74, "current -> themes/elyms", "dim"),
            (8.80, "[OK] symlink ok", "ok"),
            (8.86, "$ hyprctl monitors -j | jq '.[0].width'", "accent"),
            (8.92, "%d" % self.W, "fg"),
            (8.98, "[INFO] preview cached", "blue"),
            (9.04, "$ omarchy-theme-list --all", "accent"),
            (9.10, "catppuccin  elyms  nanally  stellarblade", "dim"),
            (9.16, "[OK] rows ready", "ok"),
            (9.22, "$ echo done", "accent"),
            (9.28, "done.", "fg"),
            (9.34, "[INFO] hold", "blue"),
            (9.40, "[OK] ready", "ok"),
            (9.46, "$ _", "accent"),
            (9.52, "[INFO] cursor blink", "dim"),
            (9.58, "[OK] terminal alive", "ok"),
            (9.64, "$ sleep 1", "accent"),
            (9.70, "[INFO] waiting", "blue"),
            (9.76, "[OK] still here", "ok"),
            (9.82, "$ ", "accent"),
            (9.88, "[INFO] loop", "dim"),
            (9.94, "[OK] hold", "ok"),
            (10.00, "$ _", "accent"),
        ]
        log.sort(key=lambda item: item[0])
        # dark glass panel behind the scrolling log keeps the text readable
        d.rectangle((8, 176, 478, h - 50), fill=th["bg"] + (90,))
        # static summary fills the top-left while the log is still short
        summary = [("source", "Elyms1.jpg  2208x1404"),
                   ("target", target),
                   ("theme", "elyms"),
                   ("output", "elyms.png")]
        sy = 84
        for key, value in summary:
            txt(d, 14, sy, key, 9, th["dim"])
            txt(d, 70, sy, value, 10, th["fg"])
            sy += 20
        # full scrollback at open; the view scrolls fast from the first
        # frame, so there is never a bottom-up fill or a blank half-pane.
        lh = 20
        fsz = 12
        log_x, log_y0, log_w = 14, 186, 452
        visible = (h - 54 - log_y0) // lh
        max_off = max(0, len(log) - visible)
        off = min(max_off, int(max(0.0, t - 0.26) * 15))
        start = off
        end_y = h - 54
        for i in range(start, min(len(log), start + visible)):
            _, text, key = log[i]
            color = {"accent": th["accent"], "fg": th["fg"],
                     "dim": th["dim"], "blue": th["blue"],
                     "ok": th["ok"], "gold": th["gold"]}[key]
            value = text
            while value and d.textlength(value, font=mono(fsz)) > log_w:
                value = value[:-1]
            y = log_y0 + fsz + (i - start) * lh
            txt(d, log_x, y, value, fsz, color)
        if max_off:
            d.rectangle((470, log_y0, 474, h - 64), fill=th["border"] + (120,))
            frac = off / max_off
            bh = int((h - 64 - log_y0) * visible / len(log))
            by = log_y0 + int((h - 64 - log_y0 - bh) * frac)
            d.rectangle((470, by, 474, by + bh),
                        fill=th["accent"] + (180,))
        d.line((482, 66, 482, h - 58), fill=th["border"] + (160,))
        # palette
        if t > 0.28:
            colors = [(hx, ps.rgb(hx)) for hx in
                      ("#6488f0", "#00f9e7", "#afff96", "#a1e574",
                       "#ed91fb", "#b879e1", "#FAF6F8", "#1e1e2e")]
            txt(d, 494, 82, "palette", 10, th["dim"])
            for i, (hexv, color) in enumerate(colors):
                x = 494 + (i % 4) * 64
                y = 96 + (i // 4) * 54
                d.rectangle((x, y, x + 56, y + 30), fill=color,
                            outline=th["border"])
                txt(d, x, y + 44, hexv, 8, th["dim"])
        # preview
        if t > 0.28:
            txt(d, 494, 208, "wallpaper / crop", 10, th["dim"])
            tx, ty, tw, thh = 494, 224, 254, 143
            k = self.s
            img.alpha_composite(self.wall_thumb.convert("RGBA"),
                                (int(round(tx * k)), int(round(ty * k))))
            d = ScaledDraw(img, k)
            d.rectangle((tx, ty, tx + tw, ty + thh),
                        outline=th["border"] + (255,))
            crop = ps.smooth((t - 2.30) / 0.30)
            if crop > 0:
                ch = int(126 * crop)
                veil = Image.new("RGBA", (int(round(tw * k)),
                                          int(round(thh * k))),
                                 (0, 0, 0, 0))
                vd = ScaledDraw(veil, k)
                vd.rectangle((0, 0, tw, 8), fill=(0, 0, 0, 150))
                vd.rectangle((0, 8 + ch, tw, thh), fill=(0, 0, 0, 150))
                img.alpha_composite(veil, (int(round(tx * k)),
                                           int(round(ty * k))))
                d = ScaledDraw(img, k)
                d.rectangle((tx, ty + 8, tx + tw, ty + 8 + ch),
                            outline=th["gold"], width=2)
                txt(d, tx + 6, ty + 26, "crop %s" % target, 11,
                    th["gold"], True)
            txt(d, tx, ty + thh + 20, "Elyms1.jpg  2208x1404", 10,
                th["dim"])
        # file list
        if t > 0.28:
            files = [("Elyms1.jpg", "3.3M", "2208x1404", True),
                     ("Elyms2.jpg", "8.1M", "4495x2860", False),
                     ("Elyms7.jpg", "7.9M", "4568x2560", False)]
            y = 404
            for name, size, dims, sel in files:
                if sel:
                    d.rectangle((488, y - 13, w - 12, y + 3),
                                fill=th["selection"] + (140,))
                txt(d, 494, y, name, 10, th["fg"] if sel else th["dim"],
                    sel)
                txt(d, 588, y, size, 9, th["dim"])
                txt(d, 626, y, dims, 9, th["dim"])
                y += 19
        # progress
        pr = 0.45 + 0.55 * ps.smooth((t - 0.26) / 3.34)
        bx0, by0, bx1, by1 = 494, h - 104, w - 14, h - 92
        d.rectangle((bx0, by0, bx1, by1), outline=th["dim"])
        d.rectangle((bx0 + 1, by0 + 1,
                     bx0 + 1 + int((bx1 - bx0 - 2) * pr), by1 - 1),
                    fill=th["accent"])
        txt(d, 494, h - 80, "pipeline  %3d%%" % int(pr * 100),
            10, th["ok"], True)
        if t >= SWITCH_T:
            txt(d, 14, h - 36, "theme set: elyms  ·  desktop updated",
                10, th["ok"])
        else:
            txt(d, 14, h - 36, "waiting for picker ...", 10, th["dim"])

    # ------------------------------------------------------------- pose
    def _pose(self, img, th, t, w, h):
        d = ScaledDraw(img, self.s)
        d.rectangle((0, 0, w, 64), fill=th["title"] + (195,))
        d.rectangle((0, h - 70, w, h), fill=th["title"] + (185,))
        if t < 2.0:
            unit, local = "pose-01-talk", t
        elif t < PICKER_OPEN:
            unit, local = "pose-04-talk", t - 2.0
        elif t < SWITCH_T:
            unit, local = "pose-05-boil", t - PICKER_OPEN
        else:
            unit, local = "pose-04-talk", 1.95 + (t - SWITCH_T)
        frames = self.pose_units[unit]
        idx = int(local * 30) % len(frames)
        txt(d, 14, 26, "elyms", 16, th["accent"], True)
        txt(d, 76, 26, "// %s" % unit, 12, th["dim"])
        if (t * 2) % 2 < 1:
            d.ellipse((w - 52, 14, w - 44, 22), fill=th["ok"])
        label = "boil" if unit == "pose-05-boil" else "talking"
        d.text((w - 14, 26), label, font=mono(10), fill=th["ok"],
               anchor="rs")
        txt(d, 14, 46, "160x180  ·  30 fps  ·  loop", 9, th["dim"])
        k = self.s
        pose = frames[idx].resize((int(round(576 * k)),
                                   int(round(648 * k))), Image.NEAREST)
        px, py = 0, 190
        img.alpha_composite(pose.convert("RGBA"),
                            (int(round(px * k)), int(round(py * k))))
        d = ScaledDraw(img, k)
        d.rectangle((px, py, px + 576, py + 648),
                    outline=th["border"] + (255,), width=2)
        ty = 900
        d.rectangle((14, ty, w - 14, ty + 4), fill=th["border"] + (120,))
        d.rectangle((14, ty, 14 + int((w - 28) * idx / len(frames)),
                     ty + 4), fill=th["accent"])
        txt(d, 14, ty + 30, "frame %03d / %d" % (idx, len(frames)),
            10, th["dim"])
        txt(d, w - 116, ty + 30, unit, 10, th["accent"])
        for i in range(12):
            bh = 4 + int(8 * (0.5 + 0.5 * math.sin(t * 18 + i)))
            x = 14 + i * 12
            d.line((x, 980, x, 980 - bh), fill=th["ok"] + (180,))
        txt(d, 14, 1010, "voice: silent / render only", 9, th["dim"])

    # ------------------------------------------------------------- frame
    def frame(self, t):
        th = MOCHA if t < SWITCH_T else ELYMS_PAL
        wall_key = "pose" if t < SWITCH_T else "wall"
        base = (self.pose_wall if t < SWITCH_T else self.wall).convert("RGBA")
        for name, rect, birth in PANES:
            self._draw_pane(base, name, rect, birth, th, t, wall_key)
        if PICKER_OPEN <= t < PICKER_CLOSE + 0.02:
            self.picker.draw(base, t)
        base.alpha_composite(self.scan)
        arr = (np.asarray(base.convert("RGB"), dtype=np.uint16) *
               np.asarray(self.vignette, dtype=np.uint16) // 255).astype(
                   np.uint8)
        out = Image.fromarray(arr, "RGB").convert("RGBA")
        if SWITCH_T <= t < SWITCH_T + 0.17:
            p = (t - SWITCH_T) / 0.17
            a = 0.18 * (1 - p)
            arr = np.asarray(out.convert("RGB")).astype(np.float32)
            arr = arr * (1 - a) + np.array([235, 246, 255], np.float32) * a
            dd = max(2, int(4 * self.s * (1 - p)))
            arr[:, :, 0] = np.roll(arr[:, :, 0], dd, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -dd, axis=1)
            sx = int(self.W * min(1.0, p * 1.6))
            bar = max(1, int(round(5 * self.s)))
            if sx < self.W:
                arr[:, sx:sx + bar] = np.array([100, 136, 240], np.float32)
            out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8),
                                  "RGB").convert("RGBA")
        return out.convert("RGB")


# ---------------------------------------------------------------- outputs

STILL_TIMES = [0.00, 0.18, 0.45, 0.75, 1.10, 1.60, 2.10, 2.60,
               3.10, 3.60, 4.10, 4.70, 5.20, 5.55, 5.75, 6.20, 6.80, 7.45]


def render_stills(stage):
    dest = WORK / "stills"
    dest.mkdir(exist_ok=True)
    for t in STILL_TIMES:
        p = dest / ("seg2-%05.2f.png" % t)
        stage.frame(t).save(p)
        print(p)


def render_contact():
    dest = WORK / "stills"
    paths = [dest / ("seg2-%05.2f.png" % t) for t in STILL_TIMES]
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = 330, 186
    label = 24
    cols = 6
    rows = (len(paths) + cols - 1) // cols
    gap = 8
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (18, 16, 32))
    d = ImageDraw.Draw(sheet)
    ft = ps.font(13)
    for i, (im, t) in enumerate(zip(thumbs, STILL_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 3, y + th + 4), "%.2f / %.2f" % (t, 46.81 + t),
               font=ft, fill=(230, 220, 245))
    out = WORK / "contact-sheet.jpg"
    sheet.save(out, quality=90)
    print(out)


def render_gif(stage, width=880, fps=15):
    tmp = WORK / "_gif"
    tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(DURATION * fps)
    for i in range(count):
        im = stage.frame(i / fps).resize((width, int(width * 9 / 16)),
                                         Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
    out = WORK / "seg2-preview.gif"
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
         "-i", str(tmp / "f%04d.png"),
         "-vf", "split[a][b];[a]palettegen=max_colors=180[p];"
                "[b][p]paletteuse=dither=bayer:bayer_scale=3",
         "-loop", "0", str(out)], check=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    tmp.rmdir()
    print(out)


def render_video(stage, fps=24):
    out = WORK / ("seg2-preview-%dp.mp4" % stage.H)
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (stage.W, stage.H),
         "-r", str(fps), "-i", "-",
         "-vf", "scale=1280:720", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         str(out)], stdin=subprocess.PIPE)
    for i in range(int(DURATION * fps)):
        proc.stdin.write(stage.frame(i / fps).tobytes())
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
    ap.add_argument("--width", type=int, default=DESIGN_W)
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    stage = Seg2Stage(args.width)
    if args.stills:
        render_stills(stage)
    if args.contact:
        render_contact()
    if args.gif:
        render_gif(stage)
    if args.video:
        render_video(stage)


if __name__ == "__main__":
    main()
