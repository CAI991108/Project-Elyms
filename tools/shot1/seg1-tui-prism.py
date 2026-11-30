#!/usr/bin/env python3
"""Shared TUI library + historical A/C main.

The current shot1-seg1 decision is B — Wide Prism; seg1-tui-wide.py imports this
file for Screen/helpers/pane functions. The A/C main below is kept as history
and is not the default.

Shot 1 segment 1: Prism pipeline TUI variants A and C.

A (2x2): boot -> pipeline | contact wall | weights/runtime | framebuffer
C (2x2): pipeline | contact wall 6x3 | framebuffer | boot+weights merged

The character terminal, glass panes, gaps and overlay are owned by seg1.py;
this process only paints one pane. Variant B lives in seg1-tui-wide.py.
"""

import argparse
import math
import struct
import sys
import time
from pathlib import Path

from paths import WORK

ESC = "\x1b["
RESET = ESC + "0m"
# Catppuccin Mocha (https://catppuccin.com/palette/).
TEXT = "205;214;244"
SUBTEXT1 = "186;194;222"
SUBTEXT0 = "166;173;200"
OVERLAY2 = "147;153;178"
OVERLAY1 = "127;132;156"
OVERLAY0 = "108;112;134"
SURFACE2 = "88;91;112"
SURFACE1 = "69;71;90"
SURFACE0 = "49;50;68"
BASE = "30;30;46"
LAVENDER = "180;190;254"
BLUE = "137;180;250"
SAPPHIRE = "116;199;236"
SKY = "137;220;235"
TEAL = "148;226;213"
GREEN = "166;227;161"
YELLOW = "249;226;175"
PEACH = "250;179;135"
MAROON = "235;160;172"
RED = "243;139;168"
MAUVE = "203;166;247"
PINK = "245;194;231"
ROSEWATER = "245;224;220"

# Semantic aliases used by the panes.
WHITE = TEXT
DIM = SUBTEXT0
AMBER = YELLOW
CYAN = SKY
MAGENTA = MAUVE
BORDER = SURFACE2
STAGE_COLORS = (BLUE, SAPPHIRE, TEAL, GREEN, YELLOW, PEACH, MAUVE)

DURATION = 4.94
PROGRESS_END = 4.80
BOOT_END = 1.80
FRAMES = 148
STAGE_NAMES = ("bundle", "timeline", "replayer", "framebuffer", "ansi", "foot", "awake")
STAGE_START = (0.0, 0.5, 1.0, 1.5, 2.0, 2.8, 3.6)
THUMBS = WORK / "cache/seg1-thumbs.bin"


def fg(color):
    return ESC + "38;2;" + color + "m"


def cup(row, col):
    return ESC + "%d;%dH" % (row, col)


class Screen:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.out = sys.stdout
        self.out.write(ESC + "2J" + ESC + "?25l")
        self.out.flush()

    def write(self, text):
        self.out.write(text)
        self.out.flush()

    def at(self, row, col, text, color=None):
        if row < 1 or row > self.rows or col < 1:
            return
        room = self.cols - col + 1
        if room <= 0:
            return
        text = text[:room]
        prefix = cup(row, col)
        if color:
            prefix += fg(color)
        self.write(prefix + text + RESET)

    def box(self, title, color=BORDER):
        self.at(1, 1, "┌" + "─" * (self.cols - 2) + "┐", color)
        for row in range(2, self.rows):
            self.at(row, 1, "│", color)
            self.at(row, self.cols, "│", color)
        self.at(self.rows, 1, "└" + "─" * (self.cols - 2) + "┘", color)
        if title:
            self.at(1, 3, " " + title + " ", LAVENDER)

    def block_image(self, row, col, img, width, height, gain=1.0):
        """img: width*height RGB bytes; renders width x height/2 half-block cells."""
        cells = height // 2
        parts = []
        for cy in range(cells):
            parts.append(cup(row + cy, col))
            for x in range(width):
                top = (cy * 2 * width + x) * 3
                bottom = ((cy * 2 + 1) * width + x) * 3
                r, g, b = img[top], img[top + 1], img[top + 2]
                r2, g2, b2 = img[bottom], img[bottom + 1], img[bottom + 2]
                if gain != 1.0:
                    r = min(255, int(r * gain)); g = min(255, int(g * gain)); b = min(255, int(b * gain))
                    r2 = min(255, int(r2 * gain)); g2 = min(255, int(g2 * gain)); b2 = min(255, int(b2 * gain))
                parts.append(
                    ESC + "38;2;%d;%d;%d;48;2;%d;%d;%dm▀" % (r, g, b, r2, g2, b2)
                )
        parts.append(RESET)
        self.write("".join(parts))

    def thumb(self, row, col, img, highlight=False):
        self.block_image(row, col, img, 12, 12, 1.20 if highlight else 0.78)

    def close(self):
        self.out.write(RESET + ESC + "?25h")
        self.out.flush()


