#!/usr/bin/env python3
"""Render Shot 3 v0.0.2 at 2560x1440 (4/3) as one 457-frame master.

    ./render_master.py --still 5.20
    ./render_master.py --stills
    ./render_master.py --video --preview
    ./render_master.py --handoff          # 29 warning frames for shot4 2K

The picture master is silent.  Audio is built by ``make_audio.py`` (silent +
SFX base, BGM preview).  A is 300 frames; B is 156 frames (B0 is live, not a
copy of A's tail); one duplicate of B's last frame gives the 0.033 s hold.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import scene  # noqa: E402
import scene_b  # noqa: E402
from profile import get_profile  # noqa: E402

P = get_profile()
W, H, FPS = P.out_w, P.out_h, 30
A_FRAMES = 300
B_FRAMES = 156
TOTAL = 457
DURATION = P.duration
STILL_TIMES = [0.0, 0.20, 0.60, 1.75, 2.45, 3.95, 4.15, 4.85, 5.30,
               6.35, 7.50, 8.30, 10.00, 10.70, 11.85, 12.85, 12.95,
               13.35, 14.15, 15.20]
HANDOFF_FRAMES = 29


def frame_at(t):
    if t < 10.0:
        return scene.shot().render(min(A_FRAMES - 1, max(0, round(t * FPS))))
    return scene_b.shot().render(
        min(B_FRAMES - 1, max(0, round((t - 10.0) * FPS))))


def still(t, path=None):
    idx = min(TOTAL - 1, max(0, round(t * FPS)))
    img = frame_at(t)
    path = path or P.still("shot3-%05.2f.png" % t)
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
    out = P.contact_src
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
        "-t", "%.6f" % DURATION, "-an", "-movflags", "+faststart", str(out),
    ]
    print(" ".join(cmd))
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    a = scene.shot()
    b = scene_b.shot()
    for i in range(TOTAL):
        if i < A_FRAMES:
            img = a.render(i)
        elif i < A_FRAMES + B_FRAMES:
            img = b.render(i - A_FRAMES)
        else:
            img = b.render(B_FRAMES - 1)
        proc.stdin.write(img.tobytes())
        if i % 30 == 0:
            print("frame %3d / %d" % (i, TOTAL), flush=True)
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


def handoff():
    """Render the warning continuation that shot4's 2K opening consumes."""
    d = P.base_dir.parent.parent / "handoff-2k"
    d.mkdir(parents=True, exist_ok=True)
    b = scene_b.shot()
    for i in range(HANDOFF_FRAMES):
        t = 5.2 + i / FPS
        b.render_tail(t).save(d / ("f%03d.png" % i))
    out = d / "shot3-tail-2k-handoff-29f.mp4"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
        "-start_number", "0", "-i", str(d / "f%03d.png"),
        "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1",
        "-an", "-movflags", "+faststart", str(out),
    ], check=True)
    (d / "manifest.json").write_text(json.dumps({
        "shot": "shot3",
        "role": "warning handoff for shot4 2K",
        "frames": HANDOFF_FRAMES,
        "fps": FPS,
        "width": W,
        "height": H,
        "start_global": 41.610,
        "start_local_b": 5.2,
        "source": "tools/shot3/scene_b.py render_tail(t), t=5.2+i/30",
        "file": out.name,
    }, indent=2) + "\n")
    print(out)
    print(d / "manifest.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--handoff", action="store_true")
    args = ap.parse_args()
    if args.still is not None:
        still(args.still)
    if args.stills:
        stills()
    if args.video:
        encode(preview=args.preview)
    if args.handoff:
        handoff()


if __name__ == "__main__":
    main()
