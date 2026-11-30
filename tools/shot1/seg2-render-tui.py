#!/usr/bin/env python3
"""RENDER / QUEUE + EBU R128 for the seg2 audio phase (80x22, glass)."""

import argparse
import math

import seg2_tui_base as U

W, H = 80, 22
RENDER_START = 8.60
RENDER_END = 12.90

TAKES = (
    ("01", "wakeup", "ok", "-14.2", "-1.1"),
    ("02", "theme", "ok", "-13.8", "-1.0"),
    ("03", "voice-01", "run", "-14.0", "-1.0"),
    ("04", "voice-02", "wait", "--", "--"),
)
STATUS_COLOR = {"ok": U.GREEN, "run": U.YELLOW, "wait": U.OVERLAY, "fail": U.RED}
SPECTRUM_COLOR = (U.TEAL, U.BLUE, U.SAPPHIRE, U.PINK)


def take_row(screen, row, ident, name, state, lufs, tp):
    col = 2
    col = screen.at(row, col, " %s  " % ident, U.BLUE)
    col = screen.at(row, col, "%-12s" % name, U.TEXT)
    col = screen.at(row, col, "%-6s" % state, STATUS_COLOR.get(state, U.OVERLAY))
    col = screen.at(row, col, "%8s %s" % (lufs, "LUFS"), U.PEACH)
    col = screen.at(row, col, "   %7s %s" % (tp, "dBTP"), U.TEAL)
    if col - 2 < 78:
        screen.at(row, col, " " * (78 - (col - 2)), None)


def spectrum(screen, t):
    for band, row in enumerate(range(10, 14)):
        for x in range(2, 78):
            u = (x - 2) / 76.0
            amp = 0.5 + 0.5 * math.sin(u * 19.0 + t * (2.6 + band * 0.9) + band * 1.7)
            amp *= 0.55 + 0.45 * math.sin(u * 6.0 - t * 1.3 + band)
            amp += 0.18 * math.sin(u * 41.0 - t * 5.0)
            amp = U.clamp(amp)
            index = int(amp * 7)
            screen.at(row, x, U.BARS[index], SPECTRUM_COLOR[band])


def draw(screen, t, static):
    if static:
        U.box(screen, W, H, "RENDER // QUEUE", "EBU R128 · 48 kHz")
        U.sep(screen, 3, W, "TAKES")
        U.sep(screen, 8, W, "LOUDNESS")
        U.sep(screen, 14, W, "RENDER")

    screen.line(2, 2, "render-queue · 48 kHz · 128f · 3.37x realtime", U.SUBTEXT, 78)
    screen.at(2, 48, "take 03 / 04", U.TEAL)

    progress = U.progress(t, RENDER_START, RENDER_END)
    done = progress >= 1.0
    for i, row in enumerate(range(4, 8)):
        ident, name, state, lufs, tp = TAKES[i]
        if ident == "03":
            state = "ok" if done else ("run" if t >= RENDER_START else "wait")
            if not done and t >= RENDER_START:
                lufs = "-14.0"
                tp = "-1.0"
        take_row(screen, row, ident, name, state, lufs, tp)

    col = 2
    col = screen.at(9, col, "I ", U.SUBTEXT)
    col = screen.at(9, col, "-14.0", U.GREEN)
    col = screen.at(9, col, "   LRA ", U.SUBTEXT)
    col = screen.at(9, col, "4.2", U.PEACH)
    col = screen.at(9, col, "   TP ", U.SUBTEXT)
    col = screen.at(9, col, "-1.0", U.TEAL)
    col = screen.at(9, col, "   range ", U.SUBTEXT)
    col = screen.at(9, col, "12.8 dB", U.PEACH)
    if col - 2 < 78:
        screen.at(9, col, " " * (78 - (col - 2)), None)

    spectrum(screen, t)

    col = 2
    col = screen.at(15, col, U.bar(progress, 20) + " ", U.GREEN if done else U.YELLOW)
    col = screen.at(15, col, "%3d%%" % int(progress * 100), U.PEACH)
    col = screen.at(15, col, "   3.37x realtime   batch ", U.SUBTEXT)
    col = screen.at(15, col, "%02d/42" % int(progress * 42), U.TEAL)
    if col - 2 < 78:
        screen.at(15, col, " " * (78 - (col - 2)), None)

    col = 2
    col = screen.at(16, col, "formant ", U.SUBTEXT)
    col = screen.at(16, col, "16", U.PEACH)
    col = screen.at(16, col, " · phoneme ", U.SUBTEXT)
    col = screen.at(16, col, "42/42", U.TEAL)
    col = screen.at(16, col, " · breath ", U.SUBTEXT)
    col = screen.at(16, col, "0.18", U.PEACH)
    col = screen.at(16, col, " · tail ", U.SUBTEXT)
    col = screen.at(16, col, "0.8s", U.PEACH)
    if col - 2 < 78:
        screen.at(16, col, " " * (78 - (col - 2)), None)

    log_lines = [
        (8.60, "take 03 start · voice-01 · 48k/32", U.BLUE),
        (8.72, "formant bank 16 loaded", U.SUBTEXT),
        (10.44, "batch 18/42 · 3.37x realtime", U.SUBTEXT),
        (10.87, "p05 performance · monitoring", U.YELLOW),
        (12.90, "take 03 ok · -14.0 LUFS · -1.0 dBTP", U.GREEN),
        (13.80, "take 04 queued · waiting for p04", U.OVERLAY),
    ]
    visible = [line for line in log_lines if t >= line[0]][-4:]
    for i, row in enumerate(range(17, 21)):
        if i < len(visible):
            stamp, text, color = visible[i]
            col = 2
            col = screen.at(row, col, U.fmt(stamp) + "  ", U.OVERLAY)
            screen.at(row, col, text, color)
            if col + len(text) - 2 < 78:
                screen.at(row, col + len(text), " " * (78 - (col + len(text) - 2)), None)
        else:
            screen.line(row, 2, "", None, 78)

    col = 2
    col = screen.at(21, col, "take 03 · voice-01   ", U.SUBTEXT)
    col = screen.at(21, col, "48 kHz", U.TEAL)
    col = screen.at(21, col, " · ", U.OVERLAY)
    col = screen.at(21, col, "stereo", U.TEAL)
    col = screen.at(21, col, " · ", U.OVERLAY)
    col = screen.at(21, col, "-14.0 LUFS", U.PEACH)
    col = screen.at(21, col, " · ", U.OVERLAY)
    col = screen.at(21, col, "render ok" if done else "rendering", U.GREEN if done else U.YELLOW)
    if col - 2 < 78:
        screen.at(21, col, " " * (78 - (col - 2)), None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-at", type=float, required=True)
    args = parser.parse_args()
    U.main_loop(args.start_at, 14.9, draw)


if __name__ == "__main__":
    main()
