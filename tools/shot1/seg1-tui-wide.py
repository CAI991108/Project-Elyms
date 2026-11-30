#!/usr/bin/env python3
"""Shot 1 segment 1: Prism wide TUI variant B.

Layout (left block): one wide 160x22 pane on the top (filmstrip + framebuffer
+ pipeline), a compact self-check pane bottom-left, weights/runtime bottom-
right, and the status strip. The character/glass/overlay are owned by seg1.py.
"""

import argparse
import importlib.util
import struct
import sys
import time
from pathlib import Path

from paths import WORK

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("seg1_tui_prism", HERE / "seg1-tui-prism.py")
lib = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lib)

ESC = lib.ESC
TEXT = lib.TEXT
SUBTEXT1 = lib.SUBTEXT1
SUBTEXT0 = lib.SUBTEXT0
DIM = lib.DIM
WHITE = lib.WHITE
BORDER = lib.BORDER
GREEN = lib.GREEN
AMBER = lib.AMBER
YELLOW = lib.YELLOW
CYAN = lib.CYAN
SKY = lib.SKY
BLUE = lib.BLUE
SAPPHIRE = lib.SAPPHIRE
TEAL = lib.TEAL
PEACH = lib.PEACH
MAUVE = lib.MAUVE
PINK = lib.PINK
LAVENDER = lib.LAVENDER
RED = lib.RED
MAGENTA = lib.MAGENTA
STAGE_COLORS = lib.STAGE_COLORS
DURATION = lib.DURATION
PROGRESS_END = lib.PROGRESS_END
FRAMES = lib.FRAMES


def draw_strip(screen, frames, t, state):
    if not state.get("drawn"):
        count = 19
        for i in range(count):
            frame = int(round(i * (FRAMES - 1) / (count - 1)))
            img = lib.scale_img(frames[frame][1], 12, 12, 7, 8)
            screen.block_image(3, 3 + i * 8, img, 7, 8)
        state["drawn"] = True
        state["count"] = count
    count = state.get("count", 19)
    index = min(count - 1, int(t / DURATION * count))
    x = 3 + index * 8
    old = state.get("marker")
    if old:
        screen.at(old[0], old[1], " ")
    screen.at(5, x - 1, "▶", PINK)
    state["marker"] = (5, x - 1)


