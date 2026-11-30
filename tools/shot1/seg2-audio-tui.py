#!/usr/bin/env python3
"""AUDIO / PipeWire device discovery for the seg2 audio phase (80x22, glass)."""

import argparse
import math

import seg2_tui_base as U

W, H = 80, 22
RENDER_START = 8.60
RENDER_END = 12.90

DEVICES = (
    ("48", "AD107 HDMI Audio", "alsa", "48k/24", "2ch", "idle", "-inf"),
    ("49", "USB Composite", "alsa", "48k/24", "2ch", "active", "-6.0"),
    ("50", "Built-in Audio", "alsa", "48k/32", "2ch", "active", "-12.0"),
    ("51", "elyms-voice-bus", "virtual", "48k/32", "2ch", "linked", "+0.0"),
)
SOURCES = (
    ("44", "Built-in Analog", "alsa", "48k/32", "2ch", "running", "+0.0"),
    ("46", "USB Mono", "alsa", "48k/24", "1ch", "suspended", "-inf"),
    ("52", "voice-bus.in", "virtual", "48k/32", "2ch", "running", "+0.0"),
    ("53", "monitor.loopback", "virtual", "48k/32", "2ch", "running", "-3.0"),
)
SINKS = (
    ("34", "USB Analog", "alsa", "48k/24", "2ch", "running", "-6.0"),
    ("61", "HDMI / DP-1", "alsa", "48k/24", "2ch", "idle", "-inf"),
    ("60", "voice-bus.out", "virtual", "48k/32", "2ch", "running", "+0.0"),
)
CLIENTS = (
    ("72", "voiceStudio", "render", "48k/32", "2ch", "render", "42%"),
    ("73", "render-queue", "monitor", "48k/24", "2ch", "monitor", "42%"),
)
STATE_COLOR = {
    "running": U.GREEN, "active": U.GREEN, "linked": U.PINK,
    "render": U.YELLOW, "monitor": U.BLUE,
    "idle": U.OVERLAY, "suspended": U.YELLOW,
}


def reveal(t, start, end, count):
    return int(U.progress(t, start, end) * count)


def item(screen, row, ident, name, tag, fmt, ch, state, db, highlight=False):
    col = 2
    width = 78
    col = screen.at(row, col, "%3s " % ident, U.BLUE)
    col = screen.at(row, col, "%-24s" % name, U.PINK if highlight else U.TEXT)
    col = screen.at(row, col, "%-9s" % ("[" + tag + "]"), U.SAPPHIRE)
    col = screen.at(row, col, "%-8s" % fmt, U.TEAL)
    col = screen.at(row, col, "%-4s" % ch, U.OVERLAY)
    col = screen.at(row, col, "%-10s" % state, STATE_COLOR.get(state, U.OVERLAY))
    col = screen.at(row, col, "%5s" % db, U.PEACH)
    if col - 2 < width:
        screen.at(row, col, " " * (width - (col - 2)), None)


def blank(screen, row):
    screen.line(row, 2, "", None, 78)


def draw(screen, t, static):
    if static:
        U.box(screen, W, H, "AUDIO // PIPEWIRE 1.6.10", "graph 42 · 48 kHz")
        U.sep(screen, 3, W, "DEVICES")
        U.sep(screen, 8, W, "SOURCES")
        U.sep(screen, 13, W, "SINKS")
        U.sep(screen, 17, W, "CLIENTS")
        U.sep(screen, 20, W, "PROBE")

    screen.line(2, 2, "server pipewire-0 · 1.6.10 · quantum 128", U.SUBTEXT, 78)
    screen.at(2, 59, "48 kHz · 13/42 nodes", U.TEAL)

    locked = t >= 9.20
    shown = reveal(t, 8.45, 8.65, len(DEVICES))
    for i, row in enumerate(range(4, 8)):
        if i < shown:
            item(screen, row, *DEVICES[i], highlight=locked and DEVICES[i][1] == "elyms-voice-bus")
        else:
            blank(screen, row)

    shown = reveal(t, 8.65, 8.82, len(SOURCES))
    for i, row in enumerate(range(9, 13)):
        if i < shown:
            item(screen, row, *SOURCES[i], highlight=locked and "voice-bus" in SOURCES[i][1])
        else:
            blank(screen, row)

    shown = reveal(t, 8.82, 8.98, len(SINKS))
    for i, row in enumerate(range(14, 17)):
        if i < shown:
            item(screen, row, *SINKS[i], highlight=locked and "voice-bus" in SINKS[i][1])
        else:
            blank(screen, row)

    progress = U.progress(t, RENDER_START, RENDER_END)
    shown = reveal(t, 8.98, 9.15, len(CLIENTS))
    for i, row in enumerate(range(18, 20)):
        if i < shown:
            client = list(CLIENTS[i])
            if client[1] in ("voiceStudio", "render-queue"):
                client[6] = "%d%%" % int(progress * 100)
            item(screen, row, *client)
        else:
            blank(screen, row)

    if t >= 9.30:
        col = 2
        for text, color in (
            ("probe ", U.SUBTEXT), ("44.1/48/96k ok", U.GREEN),
            (" · 192k n/a ", U.OVERLAY), ("latency ", U.SUBTEXT),
            ("128f/2.67ms", U.PEACH), ("  hotplug ", U.SUBTEXT),
            ("+1", U.TEAL), ("  bus ", U.SUBTEXT),
            ("locked" if locked else "probing", U.PINK if locked else U.YELLOW),
        ):
            col = screen.at(21, col, text, color)
        if col - 2 < 78:
            screen.at(21, col, " " * (78 - (col - 2)), None)
    else:
        dots = "." * (1 + int(t * 4) % 4)
        screen.line(21, 2, "wpctl status --tree   pactl list short   probe" + dots, U.OVERLAY, 78)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-at", type=float, required=True)
    args = parser.parse_args()
    U.main_loop(args.start_at, 14.9, draw)


if __name__ == "__main__":
    main()
