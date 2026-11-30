#!/usr/bin/env python3
"""Build shot4 v0.0.4: v4c opening (29 frames) + shot4 v0.0.3 from frame 29.

The v4c opening is the shot3 live warning looped to 0.967 s with one moving
red linescan; frame 29 is the first cover.  Shot4 v0.0.3 from 29 on (overload,
seg1->seg2 glitch, friendship B2) is unchanged; BGM is reused.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm.mp4"
S4_3 = ROOT / "work/shot4/base/v0.0.3/shot4-v0.0.3-1080p-bgm.mp4"
S4_3_BGM = ROOT / "work/shot4/base/v0.0.3/shot4-bgm.wav"
OUTDIR = ROOT / "work/shot4/base/v0.0.4"
OUT = OUTDIR / "shot4-v0.0.4-1080p-bgm.mp4"
TMP = ROOT / "work/shot4/v0.0.4-build"
W, H, FPS = 1920, 1080, 30


def extract(src, start, dur, tag):
    d = TMP / tag
    d.mkdir(parents=True, exist_ok=True)
    for p in d.glob("*.png"):
        p.unlink()
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(src),
         "-ss", "%.4f" % start, "-t", "%.4f" % dur,
         "-start_number", "0", str(d / "f%03d.png")], check=True)
    return sorted(d.glob("*.png"))


def linescan(img, p):
    arr = np.asarray(img, dtype=np.int16).copy()
    y = int(H * p)
    arr[max(0, y - 3):y + 3] = (arr[max(0, y - 3):y + 3] * 0.45 +
                                np.array([255, 90, 130]) * 0.55).astype(np.int16)
    arr[::4] = (arr[::4] * 0.90).astype(np.int16)
    arr = (arr.astype(np.float32) * 0.90 +
           np.array([255, 30, 80], dtype=np.float32) * 0.10)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    # shot3 live warning source (18 frames, 41.0-41.6)
    warn = [Image.open(p).convert("RGB") for p in extract(V1, 41.0, 0.6, "warn")]
    # shot4 v0.0.3 all frames
    s4 = [Image.open(p).convert("RGB") for p in extract(S4_3, 0.0, 14.8, "s4")]
    n_open = 29  # 0.967 s
    frames = []
    for i in range(n_open):
        frames.append(linescan(warn[i % len(warn)], i / (n_open - 1)))
    frames += s4[n_open:]
    assert len(frames) == len(s4), (len(frames), len(s4))
    d = TMP / "out"
    d.mkdir(exist_ok=True)
    for p in d.glob("*.png"):
        p.unlink()
    for i, im in enumerate(frames):
        im.save(d / ("f%03d.png" % i))
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(FPS),
         "-start_number", "0", "-i", str(d / "f%03d.png"),
         "-i", str(S4_3_BGM),
         "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
    print(OUT)


if __name__ == "__main__":
    main()
