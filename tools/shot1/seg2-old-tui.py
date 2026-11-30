#!/usr/bin/env python3
"""Replay seg1's wide TUI at its visual tail, then hold while it is pushed out.

seg1's last recorded tick is the TUI state at 4.88 s (12.5 Hz redraw) next to
character tick 147. Starting this pane at --base 4.88 makes the first seg2
frame match that tail frame; t keeps advancing (all values clamp) while the
window is moved off the canvas.
"""

import argparse
import importlib.util
import time
from pathlib import Path

from paths import WORK

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "seg1_tui_wide", HERE / "seg1-tui-wide.py"
)
wide = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wide)
lib = wide.lib


def draw(screen, pane, frames, t, state):
    if pane == "status":
        lib.draw_status(screen, t)
    elif pane == "p1":
        wide.draw_wide(screen, frames, t, state)
    elif pane == "p2":
        lib.draw_boot_pane(screen, t)
    elif pane == "p3":
        lib.draw_weights(screen, t)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pane", required=True, choices=["p1", "p2", "p3", "status"])
    parser.add_argument("--start-file", required=True)
    parser.add_argument("--ready", required=True)
    parser.add_argument("--thumbs", default=str(WORK / "cache/seg1-thumbs.bin"))
    parser.add_argument("--base", type=float, default=4.88)
    parser.add_argument("--hold", type=float, default=3.0)
    args = parser.parse_args()

    rows, cols = (1, 162) if args.pane == "status" else (
        (22, 162) if args.pane == "p1" else (22, 80)
    )
    screen = lib.Screen(rows, cols)
    frames = []
    if args.pane == "p1":
        fw, fh, tw, th, frames = lib.load_thumbs(args.thumbs)

    state = {}
    draw(screen, args.pane, frames, args.base, state)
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

    while time.time() < epoch:
        time.sleep(0.002)
    start = time.time()
    next_frame = start
    while time.time() - start < args.hold:
        t = args.base + (time.time() - start)
        draw(screen, args.pane, frames, t, state)
        next_frame += 0.08
        delay = next_frame - time.time()
        if delay > 0:
            time.sleep(delay)
    screen.close()


if __name__ == "__main__":
    main()
