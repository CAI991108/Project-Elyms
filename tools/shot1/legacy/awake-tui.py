#!/usr/bin/env python3
"""Shot 1 awake: the terminal panes behind the transparent character.

One process per pane. Each pane waits for the host's shared start epoch, then
prints a boot/self-check/dial-up/safetensors sequence. Text is fabricated for
the visual; nothing here is a real system probe.
"""

import argparse
import math
import random
import sys
import time
from pathlib import Path

ESC = "\x1b["
RESET = ESC + "0m"
DIM = "38;2;108;112;134"
WHITE = "38;2;232;236;245"
GREEN = "38;2;139;233;168"
AMBER = "38;2;255;210;122"
CYAN = "38;2;122;215;255"
BLUE = "38;2;137;180;250"
MAGENTA = "38;2;255;121;198"

WAVE = "▁▂▃▄▅▆▇█"
GARBLE = "0123456789abcdef/\\|_-=+*#%<>[]{}"
BLOCKS = "░▒▓█"
DURATION = 5.3
LAST_DRUM = 4.94


def fg(color):
    return ESC + color + "m"


def cup(row, col):
    return ESC + "%d;%dH" % (row, col)


def clear():
    return ESC + "2J" + ESC + "H"


class Screen:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.out = sys.stdout
        self.out.write(clear() + ESC + "?25l")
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

    def box(self, title, color=DIM):
        self.at(1, 1, "┌" + "─" * (self.cols - 2) + "┐", color)
        for row in range(2, self.rows):
            self.at(row, 1, "│", color)
            self.at(row, self.cols, "│", color)
        self.at(self.rows, 1, "└" + "─" * (self.cols - 2) + "┘", color)
        if title:
            self.at(1, 3, " " + title + " ", WHITE)

    def close(self):
        self.out.write(RESET + ESC + "?25h")
        self.out.flush()


def bar(fraction, width=10):
    fraction = max(0.0, min(1.0, fraction))
    filled = int(round(fraction * width))
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def dots(text, value="", width=154):
    """A boot line with a dim leader and a right-aligned value."""
    text = text[: width - 8]
    value = value[: width - len(text) - 3]
    gap = max(3, width - len(text) - len(value) - 2)
    return text + " " + "." * gap + " " + value


def line(screen, row, text, value="", color=GREEN, width=154):
    text = text[: width - 8]
    value = value[: width - len(text) - 3]
    gap = max(3, width - len(text) - len(value) - 2)
    screen.at(row, 3, text, color)
    screen.at(row, 3 + len(text) + 1, "." * gap, DIM)
    screen.at(row, 3 + len(text) + 1 + gap + 1, value, color)


def wait_start(path):
    while True:
        try:
            text = Path(path).read_text().strip()
        except FileNotFoundError:
            time.sleep(0.04)
            continue
        if text:
            epoch = float(text)
            while time.time() < epoch:
                time.sleep(0.002)
            return time.time()
        time.sleep(0.04)


def wave_line(width, phase, gain=1.0):
    out = []
    for x in range(width):
        value = 0.5 + 0.35 * gain * (
            0.55 * math.sin(x * 0.31 + phase)
            + 0.45 * math.sin(x * 0.11 - phase * 1.7)
        )
        index = max(0, min(len(WAVE) - 1, int(value * len(WAVE))))
        out.append(WAVE[index])
    return "".join(out)


def make_screen(pane):
    if pane == "status":
        return Screen(6, 320)
    return Screen(26, 160)


def pane_p1(screen, t, events):
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    line(screen, 22, "POST", "%3d%%" % int(fraction * 100), GREEN)
    screen.at(22, 9, bar(fraction, 120), GREEN)
    screen.at(24, 3, "> ", GREEN if t >= LAST_DRUM else WHITE)


