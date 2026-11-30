#!/usr/bin/env python3
"""Shot 4 final 2 s — friendship B on the seg2 clean tail.

Reference: the initiator's screen recording (2026-11-20 12:25) — dense
old-school windows, pixel text, big portrait crops, all popping in on the
audio hits.  Here the windows are Elyms being happy and asking to be friends:
  我们做朋友吧！！！ / 一起玩吧！！ / 你愿意吗？

Window births are aligned to the last-2s onsets (54.60–55.98 s), so this can
be dropped onto the 55–56 s audio without retiming.

B2 is the v0.0.1 friendship beat: same B layout and window timing as the
approved cut, but the background is the clean seg2 tail frame (Elyms1) so
the 54.40 hard cut continues the wallpaper.  Render at 30 fps / 1920.

Run:
    work/shot2/.venv/bin/python tools/shot4/prototype_friendship_b2.py --stills
    ... --contact --gif --video
"""

import argparse
import math
import random
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import (Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter,
                 ImageOps)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_stack as ps  # noqa: E402
from prototype_stack import ROOT, draw_text, font, text_width  # noqa: E402

WORK = ROOT / "work/shot4/friendship"
BUNDLE = ROOT / "assets/bundles/shot0-2026-11-13"
POSE6 = BUNDLE / "units/pose-06-talk/frames"
TAIL = WORK / "b2/seg2-tail.png"
TAIL_2K = WORK / "b2/seg2-tail-2k.png"
WALL_SRC = Path.home() / ".config/omarchy/themes/elyms/backgrounds/Elyms1.jpg"
W, H = 1920, 1080
DURATION = 1.98
FPS = 30

# old-desktop palette, lifted from the reference's lavender/periwinkle mood
INK = (43, 33, 78)
BORDER = (64, 60, 118)
TITLE = (139, 156, 240)
TITLE2 = (243, 184, 214)
PALE = (246, 241, 228)
PALE_BLUE = (225, 232, 255)
PALE_YELLOW = (255, 247, 214)
PALE_PINK = (255, 226, 238)
WHITE = (255, 253, 248)
ACCENT = (236, 92, 154)
TERM = ps.THEMES["mocha"]

WINDOW_PAD = 26
FACE_CX = 70.0
FACE_CY = 74.0


_FRAME_CACHE = {}


def frame(path, index):
    key = (str(path), index % 180)
    if key not in _FRAME_CACHE:
        _FRAME_CACHE[key] = Image.open(
            path / ("%04d.ppm" % (key[1] + 1))).convert("RGB")
    return _FRAME_CACHE[key]