def draw_wide(screen, frames, t, state):
    screen.box("ELYMS // PRISM")
    frame = lib.frame_no(t)
    screen.at(2, 3, " " * (screen.cols - 4), BORDER)
    screen.at(2, 3, "contact-sheet-loading.png", SAPPHIRE)
    screen.at(2, 29, "awake-loading 198f / 160×90 / 30fps", SUBTEXT0)
    screen.at(2, 71, "frame %03d/148" % frame, PEACH)
    screen.at(2, 86, lib.phase(t), GREEN if t >= 3.5667 else MAUVE)
    draw_strip(screen, frames, t, state)
    screen.at(7, 3, "framebuffer 160×90", PEACH)
    screen.at(7, 24, "14,400 cells", TEAL)
    screen.at(7, 38, "dirty 1,024", YELLOW)
    screen.at(7, 51, "runs 96", TEAL)
    screen.at(7, 60, "prev 13,376", SUBTEXT0)
    idx = lib.tick(t)
    img = lib.scale_img(frames[idx][0], 32, 36, 40, 24)
    screen.block_image(8, 3, img, 40, 24)
    col = 46
    # Clear the right-hand stats area; lengths change with the phase.
    for row in range(8, 20):
        screen.at(row, col, " " * (160 - col), BORDER)
    stage = lib.stage(t)
    screen.at(8, col, "bundle", BLUE)
    screen.at(8, 53, "─▶", BORDER)
    screen.at(8, 56, "timeline", SAPPHIRE)
    screen.at(8, 65, "─▶", BORDER)
    screen.at(8, 68, "replayer", TEAL)
    screen.at(8, 77, "─▶", BORDER)
    screen.at(8, 80, "framebuffer", GREEN)
    screen.at(9, col, "PPM P6", SAPPHIRE)
    screen.at(9, 53, "#FF00FF", PINK)
    screen.at(9, 61, "148 ticks", TEAL)
    screen.at(9, 71, "keyed", MAUVE)
    screen.at(9, 77, "160×90", TEXT)
    screen.at(10, col, "ansi", YELLOW)
    screen.at(10, 51, "▀▄ truecolor", TEXT)
    screen.at(10, 64, "23.8 KB/frame", PEACH)
    screen.at(10, 78, "DECSET 2026", SUBTEXT0)
    screen.at(11, col, "foot", PEACH)
    screen.at(11, 51, "160×90 @5.5", TEXT)
    screen.at(11, 63, "640×1080", PEACH)
    screen.at(11, 72, "glass", MAUVE)
    screen.at(12, col, "frame %03d/148" % frame, PEACH)
    screen.at(12, 60, "tick %03d" % lib.tick(t), TEAL)
    screen.at(12, 70, lib.phase(t), GREEN if t >= 3.5667 else MAUVE)
    screen.at(13, col, "dirty 1,024", YELLOW)
    screen.at(13, 58, "runs 96", TEAL)
    screen.at(13, 66, "prev 13,376", SUBTEXT0)
    screen.at(13, 78, "bytes 23.8K", SAPPHIRE)
    screen.at(14, col, "contact-sheet-loading.png", SAPPHIRE)
    screen.at(14, 72, "contact-sheet.png", SAPPHIRE)
    screen.at(15, col, "glitch-scanline.png", MAUVE)
    screen.at(15, 66, "pose-03-loading.gif", PEACH)
    screen.at(16, col, "pose-04-idle 90f loop", GREEN)
    screen.at(16, 68, "key #FF00FF", PINK)
    screen.at(17, col, "replayer key → SGR 49 transparency", TEAL)
    screen.at(18, col, lib.bar(t / PROGRESS_END, 26) + " composite %3d%%" % int(min(1.0, t / PROGRESS_END) * 100), GREEN)
    screen.at(19, col, "loading 90f", YELLOW)
    screen.at(19, 58, "+", BORDER)
    screen.at(19, 60, "scanline 18f", PEACH)
    screen.at(19, 73, "+", BORDER)
    screen.at(19, 75, "pose-04 90f", GREEN)
    screen.at(20, 3, " " * 76, BORDER)
    screen.at(20, 3, "[ AWAKE ] terminal online" if t >= 4.75 else "contact → key → half-block → ansi",
             LAVENDER if t >= 4.75 else SUBTEXT0)
    screen.at(21, 3, "bundle v3 · src 198f → 148 ticks · 160×90 · 30fps · 4.94s", SUBTEXT0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pane", required=True)
    parser.add_argument("--variant", default="b")
    parser.add_argument("--start-file", required=True)
    parser.add_argument("--ready", required=True)
    parser.add_argument("--thumbs", default=str(WORK / "cache/seg1-thumbs.bin"))
    args = parser.parse_args()

    rows, cols = (1, 162) if args.pane == "status" else ((22, 162) if args.pane == "p1" else (22, 80))
    screen = lib.Screen(rows, cols)
    frames = []
    if args.pane == "p1":
        fw, fh, tw, th, frames = lib.load_thumbs(args.thumbs)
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
    if args.pane == "status":
        lib.draw_status(screen, 0.0)
    elif args.pane == "p1":
        draw_wide(screen, frames, 0.0, state)
    elif args.pane == "p2":
        lib.draw_boot_pane(screen, 0.0)
    elif args.pane == "p3":
        lib.draw_weights(screen, 0.0)

    while time.time() < epoch:
        time.sleep(0.002)
    start = time.time()
    next_frame = start
    while True:
        t = time.time() - start
        if t > DURATION:
            break
        if args.pane == "status":
            lib.draw_status(screen, t)
        elif args.pane == "p1":
            draw_wide(screen, frames, t, state)
        elif args.pane == "p2":
            lib.draw_boot_pane(screen, t)
        elif args.pane == "p3":
            lib.draw_weights(screen, t)
        next_frame += 0.08
        delay = next_frame - time.time()
        if delay > 0:
            time.sleep(delay)
    time.sleep(0.6)
    screen.close()


if __name__ == "__main__":
    main()
