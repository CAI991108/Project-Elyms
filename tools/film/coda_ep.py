#!/usr/bin/env python3
"""Render the post-credits coda that turns shot 1-6 into the full 3:44 EP.

The coda is a placeholder for shots 7-18: one continuous paper contact
board in the same visual language as shot 6's end card, with three text
movements, a real 18-slot shot board (6 locked / 12 missing), the song
waveform, and a running EP timecode.  It is deliberately replaceable:
when a real shot lands, fill its slot and re-render.

Timeline (film time; the coda starts at 79.000 s = frame 2370)

  79.000  shot 6 end card holds
  79.800  scan wipe into the contact board
  82.000  act 1  STATUS / 制作中      故事仍在续写中
  108.070 act 2  SIGNAL / 异常       后续记忆正在被「异象·空想故知」侵凌
  158.380 act 3  SUPPLY / 告急       Token 紧急补货中
  204.070 outro: the board settles
  211.920 final card: THANKS FOR LISTENING
  223.000 fade to black
  224.000 end (6720 frames total with the 79.000 s main cut)

Picture only.  assemble_ep_2k.py builds the full 224 s audio, concatenates
this coda with the approved 79 s master, and muxes the result.

  work/shot2/.venv/bin/python tools/film/coda_ep.py --stills
  work/shot2/.venv/bin/python tools/film/coda_ep.py --render
  work/shot2/.venv/bin/python tools/film/coda_ep.py --render --start 79 --end 93 --out /tmp/coda-test.mp4
"""
from __future__ import annotations

import argparse
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H = 2560, 1440
FPS = 30
T0 = 79.0
T1 = 224.0
FRAMES = int(round((T1 - T0) * FPS))          # 4350

T_ACT2 = 108.07
T_ACT3 = 158.38
T_OUTRO = 204.07
T_FINAL = 211.92
T_BLACK = 223.0

MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
MONO_B = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf"
CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
CJK_B = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"

PAPER = (242, 237, 232)
INK = (38, 31, 44)
DIM = (126, 113, 128)
TEXT = (56, 46, 60)
MINT = (74, 190, 158)
PINK = (230, 60, 130)
AMBER = (220, 140, 40)
ACCENT = {1: MINT, 2: PINK, 3: AMBER}

STILLS = ROOT / "work/film/stills"
RENDERS = ROOT / "work/film/renders"
SONG = ROOT / "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"
ENDCARD = STILLS / "2k-f-78.90.png"
THUMB_FILES = [
    "2k-f-0.50.png", "2k-f-19.50.png", "2k-f-41.60.png",
    "2k-f-56.40.png", "2k-f-71.55.png", "2k-f-77.50.png",
]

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


def text(d, x, y, s, px, col, bold=False, mono=False, anchor="la",
         spacing=0):
    f = font(px, bold, mono)
    if not spacing:
        d.text((x, y), s, font=f, fill=col, anchor=anchor)
        return
    total = sum(f.getlength(c) + spacing for c in s) - spacing
    xx = x
    if anchor[0] == "m":
        xx = x - total / 2
    elif anchor[0] == "r":
        xx = x - total
    for c in s:
        d.text((xx, y), c, font=f, fill=col, anchor="l" + anchor[1])
        xx += f.getlength(c) + spacing


def mix(c1, c2, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(round(a + (b - a) * k)) for a, b in zip(c1, c2))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def ease(v):
    v = clamp(v)
    return v * v * (3 - 2 * v)


def fade(t, start, dur):
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return ease((t - start) / dur)


def typed(s, t, start, dur):
    if t <= start:
        return ""
    if t >= start + dur:
        return s
    n = int(len(s) * (t - start) / dur)
    return s[:max(0, n)]


def pulse(t):
    """130 BPM, first beat 0.070 s -- the same grid as the film."""
    phase = ((t - 0.070) * 130.0 / 60.0) % 1.0
    d = min(phase, 1.0 - phase)
    return math.exp(-((d / 0.10) ** 2))