def pixel_text(text, size, color, factor=2, bold=False):
    fs = max(7, int(size // factor))
    ft = font(fs, bold, True)
    w = max(2, int(ft.getlength(text)) + 2)
    h = max(2, int(fs * 1.35))
    small = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(small)
    d.text((1, 0), text, font=ft, fill=color + (255,))
    return small.resize((w * factor, h * factor), Image.NEAREST)


def paste_center(base, img, cx, cy):
    base.alpha_composite(img, (int(cx - img.width / 2),
                               int(cy - img.height / 2)))


def heart_shape(d, cx, cy, r, fill, outline=None):
    pts = [(cx, cy + r * 0.95), (cx - r * 1.25, cy - r * 0.15),
           (cx - r * 0.58, cy - r * 1.10), (cx, cy - r * 0.38),
           (cx + r * 0.58, cy - r * 1.10), (cx + r * 1.25, cy - r * 0.15)]
    d.polygon(pts, fill=fill, outline=outline)


def draw_bevel(d, w, h, fill, k=1.0, light=(255, 255, 255), dark=BORDER):
    d.rectangle((0, 0, w - 1, h - 1), fill=fill)
    d.line((0, 0, w - 1, 0), fill=light)
    d.line((0, 0, 0, h - 1), fill=light)
    d.line((0, h - 1, w - 1, h - 1), fill=dark,
           width=max(1, int(round(2 * k))))
    d.line((w - 1, 0, w - 1, h - 1), fill=dark,
           width=max(1, int(round(2 * k))))


def chrome(w, h, title, body, title_color=TITLE, icon="E", k=1.0):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_bevel(d, w, h, body, k)
    th = int(round(26 * k))
    d.rectangle((2 * k, 2 * k, w - 3 * k, th + 2 * k), fill=title_color)
    d.line((2 * k, th + 2 * k, w - 3 * k, th + 2 * k), fill=BORDER)
    d.rectangle((5 * k, 5 * k, 19 * k, 19 * k), fill=(255, 255, 255))
    d.text((7 * k, 5 * k), icon, font=font(int(round(11 * k)), True),
           fill=title_color)
    max_w = w - 92 * k
    title_px = max(int(round(11 * k)),
                   min(int(round(17 * k)), int(w / 55)))
    t = title
    while t and text_width(t, title_px, True) > max_w:
        t = t[:-1]
    draw_text(d, (26 * k, 20 * k), t, title_px, (255, 255, 255), True)
    # minimize / maximize / close
    for i, glyph in enumerate(("_", "□", "×")):
        x = w - 58 * k + i * 17 * k
        d.rectangle((x, 6 * k, x + 14 * k, 19 * k),
                    fill=(245, 242, 250), outline=BORDER)
        gl = int(round((13 if glyph != "×" else 14) * k))
        draw_text(d, (x + (4 * k if glyph == "_" else 3 * k), 18 * k),
                  glyph, gl, INK if glyph != "×" else (200, 30, 70), True)
    return img


def portrait_crop(frame_img, w, h):
    """Crop around the character's face, which is left of the frame centre."""
    sw, sh = frame_img.size
    ar = w / float(h)
    if ar < sw / float(sh):
        cw = sh * ar
        x0 = max(0.0, min(sw - cw, FACE_CX - cw / 2.0))
        box = (x0, 0, x0 + cw, sh)
    else:
        ch = sw / ar
        y0 = max(0.0, min(sh - ch, FACE_CY - ch / 2.0))
        box = (0, y0, sw, y0 + ch)
    return frame_img.crop(tuple(int(round(v)) for v in box)).resize(
        (w, h), Image.NEAREST)


def content_portrait(w, h, frame_img, caption, crop=None, pastel=None,
                     k=1.0):
    body = Image.new("RGBA", (w, h), PALE_BLUE + (255,))
    if crop:
        src = frame_img.crop(crop)
        src = src.resize((w, h), Image.NEAREST)
    else:
        src = portrait_crop(frame_img, w, h)
    src = src.convert("RGBA")
    if pastel:
        wash = Image.new("RGBA", (w, h), pastel + (34,))
        src.alpha_composite(wash)
    body.alpha_composite(src)
    d = ImageDraw.Draw(body)
    scale = max(0.9, min(1.8, (w / k) / 300.0)) * k
    bar = int(28 * scale)
    cap_px = max(int(13 * k), int(13 * scale))
    d.rectangle((0, h - bar, w, h), fill=PALE + (232,))
    draw_text(d, (int(8 * k), h - max(int(6 * k), bar // 4)), caption,
              cap_px, INK, True)
    d.rectangle((0, 0, w - 1, h - 1), outline=(255, 255, 255, 90))
    return body


def content_dialog(w, h, big, small, face=None, k=1.0):
    body = Image.new("RGBA", (w, h), PALE_YELLOW + (255,))
    d = ImageDraw.Draw(body)
    scale = max(0.82, min(1.70,
                          min((w / k) / 620.0, (h / k) / 360.0))) * k
    pad = int(14 * scale)

    icon = int(62 * scale)
    icon_h = int(icon * 1.24)
    d.rectangle((pad, pad, pad + icon, pad + icon_h), fill=PALE_PINK,
                outline=BORDER, width=max(2, int(2 * scale)))
    if face is not None:
        # the screenshot the initiator sent: head + shoulders, not a face-only
        # square.  Source anchor is left of the frame centre (face at x≈70).
        src = ImageOps.fit(face.crop((5, 0, 135, 158)),
                           (icon - int(4 * k), icon_h - int(4 * k)),
                           method=Image.NEAREST, centering=(0.5, 0.45))
        body.alpha_composite(src.convert("RGBA"),
                             (pad + int(2 * k), pad + int(2 * k)))
    else:
        heart_shape(d, pad + icon / 2, pad + icon_h / 2,
                    int(icon * 0.28), ACCENT + (255,))

    tx = pad + icon + int(10 * scale)
    tw = w - tx - pad
    y = pad + int(4 * scale)
    big_size = int(34 * scale)
    small_size = int(19 * scale)
    factor = max(2, int(round(2 * k)))

    def put(text, size, color=INK):
        nonlocal y
        buf = ""
        for ch in text:
            trial = buf + ch
            if pixel_text(trial, size, color, factor, True).width <= tw:
                buf = trial
            else:
                if buf:
                    im = pixel_text(buf, size, color, factor, True)
                    body.alpha_composite(im, (tx, y))
                    y += im.height + int(4 * scale)
                buf = ch
        if buf:
            im = pixel_text(buf, size, color, factor, True)
            body.alpha_composite(im, (tx, y))
            y += im.height + int(6 * scale)

    put(big, big_size, INK)
    if small:
        y += int(2 * scale)
        put(small, small_size, INK)

    # a small friendship row fills the old empty middle
    bw = int(92 * scale)
    bh = int(30 * scale)
    gap = int(12 * scale)
    by = h - pad - bh
    hearts_y = int(h * 0.58)
    if hearts_y < by - int(26 * scale):
        r = max(4, int(11 * scale))
        for kk in (0.35, 0.5, 0.65):
            heart_shape(d, tx + tw * kk, hearts_y, r,
                        (238, 150, 188, 220))

    label_px = max(int(12 * k), int(15 * scale))
    for i, label in enumerate(("[ 好 ！]", "[ 好呀 ]")):
        bx = tx + i * (bw + gap)
        d.rectangle((bx, by, bx + bw, by + bh), fill=(255, 255, 255),
                    outline=BORDER, width=max(2, int(2 * scale)))
        draw_text(d, (bx + int(10 * scale), by + int(21 * scale)), label,
                  label_px, INK, True)
    return body


def content_bigtext(w, h, text, color=INK, title=None, k=1.0):
    body = Image.new("RGBA", (w, h), PALE_PINK + (255,))
    d = ImageDraw.Draw(body)
    # halftone grid
    step = max(3, int(round(8 * k)))
    for y in range(0, h, step):
        for x in range(0, w, step):
            d.point((x, y), fill=(255, 255, 255, 80))
    size = min(int(h * 0.56), int(w * 0.92))
    factor = max(2, int(round(3 * k)))
    img = pixel_text(text, size, color, factor, True)
    while size > int(10 * k) and img.width > w - int(18 * k):
        size -= max(1, int(round(4 * k)))
        img = pixel_text(text, size, color, factor, True)
    paste_center(body, img, w / 2, h / 2 - int(8 * k))
    if title:
        draw_text(d, (int(12 * k), h - int(14 * k)), title,
                  int(round(13 * k)), INK, True)
    return body


def content_doodle(w, h, k=1.0):
    body = Image.new("RGBA", (w, h), PALE + (255,))
    d = ImageDraw.Draw(body)
    d.rectangle((10 * k, 10 * k, w - 10 * k, h - 34 * k),
                fill=(255, 255, 250), outline=(180, 176, 210))
    # heart
    cx, cy = w // 2 - 30 * k, h // 2 - 8 * k
    d.polygon([(cx, cy + 18 * k), (cx - 24 * k, cy - 6 * k),
               (cx - 10 * k, cy - 24 * k), (cx, cy - 10 * k),
               (cx + 10 * k, cy - 24 * k), (cx + 24 * k, cy - 6 * k)],
              fill=(255, 120, 170), outline=(160, 50, 90))
    # arrow
    d.line((w - 100 * k, h - 70 * k, w - 40 * k, h - 70 * k),
           fill=(90, 90, 150), width=max(1, int(4 * k)))
    d.polygon([(w - 40 * k, h - 70 * k), (w - 56 * k, h - 80 * k),
               (w - 56 * k, h - 60 * k)], fill=(90, 90, 150))
    draw_text(d, (12 * k, h - 10 * k), "doodle // 一起玩",
              int(round(12 * k)), INK, True)
    return body


def content_player(w, h, label="music", k=1.0):
    body = Image.new("RGBA", (w, h), PALE_BLUE + (255,))
    d = ImageDraw.Draw(body)
    d.rectangle((10 * k, 10 * k, w - 10 * k, h - 34 * k),
                fill=(235, 240, 255), outline=BORDER)
    for i, glyph in enumerate((">", "||", "<<", ">>")):
        x = 24 * k + i * 42 * k
        d.rectangle((x, h - 68 * k, x + 28 * k, h - 42 * k), fill=WHITE,
                    outline=BORDER)
        draw_text(d, (x + 5 * k, h - 47 * k), glyph,
                  int(round(13 * k)), INK, True)
    d.rectangle((24 * k, h - 36 * k, w - 24 * k, h - 26 * k),
                fill=(205, 205, 235), outline=BORDER)
    d.rectangle((24 * k, h - 36 * k, int((w - 24 * k) * 0.68),
                 h - 26 * k), fill=ACCENT)
    draw_text(d, (12 * k, h - 10 * k), label + " // 一起听",
              int(round(12 * k)), INK, True)
    return body


def content_terminal(w, h, lines, theme=None, k=1.0):
    th = theme or TERM
    body = Image.new("RGBA", (w, h), th["bg"] + (255,))
    d = ImageDraw.Draw(body)
    y = int(round(22 * k))
    for text, color in lines:
        draw_text(d, (int(round(12 * k)), y), text,
                  int(round(15 * k)), color)
        y += int(round(24 * k))
    d.rectangle((int(round(12 * k)), y + int(round(2 * k)),
                 int(round(22 * k)), y + int(round(20 * k))),
                fill=th["ok"] + (220,))
    return body


def term_chrome(w, h, title, th, k=1.0):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    radius = int(round(10 * k))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius,
                        fill=th["bg"] + (255,),
                        outline=th["border"] + (255,), width=1)
    head = int(round(52 * k))
    d.rounded_rectangle((0, 0, w - 1, head), radius=radius,
                        fill=th["title"] + (255,))
    d.rectangle((0, int(round(26 * k)), w - 1, head),
                fill=th["title"] + (255,))
    for i, color in enumerate((th["warn"], th["gold"], th["ok"])):
        cx = int(round(14 * k)) + i * int(round(13 * k))
        d.ellipse((cx - int(round(3 * k)), int(round(10 * k)),
                   cx + int(round(3 * k)), int(round(16 * k))),
                  fill=color + (235,))
    draw_text(d, (int(round(56 * k)), int(round(19 * k))), title,
              int(round(12 * k)), th["dim"], True)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius,
                        outline=th["border"] + (255,), width=1)
    return img


def content_cloud(w, h, k=1.0):
    body = Image.new("RGBA", (w, h), (206, 224, 250, 255))
    d = ImageDraw.Draw(body)
    for cx, cy, r in ((w * 0.25, h * 0.35, 34 * k),
                      (w * 0.45, h * 0.28, 46 * k),
                      (w * 0.66, h * 0.36, 38 * k)):
        d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7),
                  fill=(250, 250, 255))
    d.rectangle((w * 0.3, h * 0.72, w * 0.5, h * 0.86),
                fill=(255, 255, 255), outline=BORDER)
    draw_text(d, (12 * k, h - 12 * k), "one chair // for you",
              int(round(12 * k)), INK, True)
    return body


