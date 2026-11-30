#!/usr/bin/env python3
"""Shot 4 concept study — Elyms piles terminals over the desktop.

This is NOT the shot-4 renderer.  It is a throwaway-looking but deterministic
effect study for the "she frantically stacks terminals / 你不许看她！" beat:

  warning red  ->  click / dismiss  ->  first shell  ->  terminal flood

Run:
    work/shot2/.venv/bin/python tools/shot4/prototype_stack.py --stills
    ... --contact
    ... --gif
    ... --video
Outputs land in work/shot4/prototype/.
"""

import argparse
import math
import random
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import (Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter,
                 ImageFont, ImageOps)

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/shot4/prototype"
RED_TAIL = ROOT / "work/shot3/stills/shot3b-05.00.png"
WALLPAPER = ROOT / "work/shot3/assets/wallpaper-nanally.jpeg"

DESIGN_W, DESIGN_H = 1920, 1080
PHRASE = "你不许看她！"
WARN_RECT = (220, 455, 1700, 585)
FACE_PREVIEW = (700, 300, 1140, 720)
FACE_BIRTH = (780, 455, 1140, 585)
DURATION = 14.77

MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf"
MONO_B = "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf"
CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
CJK_B = "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc"

_FONTS = {}


def font(px, bold=False, cjk=False):
    px = max(6, int(round(px)))
    key = (px, bold, cjk)
    if key not in _FONTS:
        path = CJK_B if cjk else (MONO_B if bold else MONO)
        if cjk:
            _FONTS[key] = ImageFont.truetype(path, px, index=2)
        else:
            _FONTS[key] = ImageFont.truetype(path, px)
    return _FONTS[key]


def rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def smooth(v):
    v = clamp(v)
    return v * v * (3.0 - 2.0 * v)


def ease_out(v):
    v = clamp(v)
    return 1.0 - (1.0 - v) ** 3


def ease_out_back(v):
    v = clamp(v)
    c1 = 1.35
    c3 = c1 + 1.0
    return 1.0 + c3 * (v - 1.0) ** 3 + c1 * (v - 1.0) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def lerp_rect(a, b, k):
    return tuple(lerp(a[i], b[i], k) for i in range(4))


def is_cjk(ch):
    return ord(ch) > 0x2E7F


def text_width(value, px, bold=False):
    total = 0.0
    for ch in value:
        total += font(px, bold, is_cjk(ch)).getlength(ch)
    return total


def draw_text(d, xy, value, px, color, bold=False, anchor="ls"):
    x, y = xy
    for ch in value:
        ft = font(px, bold, is_cjk(ch))
        d.text((x, y), ch, font=ft, fill=color, anchor=anchor)
        x += ft.getlength(ch)
    return x


def draw_rich(d, xy, segments, px, bold=False):
    x, y = xy
    for value, color in segments:
        x = draw_text(d, (x, y), value, px, color, bold)
    return x


def wrap(value, max_width, px, bold=False):
    lines, current = [], ""
    for ch in value:
        if current and text_width(current + ch, px, bold) > max_width:
            lines.append(current)
            current = ch
        else:
            current += ch
    if current:
        lines.append(current)
    return lines


THEME_HEX = {
    "mocha": dict(bg="#1E1E2E", fg="#CDD6F4", dim="#6C7086", accent="#CBA6F7",
                  title="#181825", border="#45475A", warn="#F38BA8",
                  ok="#A6E3A1", gold="#F9E2AF"),
    "macchiato": dict(bg="#24273A", fg="#CAD3F5", dim="#8087A2",
                      accent="#C6A0F6", title="#1E2030", border="#494D64",
                      warn="#ED8796", ok="#A6DA95", gold="#EED49F"),
    "frappe": dict(bg="#303446", fg="#C6D0F5", dim="#838BA7",
                   accent="#CA9EE6", title="#292C3C", border="#51576D",
                   warn="#E78284", ok="#A6D189", gold="#E5C890"),
    "latte": dict(bg="#EFF1F5", fg="#4C4F69", dim="#8C8FA1", accent="#8839EF",
                  title="#DCE0E8", border="#BCC0CC", warn="#D20F39",
                  ok="#40A02B", gold="#DF8E1D"),
    "gruvbox": dict(bg="#282828", fg="#EBDBB2", dim="#928374",
                    accent="#FABD2F", title="#1D2021", border="#504945",
                    warn="#FB4934", ok="#B8BB26", gold="#FABD2F"),
    "nord": dict(bg="#2E3440", fg="#D8DEE9", dim="#616E88", accent="#88C0D0",
                 title="#242933", border="#434C5E", warn="#BF616A",
                 ok="#A3BE8C", gold="#EBCB8B"),
    "tokyo": dict(bg="#1A1B26", fg="#C0CAF5", dim="#565F89", accent="#BB9AF7",
                  title="#16161E", border="#3B4261", warn="#F7768E",
                  ok="#9ECE6A", gold="#E0AF68"),
    "dracula": dict(bg="#282A36", fg="#F8F8F2", dim="#6272A4",
                    accent="#BD93F9", title="#21222C", border="#44475A",
                    warn="#FF5555", ok="#50FA7B", gold="#F1FA8C"),
    "solarized": dict(bg="#002B36", fg="#93A1A1", dim="#586E75",
                      accent="#2AA198", title="#00212B", border="#073642",
                      warn="#DC322F", ok="#859900", gold="#B58900"),
    "phosphor": dict(bg="#04140A", fg="#7CFF9B", dim="#2E7D4F",
                     accent="#B6FFCA", title="#021008", border="#1F6B3F",
                     warn="#FF6B81", ok="#7CFF9B", gold="#D6FF7C"),
    "amber": dict(bg="#1A0F00", fg="#FFC46B", dim="#8A5A1E",
                  accent="#FFE1A8", title="#120A00", border="#6B3F0A",
                  warn="#FF7B5C", ok="#FFC46B", gold="#FFE1A8"),
    "mono": dict(bg="#0B0B0E", fg="#E6E6E6", dim="#5A5A66", accent="#FFFFFF",
                 title="#050507", border="#33333D", warn="#FF4D5E",
                 ok="#E6E6E6", gold="#FFFFFF"),
    "red": dict(bg="#2A0A10", fg="#FFB3C0", dim="#8A3A4A", accent="#FF5C77",
                title="#1C060B", border="#A32638", warn="#FF2D4B",
                ok="#FFB3C0", gold="#FFD1D8"),
}

