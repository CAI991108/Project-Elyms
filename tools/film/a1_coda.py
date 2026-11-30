#!/usr/bin/env python3
"""A1 SCREENSAVER coda: 21 Elyms wallpapers, 6.90 s each, T1/T2/T3 per wall.

This is the approved coda for the full 3:44 EP (shot 1-6 + 145 s placeholder).
Picture only; assemble_ep_a1_2k.py concatenates it with the approved 79 s
master and muxes the full audio.

Key rules
  * 21 unique wallpapers; 79.0 -> 224.0; 145.0 / 21 = 6.90476 s per wall.
  * wallpaper dissolve: last 0.45 s of each slot.
  * text: T1 -> T2 -> T3 per wallpaper; 0.14 s fade out, cut, 0.14 s fade in.
  * portrait wallpapers: static blurred background + sharp panel, smooth push.
  * subpixel affine Ken Burns (float pan) -- no integer-pixel stepping.
  * final 1 s fade to black at 223.0 -> 224.0.

  work/shot2/.venv/bin/python tools/film/a1_coda.py --stills
  work/shot2/.venv/bin/python tools/film/a1_coda.py --render
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FOLDER = Path("/home/zcai/图片/Wallpaper/异环")
W, H, FPS = 2560, 1440, 30
T0, T1 = 79.0, 224.0

MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
MONO_B = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf"
CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
CJK_B = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"
PAPER = (242, 237, 232)
MINT = (111, 227, 192)
PINK = (255, 92, 158)
AMBER = (255, 180, 84)

_FONTS: dict[tuple[int, bool, bool], ImageFont.FreeTypeFont] = {}


def font(px: int, bold: bool = False, mono: bool = False):
    key = (px, bold, mono)
    if key not in _FONTS:
        if mono:
            _FONTS[key] = ImageFont.truetype(MONO_B if bold else MONO, px)
        else:
            _FONTS[key] = ImageFont.truetype(CJK_B if bold else CJK, px, index=2)
    return _FONTS[key]


def tw(s: str, px: int, bold: bool = False, mono: bool = False) -> float:
    return font(px, bold, mono).getlength(s)


def text(d, x, y, s, px, col, bold=False, mono=False, anchor="la", spacing=0):
    f = font(px, bold, mono)
    if not spacing:
        d.text((x, y), s, font=f, fill=col, anchor=anchor)
        return
    total = sum(f.getlength(c) + spacing for c in s) - spacing
    xx = x
    if anchor[0] == "m":
        xx -= total / 2
    elif anchor[0] == "r":
        xx -= total
    for c in s:
        d.text((xx, y), c, font=f, fill=col, anchor="l" + anchor[1])
        xx += f.getlength(c) + spacing


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)),
                   Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


# 21 unique wallpapers, in the approved order.
WALLS = [
    ("Elyms4.jpg", "L", "in", "lr"),
    ("Elyms2.jpg", "L", "out", "rl"),
    ("Elyms3.jpg", "L", "in", "lr"),
    ("Elyms手机壁纸3.jpg", "P", "in", "up"),
    ("Elyms手机壁纸1.jpg", "P", "out", "down"),
    ("Elyms7.jpg", "L", "in", "lr"),
    ("Elyms5.jpg", "L", "out", "rl"),
    ("elyms0.jpeg", "L", "in", "lr"),
    ("Elyms手机壁纸2.jpg", "P", "out", "up"),
    ("Elyms手机壁纸4.jpg", "P", "in", "lr"),
    ("Elyms6.jpg", "L", "out", "rl"),
    ("Elyms 壁纸1.jpg", "P", "in", "down"),
    ("Elyms桌面壁纸1.jpg", "L", "out", "rl"),
    ("Elyms桌面壁纸2.jpg", "L", "in", "lr"),
    ("Elyms桌面壁纸3.jpg", "L", "out", "rl"),
    ("Elyms桌面壁纸.JPG", "L", "in", "lr"),
    ("Elyms 手机壁纸.JPG", "P", "out", "down"),
    ("Elyms手机壁纸4.JPG", "P", "in", "up"),
    ("Elyms1.jpg", "L", "out", "rl"),
    ("Elyms卡池壁纸.JPG", "L", "in", "lr"),
    ("Elyms Wallpaper.JPG", "L", "out", "rl"),
]

DUR = (T1 - T0) / len(WALLS)
SLOTS = []
for i, (name, kind, motion, pan) in enumerate(WALLS):
    s = T0 + i * DUR
    SLOTS.append(dict(n=i + 1, name=name, kind=kind, motion=motion, pan=pan,
                      start=s, end=s + DUR, dur=DUR))

_OVER = None
_BG = {}
_PANEL = {}
_TEXT = {}


def overlay():
    global _OVER
    if _OVER is None:
        import numpy as np
        ys = np.linspace(0, 1, H)
        xs = np.linspace(0, 1, W)
        av = np.clip((ys - 0.26) / 0.74, 0, 1) * 255.0
        al = np.clip(xs / 0.60, 0, 1) * 155.0
        alpha = 1.0 - (1.0 - av / 255.0)[:, None] * (1.0 - al / 255.0)[None, :]
        a = np.zeros((H, W, 4), dtype=np.uint8)
        a[..., 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
        _OVER = Image.fromarray(a, "RGBA")
    return _OVER


def wall(name):
    return Image.open(FOLDER / name).convert("RGB")


def slot_at(t):
    for s in SLOTS:
        if t < s["end"]:
            return s
    return SLOTS[-1]


def text_state(t):
    return (slot_at(t)["n"] - 1) % 3 + 1


def motion_f(s, t):
    p = max(0.0, min(1.0, (t - s["start"]) / s["dur"]))
    z = 1.03 + 0.05 * p if s["motion"] == "in" else 1.08 - 0.05 * p
    ox = (-38 + 76 * p) if s["pan"] == "lr" else (38 - 76 * p) if s["pan"] == "rl" else 0.0
    oy = (-24 + 48 * p) if s["pan"] == "up" else (24 - 48 * p) if s["pan"] == "down" else 0.0
    return p, z, ox, oy


def affine_cover(src, ow, oh, zoom, panx, pany):
    sw, sh = src.size
    s = max(ow / sw, oh / sh) * zoom
    sx = (sw - ow / s) / 2.0 - panx / s
    sy = (sh - oh / s) / 2.0 - pany / s
    return src.transform((ow, oh), Image.AFFINE,
                         (1.0 / s, 0, sx, 0, 1.0 / s, sy),
                         resample=Image.BICUBIC)


def bg_land(s, t):
    p, z, ox, oy = motion_f(s, t)
    im = affine_cover(wall(s["name"]), W, H, z, ox, oy)
    return Image.alpha_composite(im.convert("RGBA"), overlay()).convert("RGB")


def bg_port(s, t):
    n = s["n"]
    if n not in _BG:
        src = wall(s["name"])
        bg = cover(src, W, H)
        bg = bg.filter(ImageFilter.GaussianBlur(34))
        bg = ImageEnhance.Brightness(bg).enhance(0.38)
        _BG[n] = Image.alpha_composite(bg.convert("RGBA"), overlay()).convert("RGB")
    p, z, ox, oy = motion_f(s, t)
    src = wall(s["name"])
    ar = src.width / src.height
    ph = 1180 if ar < 0.9 else 1060
    pw = int(ph * ar)
    if pw > 1120:
        pw, ph = 1120, int(1120 / ar)
    key = (n, pw, ph)
    if key not in _PANEL:
        px, py = W - pw - 120, (H - ph) // 2
        im = _BG[n].convert("RGBA")
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        ds.rectangle((px + 14, py + 20, px + pw + 14, py + ph + 20),
                     fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(30))
        im = Image.alpha_composite(im, sh)
        _PANEL[key] = (im, px, py, pw, ph)
    im, px, py, pw, ph = _PANEL[key]
    panel = affine_cover(src, pw, ph, 1.02 + 0.04 * p, ox * 0.6, oy * 0.6)
    im = im.copy()
    im.paste(panel, (px, py))
    d = ImageDraw.Draw(im)
    d.rectangle((px, py, px + pw - 1, py + ph - 1),
                outline=(245, 240, 235, 95), width=3)
    return im.convert("RGB")


def background(s, t):
    return bg_port(s, t) if s["kind"] in ("P", "S") else bg_land(s, t)


def stext(layer, xy, s, px, col, mono=False, bold=False, spacing=0,
          blur=14, alpha=170, off=(0, 5)):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    text(ds, xy[0] + off[0], xy[1] + off[1], s, px, (0, 0, 0, alpha),
         bold=bold, mono=mono, anchor="la", spacing=spacing)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    layer.alpha_composite(sh)
    tx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tx)
    text(dt, xy[0], xy[1], s, px, col + (255,),
         bold=bold, mono=mono, anchor="la", spacing=spacing)
    layer.alpha_composite(tx)


def text_layer(state):
    if state in _TEXT:
        return _TEXT[state]
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(l)
    accent = [MINT, PINK, AMBER][state - 1]
    d.rectangle((110, 700, 270, 704), fill=accent + (255,))
    if state == 1:
        stext(l, (110, 730), "故事仍在续写中", 160, PAPER, bold=True, blur=16, alpha=180)
        stext(l, (110, 940), "TO BE CONTINUED", 40, (235, 230, 240),
              mono=True, spacing=3, blur=8, alpha=150)
        stext(l, (110, 1000), "故事还在继续，视频还在制作。", 28,
              (225, 220, 235), blur=8, alpha=140)
    elif state == 2:
        stext(l, (110, 720), "后续记忆正在被", 100, PAPER, bold=True, blur=16, alpha=180)
        stext(l, (110, 840), "「异象·空想故知」侵凌", 96, PINK,
              bold=True, blur=16, alpha=180)
        stext(l, (110, 990), "RECOVERING MEMORY", 32, (235, 230, 240),
              mono=True, spacing=3, blur=8, alpha=140)
    else:
        stext(l, (110, 720), "Token 紧急补货中", 150, PAPER, bold=True, blur=16, alpha=180)
        stext(l, (110, 910), "点赞投币助力项目开源", 48, AMBER,
              bold=True, blur=10, alpha=150)
    _TEXT[state] = l
    return l


def composite_text(im, state, alpha):
    if alpha <= 0:
        return im
    l = text_layer(state)
    if alpha < 1:
        l = l.copy()
        l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    return Image.alpha_composite(im.convert("RGBA"), l).convert("RGB")


def meta(im, slot, state):
    d = ImageDraw.Draw(im)
    text(d, 80, 56, "ELYMS  ·  HERE WE ARE AGAIN", 18, (235, 230, 240), mono=True)
    text(d, W - 80, 56, "POST-CREDITS  ·  01:19 / 03:44", 18,
         (235, 230, 240), mono=True, anchor="ra")
    text(d, 80, H - 58, "EP 03:44  ·  01:19", 18, (235, 230, 240), mono=True)
    text(d, W - 80, H - 58, "WALL %02d / 21  ·  T%d" % (slot["n"], state),
         18, (235, 230, 240), mono=True, anchor="ra")


def frame(t):
    s = slot_at(t)
    # wallpaper dissolve: last 0.45 s
    if t >= s["end"] - 0.45 and s["n"] < len(SLOTS):
        nxt = SLOTS[s["n"]]
        k = max(0.0, min(1.0, (t - (s["end"] - 0.45)) / 0.45))
        im = Image.blend(background(s, t), background(nxt, t), k)
    else:
        im = background(s, t)
    state = text_state(t)
    # sequential text fade: 0.14 s out, cut, 0.14 s in
    if t > s["end"] - 0.14:
        k = max(0.0, min(1.0, (t - (s["end"] - 0.14)) / 0.14))
        im = composite_text(im, state, 1.0 - k)
    elif t < s["start"] + 0.14 and s["n"] > 1:
        k = max(0.0, min(1.0, (t - s["start"]) / 0.14))
        im = composite_text(im, state, k)
    else:
        im = composite_text(im, state, 1.0)
    meta(im, s, state)
    # final fade to black
    if t >= 223.0:
        k = max(0.0, min(1.0, (t - 223.0) / 1.0))
        black = Image.new("RGB", (W, H), (0, 0, 0))
        im = Image.blend(im, black, k)
    return im.convert("RGB")


def render(out, start=T0, end=T1):
    import subprocess
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    f0, f1 = int(round(start * FPS)), int(round(end * FPS))
    cmd = ["ffmpeg", "-v", "warning", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
           "-r", str(FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "medium", "-crf", "16",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
           "-color_primaries", "bt709", "-color_trc", "bt709",
           "-colorspace", "bt709", "-color_range", "tv",
           "-movflags", "+faststart", str(out)]
    print("+", " ".join(cmd), flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(f / FPS).tobytes())
        if (f - f0) % 300 == 0:
            print("frame %d / %d (t %.2f)" % (f - f0, f1 - f0, f / FPS), flush=True)
    p.stdin.close()
    p.wait()
    if p.returncode:
        raise SystemExit(p.returncode)
    print(out)


def stills(outdir):
    import subprocess
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    picks = [79.5, 85.0, 90.0, 100.0, 110.0, 120.0, 135.0, 150.0,
             165.0, 180.0, 195.0, 210.0, 218.0, 223.5]
    for t in picks:
        p = outdir / ("a1-coda-%07.2f.png" % t)
        frame(t).save(p)
        print(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--start", type=float, default=T0)
    ap.add_argument("--end", type=float, default=T1)
    ap.add_argument("--out", default=str(ROOT / "work/film/renders/_coda-a1-2k-silent.mp4"))
    ap.add_argument("--stills-dir", default=str(ROOT / "work/film/stills/a1-coda"))
    args = ap.parse_args()
    if args.stills:
        stills(args.stills_dir)
    if args.render:
        render(args.out, args.start, args.end)
    if not (args.stills or args.render):
        ap.print_help()


if __name__ == "__main__":
    main()