def content_heart(w, h, k=1.0):
    body = Image.new("RGBA", (w, h), PALE_PINK + (255,))
    d = ImageDraw.Draw(body)
    cx, cy = w // 2, h // 2
    d.polygon([(cx, cy + 40 * k), (cx - 52 * k, cy - 12 * k),
               (cx - 20 * k, cy - 52 * k), (cx, cy - 22 * k),
               (cx + 20 * k, cy - 52 * k), (cx + 52 * k, cy - 12 * k)],
              fill=(255, 110, 160), outline=(150, 40, 80),
              width=max(1, int(round(2 * k))))
    heart_shape(d, 22 * k, h - 18 * k, 8 * k, (255, 255, 255, 220), INK)
    return body


@dataclass
class FSpec:
    name: str
    birth: float
    rect: tuple
    z: int
    kind: str
    title: str
    rot: float = 0.0
    frame_img: object = None
    caption: str = ""
    crop: tuple = None
    big: str = ""
    small: str = ""
    lines: tuple = ()
    params: tuple = ()
    alpha: float = 1.0
    theme: str = "mocha"
    stack: int = 0
    glow: float = 0.0
    animate: bool = False
    anim_offset: int = 30


SPECS = []


def add(spec):
    SPECS.append(spec)


TERM_TEXTS = [
    (("$ friends --add you", "accent"), ("added: you", "ok"),
     ("$ echo \"<3\"", "accent"), ("<3", "fg")),
    (("$ echo $FRIENDSHIP", "accent"), ("∞", "ok"),
     ("$ 今天也一起玩", "fg")),
    (("$ rm -rf 嫉妒", "accent"), ("嫉妒: removed", "ok"),
     ("$ ls friends", "accent"), ("you/", "fg")),
    (("$ open heart.png", "accent"), ("opened: heart.png", "ok"),
     ("$ 一起玩吧", "fg")),
    (("$ elyms --friendship", "accent"), ("opening…", "dim"),
     ("friends: 1", "ok"), ("$ _", "fg")),
    (("$ friends --list", "accent"), ("你", "ok"),
     ("$ echo \"好呀\"", "accent"), ("好呀", "fg")),
    (("$ cat friend.txt", "accent"), ("我们做朋友吧", "fg"),
     ("$ _", "ok")),
    (("$ ./play --together", "accent"), ("loading…", "dim"),
     ("ready.", "ok")),
]


