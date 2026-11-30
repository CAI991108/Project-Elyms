#!/usr/bin/env python3
"""Shared Catppuccin Mocha TUI helpers for the seg2 audio phase."""

import math
import sys
import time

ESC = "\x1b["
RESET = ESC + "0m"
TEXT = "38;2;205;214;244"
SUBTEXT = "38;2;166;173;200"
OVERLAY = "38;2;108;112;134"
SURFACE = "38;2;88;91;112"
BLUE = "38;2;137;180;250"
SAPPHIRE = "38;2;116;199;236"
TEAL = "38;2;148;226;213"
GREEN = "38;2;166;227;161"
YELLOW = "38;2;249;226;175"
PEACH = "38;2;250;179;135"
MAUVE = "38;2;203;166;247"
PINK = "38;2;245;194;231"
RED = "38;2;243;139;168"
LAVENDER = "38;2;180;190;254"

BARS = "▁▂▃▄▅▆▇█"


def clamp(value, lo=0.0, hi=1.0):
    return lo if value < lo else hi if value > hi else value


def progress(t, start, end):
    return clamp((t - start) / (end - start))


def bar(fraction, width):
    fraction = clamp(fraction)
    filled = int(round(fraction * width))
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def fmt(t):
    t = max(0.0, t)
    return "%02d:%05.2f" % (int(t) // 60, t % 60)


def pad(text, width):
    return text[:width].ljust(width)


class Screen:
    def __init__(self):
        self.out = sys.stdout
        self.buf = []
        self.out.write(ESC + "2J" + ESC + "?25l")
        self.out.flush()

    def at(self, row, col, text, color=None):
        if not text:
            return col
        self.buf.append(ESC + "%d;%dH" % (row, col))
        if color:
            self.buf.append(ESC + color + "m")
        self.buf.append(text)
        self.buf.append(RESET)
        return col + len(text)

    def line(self, row, col, text, color, width):
        return self.at(row, col, pad(text, width), color)

    def flush(self):
        self.out.write("".join(self.buf))
        self.out.flush()
        self.buf.clear()

    def close(self):
        self.out.write(RESET + ESC + "?25h")
        self.out.flush()


def box(screen, width, height, title, right=""):
    left = "┌─ " + title + " "
    right_part = (" " + right + " ┐") if right else "┐"
    fill = "─" * max(1, width - len(left) - len(right_part))
    screen.at(1, 1, left + fill + right_part, SURFACE)
    for row in range(2, height):
        screen.at(row, 1, "│", SURFACE)
        screen.at(row, width, "│", SURFACE)
    screen.at(height, 1, "└" + "─" * (width - 2) + "┘", SURFACE)


def sep(screen, row, width, title):
    left = "├─ " + title + " "
    fill = "─" * max(1, width - len(left) - 1)
    screen.at(row, 1, left + fill + "┤", SURFACE)


def main_loop(start_at, duration, draw, interval=0.10):
    screen = Screen()
    box_drawn = False
    while True:
        t = time.time() - start_at
        if t > duration + 0.4:
            break
        if t < 0:
            time.sleep(0.01)
            continue
        if not box_drawn:
            draw(screen, t, True)
            screen.flush()
            box_drawn = True
        else:
            draw(screen, t, False)
            screen.flush()
        time.sleep(interval)
    screen.close()
