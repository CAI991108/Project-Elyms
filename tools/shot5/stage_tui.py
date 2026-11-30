#!/usr/bin/env python3
"""Real foot/TUI stage for shot 5.

Renders c2 pose frames as truecolor half-blocks, so the stage pane can be
captured from a real Omarchy foot window (not a PIL mock).

Modes:
  stage : 0-7.382 s performance schedule (c02-01/04/05/08/02/07/06)
  host  : 0-7.848 s live cam, always c02-pose-02-real (talking loop)

The player waits for a start-epoch file so the recorder and the TUI share
one timeline.  It is intentionally small and dependency-light (PIL only).
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "assets/bundles/shot0-2026-11-13/units"
UNITS = {
    "idle": "c02-pose-01-idle",
    "real": "c02-pose-02-real",
    "wand": "c02-pose-04-real",
    "magic": "c02-pose-05-real",
    "close": "c02-pose-06-idle",
    "shut": "c02-pose-07-idle",
    "side": "c02-pose-08-idle",
    "full": "c02-pose-09-idle",
}
FRAMES = {}
for key, slug in UNITS.items():
    files = sorted((BUNDLE / slug / "frames").glob("*.ppm"))
    FRAMES[key] = [Image.open(str(p)).convert("RGB") for p in files]

RESET = "\x1b[0m"
HOME = "\x1b[H"
CLEAR = "\x1b[2J"


def pose_at(t, mode):
    if mode == "host":
        return "real"
    if t < 1.38:
        return "idle"
    if t < 2.31:
        return "wand"
    if t < 3.23:
        return "magic"
    if t < 3.45:
        return "side"
    if t < 3.68:
        return "real"
    if t < 3.95:
        return "side"
    if t < 5.08:
        return "shut"
    return "close"


def frame(key, t):
    frames = FRAMES[key]
    return frames[int(t * 30) % len(frames)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["stage", "host"], default="stage")
    ap.add_argument("--start-file", required=True)
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    cols, rows = shutil.get_terminal_size((100, 43))
    # leave one row for the header, one for breathing room
    img_cols = max(20, cols)
    img_rows = max(10, rows - 2)
    top = Image.new("RGB", (img_cols, img_rows * 2), (12, 10, 18))
    # wait for the host's start epoch
    start_file = Path(args.start_file)
    while not start_file.exists():
        time.sleep(0.01)
    with open(start_file, encoding="utf-8") as fh:
        epoch = float(fh.read().strip())
    sys.stdout.write("\x1b[?25l" + CLEAR)
    sys.stdout.flush()
    try:
        while True:
            t = time.monotonic() - epoch
            if t < 0:
                time.sleep(0.005)
                continue
            if args.mode == "stage" and t >= 7.382:
                break
            if args.mode == "host" and t >= 7.848:
                break
            key = pose_at(max(0.0, t), args.mode)
            src = frame(key, t)
            # cover-fit into the terminal image grid
            scale = max(img_cols / src.width, (img_rows * 2) / src.height)
            nw, nh = max(1, int(src.width * scale)), max(1, int(src.height * scale))
            im = src.resize((nw, nh), Image.NEAREST)
            x = (nw - img_cols) // 2
            y = (nh - img_rows * 2) // 2
            im = im.crop((x, y, x + img_cols, y + img_rows * 2))
            # header
            if args.mode == "stage":
                head = " stage://elyms   \x1b[38;2;255;92;119m● LIVE\x1b[0m  \x1b[38;2;160;150;190mtake %02d\x1b[0m" % (1 + int(t // 3.69))
            else:
                head = " ● LIVE   cam://elyms   \x1b[38;2;160;150;190mtalking\x1b[0m"
            out = [HOME, head, "\r\n"]
            px = im.load()
            for row in range(img_rows):
                parts = []
                last_fg = last_bg = None
                for col in range(img_cols):
                    r1, g1, b1 = px[col, row * 2]
                    r2, g2, b2 = px[col, row * 2 + 1]
                    fg = (r1, g1, b1)
                    bg = (r2, g2, b2)
                    if fg != last_fg:
                        parts.append("\x1b[38;2;%d;%d;%dm" % fg)
                        last_fg = fg
                    if bg != last_bg:
                        parts.append("\x1b[48;2;%d;%d;%dm" % bg)
                        last_bg = bg
                    parts.append("▀")
                out.append("".join(parts))
                out.append("\r\n")
            sys.stdout.write("".join(out))
            sys.stdout.flush()
            next_t = (int(t * args.fps) + 1) / args.fps
            delay = epoch + next_t - time.monotonic()
            if delay > 0:
                time.sleep(delay)
    finally:
        sys.stdout.write(RESET + "\x1b[?25h")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