def term_lines(idx, theme):
    th = ps.THEMES[theme]
    return [(text, th[color]) for text, color in TERM_TEXTS[idx % len(TERM_TEXTS)]]


def P(name, birth, rect, z, kind, title, **kw):
    add(FSpec(name, birth, rect, z, kind, title, **kw))


def T(name, birth, rect, z, theme, idx, stack=0, title="elyms@nanally: ~"):
    add(FSpec(name, birth, rect, z, "terminal", title, theme=theme,
              lines=term_lines(idx, theme), stack=stack))


def layout_a():
    """Large pastel anchors on a dense Catppuccin bed."""
    P("portrait_top", -0.25, (700, 70, 1120, 370), 70, "portrait",
      "elyms.exe", frame_img=frame(POSE6, 30), caption="elyms // talk",
      stack=1, rot=-1.0)
    P("big_friend", -0.10, (1440, 40, 1900, 560), 60, "bigtext", "朋友",
      big="朋友", small="FRIEND", params=(ACCENT,), stack=1)
    P("portrait_left", -0.05, (30, 200, 490, 900), 80, "portrait", "elyms.exe",
      frame_img=frame(POSE6, 60), caption="一起玩", stack=1, rot=1.2)
    P("friend_req", 0.43, (1120, 60, 1400, 280), 50, "dialog",
      "friend request", big="加个好友？", small="", frame_img=frame(POSE6, 90),
      stack=1)
    P("friend_dialog", 0.55, (460, 300, 1420, 820), 200, "dialog", "elyms.exe",
      big="我们做朋友吧！！！", small="一起玩，好不好？",
      frame_img=frame(POSE6, 30), stack=2, glow=0.55)
    P("dialog_play", 0.77, (1050, 820, 1600, 1070), 150, "dialog", "一起玩",
      big="一起玩吧！！", small="", frame_img=frame(POSE6, 90), stack=1)
    P("dialog_you", 1.58, (460, 830, 900, 1070), 170, "dialog", "elyms.exe",
      big="你愿意吗？", small="", frame_img=frame(POSE6, 30), stack=1)
    P("ok1", 1.70, (1450, 820, 1850, 1060), 140, "dialog", "elyms.exe",
      big="好呀", small="", frame_img=frame(POSE6, 60), stack=1)
    P("ok2", 1.76, (1430, 800, 1830, 1040), 141, "dialog", "elyms.exe",
      big="好呀", small="", frame_img=frame(POSE6, 30), stack=1)

    T("term_tl", 0.00, (-80, 50, 360, 340), 10, "mocha", 0, stack=1)
    T("term_lm", 0.20, (-120, 380, 300, 680), 11, "macchiato", 1, stack=1)
    T("term_lb", 0.43, (-80, 720, 340, 1020), 12, "frappe", 2, stack=1)
    T("term_tm", 0.10, (940, 40, 1320, 280), 20, "macchiato", 3, stack=1)
    T("term_tr", 0.55, (1560, 50, 1920, 330), 15, "mocha", 4, stack=1)
    T("term_rm", 0.90, (1620, 360, 1920, 640), 16, "frappe", 5, stack=1)
    T("term_br", 1.03, (1500, 700, 1900, 980), 30, "macchiato", 6, stack=1)
    T("term_bl", 1.13, (380, 1040, 760, 1280), 18, "mocha", 7, stack=1)
    T("term_i1", 0.90, (430, 90, 690, 310), 120, "mocha", 1, stack=0)
    T("term_i2", 1.25, (1210, 320, 1470, 520), 125, "frappe", 2, stack=0)
    T("term_i3", 1.36, (1210, 610, 1450, 810), 128, "macchiato", 3, stack=0)
    T("term_i4", 1.70, (290, 800, 520, 1010), 130, "mocha", 5, stack=0)
    T("term_i5", 1.85, (960, 1040, 1220, 1240), 132, "frappe", 6, stack=0)
    T("term_e1", 0.00, (200, -120, 560, 80), 5, "mocha", 7, stack=1)
    T("term_e2", 0.20, (620, -140, 980, 60), 6, "macchiato", 0, stack=1)
    T("term_e3", 0.70, (1880, 500, 2200, 760), 7, "frappe", 1, stack=1)
    T("term_e4", 0.95, (1860, 800, 2180, 1040), 8, "mocha", 2, stack=1)