THEMES = {name: {key: rgb(value) for key, value in fields.items()}
          for name, fields in THEME_HEX.items()}


@dataclass
class Spec:
    name: str
    birth: float
    rect: tuple
    z: int
    theme: str
    kind: str
    title: str
    motion: str = "pop"
    alpha: float = 0.96
    rot: float = 0.0
    scan: bool = False
    pixel: int = 1
    scroll: bool = False
    # character-mosaic tiles
    char_src: tuple = None
    flip: bool = False
    style: str = "clean"
    frame_offset: int = 0
    snap: float = 0.0
    start: tuple = ()
    face_final_t: float = 8.55
    face_final_dur: float = 0.65
    wrong_src: tuple = None
    wrong_style: str = "ascii"
    resolve: float = 0.0


# ---------------------------------------------------------------- content


def content_prompt(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dw, dh = cw / s, ch / s
    fs = max(7, int(clamp(min(dw / 38, dh / 20), 8, 26) * s))
    lh = int(fs * 1.55)
    x = int(14 * s)
    y = int(fs * 1.15)

    draw_rich(d, (x, y), [("elyms@nanally", th["accent"]),
                          (" ~ ", th["dim"]),
                          ("❯ ", th["ok"]),
                          (PHRASE, th["fg"])], fs, True)
    y += lh
    draw_rich(d, (x, y), [("\"", th["dim"]),
                          ("while true; do echo ", th["accent"]),
                          (PHRASE, th["fg"]),
                          ("; done", th["accent"]),
                          ("\"", th["dim"])], fs)
    y += lh
    d.rectangle((0, y - fs, cw, y + int(fs * 0.35)),
                fill=th["accent"] + (38,))
    for i in range(40):
        if y > ch - fs:
            break
        color = th["fg"] if i % 4 else th["dim"]
        draw_text(d, (x, y), PHRASE, fs, color)
        y += lh
    # a blinking block cursor is baked in; the frame is static on purpose
    d.rectangle((x, ch - int(fs * 1.6), x + fs, ch - int(fs * 0.5)),
                fill=th["ok"] + (200,))
    return img


def content_yes(cw, ch, spec, th, s):
    dw, dh = cw / s, ch / s
    fs = max(7, int(clamp(min(dw / 40, dh / 26), 7, 22) * s))
    lh = int(fs * 1.42)
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = int(12 * s)
    y = int(fs * 1.2)
    draw_rich(d, (x, y), [("$ ", th["dim"]),
                          ("yes ", th["accent"]),
                          ("\"" + PHRASE + "\"", th["fg"])], fs, True)
    y += lh
    for i in range(int(ch / lh) + 4):
        draw_text(d, (x, y), PHRASE, fs, th["fg"] if i % 5 else th["dim"])
        y += lh
    return img


def content_htop(cw, ch, spec, th, s):
    dw, dh = cw / s, ch / s
    fs = max(6, int(clamp(min(dw / 46, dh / 26), 6, 17) * s))
    lh = int(fs * 1.5)
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = int(8 * s)
    y = int(fs * 1.3)
    bar = int(dw / 13)
    draw_rich(d, (x, y), [("CPU", th["accent"]),
                          ("[" + "|" * bar + "]", th["warn"]),
                          (" 99.9%", th["warn"]),
                          ("  MEM", th["accent"]),
                          ("[" + "|" * int(bar * 0.82) + "]", th["gold"]),
                          (" 82%", th["gold"])], fs, True)
    y += lh
    draw_text(d, (x, y), "Tasks: 137, 1024 thr; 1 running", fs, th["dim"])
    y += lh
    draw_text(d, (x, y), "  PID USER      CPU%  COMMAND", fs, th["dim"], True)
    y += lh
    rows = [(1337 + i, 99.9 - i * 0.4) for i in range(14)]
    for pid, cpu in rows:
        if y > ch - fs:
            break
        draw_text(d, (x, y), "%5d elyms  %5.1f  " % (pid, cpu), fs, th["fg"])
        draw_text(d, (x + text_width("%5d elyms  %5.1f  " % (pid, cpu), fs),
                      y), PHRASE, fs, th["warn"] if cpu > 95 else th["fg"])
        y += lh
    return img


def content_ps(cw, ch, spec, th, s):
    dw, dh = cw / s, ch / s
    fs = max(6, int(clamp(min(dw / 48, dh / 28), 6, 16) * s))
    lh = int(fs * 1.5)
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = int(8 * s)
    y = int(fs * 1.3)
    draw_rich(d, (x, y), [("$ ", th["dim"]),
                          ("ps aux | grep -i ", th["accent"]),
                          ("她", th["gold"])], fs, True)
    y += lh
    draw_text(d, (x, y), "USER   PID  %CPU  TIME  COMMAND", fs, th["dim"])
    y += lh
    for i in range(18):
        if y > ch - fs:
            break
        draw_text(d, (x, y), "elyms %5d  99.9  0:42  " % (1337 + i), fs,
                  th["fg"])
        draw_text(d, (x + text_width("elyms %5d  99.9  0:42  " % (1337 + i),
                                     fs), y), PHRASE, fs, th["warn"])
        y += lh
    return img


def content_log(cw, ch, spec, th, s):
    dw, dh = cw / s, ch / s
    fs = max(6, int(clamp(min(dw / 44, dh / 24), 6, 17) * s))
    lh = int(fs * 1.5)
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = int(8 * s)
    y = int(fs * 1.3)
    rows = [
        ("41.610", "WARN", "gaze      unauthorized target: nanally", "warn"),
        ("41.612", "INFO", "elyms     countermeasure.spawn()", "fg"),
        ("41.614", "WARN", "gaze      unauthorized target: nanally", "warn"),
        ("41.616", "INFO", "elyms     countermeasure.spawn()", "fg"),
        ("41.618", "WARN", "gaze      unauthorized target: nanally", "warn"),
        ("41.620", "INFO", "elyms     deny(\"你不许看她！\")", "gold"),
    ]
    for i in range(40):
        if y > ch - fs:
            break
        ts, level, msg, color = rows[i % len(rows)]
        draw_text(d, (x, y), "[" + ts + "] ", fs, th["dim"])
        draw_text(d, (x + text_width("[" + ts + "] ", fs), y), level + " ",
                  fs, th["warn"] if level == "WARN" else th["ok"], True)
        draw_text(d, (x + text_width("[" + ts + "] " + level + " ", fs), y),
                  msg, fs, th[color])
        y += lh
    return img


def content_matrix(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(12 * s))
    step_x = max(7, int(13 * s))
    step_y = max(8, int(16 * s))
    rng = random.Random(4104)
    alphabet = "01アイウエオ你不许看她！█▓▒░"
    cols = int(cw / step_x) + 1
    rows = int(ch / step_y) + 1
    for cx in range(cols):
        head = rng.randint(-rows, rows)
        for cy in range(rows):
            if cy < head:
                continue
            age = cy - head
            if age > 12:
                continue
            ch_ = rng.choice(alphabet)
            alpha = int(240 * (1.0 - age / 14.0))
            color = th["accent"] + (max(30, alpha),) if age < 2 \
                else th["fg"] + (max(20, alpha // 2),)
            draw_text(d, (cx * step_x, cy * step_y + fs), ch_, fs, color)
    return img


def content_block(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cell = max(5, int(13 * s))
    cols = max(8, cw // cell)
    rows = max(4, ch // cell)
    grid = Image.new("L", (cols * 4, rows * 4), 0)
    gd = ImageDraw.Draw(grid)
    fs = int(min(grid.width / (len(PHRASE) * 0.98), grid.height * 0.74))
    ft = font(fs, True, True)
    bbox = gd.textbbox((0, 0), PHRASE, font=ft)
    tw, thh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    gd.text(((grid.width - tw) / 2 - bbox[0],
             (grid.height - thh) / 2 - bbox[1]), PHRASE, font=ft, fill=255)
    small = grid.resize((cols, rows), Image.LANCZOS)
    pixels = small.load()
    mono = font(max(5, int(cell * 0.92)))
    for y in range(rows):
        for x in range(cols):
            v = pixels[x, y]
            if v < 90:
                continue
            char = "█" if v > 190 else ("▓" if v > 140 else "▒")
            d.text((x * cell, y * cell + cell), char, font=mono,
                   fill=(th["accent"] if v > 190 else th["fg"]) +
                   (min(255, 130 + v),), anchor="ls")
    return img


def content_big(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dw, dh = cw / s, ch / s
    lines = 2 if dh < 280 else 3
    fs = max(10, int(min(dw / (len(PHRASE) * 1.02), dh / (lines * 1.28)) * s))
    total = lines * fs * 1.24
    y = (ch - total) / 2 + fs
    for i in range(lines):
        w = text_width(PHRASE, fs, True)
        color = th["warn"] if i % 2 else th["accent"]
        draw_text(d, ((cw - w) / 2, y), PHRASE, fs, color, True)
        y += fs * 1.24
    return img


def content_suspect(cw, ch, spec, th, s, face):
    src = ImageOps.fit(face, (cw, ch), Image.LANCZOS).convert("RGBA")
    grade = Image.new("RGBA", (cw, ch), (70, 10, 24, 70))
    src.alpha_composite(grade)
    d = ImageDraw.Draw(src)
    for y in range(0, ch, max(2, int(4 * s))):
        d.line((0, y, cw, y), fill=(0, 0, 0, 46))
    pad = int(8 * s)
    d.rectangle((pad, pad, cw - pad, int(30 * s)), fill=th["warn"] + (225,))
    draw_text(d, (pad + int(8 * s), int(23 * s)), "SUSPECT #1 // NANALLY",
              max(7, int(11 * s)), (20, 6, 10, 255), True)
    cx, cy = cw // 2, ch // 2
    size = int(min(cw, ch) * 0.30)
    d.line((cx - size, cy, cx + size, cy), fill=th["warn"] + (210,),
           width=max(1, int(2 * s)))
    d.line((cx, cy - size, cx, cy + size), fill=th["warn"] + (210,),
           width=max(1, int(2 * s)))
    d.ellipse((cx - size, cy - size, cx + size, cy + size),
              outline=th["warn"] + (190,), width=max(1, int(2 * s)))
    draw_text(d, (pad + int(8 * s), ch - int(14 * s)),
              "WALLPAPER // GAZE LOGGED", max(6, int(10 * s)),
              th["fg"] + (220,), True)
    d.rectangle((0, 0, cw - 1, ch - 1), outline=th["warn"] + (240,),
                width=max(1, int(2 * s)))
    return src


def content_redacted(cw, ch, spec, th, s, face):
    src = ImageOps.fit(face, (cw, ch), Image.LANCZOS).convert("RGBA")
    src = ImageOps.grayscale(src).convert("RGBA")
    d = ImageDraw.Draw(src)
    for i in range(9):
        y = int((i + 0.4) * ch / 9)
        h = max(3, int(ch * 0.035))
        d.rectangle((0, y, cw, y + h), fill=(8, 8, 10, 235))
    d.rectangle((0, 0, cw, int(28 * s)), fill=(8, 8, 10, 225))
    draw_text(d, (int(8 * s), int(21 * s)), "REDACTED // 你不许看",
              max(6, int(10 * s)), th["warn"], True)
    d.rectangle((0, 0, cw - 1, ch - 1), outline=th["warn"] + (220,),
                width=max(1, int(2 * s)))
    return src


def content_dialog(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(7, int(clamp(min(cw / s / 32, ch / s / 18), 8, 18) * s))
    lh = int(fs * 1.8)
    box = (int(6 * s), int(6 * s), cw - int(6 * s), ch - int(6 * s))
    d.rectangle(box, outline=th["accent"] + (240,), width=max(1, int(2 * s)))
    d.rectangle((box[0], box[1], box[2], box[1] + int(24 * s)),
                fill=th["accent"] + (220,))
    draw_text(d, (box[0] + int(8 * s), box[1] + int(17 * s)),
              "ELYMS CONTROL", max(6, int(10 * s)), th["bg"], True)
    y = box[1] + int(24 * s) + fs
    x = box[0] + int(14 * s)
    for line, color in [("检测到未授权注视。", th["fg"]),
                        ("目标：桌面壁纸 / nanally.png", th["warn"]),
                        ("处置：", th["dim"])]:
        draw_text(d, (x, y), line, fs, color)
        y += lh
    y += int(4 * s)
    buttons = [(" [ 否 ] ", th["ok"]), (" [ 绝对否 ] ", th["warn"])]
    for label, color in buttons:
        d.rectangle((x, y - fs, x + text_width(label, fs) + int(6 * s),
                     y + int(fs * 0.5)), fill=th["bg"] + (255,),
                    outline=color + (230,), width=max(1, int(2 * s)))
        draw_text(d, (x + int(3 * s), y), label, fs, color, True)
        y += int(fs * 1.9)
    draw_text(d, (x, ch - int(12 * s)), "ESC 不是选项", max(6, int(9 * s)),
              th["dim"])
    return img


def content_progress(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(clamp(min(cw / s / 38, ch / s / 20), 7, 15) * s))
    lh = int(fs * 2.4)
    x = int(10 * s)
    y = int(fs * 1.6)
    rows = [("正在关闭她的窗口…", 0.99, th["warn"]),
            ("正在删除壁纸…", 0.61, th["gold"]),
            ("正在申请独占视线…", 0.33, th["accent"]),
            ("正在复制终端…", 1.00, th["ok"])]
    for label, frac, color in rows:
        draw_text(d, (x, y), label, fs, th["fg"])
        y += int(fs * 1.3)
        bar_w = cw - int(20 * s)
        d.rectangle((x, y - fs, x + bar_w, y + int(fs * 0.2)),
                    outline=th["dim"] + (180,))
        d.rectangle((x + 1, y - fs + 1,
                     x + 1 + int((bar_w - 2) * frac), y + int(fs * 0.2) - 1),
                    fill=color + (220,))
        draw_text(d, (x, y + int(fs * 1.1)), "%3d%%" % int(frac * 100), fs,
                  color, True)
        y += lh
        if y > ch - fs:
            break
    return img


def content_count(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(clamp(min(cw / s / 46, ch / s / 24), 7, 16) * s))
    lh = int(fs * 1.7)
    x = int(10 * s)
    y = int(fs * 1.4)
    rows = [
        [("$ ", th["dim"]), ("echo ", th["accent"]),
         ("\"你不许看她！\"", th["fg"]), (" | wc -l", th["accent"])],
        [("1", th["fg"])],
        [("$ ", th["dim"]), ("while true; do echo ", th["accent"]),
         ("\"你不许看她！\"", th["fg"]), ("; done | wc -l", th["accent"])],
        [("18446744073709551615", th["warn"])],
        [("$ ", th["dim"]), ("echo $?", th["accent"])],
        [("137", th["gold"])],
        [("$ ", th["dim"]), ("pkill -f nanally", th["warn"])],
        [("pkill: 你不许看她！", th["fg"])],
    ]
    for i in range(4):
        for row in rows:
            draw_rich(d, (x, y), row, fs)
            y += lh
            if y > ch - fs:
                return img
    return img


def content_fork(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(clamp(min(cw / s / 40, ch / s / 22), 7, 16) * s))
    lh = int(fs * 1.55)
    x = int(10 * s)
    y = int(fs * 1.35)
    draw_rich(d, (x, y), [("elyms@nanally", th["accent"]),
                          (" ~ ", th["dim"]), ("❯ ", th["ok"]),
                          (":(){ :|:& };:", th["warn"])], fs, True)
    y += lh
    for i in range(40):
        if y > ch - fs:
            break
        if i < 6:
            draw_text(d, (x, y), "[%d] %d" % (i + 1, 1337 + i), fs,
                      th["dim"])
        else:
            draw_text(d, (x, y), PHRASE, fs,
                      th["fg"] if i % 3 else th["warn"])
        y += lh
    return img


def content_ssh(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(clamp(min(cw / s / 44, ch / s / 24), 7, 16) * s))
    lh = int(fs * 1.7)
    x = int(10 * s)
    y = int(fs * 1.4)
    rows = [
        ([("$ ", th["dim"]), ("ssh nanally@localhost", th["fg"])], False),
        ([("Warning: gaze access denied", th["warn"])], True),
        ([("Last login: never", th["dim"])], False),
        ([("elyms@nanally ~ ", th["accent"]), ("❯ ", th["ok"]),
          (PHRASE, th["fg"])], False),
        ([("Connection to localhost closed.", th["dim"])], False),
    ]
    for i in range(5):
        for row, bold in rows:
            draw_rich(d, (x, y), row, fs, bold)
            y += lh
            if y > ch - fs:
                return img
    return img


def content_code(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(clamp(min(cw / s / 44, ch / s / 24), 7, 18) * s))
    lh = int(fs * 1.75)
    x = int(12 * s)
    y = int(fs * 1.5)
    rows = [
        [("while", th["warn"]), (" (gaze) {", th["fg"])],
        [("    deny", th["accent"]), ("(\"", th["fg"]),
         (PHRASE, th["gold"]), ("\");", th["fg"])],
        [("    spawn", th["accent"]), ("(\"terminal\");", th["fg"])],
        [("}", th["fg"])],
        [("// TODO: 让她看不见", th["dim"])],
    ]
    for i in range(5):
        for row in rows:
            draw_rich(d, (x, y), row, fs)
            y += lh
            if y > ch - fs:
                return img
    return img


def content_ls(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(6, int(clamp(min(cw / s / 40, ch / s / 22), 7, 16) * s))
    lh = int(fs * 1.6)
    x = int(10 * s)
    y = int(fs * 1.4)
    rows = [
        [("$ ", th["dim"]), ("ls -la ~/Pictures", th["fg"])],
        [("drwxr-xr-x  elyms  .", th["dim"])],
        [("-rw-r--r--  elyms  nanally.png", th["warn"])],
        [("-rw-r--r--  elyms  us.png", th["dim"])],
        [("$ ", th["dim"]), ("rm -rf ~/Pictures/nanally.png", th["warn"])],
        [("rm: cannot remove: 你不许看她！", th["fg"])],
        [("$ ", th["dim"]), ("chmod 000 nanally.png", th["accent"])],
    ]
    for i in range(4):
        for row in rows:
            draw_rich(d, (x, y), row, fs)
            y += lh
            if y > ch - fs:
                return img
    return img


def content_tiny(cw, ch, spec, th, s):
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fs = max(5, int(8 * s))
    lh = max(6, int(fs * 1.35))
    y = lh
    i = 0
    while y < ch:
        draw_text(d, (int(3 * s), y), PHRASE, fs,
                  th["fg"] if i % 4 else th["dim"])
        y += lh
        i += 1
    return img


def content_blank(cw, ch, spec, th, s):
    return Image.new("RGBA", (cw, ch), (0, 0, 0, 0))


CONTENT = {
    "blank": content_blank,
    "prompt": content_prompt,
    "yes": content_yes,
    "htop": content_htop,
    "ps": content_ps,
    "log": content_log,
    "matrix": content_matrix,
    "block": content_block,
    "big": content_big,
    "dialog": content_dialog,
    "progress": content_progress,
    "count": content_count,
    "fork": content_fork,
    "ssh": content_ssh,
    "code": content_code,
    "ls": content_ls,
    "tiny": content_tiny,
    "suspect": content_suspect,
    "redacted": content_redacted,
}


class Term:
    def __init__(self, spec, stage):
        self.spec = spec
        self.stage = stage
        self.s = stage.s
        x0, y0, x1, y1 = [v * self.s for v in spec.rect]
        self.x0, self.y0 = int(x0), int(y0)
        self.w = max(60, int(x1 - x0))
        self.h = max(40, int(y1 - y0))
        self.title_h = max(15, int(26 * self.s))
        self.radius = max(5, int(10 * self.s))
        self.pad = max(10, int(22 * self.s))
        self.th = THEMES[spec.theme]
        self.content_h = self.h - self.title_h
        self.strip = None
        self.core = self._build_core()
        self.chrome = self.core if spec.kind == "char" else None
        self.shadow = self._build_shadow()
        self.img = self._compose(self.core)

    def _build_core(self):
        spec, th = self.spec, self.th
        core = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(core)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1),
                            radius=self.radius, fill=th["bg"] + (246,),
                            outline=th["border"] + (255,),
                            width=max(1, int(self.s)))
        d.rounded_rectangle((0, 0, self.w - 1, self.title_h * 2),
                            radius=self.radius, fill=th["title"] + (250,))
        d.rectangle((0, self.title_h, self.w - 1, self.title_h * 2),
                    fill=th["title"] + (250,))
        dot = max(2, int(3.2 * self.s))
        for i, color in enumerate((th["warn"], th["gold"], th["ok"])):
            cx = int(12 * self.s + i * 12 * self.s)
            cy = self.title_h // 2
            d.ellipse((cx - dot, cy - dot, cx + dot, cy + dot),
                      fill=color + (230,))
        title_px = max(7, int(10 * self.s))
        max_title = self.w - int(66 * self.s)
        title = spec.title
        while title and text_width(title, title_px, True) > max_title:
            title = title[:-1]
        draw_text(d, (int(50 * self.s), self.title_h * 0.76), title,
                  title_px, th["dim"], True)
        if self.w > 260:
            draw_text(d, (self.w - int(56 * self.s), self.title_h * 0.76),
                      "●", max(6, int(8 * self.s)), th["ok"])

        if spec.kind == "char":
            pass
        elif spec.scroll:
            self.strip = content_yes(self.w, self.content_h * 3, spec, th,
                                     self.s)
        else:
            func = CONTENT[spec.kind]
            if spec.kind in ("suspect", "redacted"):
                content = func(self.w, self.content_h, spec, th, self.s,
                               self.stage.face)
            else:
                content = func(self.w, self.content_h, spec, th, self.s)
            core.alpha_composite(content, (0, self.title_h))
            if spec.scan:
                sd = ImageDraw.Draw(core)
                step = max(2, int(4 * self.s))
                for y in range(self.title_h, self.h, step):
                    sd.line((0, y, self.w, y), fill=(0, 0, 0, 42))
            if spec.pixel > 1:
                small = core.resize((max(1, self.w // spec.pixel),
                                     max(1, self.h // spec.pixel)),
                                    Image.BILINEAR)
                core = small.resize((self.w, self.h), Image.NEAREST)
        d = ImageDraw.Draw(core)
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1),
                            radius=self.radius, outline=th["border"] + (255,),
                            width=max(1, int(self.s)))
        return core

    def _build_shadow(self):
        canvas = Image.new("RGBA", (self.w + 2 * self.pad,
                                    self.h + 2 * self.pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.rounded_rectangle((self.pad, self.pad + int(4 * self.s),
                             self.pad + self.w, self.pad + self.h +
                             int(4 * self.s)),
                            radius=self.radius,
                            fill=(0, 0, 0, int(150 * self.spec.alpha)))
        sh = sh.filter(ImageFilter.GaussianBlur(9 * self.s))
        canvas.alpha_composite(sh)
        return canvas

    def _compose(self, core):
        canvas = self.shadow.copy()
        canvas.alpha_composite(core, (self.pad, self.pad))
        return canvas

    def image(self, t):
        if self.spec.kind == "char":
            core = self.chrome.copy()
            content = self.stage.char_crop(self.spec, t, self.w,
                                           self.content_h)
            core.alpha_composite(content.convert("RGBA"), (0, self.title_h))
            return self._compose(core)
        if self.strip is None:
            return self.img
        core = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(core)
        th = self.th
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1),
                            radius=self.radius, fill=th["bg"] + (246,),
                            outline=th["border"] + (255,),
                            width=max(1, int(self.s)))
        d.rounded_rectangle((0, 0, self.w - 1, self.title_h * 2),
                            radius=self.radius, fill=th["title"] + (250,))
        d.rectangle((0, self.title_h, self.w - 1, self.title_h * 2),
                    fill=th["title"] + (250,))
        dot = max(2, int(3.2 * self.s))
        for i, color in enumerate((th["warn"], th["gold"], th["ok"])):
            cx = int(12 * self.s + i * 12 * self.s)
            cy = self.title_h // 2
            d.ellipse((cx - dot, cy - dot, cx + dot, cy + dot),
                      fill=color + (230,))
        draw_text(d, (int(50 * self.s), self.title_h * 0.76),
                  self.spec.title, max(7, int(10 * self.s)), th["dim"], True)
        max_off = max(1, self.strip.height - self.content_h)
        off = int((t * 46 * self.s) % max_off)
        core.alpha_composite(
            self.strip.crop((0, off, self.w, off + self.content_h)),
            (0, self.title_h))
        d.rounded_rectangle((0, 0, self.w - 1, self.h - 1),
                            radius=self.radius, outline=th["border"] + (255,),
                            width=max(1, int(self.s)))
        return self._compose(core)

    def _alpha(self, img, factor):
        if factor >= 0.999:
            return img
        out = img.copy()
        out.putalpha(out.getchannel("A").point(
            lambda v: int(v * factor)))
        return out

    def _draw_face(self, base, t, img):
        p1 = smooth((t - self.spec.birth) / 0.85)
        p2 = smooth((t - self.spec.face_final_t) /
                    self.spec.face_final_dur)
        r1 = lerp_rect(FACE_BIRTH, FACE_PREVIEW, p1)
        r = lerp_rect(r1, self.spec.rect, p2)
        rw = max(40, int((r[2] - r[0]) * self.s))
        rh = max(20, int((r[3] - r[1]) * self.s))
        core = img.crop((self.pad, self.pad, self.pad + self.w,
                         self.pad + self.h))
        core = core.resize((rw, rh), Image.BILINEAR)
        alpha = self.spec.alpha * smooth(p1 * 1.35)
        core = self._alpha(core, alpha)
        cx = (r[0] + r[2]) / 2 * self.s
        cy = (r[1] + r[3]) / 2 * self.s
        base.alpha_composite(core, (int(cx - rw / 2), int(cy - rh / 2)))

    def _draw_snap(self, base, t, img):
        spec = self.spec
        p = clamp((t - spec.birth) / max(0.05, spec.snap - spec.birth))
        e = ease_out_back(p)
        dx, dy, rot0, sc0 = spec.start or (0.0, 0.0, 0.0, 1.0)
        cx = self.x0 + self.w / 2
        cy = self.y0 + self.h / 2
        cx += dx * (1.0 - e)
        cy += dy * (1.0 - e)
        if p < 0.995:
            seed = sum(map(ord, spec.name))
            cx += math.sin(t * 41 + seed) * 4 * (1 - p)
            cy += math.cos(t * 37 + seed) * 4 * (1 - p)
        sc = sc0 + (1.0 - sc0) * e
        rot = rot0 * (1.0 - e)
        if sc != 1.0:
            nw = max(1, int(img.width * sc))
            nh = max(1, int(img.height * sc))
            img = img.resize((nw, nh), Image.BILINEAR)
            x = int(cx - nw / 2)
            y = int(cy - nh / 2)
        else:
            x = int(cx - img.width / 2)
            y = int(cy - img.height / 2)
        if abs(rot) > 0.01:
            img = img.rotate(-rot, resample=Image.BICUBIC, expand=True)
            x = int(cx - img.width / 2)
            y = int(cy - img.height / 2)
        alpha = spec.alpha * smooth(min(1.0, p * 2.6))
        img = self._alpha(img, alpha)
        base.alpha_composite(img, (x, y))

    def draw(self, base, t):
        spec = self.spec
        if t < spec.birth:
            return
        dur = 0.85 if spec.motion == "morph" else 0.24
        p = clamp((t - spec.birth) / dur)
        e = ease_out(p)
        img = self.image(t)

        if spec.motion == "face":
            return self._draw_face(base, t, img)

        if spec.motion == "snap":
            return self._draw_snap(base, t, img)

        alpha = spec.alpha * smooth(min(1.0, p * 1.6))

        if spec.motion == "morph":
            # the first shell unfolds out of the warning rectangle
            r = lerp_rect(WARN_RECT, spec.rect, smooth(p))
            rw = max(30, int((r[2] - r[0]) * self.s))
            rh = max(18, int((r[3] - r[1]) * self.s))
            core = self.core.resize((rw, rh), Image.BILINEAR)
            core = self._alpha(core, alpha)
            cx = (r[0] + r[2]) / 2 * self.s
            cy = (r[1] + r[3]) / 2 * self.s
            base.alpha_composite(core, (int(cx - rw / 2), int(cy - rh / 2)))
            return

        sc = 1.0
        dx = dy = 0.0
        if spec.motion == "pop":
            sc = 0.90 + 0.10 * e + 0.015 * math.sin(math.pi * p)
        elif spec.motion == "zoom":
            sc = 0.55 + 0.45 * e
        elif spec.motion == "slide_l":
            dx = -(1.0 - e) * 150 * self.s
        elif spec.motion == "slide_t":
            dy = -(1.0 - e) * 190 * self.s
        elif spec.motion == "drop":
            dy = -(1.0 - e) * 260 * self.s
        elif spec.motion == "fade":
            sc = 1.0

        if sc != 1.0:
            nw, nh = max(1, int(img.width * sc)), max(1, int(img.height * sc))
            img = img.resize((nw, nh), Image.BILINEAR)
            cx = self.x0 + self.w / 2 + dx
            cy = self.y0 + self.h / 2 + dy
            x, y = int(cx - nw / 2), int(cy - nh / 2)
        else:
            x = int(self.x0 - self.pad + dx)
            y = int(self.y0 - self.pad + dy)

        if spec.rot:
            img = img.rotate(-spec.rot, resample=Image.BICUBIC, expand=True)
            cx = self.x0 + self.w / 2 + dx
            cy = self.y0 + self.h / 2 + dy
            x, y = int(cx - img.width / 2), int(cy - img.height / 2)

        img = self._alpha(img, alpha)
        base.alpha_composite(img, (x, y))


# ----------------------------------------------------------------- specs


def build_specs():
    specs = [
        Spec("first", 0.98, (520, 300, 1400, 820), 100, "mocha", "prompt",
             "elyms@nanally: ~", motion="morph", alpha=0.97),
        Spec("ps", 2.55, (1240, 100, 1760, 420), 60, "gruvbox", "ps",
             "ps aux | grep 她", motion="slide_l"),
        Spec("dialog", 3.05, (100, 620, 620, 930), 65, "latte", "dialog",
             "ELYMS CONTROL"),
        Spec("matrix", 3.30, (700, 70, 1120, 300), 70, "phosphor", "matrix",
             "cmatrix", motion="slide_t", scan=True),
        # large, low-z beds: they read as the flood behind everything
        Spec("bed1", 3.62, (-40, -30, 900, 700), 5, "macchiato", "big",
             "elyms.exe", alpha=0.62, motion="fade"),
        Spec("bed2", 5.40, (980, 400, 1960, 1120), 6, "dracula", "big",
             "elyms.exe", alpha=0.58, motion="fade"),
        Spec("bed3", 7.80, (220, 420, 1320, 1120), 7, "tokyo", "big",
             "elyms.exe", alpha=0.55, motion="fade"),
        # key readable windows
        Spec("htop", 4.10, (60, 120, 480, 400), 55, "nord", "htop",
             "htop", alpha=0.95),
        Spec("big_l", 4.50, (250, 340, 740, 660), 80, "solarized", "big",
             "你不许看她！", rot=-4.0, alpha=0.93),
        Spec("log_r", 4.85, (1270, 460, 1710, 780), 85, "red", "log",
             "diagnostic", scan=True, alpha=0.94),
        Spec("yes", 5.10, (740, 730, 1240, 1010), 75, "amber", "yes",
             "watch -n 0.1", scroll=True, alpha=0.93),
        Spec("suspect", 5.35, (960, 150, 1610, 560), 115, "mono", "suspect",
             "SUSPECT #1 — nanally.png", alpha=0.97),
        Spec("code", 5.70, (420, 690, 780, 940), 88, "frappe", "code",
             "no_gaze.c", rot=3.0, alpha=0.94),
        Spec("count", 6.00, (1450, 90, 1860, 360), 90, "mono", "count",
             "wc -l", alpha=0.92),
        Spec("ssh", 6.35, (120, 430, 470, 650), 92, "mocha", "ssh",
             "ssh nanally", alpha=0.93),
        Spec("ls", 6.75, (900, 300, 1280, 560), 96, "latte", "ls",
             "~/Pictures", alpha=0.95),
        Spec("redacted", 7.10, (1120, 780, 1520, 1030), 97, "mono", "redacted",
             "REDACTED", alpha=0.93),
        Spec("progress", 7.55, (350, 60, 760, 300), 98, "gruvbox", "progress",
             "countermeasure", alpha=0.94),
        Spec("block", 8.00, (520, 480, 1000, 760), 99, "phosphor", "block",
             "echo 你不许看她！", alpha=0.95),
        Spec("tiny", 8.55, (1560, 560, 1770, 720), 120, "amber", "tiny",
             "tail -f", alpha=0.88),
    ]

    # accelerating flood through seg 2
    anchors = [
        (40, 40, 760, 430), (1160, 40, 1880, 430),
        (40, 600, 620, 1040), (1300, 560, 1880, 1040),
        (660, 40, 1260, 320), (700, 760, 1280, 1040),
        (260, 260, 860, 700), (1060, 260, 1660, 700),
        (600, 340, 1320, 760),
    ]
    kinds = ["htop", "log", "yes", "code", "count", "redacted",
             "progress", "ssh", "tiny", "fork", "ls", "big", "block",
             "ps", "dialog", "matrix"]
    themes = ["mocha", "gruvbox", "nord", "tokyo", "dracula", "solarized",
              "phosphor", "amber", "frappe", "macchiato", "latte", "mono"]
    rng = random.Random(20261120)

    birth = 3.72
    gap = 0.55
    index = 0
    while birth < 10.95:
        ax0, ay0, ax1, ay1 = anchors[index % len(anchors)]
        w = rng.randint(320, 700)
        h = rng.randint(210, 430)
        x = rng.randint(ax0, max(ax0, ax1 - w))
        y = rng.randint(ay0, max(ay0, ay1 - h))
        if rng.random() < 0.18:
            x -= rng.randint(40, 160)
        if rng.random() < 0.18:
            y -= rng.randint(30, 120)
        kind = kinds[index % len(kinds)]
        spec = Spec("fill%02d" % index, birth, (x, y, x + w, y + h),
                    18 + (index * 7) % 70,
                    themes[(index * 5 + 3) % len(themes)], kind,
                    rng.choice(["elyms.exe", "bash", "elyms@nanally: ~",
                                "grep -r 她 /", "elyms.exe --spawn",
                                "top", "zsh"]),
                    motion=rng.choice(["pop", "pop", "slide_l", "slide_t",
                                       "zoom", "drop"]),
                    alpha=rng.uniform(0.86, 0.96),
                    rot=rng.choice([0, 0, 0, rng.uniform(-6, 6)]),
                    scan=rng.random() < 0.22,
                    pixel=1 if rng.random() > 0.15 else 2,
                    scroll=(kind == "yes"))
        specs.append(spec)
        index += 1
        birth += gap
        gap = max(0.16, gap * 0.94)

    # seg 3: more windows, bigger, tighter
    for i, (birth_t, anchor, theme, kind) in enumerate([
            (11.10, 0, "red", "block"),
            (11.42, 1, "macchiato", "fork"),
            (11.72, 2, "latte", "big"),
            (12.02, 3, "phosphor", "progress"),
            (12.30, 4, "gruvbox", "yes"),
            (12.58, 5, "nord", "log"),
            (12.86, 6, "dracula", "count"),
            (13.14, 7, "amber", "ssh"),
    ]):
        ax0, ay0, ax1, ay1 = anchors[anchor]
        w = rng.randint(430, 820)
        h = rng.randint(260, 480)
        x = rng.randint(ax0, max(ax0, ax1 - w))
        y = rng.randint(ay0, max(ay0, ay1 - h))
        specs.append(Spec("seg3_%d" % i, birth_t, (x, y, x + w, y + h),
                          124 + i,
                          theme, kind, "elyms.exe", motion="zoom",
                          alpha=rng.uniform(0.90, 0.97),
                          rot=rng.choice([0, rng.uniform(-5, 5)]),
                          scan=rng.random() < 0.3,
                          scroll=(kind == "yes")))

    # the fork-bomb cascade: identical children spawning on top of the pile
    for i in range(4):
        x, y = 1460 + i * 22, 690 + i * 18
        specs.append(Spec("spawn%d" % i, 6.55 + i * 0.13,
                          (x, y, x + 300, y + 220), 121 + i, "mocha",
                          "fork", "elyms.exe --spawn", motion="pop",
                          alpha=0.96, rot=rng.uniform(-3, 3)))

    # the final shout, bottom band
    specs.append(Spec("giant", 12.15, (140, 760, 1780, 1040), 150, "red",
                      "big", "你不许看她！", motion="zoom", alpha=0.95))

    return specs


class Stage:
    def __init__(self, width, specs=None):
        self.W = int(width)
        self.H = int(round(DESIGN_H * width / DESIGN_W))
        self.s = self.W / DESIGN_W
        red = Image.open(RED_TAIL).convert("RGB")
        self.bg_red = red.resize((self.W, self.H), Image.LANCZOS)
        wp = Image.open(WALLPAPER).convert("RGB")
        wp = ImageOps.fit(wp, (DESIGN_W, DESIGN_H), Image.LANCZOS)
        wp = ImageEnhance.Brightness(wp).enhance(0.84)
        wp = ImageEnhance.Color(wp).enhance(1.04)
        self.bg_clean = wp.resize((self.W, self.H), Image.LANCZOS)
        face = wp.crop((790, 70, 1420, 610))
        self.face = face
        self.scan = self._scan_overlay()
        self.vignette = self._vignette()
        self.specs = specs if specs is not None else build_specs()
        self.terms = [Term(spec, self) for spec in self.specs]
        self.terms.sort(key=lambda term: (term.spec.z, term.spec.birth))

    def _scan_overlay(self):
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        step = max(2, int(4 * self.s))
        for y in range(0, self.H, step):
            d.line((0, y, self.W, y), fill=(0, 0, 0, 20))
        return layer

    def _vignette(self):
        yy, xx = np.mgrid[0:self.H, 0:self.W]
        nx = (xx - self.W / 2) / (self.W / 2)
        ny = (yy - self.H / 2) / (self.H / 2)
        v = 1.0 - 0.30 * np.clip((nx ** 2 + ny ** 2) ** 0.9, 0, 1)
        arr = np.repeat((v * 255).astype(np.uint8)[:, :, None], 3, axis=2)
        return Image.fromarray(arr, "RGB")

    def _cursor(self, base, t):
        if not (0.50 <= t <= 1.45):
            return
        p = smooth((t - 0.50) / 0.42)
        sx, sy = 1150, 780
        tx, ty = 1640, 545
        x = lerp(sx, tx, p) * self.s
        y = lerp(sy, ty, p) * self.s
        if t > 0.96:
            age = (t - 0.96) / 0.34
            if age < 1.0:
                r = int((5 + 42 * age) * self.s)
                layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
                ld = ImageDraw.Draw(layer)
                ld.ellipse((x - r, y - r, x + r, y + r),
                           outline=(255, 245, 245, int(200 * (1 - age))),
                           width=max(1, int(2 * self.s)))
                base.alpha_composite(layer)
        scale = 1.25 * self.s
        pts = [(0, 0), (0, 24), (6, 18), (10, 28), (15, 26), (11, 16),
               (19, 16)]
        poly = [(x + px * scale, y + py * scale) for px, py in pts]
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.polygon([(px + 4 * self.s, py + 5 * self.s) for px, py in poly],
                   fill=(0, 0, 0, 110))
        ld.polygon(poly, fill=(245, 245, 250, 245),
                   outline=(15, 15, 22, 255), width=max(1, int(self.s)))
        base.alpha_composite(layer)

    def redp(self, t):
        return smooth((t - 0.95) / 1.15)

    def frame(self, t):
        redp = self.redp(t)
        base = Image.blend(self.bg_red, self.bg_clean, redp).convert("RGBA")
        if 0.95 <= t < 1.08:
            flash = math.sin(math.pi * (t - 0.95) / 0.13) * 0.16
            base = Image.blend(
                base.convert("RGB"),
                Image.new("RGB", base.size, (255, 245, 245)),
                flash).convert("RGBA")
        self._cursor(base, t)
        for term in self.terms:
            term.draw(base, t)
        base.alpha_composite(self.scan)
        out = ImageChops.multiply(base.convert("RGB"), self.vignette)
        return out


# ---------------------------------------------------------------- outputs


STILL_TIMES = [0.0, 0.95, 1.35, 2.20, 3.40, 4.80, 6.60, 8.40, 10.20,
               11.60, 12.80, 14.70]


def render_stills(width=1920):
    stage = Stage(width)
    dest = WORK / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    paths = []
    for t in STILL_TIMES:
        path = dest / ("stack-%05.2f.png" % t)
        stage.frame(t).save(path)
        paths.append(path)
        print(path)
    return paths


def render_contact(width=440, gap=12, cols=4):
    stills = WORK / "stills"
    paths = [stills / ("stack-%05.2f.png" % t) for t in STILL_TIMES]
    if not all(p.exists() for p in paths):
        raise SystemExit("run --stills first")
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = width, int(width * 9 / 16)
    label = 26
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (15, 15, 22))
    d = ImageDraw.Draw(sheet)
    ft = font(15)
    for i, (im, t) in enumerate(zip(thumbs, STILL_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 5), "t = %05.2f s" % t, font=ft,
               fill=(166, 173, 200))
    out = WORK / "contact-sheet.jpg"
    sheet.save(out, quality=90)
    print(out)


def render_gif(width=880, fps=12, colors=128):
    stage = Stage(1280)
    tmp = WORK / "_gif_frames"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(DURATION * fps)
    for i in range(count):
        t = i / fps
        im = stage.frame(t).resize((width, int(width * 9 / 16)),
                                   Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
        if i % 24 == 0:
            print("gif frame %d/%d" % (i, count), flush=True)
    out = WORK / "stack-preview.gif"
    cmd = ["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
           "-i", str(tmp / "f%04d.png"),
           "-vf", "split[a][b];[a]palettegen=max_colors=%d[p];"
                  "[b][p]paletteuse=dither=bayer:bayer_scale=3" % colors,
           "-loop", "0", str(out)]
    subprocess.run(cmd, check=True)
    print(out)


def render_video(width=1280, fps=24):
    stage = Stage(width)
    out = WORK / "stack-preview-720p.mp4"
    cmd = ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "%dx%d" % (stage.W, stage.H),
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = int(DURATION * fps)
    for i in range(frames):
        proc.stdin.write(stage.frame(i / fps).tobytes())
        if i % 48 == 0:
            print("video frame %d/%d" % (i, frames), flush=True)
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
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    if args.stills:
        render_stills()
    if args.contact:
        render_contact()
    if args.gif:
        render_gif()
    if args.video:
        render_video()


if __name__ == "__main__":
    main()
