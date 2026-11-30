#!/usr/bin/env python3
"""Render shot2 first-contact offline.

    ./render.py --still 2.7          # one PNG
    ./render.py --stills             # key stills + contact sheet
    ./render.py --video --preview    # silent picture master + 720p preview

The picture master is silent; run voice_mix.py afterwards to make the
voice-only base and the BGM preview.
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
DURATION = P.duration
FRAMES = P.frames
STILL_TIMES = [0.0, 0.25, 0.5, 0.75, 1.0, 1.3, 1.6, 1.9, 2.2, 2.5,
               2.75, 3.0, 3.2, 3.5, 4.1, 4.7, 5.3, 6.0, 6.8]


def still(t, path=None):
    idx = min(FRAMES - 1, max(0, round(t * FPS)))
    img = scene.shot().render(idx)
    path = path or P.still("shot2-%05.2f.png" % t)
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
    out = P.stills_dir / "shot2-contact.png"
    sheet.save(out)
    print(out)


def encode(preview=False):
    out = P.render("silent")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-v", "warning", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
        "-t", "%.6f" % DURATION, "-movflags", "+faststart", str(out),
    ]
    print(" ".join(cmd))
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    shot = scene.shot()
    for i in range(FRAMES):
        img = shot.render(i)
        proc.stdin.write(img.tobytes())
        if i % 20 == 0:
            print("frame %3d / %d" % (i, FRAMES), flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc:
        raise SystemExit("ffmpeg failed: %d" % rc)
    print(out)
    if preview:
        pv = P.render("720p-preview")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(out),
            "-vf", "scale=1280:720:flags=lanczos",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(pv),
        ], check=True)
        print(pv)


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