def layout_b():
    """The Catppuccin wall dominates; a few large pastel accents."""
    P("friend_dialog", 0.55, (540, 300, 1380, 800), 200, "dialog", "elyms.exe",
      big="我们做朋友吧！！！", small="一起玩，好不好？",
      frame_img=frame(POSE6, 30), stack=2, glow=0.55)
    P("big_friend", -0.10, (1380, 30, 1900, 600), 55, "bigtext", "朋友",
      big="朋友", small="FRIEND", params=(ACCENT,), stack=1)
    P("portrait_left", -0.05, (40, 60, 420, 620), 60, "portrait", "elyms.exe",
      frame_img=frame(POSE6, 30), caption="一起玩", stack=1, rot=1.2,
      animate=True, anim_offset=30)
    P("dialog_play", 0.77, (1120, 780, 1620, 1040), 130, "dialog", "一起玩",
      big="一起玩吧！！", small="", frame_img=frame(POSE6, 90), stack=1)
    P("dialog_you", 1.58, (680, 820, 1100, 1070), 170, "dialog", "elyms.exe",
      big="你愿意吗？", small="", frame_img=frame(POSE6, 30), stack=1)
    P("ok1", 1.70, (1450, 840, 1850, 1070), 140, "dialog", "elyms.exe",
      big="好呀", small="", frame_img=frame(POSE6, 60), stack=1)
    P("ok2", 1.76, (1430, 820, 1830, 1050), 141, "dialog", "elyms.exe",
      big="好呀", small="", frame_img=frame(POSE6, 30), stack=1)

    for i, (rect, theme, idx) in enumerate([
            ((0, 0, 520, 300), "mocha", 0),
            ((0, 640, 520, 1040), "macchiato", 1),
            ((1500, 0, 1920, 300), "frappe", 2),
            ((1450, 680, 1920, 1080), "mocha", 3),
            ((-150, 300, 300, 620), "macchiato", 4),
            ((1600, 320, 1920, 680), "frappe", 5)]):
        T("big%d" % i, 0.00 + i * 0.10, rect, 8 + i, theme, idx, stack=1)

    inner = [
        (0.20, (420, 60, 720, 300), "mocha", 6),
        (0.32, (760, 40, 1040, 260), "macchiato", 7),
        (0.43, (1080, 80, 1360, 320), "frappe", 0),
        (0.55, (400, 360, 700, 620), "mocha", 1),
        (0.67, (120, 600, 420, 860), "macchiato", 2),
        (0.77, (1320, 520, 1600, 780), "frappe", 3),
        (0.90, (980, 760, 1260, 1000), "mocha", 4),
        (1.03, (540, 1000, 820, 1220), "macchiato", 5),
        (1.13, (1050, 1000, 1330, 1220), "frappe", 6),
        (1.25, (180, 880, 460, 1100), "mocha", 7),
        (1.36, (1380, 860, 1660, 1080), "macchiato", 0),
        (1.48, (900, 180, 1180, 400), "frappe", 1),
        (1.70, (700, 680, 960, 900), "mocha", 2),
    ]
    for i, (birth, rect, theme, idx) in enumerate(inner):
        T("i%d" % i, birth, rect, 90 + i * 2, theme, idx, stack=0)

    for i, rect in enumerate([
            (1200, -140, 1560, 60), (300, -120, 660, 80),
            (1880, 500, 2200, 780), (-200, 700, 160, 980)]):
        T("e%d" % i, 0.0 + i * 0.15, rect, 5 + i, "mocha", i, stack=1)


