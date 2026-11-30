#!/usr/bin/env python3
"""Shot 1 awake, non-overlapping grid: 2x2 panes left, character right.

Panes are 80x22 cells (640x528 at font size 12). The bottom-left status strip
is 160x1 (1280x24). The character is a separate 160x90 terminal on the right
(640x1080 at font size 5.5). The 1920x1080 scene has no overlapping windows.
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
DURATION = 19.6
LAST_DRUM = 4.94
PHASE2 = 4.94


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


def line(screen, row, text, value="", color=GREEN, width=74):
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
        return Screen(1, 160)
    return Screen(22, 80)


def pane_p1(screen, t, events):
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    line(screen, 20, "POST", "%3d%%" % int(fraction * 100), GREEN)
    screen.at(20, 9, bar(fraction, 60), GREEN)
    screen.at(21, 3, "> ", GREEN if t >= LAST_DRUM else WHITE)


def pane_p2(screen, t, events):
    phase = t * 6.0
    gain = 0.35 if t < 1.6 else 1.0
    for row in range(6, 12):
        screen.at(row, 3, wave_line(74, phase + row * 0.4, gain), CYAN if row % 2 else BLUE)
    fraction = max(0.0, min(1.0, (t - 2.8) / 1.8))
    line(screen, 15, "mmap model.safetensors", "32768 MiB", CYAN)
    line(screen, 16, "shard 01/08", "%d/8" % min(8, int(fraction * 8)), DIM)
    screen.at(17, 3, "mmap " + bar(fraction, 62) + " " + ("OK" if fraction >= 1 else ".."), AMBER)
    if t >= 4.2:
        line(screen, 19, "params loaded", "7.2B / 7.2B", GREEN)


def pane_p3(screen, t, events):
    for index in range(8):
        row = 4 + index
        start = 2.9 + index * 0.17
        fraction = max(0.0, min(1.0, (t - start) / 0.5))
        name = "model-%05d.safetensors" % (index + 1)
        state = "OK" if fraction >= 1 else ".."
        value = "%s %s" % (bar(fraction, 8), state)
        line(screen, row, name, value, GREEN if fraction >= 1 else DIM)
    if t >= 4.55:
        line(screen, 13, "verify sha256", "OK", AMBER)
    if t >= 4.75:
        line(screen, 15, "[ OK ] 8/8 shards", "ready", GREEN)
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    line(screen, 18, "params", "%3d%%" % int(fraction * 100), GREEN)
    screen.at(18, 12, bar(fraction, 60), GREEN)
    if t >= 4.2:
        line(screen, 20, "params loaded", "7.2B / 7.2B", GREEN)


def pane_p4(screen, t, events):
    phase = int(t * 12)
    rng = random.Random(20261116 + phase)
    for row in range(3, 20):
        if row % 2 == 0:
            continue
        text = "".join(rng.choice(GARBLE + BLOCKS) for _ in range(74))
        screen.at(row, 3, text, DIM if row % 4 else BLUE)
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    line(screen, 20, "runtime", "%3d%%" % int(fraction * 100), MAGENTA)
    screen.at(20, 11, bar(fraction, 60), MAGENTA)
    line(screen, 21, "active 3.2B decode · 0.8B prefill · KV 1.5 MiB/token", "", WHITE)


def pane_status(screen, t, events):
    fraction = max(0.0, min(1.0, t / LAST_DRUM))
    screen.at(1, 1, "ELYMS // COLD BOOT", WHITE)
    screen.at(1, 22, "00:%05.2f / 00:04.94" % min(t, LAST_DRUM), DIM)
    screen.at(1, 46, bar(fraction, 40) + " %3d%%" % int(fraction * 100), GREEN)
    screen.at(1, 90, "[ OK ]" if t >= 4.8 else "[ .. ]", GREEN if t >= 4.8 else AMBER)
    screen.at(1, 100, "active 3.2B decode · KV 1.5 MiB/token", WHITE)



PHASE2 = 4.94
LOG_EVENTS = [
    (5.15, "$ nvidia-smi"),
    (5.35, "GPU0 RTX 4090 24G 42C"),
    (5.55, "GPU1 RTX 4090 24G 43C"),
    (5.75, "GPU2 RTX 4090 24G 41C"),
    (5.95, "GPU3 RTX 4090 24G 44C"),
    (6.55, "$ top -b -n 1"),
    (6.75, "PID   COMMAND        CPU%"),
    (6.95, "1077  elyms-prism    12.4"),
    (7.15, "2041  foot            3.2"),
    (7.55, "load 0.42 0.38 0.31"),
    (8.55, "$ free -h"),
    (8.75, "mem  32768 / 131072 MiB"),
    (8.95, "swap 0 / 65536 MiB"),
    (10.55, "$ lspci | grep -i nvidia"),
    (10.75, "01:00.0 3D controller"),
    (10.95, "02:00.0 3D controller"),
    (12.55, "$ cat /proc/cpuinfo"),
    (12.75, "model name : ..."),
    (12.95, "cpu cores  : 32"),
    (15.15, "$ sensors"),
    (15.35, "GPU0 42C  GPU1 43C"),
    (15.55, "GPU2 41C  GPU3 44C"),
    (17.15, "$ _"),
]
INPUT_EVENTS = [
    (5.00, "mouse click (120,480)"),
    (6.00, "key ESC"),
    (7.00, "key Ctrl+C"),
    (8.00, "mouse drag (200,120)"),
    (9.00, "key F5"),
    (10.00, "mouse scroll -3"),
    (11.00, "mouse click (600,300)"),
    (12.00, "key Enter"),
    (13.00, "key Ctrl+Z"),
    (14.00, "mouse move"),
    (15.00, "key Esc"),
    (16.00, "mouse click (80,80)"),
    (17.00, "key Tab"),
    (18.00, "mouse click (900,500)"),
]
log_entries = []
input_entries = []


def phase2_fetch(screen):
    screen.write(clear())
    screen.box("ELYMS // LOCAL NODE")
    rows = [
        ("OS", "Arch Linux x86_64"),
        ("KERNEL", "6.12.1-arch1-1"),
        ("UPTIME", "0d 00:05:12"),
        ("SHELL", "/bin/zsh"),
        ("GPU", "RTX 4090 x8"),
        ("DRIVER", "570.86"),
        ("MEM", "32768 MiB / 131072 MiB"),
        ("SWAP", "0 MiB / 65536 MiB"),
        ("DISK", "1.8T / 4.0T"),
        ("NET", "up 1.2 Gb/s"),
        ("LOAD", "0.42 0.38 0.31"),
    ]
    for index, (key, value) in enumerate(rows):
        line(screen, 3 + index, key, value, WHITE)
    line(screen, 16, "NODE", "elyms-01", DIM)
    screen.at(18, 3, "> ", GREEN)


def phase2_top(screen, t):
    screen.write(clear())
    screen.box("TOP")
    screen.at(2, 3, "PID   COMMAND        CPU%  MEM%", DIM)
    rows = [
        ("1077", "elyms-prism"),
        ("2041", "foot"),
        ("3120", "Xorg"),
        ("4110", "kworker/0:1"),
        ("5220", "pipewire"),
    ]
    for index, (pid, name) in enumerate(rows):
        if index == 0:
            cpu = 12.4 + 2.0 * math.sin(t * 1.7)
            mem = 2.1
        else:
            cpu = max(0.1, 3.2 - index * 0.35 + 1.1 * math.sin(t * 1.3 + index))
            mem = max(0.0, 0.8 - index * 0.12)
        screen.at(4 + index, 3, "%-5s %-14s %5.1f %5.1f" % (pid, name, cpu, mem),
                  WHITE if index == 0 else DIM)
    screen.at(12, 3, "load average: 0.42 0.38 0.31", DIM)
    screen.at(14, 3, "cpu " + bar(0.12, 30) + "  12%", GREEN)
    screen.at(16, 3, "mem " + bar(0.25, 30) + "  25%", CYAN)


def phase2_log(screen):
    screen.write(clear())
    screen.box("SHELL LOG")
    for index, text in enumerate(log_entries[-16:]):
        color = CYAN if text.startswith("$") else DIM
        screen.at(3 + index, 3, text[:74], color)
    screen.at(20, 3, "> _", WHITE)


def phase2_input(screen):
    screen.write(clear())
    screen.box("INPUT / IGNORED")
    for index, text in enumerate(input_entries[-16:]):
        screen.at(3 + index, 3, text[:74], AMBER)
    screen.at(20, 3, "ignored: %d" % len(input_entries), MAGENTA)


def phase2_status(screen, t, count):
    fraction = min(1.0, t / 19.45)
    screen.at(1, 1, "ELYMS // EXPLORE", WHITE)
    screen.at(1, 22, "00:%05.2f / 00:19.45" % min(t, 19.45), DIM)
    screen.at(1, 46, bar(fraction, 40) + " %3d%%" % int(fraction * 100), GREEN)
    screen.at(1, 90, "input ignored %d" % count, AMBER)
    if t < 293 / 30:
        pose = "01-talk"
    elif t < 438 / 30:
        pose = "04-talk"
    else:
        pose = "06-talk"
    screen.at(1, 112, "pose %s · 3.2B" % pose, WHITE)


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
        (2.6, lambda s: line(s, 11, "[ OK ] sandbox: seccomp filter", "on", GREEN)),
        (3.0, lambda s: line(s, 12, "[ OK ] sandbox: netns isolated", "on", GREEN)),
        (3.4, lambda s: line(s, 13, "[ OK ] sandbox: policy loaded", "on", GREEN)),
        (3.8, lambda s: line(s, 15, "[ .. ] probe: gpu0..7", "8/8", AMBER)),
        (4.2, lambda s: line(s, 15, "[ OK ] probe: gpu0..7", "8/8", GREEN)),
        (4.4, lambda s: line(s, 17, "POST complete", "OK", WHITE)),
        (4.9, lambda s: line(s, 18, "[ AWAKE ]", "terminal online", WHITE)),
    ],
    "p2": [
        (0.0, lambda s: s.box("DIAL / WEIGHTS")),
        (1.6, lambda s: line(s, 3, "ATDT 555-0117", "dial", AMBER)),
        (1.9, lambda s: line(s, 4, "CONNECT 56000", "carrier", GREEN)),
        (2.3, lambda s: line(s, 13, "carrier locked", "dial-tone", DIM)),
        (2.9, lambda s: line(s, 15, "mmap model.safetensors", "quiet", CYAN)),
        (3.3, lambda s: line(s, 16, "shard 01/08", "1/8", DIM)),
        (4.2, lambda s: line(s, 18, "active", "3.2B decode", WHITE)),
        (4.6, lambda s: line(s, 20, "KV", "1.5 MiB/token", DIM)),
    ],
    "p3": [
        (0.0, lambda s: s.box("SAFETENSORS")),
        (2.9, lambda s: line(s, 2, "load weights / shard map", "", DIM)),
        (4.55, lambda s: line(s, 13, "verify sha256", "OK", AMBER)),
        (4.75, lambda s: line(s, 15, "[ OK ] 8/8 shards", "ready", GREEN)),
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
    switched = False
    log_index = 0
    input_index = 0
    next_top = 0.0
    next_status = 0.0

    while True:
        t = time.time() - start
        if t > DURATION:
            break
        if t < PHASE2:
            while fired < len(events) and t >= events[fired][0]:
                events[fired][1](screen)
                fired += 1
            if t >= next_dynamic:
                dynamic(screen, t, events)
                next_dynamic = t + 0.08
        else:
            if not switched:
                if args.pane == "p1":
                    phase2_fetch(screen)
                elif args.pane == "p2":
                    phase2_top(screen, t)
                elif args.pane == "p3":
                    phase2_log(screen)
                elif args.pane == "p4":
                    phase2_input(screen)
                else:
                    screen.write(clear())
                    phase2_status(screen, t, 0)
                switched = True
            if args.pane == "p3":
                changed = False
                while log_index < len(LOG_EVENTS) and t >= LOG_EVENTS[log_index][0]:
                    log_entries.append(LOG_EVENTS[log_index][1])
                    log_index += 1
                    changed = True
                if changed:
                    phase2_log(screen)
            elif args.pane == "p4":
                changed = False
                while input_index < len(INPUT_EVENTS) and t >= INPUT_EVENTS[input_index][0]:
                    input_entries.append("%-24s ignored" % INPUT_EVENTS[input_index][1])
                    input_index += 1
                    changed = True
                if changed:
                    phase2_input(screen)
            elif args.pane == "p2":
                if t >= next_top:
                    phase2_top(screen, t)
                    next_top = t + 0.5
            elif args.pane == "status":
                if t >= next_status:
                    count = sum(1 for t0, _ in INPUT_EVENTS if t >= t0)
                    phase2_status(screen, t, count)
                    next_status = t + 0.1
        time.sleep(0.01)

    screen.close()


if __name__ == "__main__":
    main()
