#!/usr/bin/env python3
"""Shot 1 segment 1: live glitch / moire overlay for the character terminal.

Runs in a transparent 160x90 foot window pinned exactly over the character
pane. It draws only ink: sparse drifting moire, scanline tears and random
jittering character blocks. The background stays fully transparent so the
glass character terminal and the desktop wallpaper below remain visible.

Usage:
    seg1-char-fx.py --start-file <file> --ready <file> [--duration 4.94]
"""

import argparse
import math
import random
import sys
import time
from pathlib import Path

ESC = "\x1b["
RESET = ESC + "0m"
COLS = 160
ROWS = 90
GUTTER = 12  # clean left strip for tick-1 sync calibration
FRAME = 1.0 / 25.0
GARBLE = "0123456789abcdef/\\|_-=+*#%<>[]{}"
BLOCKS = "░▒▓█▚▞▙▟"
# Catppuccin Mocha accents for the live glitch layer.
MOIRE_A = "116;199;236"   # sapphire
MOIRE_B = "203;166;247"   # mauve
MOIRE_C = "108;112;134"   # overlay0
NOISE = "127;132;156"     # overlay1
BRIGHT = ("137;220;235", "245;194;231", "249;226;175", "166;227;161", "180;190;254")
DIM = ("127;132;156", "108;112;134", "116;199;236", "203;166;247")


def fg(color):
    return ESC + "38;2;" + color + "m"


def cup(row, col):
    return ESC + "%d;%dH" % (row, col)


class Screen:
    def __init__(self):
        self.prev = {}
        self.out = sys.stdout
        self.out.write(ESC + "2J" + ESC + "?25l")
        self.out.flush()

    def draw(self, cells):
        parts = [ESC + "?2026h"]
        for (row, col), (char, color) in self.prev.items():
            if cells.get((row, col)) != (char, color):
                parts.append(cup(row, col) + RESET + " ")
        for key, (char, color) in cells.items():
            if self.prev.get(key) != (char, color):
                row, col = key
                parts.append(cup(row, col) + fg(color) + char)
        parts.append(ESC + "?2026l")
        if len(parts) > 2:
            self.out.write("".join(parts))
            self.out.flush()
        self.prev = cells

    def close(self):
        self.out.write(RESET + ESC + "?25h")
        self.out.flush()


def read_start_epoch(path):
    while True:
        try:
            text = Path(path).read_text().strip()
        except FileNotFoundError:
            time.sleep(0.04)
            continue
        if text:
            return float(text)
        time.sleep(0.04)


def wire_until(epoch):
    while time.time() < epoch:
        time.sleep(0.002)