def layout_c():
    """Left pastel hero, right Catppuccin wall."""
    P("friend_dialog", 0.55, (60, 280, 1040, 840), 200, "dialog", "elyms.exe",
      big="我们做朋友吧！！！", small="一起玩，好不好？",
      frame_img=frame(POSE6, 30), stack=2, glow=0.55)
    P("big_friend", -0.10, (1060, 30, 1560, 600), 60, "bigtext", "朋友",
      big="朋友", small="FRIEND", params=(ACCENT,), stack=1)
    P("portrait_top", -0.05, (80, 30, 520, 300), 65, "portrait", "elyms.exe",
      frame_img=frame(POSE6, 30), caption="elyms // talk", stack=1)
    P("portrait_left", 0.30, (60, 820, 480, 1080), 80, "portrait", "elyms.exe",
      frame_img=frame(POSE6, 60), caption="一起玩", stack=1, rot=1.2)
    P("dialog_play", 0.77, (1000, 820, 1440, 1060), 150, "dialog", "一起玩",
      big="一起玩吧！！", small="", frame_img=frame(POSE6, 90), stack=1)
    P("dialog_you", 1.58, (520, 840, 960, 1070), 170, "dialog", "elyms.exe",
      big="你愿意吗？", small="", frame_img=frame(POSE6, 30), stack=1)
    P("ok1", 1.70, (1480, 850, 1860, 1070), 140, "dialog", "elyms.exe",
      big="好呀", small="", frame_img=frame(POSE6, 60), stack=1)

    right = [
        ((1420, -40, 1740, 300), "mocha", 0),
        ((1740, 20, 2060, 360), "macchiato", 1),
        ((1400, 320, 1720, 640), "frappe", 2),
        ((1720, 380, 2040, 700), "mocha", 3),
        ((1420, 660, 1740, 980), "macchiato", 4),
        ((1700, 720, 2020, 1040), "frappe", 5),
    ]
    for i, (rect, theme, idx) in enumerate(right):
        T("r%d" % i, 0.0 + i * 0.12, rect, 8 + i, theme, idx, stack=1)

    edge = [
        ((960, 540, 1360, 800), 17, "mocha", 1),
        ((-220, 300, 60, 620), 18, "macchiato", 2),
        ((600, 1020, 980, 1260), 19, "frappe", 3),
        ((1880, 1040, 2200, 1260), 20, "mocha", 4),
    ]
    for i, (rect, z, theme, idx) in enumerate(edge):
        T("edge%d" % i, 0.10 + i * 0.10, rect, z, theme, idx, stack=1)

    inner = [
        ((400, 60, 680, 290), 120, "mocha", 5),
        ((900, 560, 1180, 780), 125, "frappe", 6),
        ((340, 520, 620, 740), 128, "macchiato", 7),
        ((960, 820, 1220, 1040), 130, "mocha", 0),
        ((300, 1040, 580, 1260), 132, "frappe", 1),
        ((1200, 560, 1440, 760), 134, "macchiato", 2),
    ]
    for i, (rect, z, theme, idx) in enumerate(inner):
        T("in%d" % i, 0.43 + i * 0.20, rect, z, theme, idx, stack=0)


def build_specs(variant="a"):
    SPECS.clear()
    if variant in ("b", "b2"):
        layout_b()
    elif variant == "c":
        layout_c()
    else:
        layout_a()
    return SPECS


class Win:
    def __init__(self, spec, k=1.0):
        self.spec = spec
        self.k = k
        self.pad = int(round(WINDOW_PAD * k))
        x0, y0, x1, y1 = spec.rect
        self.w = max(int(round(40 * k)), x1 - x0)
        self.h = max(int(round(30 * k)), y1 - y0)
        self.img = self.build()
        self.core = self.img.crop((self.pad, self.pad,
                                   self.pad + self.w,
                                   self.pad + self.h))

    def build(self):
        s = self.spec
        k = self.k
        title_h = int(round(26 * k))
        body_h = self.h - title_h
        if s.kind == "portrait":
            content = content_portrait(self.w, body_h, s.frame_img,
                                       s.caption, s.crop, k=k)
        elif s.kind == "dialog":
            content = content_dialog(self.w, body_h, s.big, s.small,
                                     s.frame_img, k=k)
        elif s.kind == "bigtext":
            content = content_bigtext(self.w, body_h, s.big,
                                      s.params[0] if s.params else INK, k=k)
        elif s.kind == "doodle":
            content = content_doodle(self.w, body_h, k=k)
        elif s.kind == "player":
            content = content_player(self.w, body_h,
                                     s.params[0] if s.params else "music", k=k)
        elif s.kind == "terminal":
            th = ps.THEMES[s.theme]
            content = content_terminal(self.w, body_h, s.lines, th, k=k)
        elif s.kind == "cloud":
            content = content_cloud(self.w, body_h, k=k)
        elif s.kind == "heart":
            content = content_heart(self.w, body_h, k=k)
        else:
            content = Image.new("RGBA", (self.w, body_h), PALE)

        if s.kind == "terminal":
            th = ps.THEMES[s.theme]
            core = term_chrome(self.w, self.h, s.title, th, k=k)
            core.alpha_composite(content,
                                 (int(round(2 * k)), title_h))
        else:
            core = chrome(self.w, self.h, s.title, PALE_BLUE,
                          TITLE2 if s.kind in ("dialog",) else TITLE, "E",
                          k=k)
            core.alpha_composite(content,
                                 (int(round(2 * k)), title_h))
        canvas = Image.new("RGBA", (self.w + 2 * self.pad,
                                    self.h + 2 * self.pad), (0, 0, 0, 0))
        band = int(round(10 * k))
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rectangle((self.pad, self.pad + band, self.pad + self.w,
                      self.pad + self.h + band), fill=(22, 17, 44, 175))
        sh = sh.filter(ImageFilter.GaussianBlur(int(round(16 * k))))
        canvas.alpha_composite(sh)

        if s.glow:
            sp = int(round(12 * k))
            gl = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            gd.rounded_rectangle((self.pad - sp, self.pad - sp,
                                  self.pad + self.w + sp,
                                  self.pad + self.h + sp),
                                 radius=int(round(18 * k)),
                                 outline=(255, 126, 176,
                                          int(150 * s.glow)),
                                 width=max(1, int(round(7 * k))))
            gl = gl.filter(ImageFilter.GaussianBlur(int(round(14 * k))))
            canvas.alpha_composite(gl)

        # stacked sheets under the front window: depth without tiny windows
        for sheet in range(s.stack, 0, -1):
            ox = self.pad + sheet * int(round(10 * k))
            oy = self.pad + sheet * int(round(12 * k))
            bd = ImageDraw.Draw(canvas)
            bd.rounded_rectangle((ox, oy, ox + self.w, oy + self.h),
                                 radius=int(round(10 * k)),
                                 fill=(35, 30, 58, 240),
                                 outline=(78, 70, 112, 230))
            bd.rectangle((ox + int(round(2 * k)), oy + int(round(2 * k)),
                          ox + self.w - int(round(2 * k)),
                          oy + int(round(26 * k))),
                         fill=(58, 52, 92, 255))
            bd.line((ox + int(round(8 * k)), oy + int(round(14 * k)),
                     ox + min(self.w - int(round(8 * k)),
                              int(round(120 * k))),
                     oy + int(round(14 * k))),
                    fill=(120, 112, 155, 180), width=1)

        canvas.alpha_composite(core, (self.pad, self.pad))
        return canvas

    def image(self, t):
        if self.spec.kind == "portrait" and self.spec.animate:
            idx = (self.spec.anim_offset + int(t * 30)) % 180
            self.spec.frame_img = frame(POSE6, idx)
            return self.build()
        return self.img

    def draw(self, base, t, offset=(0, 0)):
        s = self.spec
        if t < s.birth:
            return
        p = min(1.0, (t - s.birth) / 0.22)
        e = 1.0 - (1.0 - p) ** 3
        sc = 0.94 + 0.06 * e
        img = self.image(t)
        cxp = s.rect[0] + self.w / 2 + offset[0]
        cyp = s.rect[1] + self.h / 2 + offset[1]
        nw, nh = max(1, int(img.width * sc)), max(1, int(img.height * sc))
        img = img.resize((nw, nh), Image.BILINEAR)
        if s.rot:
            img = img.rotate(-s.rot, resample=Image.BICUBIC, expand=True)
        alpha = min(1.0, p * 1.8) * s.alpha
        if alpha < 0.999:
            img = img.copy()
            img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
        base.alpha_composite(img, (int(cxp - img.width / 2),
                                   int(cyp - img.height / 2)))


