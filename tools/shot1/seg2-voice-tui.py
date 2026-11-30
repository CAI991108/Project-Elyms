#!/usr/bin/env python3
"""VOICESTUDIO / formant + phoneme voice render for seg2 (80x45, glass)."""

import argparse
import bisect
import math

import seg2_tui_base as U

W, H = 80, 45
START = 8.35
TAKE_END = 14.51
RENDER_START = 8.60
RENDER_END = 12.90

PHONEME_SET = (
    ("a", "open", (700, 1220, 2600, 3400), "A"),
    ("e", "mid", (500, 1800, 2500, 3400), "E"),
    ("i", "close", (300, 2200, 3000, 3600), "I"),
    ("o", "mid", (500, 900, 2400, 3300), "O"),
    ("u", "close", (320, 800, 2200, 3200), "U"),
    ("m", "nasal", (250, 1100, 2200, 3200), "M"),
    ("n", "nasal", (250, 1500, 2500, 3300), "N"),
    ("s", "fricative", (0, 4000, 6000, 7000), "S"),
    ("t", "stop", (0, 1800, 2600, 3400), "T"),
    ("l", "liquid", (360, 1300, 2700, 3500), "L"),
    ("r", "liquid", (420, 1200, 1600, 2400), "R"),
    ("k", "stop", (0, 2000, 2800, 3800), "K"),
)
PATTERN = (0, 1, 2, 3, 4, 5, 0, 6, 7, 8, 1, 9, 2, 10, 3, 4, 11, 0, 1, 2, 3,
           4, 5, 6, 7, 8, 9, 1, 2, 3, 4, 0, 11, 10, 1, 2, 3, 4, 5, 6, 7)
PHONEMES = []
for index in range(42):
    stamp = RENDER_START + index * 0.14
    item = PHONEME_SET[PATTERN[index % len(PATTERN)]]
    PHONEMES.append((stamp,) + item)
TIMES = [entry[0] for entry in PHONEMES]
ROW_COLORS = (U.PINK, U.MAUVE, U.SAPPHIRE, U.BLUE, U.TEAL, U.TEAL, U.GREEN, U.GREEN)


def current_index(t):
    return max(0, min(len(PHONEMES) - 1, bisect.bisect_right(TIMES, t) - 1))


def current(t):
    return PHONEMES[current_index(t)]


def spectrogram(screen, t):
    for row in range(8):
        center = 7000 - row * 850
        for x in range(2, 78):
            tt = START + (x - 2) / 76.0 * (TAKE_END - START)
            index = current_index(tt)
            entry = PHONEMES[index]
            formants = entry[3]
            amp = 0.10
            for value in formants:
                amp += 0.85 * math.exp(-((center - value) / 430.0) ** 2)
            amp *= 0.82 + 0.18 * math.sin(tt * 9.0 + x * 0.63)
            amp += 0.06 * math.sin(x * 1.7 - tt * 7.0)
            amp = U.clamp(amp)
            screen.at(7 + row, x, U.BARS[int(amp * 7)], ROW_COLORS[row])


def playhead(screen, t):
    x = 2 + int(U.clamp((t - START) / (TAKE_END - START)) * 75)
    for row in range(7, 15):
        screen.at(row, x, "│", U.LAVENDER)