def pane_p2(screen, t, events):
    phase = t * 6.0
    gain = 0.35 if t < 1.6 else 1.0
    for row in range(7, 13):
        screen.at(row, 3, wave_line(154, phase + row * 0.4, gain), CYAN if row % 2 else BLUE)
    fraction = max(0.0, min(1.0, (t - 2.8) / 1.8))
    line(screen, 16, "mmap model.safetensors", "32768 MiB", CYAN)
    line(screen, 18, "shard 01/08", "%d/8" % min(8, int(fraction * 8)), DIM)
    screen.at(23, 3, "mmap " + bar(fraction, 120) + " " + ("OK" if fraction >= 1 else ".."), AMBER)
    if t >= 4.2:
        line(screen, 20, "params loaded", "7.2B / 7.2B", GREEN)


def pane_p3(screen, t, events):
    for index in range(8):
        row = 5 + index
        start = 2.9 + index * 0.17
        fraction = max(0.0, min(1.0, (t - start) / 0.5))
        name = "model-%05d.safetensors" % (index + 1)
        state = "OK" if fraction >= 1 else ".."
        value = "%s %s" % (bar(fraction, 12), state)
        line(screen, row, name, value, GREEN if fraction >= 1 else DIM)
    if t >= 4.55:
        line(screen, 14, "verify sha256", "OK", AMBER)
    if t >= 4.75:
        line(screen, 16, "[ OK ] 8/8 shards", "ready", GREEN)
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    line(screen, 19, "params", "%3d%%" % int(fraction * 100), GREEN)
    screen.at(19, 12, bar(fraction, 120), GREEN)
    if t >= 4.2:
        line(screen, 21, "params loaded", "7.2B / 7.2B", GREEN)
        line(screen, 23, "active", "3.2B decode", WHITE)


def pane_p4(screen, t, events):
    phase = int(t * 12)
    rng = random.Random(20261116 + phase)
    for row in range(3, 23):
        if row % 2 == 0:
            continue
        text = "".join(rng.choice(GARBLE + BLOCKS) for _ in range(154))
        screen.at(row, 3, text, DIM if row % 4 else BLUE)
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    line(screen, 24, "runtime", "%3d%%" % int(fraction * 100), MAGENTA)
    screen.at(24, 11, bar(fraction, 120), MAGENTA)
    line(screen, 25, "active 3.2B decode · 0.8B prefill · KV 1.5 MiB/token", "", WHITE)


def pane_status(screen, t, events):
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    screen.at(1, 1, "ELYMS // COLD BOOT", WHITE)
    screen.at(1, 22, "00:%05.2f / 00:04.94" % min(t, LAST_DRUM), DIM)
    screen.at(1, 46, bar(fraction, 48) + " %3d%%" % int(fraction * 100), GREEN)
    screen.at(1, 100, "[ OK ]" if t >= 4.8 else "[ .. ]", GREEN if t >= 4.8 else AMBER)
    phase = t * 7.0
    for row in range(2, 4):
        screen.at(row, 1, wave_line(320, phase + row * 0.5, 0.6 if t < 1.6 else 1.0),
                  CYAN if row % 2 else BLUE)
    screen.at(4, 1, "POWER 8x   PCIE x16   NVLINK 8/8   MEM 32768 MiB   ECC CLEAN   SANDBOX ON", DIM)
    screen.at(5, 1, "active 3.2B decode · 0.8B prefill · KV 1.5 MiB/token", WHITE)
    if t >= 2.8:
        screen.at(6, 1, "mmap model.safetensors  " + bar(min(1.0, (t - 2.8) / 1.6), 24), AMBER)
    if t >= 4.2:
        screen.at(6, 1, "[ OK ] params loaded 7.2B / 7.2B", GREEN)
    if t >= 4.8:
        screen.at(6, 280, "[ AWAKE ] terminal online", GREEN)