class Stage:
    def __init__(self, width=1920, variant="a"):
        self.W = int(width)
        self.scale = self.W / float(W)
        self.H = int(round(H * self.scale))
        self.variant = variant
        self.specs = build_specs(variant)
        if self.scale != 1.0:
            for spec in self.specs:
                spec.rect = tuple(
                    int(round(value * self.scale)) for value in spec.rect)
        self.wins = sorted((Win(spec, self.scale) for spec in self.specs),
                           key=lambda w: (w.spec.z, w.spec.birth))
        self.bg = self._background()
        self.scan = self._scan()
        self.vignette = self._vignette()

    def _background(self):
        # The 54.40 cut lands on the clean seg2 tail (Elyms1).  Keep that
        # wallpaper, with only a light grade so the pastel windows still read.
        path = TAIL
        if self.scale > 1:
            path = TAIL_2K if TAIL_2K.exists() else WALL_SRC
        img = Image.open(path).convert("RGB")
        if img.size != (self.W, self.H):
            img = ImageOps.fit(img, (self.W, self.H), Image.LANCZOS)
        img = ImageEnhance.Brightness(img).enhance(1.0)
        img = ImageEnhance.Color(img).enhance(1.04)
        wash = Image.new("RGB", (self.W, self.H), (24, 20, 42))
        img = Image.blend(img, wash, 0.02)
        return img

    def _scan(self):
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        step = max(2, int(round(4 * self.scale)))
        for y in range(0, self.H, step):
            d.line((0, y, self.W, y), fill=(35, 26, 70, 30))
        return layer

    def _vignette(self):
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        nx = (xx - self.W / 2) / (self.W / 2)
        ny = (yy - self.H / 2) / (self.H / 2)
        v = 1.0 - 0.16 * np.clip((nx ** 2 + ny ** 2) ** 0.9, 0, 1)
        arr = np.repeat((v * 255).astype(np.uint8)[:, :, None], 3, axis=2)
        return Image.fromarray(arr, "RGB")

    def _impact(self, t):
        sc = self.scale
        dx = dy = punch = 0.0
        for o in (0.201, 0.549, 0.665, 0.770, 0.898, 1.025, 1.130,
                  1.362, 1.583):
            age = t - o
            if 0 <= age < 0.22:
                a = (1.0 - age / 0.22) ** 2
                dx += math.sin(age * 140 + o * 80) * 7.0 * sc * a
                dy += math.cos(age * 120 + o * 60) * 6.0 * sc * a
                punch = max(punch, 0.014 * a)
        return dx, dy, punch

    def frame(self, t):
        z = 1.0 + 0.028 * min(1.0, t / DURATION)
        bw, bh = int(self.W * z), int(self.H * z)
        bg = self.bg.resize((bw, bh), Image.BILINEAR)
        dx, dy, punch = self._impact(t)
        jx = int(math.sin(t * 0.5) * self.scale + dx)
        jy = int(math.cos(t * 0.4) * self.scale + dy)
        x = (bw - self.W) // 2 + jx
        y = (bh - self.H) // 2 + jy
        base = bg.crop((x, y, x + self.W, y + self.H)).convert("RGBA")
        for win in self.wins:
            win.draw(base, t, (dx, dy))
        base.alpha_composite(self.scan)
        out = ImageChops.multiply(base.convert("RGB"), self.vignette)
        if punch > 0.0005:
            pw = int(self.W * (1.0 + punch))
            ph = int(self.H * (1.0 + punch))
            out = out.resize((pw, ph), Image.BILINEAR)
            ox = (pw - self.W) // 2
            oy = (ph - self.H) // 2
            out = out.crop((ox, oy, ox + self.W, oy + self.H))
        for o in (0.201, 0.665, 1.130, 1.583):
            age = t - o
            if 0 <= age < 0.09:
                d = max(1, int(round(5 * self.scale * (1 - age / 0.09))))
                arr = np.asarray(out).copy()
                arr[:, :, 0] = np.roll(arr[:, :, 0], d, axis=1)
                arr[:, :, 2] = np.roll(arr[:, :, 2], -d, axis=1)
                out = Image.fromarray(arr)
        for o in (0.665, 1.583):
            age = t - o
            if 0 <= age < 0.07:
                a = 0.07 * (1 - age / 0.07)
                out = Image.blend(out, Image.new("RGB", out.size,
                                                 (255, 235, 246)), a)
        return out


