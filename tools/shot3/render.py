#!/usr/bin/env python3
"""Render Shot 3 A (the fake close) as a standalone 10 s segment.

The canonical v0.0.2 master is ``render_master.py`` (A+B+hold, 457 f).  This
script is for A-only stills / segment previews.

    ./render.py --still 6.2
    ./render.py --stills
    ./render.py --video --preview
"""

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import scene  # noqa: E402
from profile import get_profile  # noqa: E402

P = get_profile()
W, H, FPS = P.out_w, P.out_h, 30
DURATION = 10.0
FRAMES = 300
STILL_TIMES = [0.0, 0.9, 1.6, 1.9, 2.6, 3.2, 3.6, 4.0, 4.3, 5.6,
               5.95, 6.15, 6.4, 7.6, 8.5, 9.8]


def still(t, path=None):
    idx = min(FRAMES - 1, max(0, round(t * FPS)))
    img = scene.shot().render(idx)
    path = path or P.still("shot3-a-%05.2f.png" % t)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    print(path)
    return path


def stills():
    P.stills_dir.mkdir(parents=True, exist_ok=True)
    paths = [still(t) for t in STILL_TIMES]
    thumbs = [Image.open(p) for p in paths]
    cols, rows = 4, (len(thumbs) + 3) // 4
    tw, th = 480, 270
    sheet = Image.new("RGB", (cols * tw + 8 * (cols + 1),
                              rows * th + 8 * (rows + 1)), (17, 17, 27))
    for i, img in enumerate(thumbs):
        x = 8 + (i % cols) * (tw + 8)
        y = 8 + (i // cols) * (th + 8)
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y))
    out = P.stills_dir / "shot3-a-contact.png"
    sheet.save(out)
    print(out)


def encode(preview=False):
    out = P.base_dir / ("%s-a-silent.mp4" % P.render_prefix)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-v", "warning", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
        "-t", "%.6f" % DURATION, "-an", str(out),
    ]
    print(" ".join(cmd))
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    shot = scene.shot()
    for i in range(FRAMES):
        img = shot.render(i)
        proc.stdin.write(img.tobytes())
        if i % 30 == 0:
            print("frame %3d / %d" % (i, FRAMES), flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc:
        raise SystemExit("ffmpeg failed: %d" % rc)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    if args.still is not None:
        still(args.still)
    if args.stills:
        stills()
    if args.video:
        encode(preview=args.preview)


if __name__ == "__main__":
    main()
