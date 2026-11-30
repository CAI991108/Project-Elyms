#!/usr/bin/env python3
"""Render Shot 3 B (the 5.2 s chat-to-desktop hand-off) as a segment.

The canonical v0.0.2 master is ``render_master.py``; this is for B-only stills.
"""

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import scene_b  # noqa: E402
from profile import get_profile  # noqa: E402

P = get_profile()
W, H, FPS = P.out_w, P.out_h, 30
DURATION = 5.2
FRAMES = 156
STILL_TIMES = [0.0, 0.4, 0.6, 1.5, 1.8, 2.0, 2.2, 2.5,
               2.8, 2.95, 3.1, 3.35, 3.6, 4.3, 5.0]


def still(t):
    idx = min(FRAMES - 1, max(0, round(t * FPS)))
    img = scene_b.shot().render(idx)
    p = P.still("shot3b-%05.2f.png" % t)
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    print(p)
    return p


def stills():
    paths = [still(t) for t in STILL_TIMES]
    thumbs = [Image.open(p) for p in paths]
    cols, rows = 4, (len(thumbs) + 3) // 4
    tw, th = 480, 270
    sheet = Image.new("RGB", (cols * tw + 8 * (cols + 1),
                              rows * th + 8 * (rows + 1)), (17, 17, 27))
    for i, im in enumerate(thumbs):
        x = 8 + (i % cols) * (tw + 8)
        y = 8 + (i // cols) * (th + 8)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
    out = P.stills_dir / "shot3b-contact.png"
    sheet.save(out)
    print(out)


def encode():
    out = P.base_dir / ("%s-b-silent.mp4" % P.render_prefix)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "warning", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
           "-t", "%.6f" % DURATION, "-an", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    shot = scene_b.shot()
    for i in range(FRAMES):
        proc.stdin.write(shot.render(i).tobytes())
        if i % 30 == 0:
            print("frame %3d / %d" % (i, FRAMES), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--video", action="store_true")
    args = ap.parse_args()
    if args.still is not None:
        still(args.still)
    if args.stills:
        stills()
    if args.video:
        encode()


if __name__ == "__main__":
    main()
