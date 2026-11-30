#!/usr/bin/env python3
"""Shot 4 v0.0.4 opening sample: live shot3 warning -> click -> clean -> first cover.

41.0-41.6 shot3 live warning
41.6-41.9 shot4 head replaced with the shot3 warning (live)
41.9-42.1 click + warning collapse glitch
42.1-42.55 clean desktop background
42.56 first cover terminal
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm.mp4"
OUT = ROOT / "work/film/seam/shot3-4-opening-v4-720p.mp4"
TMP = ROOT / "work/film/seam/_openv4"
W, H = 1920, 1080
FPS = 30


def frames(start, dur, tag):
    d = TMP / tag
    d.mkdir(parents=True, exist_ok=True)
    for p in d.glob("*.png"):
        p.unlink()
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(V1),
         "-ss", "%.4f" % start, "-t", "%.4f" % dur,
         "-start_number", "0", str(d / "f%03d.png")], check=True)
    return sorted(d.glob("*.png"))


def glitch(img, p):
    arr = np.asarray(img, dtype=np.int16).copy()
    rng = np.random.default_rng(42 + int(p * 1000))
    for _ in range(8):
        y = int(rng.integers(0, H - 40))
        h = int(rng.integers(6, 40))
        dx = int(rng.integers(-30, 30))
        arr[y:y + h] = np.roll(arr[y:y + h], dx, axis=1)
    d = int(2 + 7 * p)
    arr[:, :, 0] = np.roll(arr[:, :, 0], d, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -d, axis=1)
    arr[::4] = (arr[::4] * 0.75).astype(np.int16)
    y0, y1 = 380, 575
    arr[y0:y1] = (arr[y0:y1] * 0.85).astype(np.int16)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def make():
    TMP.mkdir(parents=True, exist_ok=True)
    shot3 = [Image.open(p).convert("RGB") for p in frames(41.0, 0.6, "s3")]
    shot4 = [Image.open(p).convert("RGB") for p in frames(41.6, 1.2, "s4")]
    # shot4 head replaced by the shot3 live warning (41.3-41.6)
    live = shot3[-9:]
    out = []
    # 41.0-41.6
    out += shot3
    # 41.6-41.9: live warning
    out += live
    # 41.9-42.1: visible mouse cursor + click + collapse glitch
    d = ImageDraw.Draw(shot4[9])
    for k, im in enumerate(shot4[9:15]):
        frame = glitch(im, (k + 1) / 6).convert("RGB")
        dd = ImageDraw.Draw(frame)
        # pointer moves down-right toward the warning box
        px = 1130 + k * 8
        py = 610 - k * 12
        pts = [(px, py), (px + 16, py + 38), (px + 24, py + 28),
               (px + 36, py + 44), (px + 46, py + 38),
               (px + 34, py + 24), (px + 48, py + 20)]
        dd.polygon(pts, fill=(255, 255, 255), outline=(0, 0, 0))
        if k >= 2:
            dd.ellipse((px - 14, py - 14, px + 18, py + 18),
                       outline=(255, 80, 120), width=3)
        out.append(frame)
    # 42.1-42.55: clean background; take the clean part from shot4 near 0.96
    import sys
    sys.path.insert(0, str(ROOT / "tools/shot4"))
    import prototype_seg1 as s1
    clean = s1.Seg1Stage(1920, "overload").bg_clean
    for _ in range(14):
        out.append(clean.copy())
    # 42.56 first cover over clean bg (frame 28 is still the warning; start 29)
    for im in shot4[29:]:
        frame = im.copy()
        frame.paste(clean.crop((0, 430, W, 620)), (0, 430))
        out.append(frame)
    d = TMP / "out"
    d.mkdir(exist_ok=True)
    for p in d.glob("*.png"):
        p.unlink()
    for i, im in enumerate(out):
        im.save(d / ("f%03d.png" % i))
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(FPS),
         "-start_number", "0", "-i", str(d / "f%03d.png"),
         "-ss", "41.0", "-t", "1.8", "-i", str(V1),
         "-map", "0:v", "-map", "1:a",
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "aac", "-b:a", "192k", "-shortest", str(OUT)], check=True)
    print(OUT)


if __name__ == "__main__":
    make()
