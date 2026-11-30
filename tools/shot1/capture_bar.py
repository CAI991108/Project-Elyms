#!/usr/bin/env python3
"""Capture the real Omarchy shell bar for compositing onto 2K shots.

The 1440p scene is recorded with the monitor at scale 1.0, so the live bar is
only 26 px tall.  For the film we want the real bar at the scene's UI scale
(1.25x): capture it once on workspace 9 with the monitor at scale 1.25, crop
the top strip, and composite that strip onto the shot master in post.

The capture includes the wallpaper behind the bar (the bar is transparent), so
it is meant to be pasted at the very top of the frame; the shot content starts
at BAR_H.

    python3 tools/shot1/capture_bar.py --scale 1.25 --height 33 \
        --out assets/bar/omarchy-shell-bar-2k-1.25x.png
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
import time
from pathlib import Path

import run as host
import profile as prof
from paths import ROOT

P = prof.get_profile()
WORKSPACE = 9


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scale", type=float, default=1.25)
    ap.add_argument("--height", type=int, default=33)
    ap.add_argument("--out", default=str(ROOT / "assets/bar/omarchy-shell-bar-2k-1.25x.png"))
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    previous_ws = None
    result = subprocess.run(["hyprctl", "activeworkspace", "-j"], capture_output=True, text=True)
    if result.returncode == 0:
        import json
        previous_ws = json.loads(result.stdout).get("id")

    with tempfile.TemporaryDirectory(prefix="bar-cap-") as tmp:
        full = Path(tmp) / "full.png"
        with prof.recording_scale(P, args.scale) as before:
            monitor = prof.pick_monitor(P)
            print("bar capture: scale %.2f -> %.2f, monitor %s %dx%d"
                  % (before, args.scale, monitor["name"], monitor["width"], monitor["height"]))
            host.dispatch("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
            host.dispatch("hl.dsp.cursor.move({ x = 10, y = 1500 })")
            time.sleep(1.2)
            subprocess.run(["grim", "-o", monitor["name"], str(full)], check=True)
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(full),
                 "-vf", "crop=%d:%d:0:0" % (monitor["width"], args.height),
                 str(out)],
                check=True,
            )
            if previous_ws is not None:
                host.dispatch("hl.dsp.focus({ workspace = %d })" % previous_ws)
    print("wrote", out)
    subprocess.run(["identify", str(out)])


if __name__ == "__main__":
    main()