def bar(fraction, width=20):
    fraction = max(0.0, min(1.0, fraction))
    filled = int(round(fraction * width))
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def line(screen, row, text, value="", color=GREEN, width=74):
    text = text[: width - 8]
    value = value[: width - len(text) - 3]
    gap = max(3, width - len(text) - len(value) - 2)
    screen.at(row, 3, text, color)
    screen.at(row, 3 + len(text) + 1, "." * gap, BORDER)
    screen.at(row, 3 + len(text) + 1 + gap + 1, value, color)


def tick(t):
    return max(0, min(FRAMES - 1, int(t * 30)))


def frame_no(t):
    return max(1, min(FRAMES, int(t * 30) + 1))


def phase(t):
    if t < 3.0:
        return "pose-03 loading"
    if t < 3.5667:
        return "scanline 18f"
    return "pose-04 clear"


def stage(t):
    index = 0
    for i, start in enumerate(STAGE_START):
        if t >= start:
            index = i
    return index


def load_thumbs(path):
    data = Path(path).read_bytes()
    magic, version, count, fw, fh, tw, th = struct.unpack_from("<4sBHHHHH", data, 0)
    assert magic == b"S1TH" and version == 1
    offset = struct.calcsize("<4sBHHHHH")
    frames = []
    for _ in range(count):
        fb = data[offset : offset + fw * fh * 3]
        offset += fw * fh * 3
        ct = data[offset : offset + tw * th * 3]
        offset += tw * th * 3
        frames.append((fb, ct))
    return fw, fh, tw, th, frames