TIMELINES = {
    "p1": [
        (0.0, lambda s: s.box("ELYMS // COLD BOOT")),
        (0.2, lambda s: line(s, 3, "POST", "00:00.00", DIM)),
        (0.5, lambda s: line(s, 5, "[ OK ] power: 8x GPU online", "8/8", GREEN)),
        (0.8, lambda s: line(s, 6, "[ OK ] pcie: link up x16", "x16", GREEN)),
        (1.1, lambda s: line(s, 7, "[ OK ] nvlink: 8/8", "8/8", GREEN)),
        (1.4, lambda s: line(s, 8, "[ .. ] mem test", "32768 MiB", AMBER)),
        (1.9, lambda s: line(s, 8, "[ OK ] mem test", "32768 MiB", GREEN)),
        (2.2, lambda s: line(s, 9, "[ OK ] ecc: clean", "clean", GREEN)),
        (2.6, lambda s: line(s, 11, "[ OK ] sandbox: seccomp filter installed", "on", GREEN)),
        (3.0, lambda s: line(s, 12, "[ OK ] sandbox: netns isolated", "on", GREEN)),
        (3.4, lambda s: line(s, 13, "[ OK ] sandbox: policy loaded", "on", GREEN)),
        (3.8, lambda s: line(s, 15, "[ .. ] probe: gpu0..7", "8/8", AMBER)),
        (4.2, lambda s: line(s, 15, "[ OK ] probe: gpu0..7", "8/8", GREEN)),
        (4.4, lambda s: line(s, 17, "POST complete", "OK", WHITE)),
        (4.9, lambda s: line(s, 19, "[ AWAKE ]", "terminal online", WHITE)),
    ],
    "p2": [
        (0.0, lambda s: s.box("DIAL / WEIGHTS")),
        (1.6, lambda s: line(s, 3, "ATDT 555-0117", "dial", AMBER)),
        (1.9, lambda s: line(s, 4, "CONNECT 56000", "carrier", GREEN)),
        (2.3, lambda s: line(s, 14, "carrier locked", "dial-tone", DIM)),
        (2.9, lambda s: line(s, 16, "mmap model.safetensors", "32768 MiB", CYAN)),
        (3.3, lambda s: line(s, 18, "shard 01/08", "1/8", DIM)),
        (4.2, lambda s: line(s, 20, "active", "3.2B decode", WHITE)),
        (4.6, lambda s: line(s, 22, "KV", "1.5 MiB/token", DIM)),
    ],
    "p3": [
        (0.0, lambda s: s.box("SAFETENSORS")),
        (2.9, lambda s: line(s, 3, "load weights / shard map", "", DIM)),
        (4.55, lambda s: line(s, 14, "verify sha256", "OK", AMBER)),
        (4.75, lambda s: line(s, 16, "[ OK ] 8/8 shards", "ready", GREEN)),
    ],
    "p4": [
        (0.0, lambda s: s.box("MODEL / RUNTIME")),
        (0.6, lambda s: line(s, 2, "gpu0  sm_120   nvlink 8/8", "", DIM)),
    ],
    "status": [],
}

DYNAMICS = {
    "p1": pane_p1,
    "p2": pane_p2,
    "p3": pane_p3,
    "p4": pane_p4,
    "status": pane_status,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pane", required=True, choices=sorted(TIMELINES))
    parser.add_argument("--start-file", required=True)
    parser.add_argument("--ready", required=True)
    args = parser.parse_args()

    screen = make_screen(args.pane)
    if args.pane == "status":
        screen.at(1, 1, "ELYMS // COLD BOOT  waiting for clock", DIM)
    else:
        screen.box("waiting for clock")
    Path(args.ready).write_text("ready\n")

    start = wait_start(args.start_file)
    events = TIMELINES[args.pane]
    dynamic = DYNAMICS[args.pane]
    fired = 0
    next_dynamic = 0.0

    while True:
        t = time.time() - start
        if t > DURATION:
            break
        while fired < len(events) and t >= events[fired][0]:
            events[fired][1](screen)
            fired += 1
        if t >= next_dynamic:
            dynamic(screen, t, events)
            next_dynamic = t + 0.08
        time.sleep(0.01)

    screen.close()


if __name__ == "__main__":
    main()