STILL_TIMES = [0.00, 0.20, 0.55, 0.68, 0.77, 0.95,
               1.13, 1.36, 1.58, 1.70, 1.85, 1.98]


def render_stills(width=1920, variant="b2"):
    stage = Stage(width, variant)
    dest = WORK / variant / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    for t in STILL_TIMES:
        p = dest / ("friends-%05.2f.png" % t)
        stage.frame(t).save(p)
        print(p)


def render_contact(width=440, gap=12, cols=4, variant="b2"):
    dest = WORK / variant / "stills"
    paths = [dest / ("friends-%05.2f.png" % t) for t in STILL_TIMES]
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = width, int(width * 9 / 16)
    label = 26
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (25, 22, 45))
    d = ImageDraw.Draw(sheet)
    ft = font(15)
    for i, t in enumerate(STILL_TIMES):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(thumbs[i].resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 5), "t = %05.2f s" % t, font=ft,
               fill=(220, 214, 240))
    out = WORK / variant / "contact-sheet.jpg"
    sheet.save(out, quality=90)
    print(out)


def render_gif(width=880, fps=15, variant="b2"):
    stage = Stage(1280, variant)
    outdir = WORK / variant
    tmp = outdir / "_gif"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(DURATION * fps)
    for i in range(count):
        im = stage.frame(i / fps).resize((width, int(width * 9 / 16)),
                                         Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
    out = outdir / ("friendship-%s.gif" % variant)
    subprocess.run(["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
                    "-i", str(tmp / "f%04d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=160[p];"
                           "[b][p]paletteuse=dither=bayer:bayer_scale=3",
                    "-loop", "0", str(out)], check=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    tmp.rmdir()
    print(out)


def render_video(width=1920, fps=30, variant="b2"):
    stage = Stage(width, variant)
    out = WORK / variant / ("friendship-%s-%dp.mp4" % (variant, stage.H))
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (stage.W, stage.H),
         "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         str(out)], stdin=subprocess.PIPE)
    for i in range(int(DURATION * fps)):
        proc.stdin.write(stage.frame(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def render_compare(width=600):
    """A/B/C final frames + an impact frame, for choosing."""
    tw, th, gap, lab = width, int(width * 9 / 16), 16, 44
    rows = (("friends-01.98.png", "终帧"), ("friends-00.68.png", "55.08 s 冲击帧"))
    sheet = Image.new("RGB", (3 * tw + 4 * gap,
                              len(rows) * (th + lab + gap) + gap),
                      (18, 16, 32))
    d = ImageDraw.Draw(sheet)
    fs = font(14, False, True)
    labels = {
        "a": "A · 大 pastel 锚点 + 暗色床",
        "b": "B · Catppuccin 墙为主",
        "c": "C · 左 pastel / 右终端墙",
    }
    for r, (fname, tag) in enumerate(rows):
        y = gap + r * (th + lab + gap)
        for i, v in enumerate(("a", "b", "c")):
            p = WORK / v / "stills" / fname
            im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
            x = gap + i * (tw + gap)
            sheet.paste(im, (x, y))
            d.rectangle((x, y, x + tw, y + th), outline=(90, 84, 130),
                        width=1)
            d.text((x + 4, y + th + 7), "%s · %s" % (labels[v], tag),
                   font=fs, fill=(230, 220, 245))
    out = WORK / "compare.jpg"
    sheet.save(out, quality=90)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--variant", choices=("a", "b", "b2", "c"), default="b2")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--width", type=int, default=1920)
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    variants = ("b2",) if args.all else (args.variant,)
    for v in variants:
        (WORK / v).mkdir(parents=True, exist_ok=True)
        if args.stills:
            render_stills(width=args.width, variant=v)
        if args.contact:
            render_contact(variant=v)
        if args.gif:
            render_gif(variant=v)
        if args.video:
            render_video(width=args.width, variant=v)
    if args.compare:
        render_compare()


if __name__ == "__main__":
    main()
