#!/usr/bin/env python3
"""Shot 3 -> Shot 4 seam: linescan/glitch transition.

The shot3 final warning and the shot4 opening warning are the same scene
rendered separately.  Instead of blending them, cover the seam with a
deliberate 0.30 s horizontal-linescan wipe + RGB/slice glitch + warning-box
jitter.  Shot4's seg2 tiling (5.2 s in) and B2 timing are untouched.

Outputs (work/film):
  seam/shot3-4-seam-glitch-720p.mp4
  seam/shot3-4-seam-compare-glitch.jpg
  renders/elyms-shot1-4-1080p-voice-bgm-v3.mp4
  renders/elyms-shot1-4-720p-preview-v3.mp4
  stills/elyms-shot1-4-contact-v3.jpg
"""

import math
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm.mp4"
V3 = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm-v3.mp4"
PREVIEW = ROOT / "work/film/renders/elyms-shot1-4-720p-preview-v3.mp4"
CONTACT = ROOT / "work/film/stills/elyms-shot1-4-contact-v3.jpg"
SEAM = ROOT / "work/film/seam"
SAMPLE = SEAM / "shot3-4-seam-glitch-720p.mp4"
COMPARE = SEAM / "shot3-4-seam-compare-glitch.jpg"
W, H, FPS = 1920, 1080, 30
START, END = 41.45, 41.75
SAMPLE_START, SAMPLE_DUR = 40.9, 1.6


def extract_frames(src, start, dur, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    for p in outdir.glob("*.png"):
        p.unlink()
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(src),
         "-ss", "%.4f" % start, "-t", "%.4f" % dur,
         "-start_number", "0", str(outdir / "f%03d.png")], check=True)
    return sorted(outdir.glob("*.png"))


def glitch(a, b, p, rng):
    # horizontal linescan wipe: shot3 above, shot4 below
    y = int(H * (0.08 + 0.84 * p))
    out = a.copy()
    out.paste(b, (0, y))
    arr = np.asarray(out, dtype=np.int16).copy()
    # broad slices
    for _ in range(7 + int(9 * math.sin(math.pi * p))):
        sy = rng.randrange(0, H - 40)
        sh = rng.randint(6, 40)
        dx = rng.randint(-int(8 + 24 * p), int(8 + 24 * p))
        arr[sy:sy + sh] = np.roll(arr[sy:sy + sh], dx, axis=1)
    # warning box (y ~ 380-570) gets stronger jitter
    for _ in range(5):
        sy = rng.randrange(380, 550)
        sh = rng.randint(5, 22)
        dx = rng.randint(-int(14 + 34 * p), int(14 + 34 * p))
        arr[sy:sy + sh] = np.roll(arr[sy:sy + sh], dx, axis=1)
    # RGB split
    d = int(2 + 7 * p)
    arr[:, :, 0] = np.roll(arr[:, :, 0], d, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -d, axis=1)
    # scanlines
    if p > 0.02:
        arr[::4] = (arr[::4] * (0.88 - 0.20 * p)).astype(np.int16)
    # red warning tint band
    y0, y1 = 380, 575
    band = arr[y0:y1].astype(np.float32)
    red = np.array([255, 30, 90], dtype=np.float32)
    band = band * 0.92 + red * 0.08 * p
    arr[y0:y1] = np.clip(band, 0, 255).astype(np.int16)
    # moving red/white scanline
    arr[max(0, y - 1):y + 2] = np.array([255, 210, 225], dtype=np.int16)
    arr[max(0, y + 2):y + 5] = (
        arr[max(0, y + 2):y + 5].astype(np.float32) * 0.55).astype(np.int16)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def make():
    SEAM.mkdir(parents=True, exist_ok=True)
    tmp = SEAM / "_src"
    frames = extract_frames(V1, START, 0.30, tmp)
    n = len(frames)
    # use a/b around the cut: a from the first half, b from the second
    a_frames = extract_frames(V1, START, 0.15, SEAM / "_a")
    b_frames = extract_frames(V1, 41.60, 0.15, SEAM / "_b")
    outdir = SEAM / "_out"
    outdir.mkdir(exist_ok=True)
    for p in outdir.glob("*.png"):
        p.unlink()
    for k in range(n):
        p = k / max(1, n - 1)
        rng = random.Random(7000 + k)
        a = Image.open(a_frames[min(k, len(a_frames) - 1)]).convert("RGB")
        b = Image.open(b_frames[min(k, len(b_frames) - 1)]).convert("RGB")
        img = glitch(a, b, p, rng)
        img.save(outdir / ("f%03d.png" % k))
    # seam sample: 40.9-42.5 with the glitched 0.30 s
    sample_frames = extract_frames(V1, SAMPLE_START, SAMPLE_DUR, SEAM / "_sample")
    # replace frames from 41.45 with the glitch
    for p in sample_frames:
        idx = int(p.stem[1:])
        t = SAMPLE_START + idx / FPS
        if START - 0.001 <= t < END - 0.001:
            k = min(n - 1, int((t - START) * FPS))
            src = outdir / ("f%03d.png" % k)
            p.write_bytes(src.read_bytes())
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(FPS),
         "-start_number", "0", "-i", str(SEAM / "_sample/f%03d.png"),
         "-i", str(V1), "-map", "0:v", "-map", "1:a?",
         "-ss", "0", "-t", "%.3f" % SAMPLE_DUR,
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "aac", "-b:a", "192k", "-shortest", str(SAMPLE)], check=True)
    # full v3: replace 0.30 s of v1, copy the rest, re-encode
    full = SEAM / "_full"
    full.mkdir(exist_ok=True)
    for p in full.glob("*.png"):
        p.unlink()
    all_frames = extract_frames(V1, 0.0, 56.4, full)
    for p in all_frames:
        idx = int(p.stem[1:])
        t = idx / FPS
        if START - 0.001 <= t < END - 0.001:
            k = min(n - 1, int((t - START) * FPS))
            p.write_bytes((outdir / ("f%03d.png" % k)).read_bytes())
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(FPS),
         "-start_number", "0", "-i", str(full / "f%03d.png"),
         "-i", str(V1), "-map", "0:v", "-map", "1:a?",
         "-t", "56.367", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
         "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(V3)],
        check=True)
    # preview
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(V3),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
         str(PREVIEW)], check=True)
    # contact: reuse v1 key times but from v3
    times = [0.0, 19.3, 19.5, 26.3, 26.5, 41.5, 41.7, 46.8, 54.4, 56.3]
    thumbs = []
    for t in times:
        p = SEAM / ("_c%.1f.png" % t)
        subprocess.run(
            ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % t,
             "-i", str(V3), "-frames:v", "1", "-update", "1", str(p)],
            check=True)
        thumbs.append((t, Image.open(p).convert("RGB")))
    tw, th, gap, lab = 384, 216, 10, 24
    cols = 5
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (16, 14, 28))
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 13, index=2)
    for i, (t, im) in enumerate(thumbs):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 4), "%.1f s" % t, font=ft,
               fill=(225, 218, 240))
    sheet.save(CONTACT, quality=92)
    print(SAMPLE, V3, PREVIEW, CONTACT, sep="\n")


if __name__ == "__main__":
    make()