def moire(t, phase):
    cells = {}
    # Two slightly different sine fields interfere into slow wavy bands.
    for y in range(ROWS):
        for x in range(GUTTER, COLS):
            a = math.sin(x * 0.19 + y * 0.33 + t * 0.85 + phase)
            b = math.sin(x * 0.17 - y * 0.31 - t * 0.65)
            v = a - b
            if abs(v) < 0.075:
                char = "░" if (x + y) % 2 else "▒"
                color = MOIRE_A if (x // 7 + y // 7 + int(t * 2)) % 2 else MOIRE_B
                if x < 24 or x > 136 or y < 8 or y > 82:
                    color = MOIRE_C
                cells[(y + 1, x + 1)] = (char, color)
    return cells


def spawn_band(rng, t, bands):
    y = rng.randrange(4, ROWS - 4)
    x0 = rng.randrange(GUTTER + 1, COLS - 30)
    length = rng.randrange(8, 44)
    char = rng.choice("─▒░█")
    color = rng.choice(BRIGHT if rng.random() < 0.28 else DIM)
    bands.append(
        {
            "y": y,
            "x0": x0,
            "length": length,
            "char": char,
            "color": color,
            "ttl": t + rng.uniform(0.08, 0.32),
            "vx": rng.choice((-1, 0, 1)),
        }
    )


def spawn_glitch(rng, t, glitches):
    count = rng.randrange(1, 4)
    for _ in range(count):
        if rng.random() < 0.8:
            # Prefer the edges so the face stays readable.
            side = rng.randrange(4)
            if side == 0:
                x = rng.randrange(GUTTER + 1, 40)
                y = rng.randrange(1, ROWS - 3)
            elif side == 1:
                x = rng.randrange(COLS - 40, COLS - 3)
                y = rng.randrange(1, ROWS - 3)
            elif side == 2:
                x = rng.randrange(GUTTER + 1, COLS - 3)
                y = rng.randrange(1, 18)
            else:
                x = rng.randrange(GUTTER + 1, COLS - 3)
                y = rng.randrange(ROWS - 20, ROWS - 3)
        else:
            x = rng.randrange(GUTTER + 1, COLS - 3)
            y = rng.randrange(1, ROWS - 3)
        if 45 <= x < 115 and 8 <= y < 55 and rng.random() > 0.25:
            continue
        glitches.append(
            {
                "x": x,
                "y": y,
                "w": rng.randrange(1, 4),
                "h": rng.randrange(1, 3),
                "char": rng.choice(GARBLE + BLOCKS * 2),
                "color": rng.choice(BRIGHT if rng.random() < 0.35 else DIM),
                "ttl": t + rng.uniform(0.04, 0.18),
            }
        )


def overlay(rng, t, bands, glitches):
    cells = moire(t, 0.0)
    # scanline tears
    for band in list(bands):
        if t > band["ttl"]:
            bands.remove(band)
            continue
        band["x0"] = max(1, min(COLS - band["length"], band["x0"] + band["vx"]))
        for x in range(band["x0"], band["x0"] + band["length"]):
            cells[(band["y"], x)] = (band["char"], band["color"])
    if rng.random() < 0.12:
        spawn_band(rng, t, bands)
    # random jitter blocks
    for glitch in list(glitches):
        if t > glitch["ttl"]:
            glitches.remove(glitch)
            continue
        dx = rng.choice((-1, 0, 0, 1))
        dy = rng.choice((-1, 0, 0, 1))
        char = glitch["char"] if rng.random() < 0.7 else rng.choice(GARBLE + BLOCKS * 2)
        for yy in range(glitch["y"] + dy, min(ROWS + 1, glitch["y"] + glitch["h"] + dy)):
            for xx in range(glitch["x"] + dx, min(COLS + 1, glitch["x"] + glitch["w"] + dx)):
                if xx > GUTTER and yy >= 1:
                    cells[(yy, xx)] = (char, glitch["color"])
    if rng.random() < 0.30:
        spawn_glitch(rng, t, glitches)
    # single-cell sparkle
    for _ in range(16):
        x = rng.randrange(GUTTER + 1, COLS + 1)
        y = rng.randrange(1, ROWS + 1)
        if rng.random() < 0.18:
            cells[(y, x)] = (rng.choice("·∙.:"), rng.choice(BRIGHT if rng.random() < 0.2 else DIM))
    return {key: value for key, value in cells.items() if key[1] > GUTTER}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-file", required=True)
    parser.add_argument("--ready", required=True)
    parser.add_argument("--duration", type=float, default=4.94)
    args = parser.parse_args()

    screen = Screen()
    Path(args.ready).write_text("ready\n")
    epoch = read_start_epoch(args.start_file)
    rng = random.Random(20261116)
    bands = []
    glitches = []
    # Hold a t=0 effect frame during the pre-roll, so video frame 0 has ink.
    screen.draw(overlay(rng, 0.0, bands, glitches))
    wire_until(epoch)
    start = time.time()
    next_frame = start
    while True:
        t = time.time() - start
        if t > args.duration:
            break
        screen.draw(overlay(rng, t, bands, glitches))
        next_frame += FRAME
        delay = next_frame - time.time()
        if delay > 0:
            time.sleep(delay)
    # Keep the last ink on screen during the recorder post-roll.
    time.sleep(0.6)
    screen.close()


if __name__ == "__main__":
    main()