def draw(screen, t, static):
    if static:
        U.box(screen, W, H, "VOICESTUDIO // elyms-01", "take 03")
        U.sep(screen, 4, W, "TRANSPORT")
        U.sep(screen, 6, W, "FORMANT SPECTRUM")
        U.sep(screen, 15, W, "TRACKS")
        U.sep(screen, 20, W, "PHONEME STREAM")
        U.sep(screen, 31, W, "RENDER")
        U.sep(screen, 36, W, "LOG")

    col = 2
    col = screen.at(2, col, "voice-01", U.PINK)
    col = screen.at(2, col, " · elyms-01 · ", U.SUBTEXT)
    col = screen.at(2, col, "48 kHz / 24 bit", U.TEAL)
    col = screen.at(2, col, " · ", U.OVERLAY)
    col = screen.at(2, col, "stereo", U.TEAL)
    screen.at(2, 65, "take 03", U.PINK)

    col = 2
    col = screen.at(3, col, "segment 14.51 s", U.PEACH)
    col = screen.at(3, col, " · ", U.OVERLAY)
    col = screen.at(3, col, "220 Hz", U.PEACH)
    col = screen.at(3, col, " · formant ", U.SUBTEXT)
    col = screen.at(3, col, "16", U.PEACH)
    col = screen.at(3, col, " · phoneme ", U.SUBTEXT)
    col = screen.at(3, col, "42", U.PEACH)
    col = screen.at(3, col, " · viseme ", U.SUBTEXT)
    col = screen.at(3, col, "18", U.PEACH)

    col = 2
    col = screen.at(5, col, U.fmt(t), U.PEACH)
    col = screen.at(5, col, " / ", U.OVERLAY)
    col = screen.at(5, col, U.fmt(TAKE_END), U.SUBTEXT)
    col = screen.at(5, col, "   PLAY", U.GREEN)
    col = screen.at(5, col, "  3.37x", U.TEAL)
    col = screen.at(5, col, "  loop off", U.OVERLAY)
    col = screen.at(5, col, "  swing 0%", U.OVERLAY)

    spectrogram(screen, t)
    playhead(screen, t)

    entry = current(t)
    phoneme, kind, formants, viseme = entry[1], entry[2], entry[3], entry[4]
    col = 2
    col = screen.at(16, col, "VOICE    ", U.MAUVE)
    col = screen.at(16, col, "formant ", U.SUBTEXT)
    col = screen.at(16, col, "16", U.PEACH)
    col = screen.at(16, col, " · breath ", U.SUBTEXT)
    col = screen.at(16, col, "0.18", U.PEACH)
    col = screen.at(16, col, " · vibrato ", U.SUBTEXT)
    col = screen.at(16, col, "4.8 Hz", U.TEAL)
    col = screen.at(17, 2, "FORMANT  ", U.MAUVE)
    for label, value in zip(("F1", "F2", "F3", "F4"), formants):
        col = screen.at(17, col, label + " ", U.SUBTEXT)
        col = screen.at(17, col, "%-5d" % value, U.PEACH)
    col = screen.at(18, 2, "PHONEME  ", U.MAUVE)
    col = screen.at(18, col, "alignment ", U.SUBTEXT)
    col = screen.at(18, col, "42/42", U.TEAL)
    col = screen.at(18, col, " · viseme ", U.SUBTEXT)
    col = screen.at(18, col, "18", U.PEACH)
    col = screen.at(18, col, " · stress ", U.SUBTEXT)
    col = screen.at(18, col, "6", U.PEACH)
    col = screen.at(19, 2, "ROOM     ", U.MAUVE)
    col = screen.at(19, col, "early ", U.SUBTEXT)
    col = screen.at(19, col, "12 ms", U.PEACH)
    col = screen.at(19, col, " · tail ", U.SUBTEXT)
    col = screen.at(19, col, "0.8 s", U.PEACH)
    col = screen.at(19, col, " · width ", U.SUBTEXT)
    col = screen.at(19, col, "0.6", U.PEACH)

    index = current_index(t)
    start = max(0, index - 4)
    for offset in range(10):
        row = 21 + offset
        slot = start + offset
        if slot < len(PHONEMES):
            stamp, phon, kind, formants, viseme = PHONEMES[slot]
            is_current = slot == index
            col = 2
            col = screen.at(row, col, U.fmt(stamp), U.OVERLAY)
            col = screen.at(row, col, "  ", None)
            col = screen.at(row, col, "%-2s" % phon, U.PINK if is_current else U.TEAL)
            col = screen.at(row, col, "  ", None)
            col = screen.at(row, col, "%-10s" % kind, U.LAVENDER if is_current else U.SAPPHIRE)
            col = screen.at(row, col, "  F1 ", U.SUBTEXT)
            col = screen.at(row, col, "%-4d" % formants[0], U.PEACH)
            col = screen.at(row, col, " F2 ", U.SUBTEXT)
            col = screen.at(row, col, "%-4d" % formants[1], U.PEACH)
            col = screen.at(row, col, " viseme ", U.SUBTEXT)
            col = screen.at(row, col, "%-2s" % viseme, U.PINK)
            if col - 2 < 78:
                screen.at(row, col, " " * (78 - (col - 2)), None)
        else:
            screen.line(row, 2, "", None, 78)

    progress = U.progress(t, RENDER_START, RENDER_END)
    done = progress >= 1.0
    col = 2
    col = screen.at(32, col, U.bar(progress, 20) + " ", U.GREEN if done else U.YELLOW)
    col = screen.at(32, col, "%3d%%" % int(progress * 100), U.PEACH)
    col = screen.at(32, col, "   3.37x realtime   batch ", U.SUBTEXT)
    col = screen.at(32, col, "%02d/42" % int(progress * 42), U.TEAL)
    col = 2
    col = screen.at(33, col, "formant ", U.SUBTEXT)
    col = screen.at(33, col, "16", U.PEACH)
    col = screen.at(33, col, " · phoneme ", U.SUBTEXT)
    col = screen.at(33, col, "42/42", U.TEAL)
    col = screen.at(33, col, " · breath ", U.SUBTEXT)
    col = screen.at(33, col, "0.18", U.PEACH)
    col = screen.at(33, col, " · tail ", U.SUBTEXT)
    col = screen.at(33, col, "0.8s", U.PEACH)
    col = 2
    col = screen.at(34, col, "take 03  render  ", U.SUBTEXT)
    col = screen.at(34, col, "%.1fs / 14.5s" % max(0.0, min(t, RENDER_END) - RENDER_START), U.PEACH)
    col = screen.at(34, col, "   xrun ", U.SUBTEXT)
    col = screen.at(34, col, "0", U.GREEN)
    col = 2
    col = screen.at(35, col, "voice bus ", U.SUBTEXT)
    col = screen.at(35, col, "linked", U.PINK if t >= 8.90 else U.YELLOW)
    col = screen.at(35, col, " · 48k/32 · 128f · ", U.SUBTEXT)
    col = screen.at(35, col, "48 kHz", U.TEAL)

    log_lines = [
        (8.35, "voiceStudio 4.32 · take 03 · p06 card", U.BLUE),
        (8.60, "voice bus linked · 48k/32 · 128f", U.PINK),
        (8.72, "formant bank 16 loaded", U.SUBTEXT),
        (8.90, "phoneme alignment 42/42 · viseme 18", U.SUBTEXT),
        (10.44, "render batch 18/42 · 3.37x realtime", U.SUBTEXT),
        (10.87, "p05 performance · live monitoring", U.YELLOW),
        (12.90, "take 03 ok · -14.0 LUFS · -1.0 dBTP", U.GREEN),
        (13.80, "p04 · take 04 queued", U.OVERLAY),
    ]
    visible = [line for line in log_lines if t >= line[0]][-7:]
    for offset in range(7):
        row = 37 + offset
        if offset < len(visible):
            stamp, text, color = visible[offset]
            col = 2
            col = screen.at(row, col, U.fmt(stamp) + "  ", U.OVERLAY)
            screen.at(row, col, text, color)
            if col + len(text) - 2 < 78:
                screen.at(row, col + len(text), " " * (78 - (col + len(text) - 2)), None)
        else:
            screen.line(row, 2, "", None, 78)

    col = 2
    col = screen.at(44, col, "aether-voice · ", U.OVERLAY)
    col = screen.at(44, col, "take 03", U.PINK)
    col = screen.at(44, col, " · ", U.OVERLAY)
    col = screen.at(44, col, "48k/24", U.TEAL)
    col = screen.at(44, col, " · 128f · ", U.OVERLAY)
    col = screen.at(44, col, "-14.0 LUFS", U.PEACH)
    col = screen.at(44, col, " · ", U.OVERLAY)
    col = screen.at(44, col, "ok" if done else "rend", U.GREEN if done else U.YELLOW)
    if col - 2 < 78:
        screen.at(44, col, " " * (78 - (col - 2)), None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-at", type=float, required=True)
    args = parser.parse_args()
    U.main_loop(args.start_at, 14.9, draw)


if __name__ == "__main__":
    main()