def scale_img(img, sw, sh, dw, dh):
    out = bytearray()
    for y in range(dh):
        sy = min(sh - 1, y * sh // dh)
        for x in range(dw):
            sx = min(sw - 1, x * sw // dw)
            i = (sy * sw + sx) * 3
            out += img[i : i + 3]
    return bytes(out)


def read_cells(img, width, height):
    return len(img) == width * height * 3


def draw_boot(screen, t):
    screen.box("ELYMS // COLD BOOT")
    screen.at(2, 3, "POST", DIM)
    screen.at(2, 30, "00:00.00", DIM)
    events = [
        (0.20, 3, "[ OK ] power: 2x GPU online", "2/2", GREEN),
        (0.40, 4, "[ OK ] pcie: link up x8", "x8", GREEN),
        (0.60, 5, "[ OK ] nvlink: n/a", "n/a", GREEN),
        (0.80, 6, "[ .. ] memtest", "32768 MiB", AMBER),
        (1.10, 7, "[ OK ] ecc: n/a", "n/a", GREEN),
        (1.30, 8, "[ OK ] sandbox: seccomp/netns", "on", GREEN),
        (1.55, 9, "[ .. ] probe gpu0..1", "2/2", AMBER),
    ]
    for started, row, text, value, color in events:
        if t >= started:
            if row == 6 and t >= 1.05:
                text, color = "[ OK ] memtest", GREEN
            if row == 9 and t >= 1.75:
                text, color = "[ OK ] probe gpu0..1", GREEN
            line(screen, row, text, value, color)
    if t >= 1.05:
        line(screen, 6, "[ OK ] memtest", "32768 MiB", GREEN)
    if t >= 1.75:
        line(screen, 9, "[ OK ] probe gpu0..1", "2/2", GREEN)
    fraction = min(1.0, t / BOOT_END)
    screen.at(11, 3, "POST", GREEN)
    screen.at(11, 9, bar(fraction, 52), GREEN)
    screen.at(11, 63, "%3d%%" % int(fraction * 100), GREEN)
    screen.at(13, 3, "contact-sheet-loading.png", DIM)
    screen.at(13, 33, "frames 0..%d" % min(FRAMES, tick(t) + 1), DIM)
    screen.at(13, 50, "key #FF00FF", DIM)
    if t >= BOOT_END:
        screen.at(16, 3, "POST complete", WHITE)
        screen.at(16, 30, "OK", WHITE)


def draw_pipeline(screen, t):
    screen.box("ELYMS // PRISM PIPELINE")
    index = stage(t)
    screen.at(2, 3, "bundle v3   shot1-char-v2   awake-loading 198f", DIM)
    screen.at(3, 3, "grid 160×90   fps 30   PPM P6   key #FF00FF", DIM)
    screen.at(4, 3, "axis seg1-axis.json   ticks 148   track char   hold", DIM)
    names = STAGE_NAMES
    positions = [(6, 3), (6, 13), (6, 25), (6, 37)]
    for i, (row, col) in enumerate(positions):
        color = CYAN if index == i else DIM
        screen.at(row, col, names[i], color)
    screen.at(6, 10, "─▶", DIM)
    screen.at(6, 22, "─▶", DIM)
    screen.at(6, 34, "─▶", DIM)
    screen.at(7, 42, "│", DIM)
    screen.at(8, 42, "▼", DIM)
    screen.at(9, 42, "ansi ▀▄ truecolor", CYAN if index == 4 else DIM)
    screen.at(10, 42, "23.8 KB/frame", DIM)
    screen.at(11, 42, "│", DIM)
    screen.at(12, 42, "▼", DIM)
    screen.at(13, 42, "foot 640×1080", CYAN if index == 5 else DIM)
    screen.at(14, 42, "▀▄▀▄ 160×90", DIM)
    screen.at(15, 42, "awake 4.94s", CYAN if index == 6 else DIM)
    screen.at(8, 3, "PPM P6 160×180", DIM)
    screen.at(9, 3, "#FF00FF key", DIM)
    screen.at(10, 3, "198 frames / 30 fps", DIM)
    screen.at(11, 3, "contact-sheet-loading.png", DIM)
    screen.at(12, 3, "148 ticks / hold", DIM)
    screen.at(13, 3, "frame %03d/148" % frame_no(t), WHITE)
    screen.at(14, 3, "dirty 1,024  runs 96", DIM)
    screen.at(16, 3, "contact-sheet.png   glitch-scanline.png", DIM)
    screen.at(17, 3, "pose-04-idle 90f loop   keyed", DIM)
    for row in (18, 19, 20, 21):
        screen.at(row, 3, " " * 76, DIM)
    screen.at(18, 3, "frame %03d/148  tick %03d  %s" % (frame_no(t), tick(t), phase(t)), WHITE)
    screen.at(19, 3, "ansi 23.8 KB/f · 30 fps · 714 KB/s", DIM)
    screen.at(20, 3, bar(t / PROGRESS_END, 34) + " composite %3d%%" % int(min(1.0, t / PROGRESS_END) * 100), GREEN)
    screen.at(21, 3, "[ AWAKE ] terminal online" if t >= 4.75 else "bundle → timeline → replayer → framebuffer", WHITE if t >= 4.75 else DIM)


def draw_contact_wall(screen, frames, wall_cols):
    count = 5 * 3 if wall_cols == 5 else 6 * 3
    for i in range(count):
        frame = int(round(i * (FRAMES - 1) / (count - 1)))
        x = 3 + (i % wall_cols) * 13
        y = 2 + (i // wall_cols) * 7
        screen.thumb(y, x, frames[frame][1])
    return count


def contact_thumb(screen, frames, index, wall_cols, count, highlight):
    frame = int(round(index * (FRAMES - 1) / (count - 1)))
    x = 3 + (index % wall_cols) * 13
    y = 2 + (index // wall_cols) * 7
    screen.thumb(y, x, frames[frame][1], highlight)


def contact_state(screen, frames, wall_cols, t, state):
    count = 5 * 3 if wall_cols == 5 else 6 * 3
    index = min(count - 1, int(t / DURATION * count))
    if not state.get("drawn"):
        screen.box("CONTACT / 148f")
        state["count"] = draw_contact_wall(screen, frames, wall_cols)
        contact_thumb(screen, frames, 0, wall_cols, count, True)
        state["index"] = 0
        state["drawn"] = True
    old_index = state.get("index", 0)
    if old_index != index:
        contact_thumb(screen, frames, old_index, wall_cols, count, False)
        contact_thumb(screen, frames, index, wall_cols, count, True)
        state["index"] = index
    x = 3 + (index % wall_cols) * 13
    y = 2 + (index // wall_cols) * 7
    # Move the cursor triangle in the one-cell gap to the left of a thumb.
    old = state.get("marker")
    if old:
        screen.at(old[0], old[1], " ")
    screen.at(y + 3, x - 1, "▶", CYAN)
    state["marker"] = (y + 3, x - 1)
    frame = int(round(index * (FRAMES - 1) / (count - 1)))
    if wall_cols == 5:
        screen.at(2, 68, "contact", DIM)
        screen.at(3, 68, "sheet.png", DIM)
        screen.at(4, 68, "148 frames", DIM)
        screen.at(5, 68, "160×90", DIM)
        screen.at(6, 68, "key #FF00FF", DIM)
        screen.at(7, 68, "frame %03d" % (frame + 1), WHITE)
        screen.at(8, 68, phase(t)[:12], DIM)
        screen.at(9, 68, bar(t / PROGRESS_END, 8), GREEN)
        screen.at(10, 68, "tick %03d" % tick(t), DIM)
        screen.at(11, 68, "pose-04", DIM)
        screen.at(12, 68, "idle 90f", DIM)
        screen.at(13, 68, "contact", DIM)
        screen.at(14, 68, "5×3 wall", DIM)
        screen.at(15, 68, "148f", DIM)
    else:
        screen.at(1, 17, " " * 60, DIM)
        screen.at(1, 18, "· frame %03d · %s" % (frame + 1, phase(t)), WHITE)


def draw_framebuffer(screen, frames, t, state):
    screen.box("FRAME BUFFER")
    idx = tick(t)
    screen.block_image(3, 3, frames[idx][0], 32, 36)
    col = 37
    for row in range(3, 21):
        screen.at(row, col, " " * 42, DIM)
    screen.at(3, col, "frame %03d/148" % frame_no(t), WHITE)
    screen.at(4, col, "tick %03d/148" % idx, DIM)
    screen.at(5, col, "phase " + phase(t), AMBER if t < 3.0 else GREEN)
    screen.at(6, col, "dirty 1,024", DIM)
    screen.at(7, col, "runs 96", DIM)
    screen.at(8, col, "prev 13,376", DIM)
    screen.at(9, col, "bytes 23.8 KB", DIM)
    screen.at(10, col, "sync DECSET 2026", DIM)
    screen.at(11, col, "──────────────", DIM)
    screen.at(12, col, "composite", WHITE)
    screen.at(13, col, "loading 90f", DIM)
    screen.at(14, col, "scanline 18f", DIM)
    screen.at(15, col, "pose-04 90f", DIM)
    screen.at(16, col, bar(t / PROGRESS_END, 20) + " %3d%%" % int(min(1.0, t / PROGRESS_END) * 100), GREEN)
    screen.at(17, col, phase(t), WHITE)
    screen.at(18, col, "key #FF00FF", DIM)
    screen.at(19, col, "contact-sheet 148f", DIM)
    screen.at(20, col, "30 fps · 714 KB/s", DIM)
    state["idx"] = idx


def draw_weights(screen, t):
    screen.box("WEIGHTS / RUNTIME")
    screen.at(2, 3, "ATDT 316651", PEACH)
    screen.at(2, 48, "carrier locked", OVERLAY1)
    screen.at(3, 3, "CONNECT 56000", TEAL)
    screen.at(3, 48, "dial-tone", OVERLAY1)
    line(screen, 4, "mmap model.safetensors", "3.8 GiB", SAPPHIRE)
    for row in (5, 6):
        screen.at(row, 3, " " * 76, BORDER)
    shard = min(1.0, max(0.0, (t - 1.6) / 1.0))
    line(screen, 5, "shard 01/08", bar(shard, 8) + (" OK" if shard >= 1 else " .."),
         GREEN if shard >= 1 else YELLOW)
    params = min(1.0, max(0.0, (t - 2.2) / 0.8))
    line(screen, 6, "params loaded", "7.2B / 7.2B" if params >= 1 else "%d%%" % int(params * 100),
         TEAL if params >= 1 else YELLOW)
    screen.at(8, 3, "active 3.2B decode · 0.8B prefill", TEXT)
    screen.at(9, 3, "KV 0.5 MiB/token · ctx 8192 · q4_k_m", MAUVE)
    screen.at(10, 3, "gpu0 sm_89 · nvlink n/a · batch 8", SUBTEXT0)
    decode = min(1.0, max(0.0, t / 4.0))
    prefill = min(1.0, max(0.0, (t - 1.0) / 3.6))
    kv = min(1.0, max(0.0, (t - 1.4) / 3.2))
    runtime = min(1.0, max(0.0, t / PROGRESS_END))
    for row in (12, 13, 14, 16, 21):
        screen.at(row, 3, " " * 76, BORDER)
    screen.at(12, 3, "decode ", SUBTEXT0)
    screen.at(12, 11, bar(decode, 20), GREEN)
    screen.at(12, 34, "%3d%%" % int(decode * 100), GREEN)
    screen.at(13, 3, "prefill", SUBTEXT0)
    screen.at(13, 11, bar(prefill, 20), BLUE)
    screen.at(13, 34, "%3d%%" % int(prefill * 100), BLUE)
    screen.at(14, 3, "kv", SUBTEXT0)
    screen.at(14, 11, bar(kv, 20), MAUVE)
    screen.at(14, 34, "%3d%%" % int(kv * 100), MAUVE)
    screen.at(16, 3, "runtime", SUBTEXT0)
    screen.at(16, 11, bar(runtime, 20), TEAL)
    screen.at(16, 34, "%3d%%" % int(runtime * 100), TEAL)
    screen.at(17, 3, "state active · decode steady", SUBTEXT0)
    screen.at(18, 3, "prefill queued · kv 0.5 MiB/token", SUBTEXT0)
    screen.at(19, 3, "contact-sheet-loading.png  148f", SAPPHIRE)
    screen.at(20, 3, "key #FF00FF · pose-04-idle 90f loop", PINK)
    screen.at(21, 3, "[ AWAKE ] terminal online" if t >= 4.75 else "runtime online",
             LAVENDER if t >= 4.75 else SUBTEXT0)


def draw_merged(screen, t):
    screen.box("BOOT / WEIGHTS")
    fraction = min(1.0, t / PROGRESS_END)
    for row in (2, 7, 8, 12, 13, 14, 16, 17, 21):
        screen.at(row, 3, " " * 76, DIM)
    screen.at(2, 3, "COMPOSITE", GREEN)
    screen.at(2, 13, bar(fraction, 34), GREEN)
    screen.at(2, 51, "%3d%%" % int(fraction * 100), GREEN)
    screen.at(3, 3, "[ OK ] power 2/2 · pcie x8 · nvlink n/a", GREEN)
    screen.at(4, 3, "[ OK ] memtest 32768 MiB · ecc n/a", GREEN)
    screen.at(5, 3, "[ OK ] sandbox seccomp/netns/policy on", GREEN)
    screen.at(6, 3, "mmap model.safetensors  3.8 GiB", CYAN)
    shard = min(1.0, max(0.0, (t - 1.6) / 1.0))
    screen.at(7, 3, "shard 01/08 " + bar(shard, 8) + (" OK" if shard >= 1 else " .."), GREEN if shard >= 1 else DIM)
    params = min(1.0, max(0.0, (t - 2.2) / 0.8))
    screen.at(8, 3, "params loaded  " + ("7.2B / 7.2B" if params >= 1 else "%d%%" % int(params * 100)), GREEN if params >= 1 else DIM)
    screen.at(9, 3, "active 3.2B decode · 0.8B prefill", WHITE)
    screen.at(10, 3, "KV 0.5 MiB/token · q4_k_m", DIM)
    decode = min(1.0, max(0.0, t / 4.0))
    prefill = min(1.0, max(0.0, (t - 1.0) / 3.6))
    kv = min(1.0, max(0.0, (t - 1.4) / 3.2))
    screen.at(12, 3, "decode " + bar(decode, 18) + " %3d%%" % int(decode * 100), GREEN)
    screen.at(13, 3, "prefill " + bar(prefill, 18) + " %3d%%" % int(prefill * 100), CYAN)
    screen.at(14, 3, "kv      " + bar(kv, 18) + " %3d%%" % int(kv * 100), MAGENTA)
    screen.at(16, 3, "composite " + bar(t / PROGRESS_END, 26) + " %3d%%" % int(min(1.0, t / PROGRESS_END) * 100), GREEN)
    screen.at(17, 3, "frame %03d/148  %s" % (frame_no(t), phase(t).ljust(15)), WHITE)
    screen.at(18, 3, "contact-sheet-loading.png", DIM)
    screen.at(19, 3, "key #FF00FF · 148 frames", DIM)
    screen.at(20, 3, "runtime active · decode steady", DIM)
    screen.at(21, 3, "[ AWAKE ] terminal online" if t >= 4.75 else "compositing frame", WHITE if t >= 4.75 else DIM)


def draw_pipeline_only(screen, t):
    draw_pipeline(screen, t)


def draw_boot_pane(screen, t):
    screen.box("SELF-CHECK")
    fraction = min(1.0, t / PROGRESS_END)
    for row in (2, 7, 8, 12, 13, 14, 16, 17, 21):
        screen.at(row, 3, " " * 76, BORDER)
    screen.at(2, 3, "COMPOSITE", TEXT)
    screen.at(2, 13, bar(fraction, 34), GREEN)
    screen.at(2, 51, "%3d%%" % int(fraction * 100), GREEN)
    probe = "[ OK ]" if t >= 1.75 else "[ .. ]"
    rows = [
        (3, "[ OK ] power    2x GPU online", "2/2", GREEN),
        (4, "[ OK ] pcie     link up x8", "x8", SAPPHIRE),
        (5, "[ OK ] nvlink   n/a", "n/a", TEAL),
        (6, "[ OK ] memtest  32768 MiB", "OK", GREEN),
        (7, "[ OK ] ecc      n/a", "n/a", GREEN),
        (8, "[ OK ] sandbox  seccomp/netns/policy", "on", MAUVE),
        (9, probe + " probe    gpu0..1", "2/2", YELLOW if t < 1.75 else GREEN),
        (10, "POST complete", "OK" if t >= 2.0 else "..", TEXT if t >= 2.0 else SUBTEXT0),
    ]
    for row, text, value, color in rows:
        if t >= 0.2 + (row - 3) * 0.12:
            line(screen, row, text, value, color)
    if t >= 4.75:
        line(screen, 12, "[ AWAKE ]", "terminal online", LAVENDER)
    line(screen, 14, "contact-sheet-loading.png", "148f", SAPPHIRE)
    screen.at(16, 3, "bundle", BLUE)
    screen.at(16, 10, "→", BORDER)
    screen.at(16, 12, "timeline", SAPPHIRE)
    screen.at(16, 22, "→", BORDER)
    screen.at(16, 24, "replayer", TEAL)
    screen.at(16, 34, "→", BORDER)
    screen.at(16, 36, "framebuffer", GREEN)
    screen.at(17, 3, "ansi", YELLOW)
    screen.at(17, 8, "▀▄ truecolor", TEXT)
    screen.at(17, 22, "→", BORDER)
    screen.at(17, 24, "foot", PEACH)
    screen.at(17, 29, "640×1080", TEXT)
    screen.at(19, 3, "frame %03d/148" % frame_no(t), PEACH)
    screen.at(19, 20, phase(t).ljust(15), MAUVE if t < 3.5667 else GREEN)
    screen.at(20, 3, bar(t / PROGRESS_END, 34) + " %3d%%" % int(fraction * 100), GREEN)


def draw_status(screen, t):
    fraction = min(1.0, t / PROGRESS_END)
    frame = frame_no(t)
    screen.at(1, 1, " " * screen.cols, BORDER)
    screen.at(1, 1, "ELYMS // PRISM", LAVENDER)
    screen.at(1, 19, "00:%05.2f / 00:04.94" % min(t, DURATION), SUBTEXT0)
    screen.at(1, 43, bar(fraction, 30) + " %3d%%" % int(fraction * 100), GREEN)
    screen.at(1, 82, "frame %03d/148" % frame, PEACH)
    screen.at(1, 97, "[ OK ]" if t >= 4.80 else "[ .. ]", GREEN if t >= 4.80 else YELLOW)
    screen.at(1, 105, "composite %3d%%" % int(min(1.0, t / PROGRESS_END) * 100), MAUVE)
    screen.at(1, 122, "pose-04 clear" if t >= 3.5667 else phase(t), GREEN if t >= 3.5667 else MAUVE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pane", required=True)
    parser.add_argument("--variant", required=True, choices=("a", "c"))
    parser.add_argument("--start-file", required=True)
    parser.add_argument("--ready", required=True)
    parser.add_argument("--thumbs", default=str(THUMBS))
    args = parser.parse_args()

    rows, cols = (1, 160) if args.pane == "status" else (22, 80)
    screen = Screen(rows, cols)
    fw = fh = tw = th = 0
    frames = []
    if args.pane in ("p2", "p4") or (args.variant == "c" and args.pane in ("p2", "p3")):
        fw, fh, tw, th, frames = load_thumbs(args.thumbs)
    if args.pane == "status":
        screen.at(1, 1, "ELYMS // PRISM  waiting for clock", DIM)
    else:
        screen.box("waiting for clock")
    Path(args.ready).write_text("ready\n")

    while True:
        try:
            text = Path(args.start_file).read_text().strip()
        except FileNotFoundError:
            time.sleep(0.04)
            continue
        if text:
            epoch = float(text)
            break
        time.sleep(0.04)

    state = {}
    # Hold the t=0 state during the pre-roll.
    if args.pane == "status":
        draw_status(screen, 0.0)
    elif args.pane == "p1":
        if args.variant == "a":
            draw_boot(screen, 0.0)
        else:
            draw_pipeline(screen, 0.0)
    elif args.pane == "p2":
        if args.variant == "a":
            contact_state(screen, frames, 5, 0.0, state)
        else:
            contact_state(screen, frames, 6, 0.0, state)
    elif args.pane == "p3":
        if args.variant == "c":
            draw_framebuffer(screen, frames, 0.0, state)
        else:
            draw_weights(screen, 0.0)
    elif args.pane == "p4":
        if args.variant == "c":
            draw_merged(screen, 0.0)
        else:
            draw_framebuffer(screen, frames, 0.0, state)

    while time.time() < epoch:
        time.sleep(0.002)
    start = time.time()
    switched = False
    next_frame = start
    while True:
        t = time.time() - start
        if t > DURATION:
            break
        if args.pane == "status":
            draw_status(screen, t)
        elif args.pane == "p1":
            if args.variant == "a":
                if t < BOOT_END:
                    draw_boot(screen, t)
                else:
                    if not switched:
                        screen.write(ESC + "2J")
                        draw_pipeline(screen, t)
                        switched = True
                    else:
                        draw_pipeline(screen, t)
            else:
                draw_pipeline(screen, t)
        elif args.pane == "p2":
            contact_state(screen, frames, 5 if args.variant == "a" else 6, t, state)
        elif args.pane == "p3":
            if args.variant == "c":
                draw_framebuffer(screen, frames, t, state)
            else:
                draw_weights(screen, t)
        elif args.pane == "p4":
            if args.variant == "c":
                draw_merged(screen, t)
            else:
                draw_framebuffer(screen, frames, t, state)
        next_frame += 0.08
        delay = next_frame - time.time()
        if delay > 0:
            time.sleep(delay)
    time.sleep(0.6)
    screen.close()


if __name__ == "__main__":
    main()