def cover(im, size):
    w, h = size
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)),
                   Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def dashed(d, box, col, width=2, dash=10, gap=7):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash + gap):
        d.line((x, y0, min(x + dash, x1), y0), fill=col, width=width)
        d.line((x, y1, min(x + dash, x1), y1), fill=col, width=width)
    for y in range(y0, y1, dash + gap):
        d.line((x0, y, x0, min(y + dash, y1)), fill=col, width=width)
        d.line((x1, y, x1, min(y + dash, y1)), fill=col, width=width)


def noise_tile(w, h, seed):
    rng = np.random.default_rng(seed)
    a = rng.integers(0, 255, (h, w, 3), dtype=np.uint8)
    a = (a * 0.42).astype(np.uint8)
    a[..., 0] = np.clip(a[..., 0].astype(np.int16) + 55, 0, 255)
    a[..., 2] = np.clip(a[..., 2].astype(np.int16) * 0.8 + 25, 0, 255)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    for yy in range(0, h, 4):
        d.line((0, yy, w, yy), fill=(20, 10, 20), width=1)
    return im


class Coda:
    def __init__(self):
        self.paper = self.build_paper()
        self.endcard = Image.open(ENDCARD).convert("RGB")
        if self.endcard.size != (W, H):
            self.endcard = cover(self.endcard, (W, H))
        self.thumbs = [self.thumb(n) for n in THUMB_FILES]
        self.noise = [noise_tile(368, 170, 7 + i) for i in range(4)]
        self.env = self.song_env()
        self.wave_gray = self.build_wave((211, 201, 202))
        self.wave_accent = {a: self.build_wave(ACCENT[a]) for a in (1, 2, 3)}
        # tile positions for the 12 missing slots
        self.slots = {}
        x0, y0 = 80, 634
        gap = 14
        tw_ = (W - 160 - gap * 5) // 6
        for k in range(18):
            self.slots[k] = (x0 + (k % 6) * (tw_ + gap),
                             y0 + (k // 6) * (190 + gap), tw_, 190)
        self.base = {a: self.build_board(a) for a in (1, 2, 3)}
        self.final_base = self.build_final_base()

    # ---------------------------------------------------------------- assets
    def build_paper(self):
        im = Image.new("RGB", (W, H), PAPER)
        rng = np.random.default_rng(3)
        n = rng.normal(0, 2.0, (H, W, 1)).repeat(3, axis=2)
        a = np.clip(np.asarray(im).astype(np.float32) + n, 0, 255)
        im = Image.fromarray(a.astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.rectangle((18, 18, W - 19, H - 19), outline=(20, 16, 24), width=4)
        return im

    def thumb(self, name):
        return cover(Image.open(STILLS / name).convert("RGB"), (388, 190))

    def song_env(self):
        cache = RENDERS / "_song-env.npy"
        if cache.exists():
            return np.load(cache)
        proc = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(SONG), "-ac", "1",
             "-ar", "8000", "-f", "f32le", "-"], capture_output=True,
            check=True)
        x = np.frombuffer(proc.stdout, dtype=np.float32)
        bins = np.array_split(x, 2400)
        peak = np.array([np.abs(b).max() if len(b) else 0 for b in bins])
        peak = np.clip(peak / (np.percentile(peak, 98) + 1e-9), 0, 1) ** 0.55
        RENDERS.mkdir(parents=True, exist_ok=True)
        np.save(cache, peak)
        return peak

    def build_wave(self, color):
        im = Image.new("RGBA", (2400, 64), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, v in enumerate(self.env):
            yy = 32
            d.line((i, yy - 31 * v, i, yy + 31 * v), fill=color + (255,),
                   width=1)
        return im

    def build_board(self, act):
        im = self.paper.copy()
        d = ImageDraw.Draw(im)
        accent = ACCENT[act]
        text(d, 70, 64, "ELYMS  ·  HERE WE ARE AGAIN", 22, DIM, mono=True)
        text(d, W - 70, 64, "POST-CREDITS  ·  01:19 / 03:44", 22, DIM,
             mono=True, anchor="ra")
        d.line((70, 102, W - 70, 102), fill=(190, 180, 184), width=1)
        # board header
        text(d, 80, 580, "SHOT BOARD", 24, INK, mono=True, bold=True)
        text(d, W - 80, 580, "12 MISSING  ·  145.0 s", 22, DIM, mono=True,
             anchor="ra")
        # tiles
        for k, (cx, cy, tw_, th_) in self.slots.items():
            if k < 6:
                im.paste(self.thumbs[k], (cx, cy))
                if act == 2:
                    ov = Image.new("RGBA", (tw_, th_), (255, 40, 120, 22))
                    cur = im.crop((cx, cy, cx + tw_, cy + th_)).convert("RGBA")
                    im.paste(Image.alpha_composite(cur, ov).convert("RGB"),
                             (cx, cy))
                d.rectangle((cx, cy, cx + tw_ - 1, cy + th_ - 1),
                            outline=(60, 50, 60), width=2)
                d.rectangle((cx, cy + th_ - 30, cx + tw_ - 1,
                             cy + th_ - 1), fill=(12, 10, 18))
                text(d, cx + 8, cy + th_ - 15,
                     "%02d  SHOT %02d  ·  LOCKED" % (k + 1, k + 1), 15,
                     (235, 230, 240), mono=True, anchor="lm")
            else:
                d.rectangle((cx, cy, cx + tw_ - 1, cy + th_ - 1),
                            fill=(234, 226, 217))
                dashed(d, (cx, cy, cx + tw_ - 1, cy + th_ - 1),
                       (196, 184, 190), 2, 8, 6)
                if act == 2 and k in (8, 12, 15):
                    continue
                text(d, cx + tw_ // 2, cy + th_ // 2 - 18, "%02d" % (k + 1),
                     40, (200, 190, 192), mono=True, anchor="ms")
                text(d, cx + tw_ // 2, cy + th_ // 2 + 24, "MISSING", 14,
                     (178, 166, 170), mono=True, anchor="ms")
        # bottom static labels / tracks
        d.rectangle((80, 1340, W - 80, 1342), fill=(214, 204, 204))
        text(d, 80, 1356, "00:00", 18, DIM, mono=True)
        text(d, W - 80, 1356, "03:44", 18, DIM, mono=True, anchor="ra")
        text(d, W // 2, 1356, "06 / 18 SHOTS  ·  HERE WE ARE AGAIN", 18,
             DIM, mono=True, anchor="ma")
        # status track
        d.rectangle((80, 526, W - 80, 531), fill=(218, 208, 206))
        return im

    def build_final_base(self):
        im = self.paper.copy()
        d = ImageDraw.Draw(im)
        text(d, 70, 64, "ELYMS  ·  HERE WE ARE AGAIN", 22, DIM, mono=True)
        text(d, W - 70, 64, "03:44  ·  06 OF 18", 22, DIM, mono=True,
             anchor="ra")
        d.line((70, 102, W - 70, 102), fill=(190, 180, 184), width=1)
        # six finished frames, one row
        gap = 22
        tw_, th_ = 280, 158
        total = 6 * tw_ + 5 * gap
        x0 = (W - total) // 2
        y0 = 940
        for k in range(6):
            cx = x0 + k * (tw_ + gap)
            im.paste(cover(Image.open(STILLS / THUMB_FILES[k]).convert("RGB"),
                           (tw_, th_)), (cx, y0))
            d.rectangle((cx, y0, cx + tw_ - 1, y0 + th_ - 1),
                        outline=(60, 50, 60), width=2)
            text(d, cx + tw_ // 2, y0 + th_ + 18, "%02d" % (k + 1), 16,
                 DIM, mono=True, anchor="ma")
        d.rectangle((80, 1340, W - 80, 1342), fill=(214, 204, 204))
        text(d, 80, 1356, "00:00", 18, DIM, mono=True)
        text(d, W - 80, 1356, "03:44", 18, DIM, mono=True, anchor="ra")
        text(d, W // 2, 1356, "06 / 18 SHOTS  ·  HERE WE ARE AGAIN", 18,
             DIM, mono=True, anchor="ma")
        return im

    # ---------------------------------------------------------------- drawing
    def draw_board_dynamic(self, im, act, t):
        d = ImageDraw.Draw(im)
        accent = ACCENT[act]
        p = pulse(t)
        ag = mix(accent, (255, 255, 255), 0.12 * p)
        d.rectangle((70, 102, 330, 105), fill=ag)
        if act == 2:
            for k in (8, 12, 15):
                cx, cy, tw_, th_ = self.slots[k]
                im.paste(self.noise[(int(t * 8) + k) % len(self.noise)],
                         (cx + 10, cy + 10))
                d.rectangle((cx, cy, cx + tw_ - 1, cy + th_ - 1),
                            outline=PINK, width=2)
                text(d, cx + tw_ // 2, cy + th_ // 2 - 10, "RECOVERING", 16,
                     PINK, mono=True, anchor="ms")
        if act == 2 and T_ACT2 <= t < T_ACT3:
            yy = 834 + int((t * 57) % (2 * 204))
            d.rectangle((80, yy, W - 80, yy + 2), fill=ag)
        self.draw_status(d, act, t, ag)
        self.draw_title(im, d, act, t, ag)
        self.draw_wave(im, t, act, ag)
        self.draw_progress(d, t, ag)

    def draw_status(self, d, act, t, accent):
        if act == 1:
            label, val = "SHOT PROGRESS", "06 / 18"
            frac = 6 / 18 * ease((t - 80.4) / 1.8)
        elif act == 2:
            frac = 0.42 * ease((t - 108.45) / 16.0) + \
                0.02 * math.sin((t - 125.15) * 1.2)
            label, val = "MEMORY RECOVERY", "%d%%" % int(round(clamp(frac) * 100))
        else:
            label, val = "TOKEN RESERVE", "12%"
            frac = 0.12 + 0.01 * pulse(t)
        frac = clamp(frac)
        text(d, 80, 500, label, 20, DIM, mono=True)
        text(d, W - 80, 500, val, 20, accent, mono=True, bold=True,
             anchor="ra")
        d.rectangle((80, 526, 80 + int((W - 160) * frac), 531),
                    fill=accent)

    def draw_title(self, im, d, act, t, accent):
        x = 80
        if act == 1:
            k = fade(t, 80.6, 0.3)
            if k > 0:
                c = mix(PAPER, accent, k)
                text(d, x, 148, "STATUS /", 26, c, mono=True, bold=True)
                text(d, x + tw("STATUS / ", 26, mono=True, bold=True),
                     148, "制作中", 26, c, bold=True)
            hero = typed("故事仍在续写中", t, 80.8, 0.7)
            if hero:
                text(d, x, 190, hero, 92, INK, bold=True)
            k = fade(t, 81.5, 0.4)
            if k > 0:
                text(d, x, 326, "TO BE CONTINUED", 44,
                     mix(PAPER, DIM, k), mono=True, spacing=2)
            b1 = typed("故事还在继续，视频还在制作。", t, 81.8, 0.5)
            if b1:
                text(d, x, 390, b1, 30, TEXT)
            b2 = typed("后续镜头，仍在构思中。", t, 82.3, 0.5)
            if b2:
                text(d, x, 434, b2, 30, TEXT)
            self.cursor(d, t, x + tw(b2, 30) + 10, 434, accent, b2,
                        t >= 82.3, 82.8)
        elif act == 2:
            k = fade(t, 108.45, 0.3)
            if k > 0:
                c = mix(PAPER, accent, k)
                text(d, x, 148, "SIGNAL /", 26, c, mono=True, bold=True)
                text(d, x + tw("SIGNAL / ", 26, mono=True, bold=True),
                     148, "异常", 26, c, bold=True)
            h1 = typed("后续记忆正在被", t, 108.45, 0.45)
            if h1:
                text(d, x, 190, h1, 76, INK, bold=True)
            h2 = typed("「异象·空想故知」侵凌", t, 108.95, 0.8)
            if h2:
                text(d, x, 278, h2, 76, PINK, bold=True)
            k = fade(t, 109.65, 0.4)
            if k > 0:
                text(d, x, 380, "RECOVERING MEMORY", 38,
                     mix(PAPER, DIM, k), mono=True, spacing=2)
            b = typed("后续的记忆，正在找回中。", t, 109.95, 0.6)
            if b:
                text(d, x, 440, b, 30, TEXT)
            self.cursor(d, t, x + tw(b, 30) + 10, 440, accent, b,
                        t >= 109.95, 110.55)
        else:
            k = fade(t, 158.76, 0.3)
            if k > 0:
                c = mix(PAPER, accent, k)
                text(d, x, 148, "SUPPLY /", 26, c, mono=True, bold=True)
                text(d, x + tw("SUPPLY / ", 26, mono=True, bold=True),
                     148, "告急", 26, c, bold=True)
            hero = typed("Token 紧急补货中", t, 158.76, 0.7)
            if hero:
                text(d, x, 190, hero, 92, INK, bold=True)
            s1 = typed("家人们一键三连", t, 159.46, 0.5)
            if s1:
                text(d, x, 324, s1, 62, AMBER, bold=True)
            s2 = typed("助力后续剧情。", t, 159.96, 0.5)
            if s2:
                text(d, x, 390, s2, 62, AMBER, bold=True)
            self.cursor(d, t, x + tw(s2, 62) + 10, 390, accent, s2,
                        t >= 159.96, 160.46)

    def cursor(self, d, t, x, y, accent, s, started, finish):
        if not started or t > finish + 0.4:
            return
        if int(t * 2) % 2 == 0:
            d.rectangle((x, y + 24, x + 12, y + 58), fill=accent)

    def draw_wave(self, im, t, act, accent):
        frac = clamp(t / T1)
        px = int(2400 * frac)
        wave = self.wave_gray.copy()
        if px > 0:
            wave.paste(self.wave_accent[act].crop((0, 0, px, 64)), (0, 0))
        im.paste(wave, (80, 1250), wave)
        x = 80 + px
        d = ImageDraw.Draw(im)
        d.line((x, 1242, x, 1322), fill=(30, 24, 32), width=2)
        r = 6 + int(2 * pulse(t))
        d.ellipse((x - r, 1282 - r, x + r, 1282 + r), fill=accent)

    def draw_progress(self, d, t, accent):
        frac = clamp(t / T1)
        d.rectangle((80, 1340, 80 + int(2400 * frac), 1342), fill=accent)

    def draw_final(self, t):
        im = self.final_base.copy()
        d = ImageDraw.Draw(im)
        k = fade(t, 211.5, 1.0)
        if k > 0:
            c1 = mix(PAPER, INK, k)
            c2 = mix(PAPER, DIM, k)
            c3 = mix(PAPER, MINT, k)
            text(d, W // 2, 300, "THANKS FOR LISTENING", 54, c1,
                 mono=True, anchor="ma", spacing=4)
            text(d, W // 2, 388, "感谢听到这里。", 40, c1, bold=True,
                 anchor="ma")
            text(d, W // 2, 456, "故事仍在续写中。", 34, c2, anchor="ma")
            text(d, W // 2, 524, "TO BE CONTINUED", 30, c3, mono=True,
                 anchor="ma", spacing=3)
            text(d, W // 2, 584, "06 / 18  ·  2026.11", 20, c2, mono=True,
                 anchor="ma")
        self.draw_wave(im, t, 1, MINT)
        self.draw_progress(d, t, MINT)
        # final fade
        if t >= T_BLACK:
            k = clamp((t - T_BLACK) / (T1 - T_BLACK))
            black = Image.new("RGB", (W, H), (0, 0, 0))
            im = Image.blend(im, black, k)
        return im

    def glitch(self, im, amount, seed):
        if amount <= 0:
            return im
        a = np.asarray(im)
        dx = int(6 * amount)
        if dx:
            ch = list(im.split())
            ch[0] = ImageChops.offset(ch[0], dx, 0)
            ch[2] = ImageChops.offset(ch[2], -dx, 0)
            im = Image.merge("RGB", ch)
        rng = np.random.default_rng(seed)
        for _ in range(max(1, int(7 * amount))):
            y = int(rng.integers(0, H - 8))
            h = int(rng.integers(4, 18))
            shift = int(rng.integers(-46, 46))
            strip = im.crop((0, y, W, y + h))
            im.paste(strip, (shift, y))
        d = ImageDraw.Draw(im)
        yy = int(rng.integers(0, H))
        d.line((0, yy, W, yy), fill=(255, 255, 255), width=2)
        return im

    # ---------------------------------------------------------------- frames
    def frame(self, t):
        if t < 79.8:
            return self.endcard
        if t < 80.4:
            k = (t - 79.8) / 0.6
            cut = int(H * k)
            im = self.endcard.copy()
            im.paste(self.base[1].crop((0, 0, W, cut)), (0, 0))
            d = ImageDraw.Draw(im)
            d.rectangle((0, max(0, cut - 4), W, cut + 4), fill=MINT)
            return im
        if t >= T_FINAL:
            return self.draw_final(t)
        act = 1 if t < T_ACT2 else 2 if t < T_ACT3 else 3
        im = self.base[act].copy()
        self.draw_board_dynamic(im, act, t)
        if act == 2 and T_ACT2 <= t < T_ACT2 + 0.38:
            amount = 1.0 - (t - T_ACT2) / 0.38
            im = self.glitch(im, amount, int(t * 30))
        if act == 3 and T_ACT3 <= t < T_ACT3 + 0.38:
            amount = 1.0 - (t - T_ACT3) / 0.38
            im = self.glitch(im, amount, int(t * 30))
        if T_FINAL - 1.0 <= t < T_FINAL:
            k = (t - (T_FINAL - 1.0)) / 1.0
            im = Image.blend(im, self.draw_final(t), k)
        return im

    # ---------------------------------------------------------------- outputs
    def stills(self):
        picks = [79.2, 79.95, 81.0, 83.0, 90.0, 108.2, 110.0, 120.0,
                 140.0, 158.5, 161.0, 175.0, 190.0, 205.0, 212.0, 218.0,
                 223.5]
        out = RENDERS / "coda-stills"
        out.mkdir(parents=True, exist_ok=True)
        for t in picks:
            p = out / ("coda-%06.2f.png" % t)
            self.frame(t).save(p)
            print(p)
        # contact sheet 5 x 4
        cols, rows = 4, 5
        tw_, th_, gap, lab = 480, 270, 10, 26
        sheet = Image.new("RGB", (cols * tw_ + gap * (cols + 1),
                                  rows * (th_ + lab) + gap * (rows + 1)),
                          (18, 16, 28))
        d = ImageDraw.Draw(sheet)
        for i, t in enumerate(picks[:cols * rows]):
            im = self.frame(t)
            x = gap + (i % cols) * (tw_ + gap)
            y = gap + (i // cols) * (th_ + lab + gap)
            sheet.paste(im.resize((tw_, th_), Image.LANCZOS), (x, y))
            d.text((x + 4, y + th_ + 5), "%.2f s" % t, font=font(16, mono=True),
                   fill=(235, 225, 250))
        p = out / "coda-contact.jpg"
        sheet.save(p, quality=92)
        print(p)

    def render(self, out, start=T0, end=T1):
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        f0 = int(round(start * FPS))
        f1 = int(round(end * FPS))
        cmd = [
            "ffmpeg", "-v", "warning", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
            "-r", str(FPS), "-i", "-", "-an",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-color_range", "tv",
            "-movflags", "+faststart", str(out),
        ]
        print("+", " ".join(cmd), flush=True)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for f in range(f0, f1):
                t = f / FPS
                im = self.frame(t)
                proc.stdin.write(im.tobytes())
                if (f - f0) % 150 == 0:
                    print("frame %d / %d (t %.2f)" % (f - f0, f1 - f0, t),
                          flush=True)
        finally:
            proc.stdin.close()
            proc.wait()
        if proc.returncode:
            raise SystemExit("ffmpeg failed: %s" % proc.returncode)
        print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--start", type=float, default=T0)
    ap.add_argument("--end", type=float, default=T1)
    ap.add_argument("--out", default=str(RENDERS / "_coda-2k-silent.mp4"))
    args = ap.parse_args()
    c = Coda()
    if args.stills:
        c.stills()
    if args.render:
        c.render(args.out, args.start, args.end)
    if not (args.stills or args.render):
        ap.print_help()


if __name__ == "__main__":
    main()
