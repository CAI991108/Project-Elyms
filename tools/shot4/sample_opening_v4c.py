#!/usr/bin/env python3
"""v4c: single continuous shot3 warning source + one red linescan, then f47 cover."""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm.mp4"
TMP = ROOT / "work/film/seam/_openv4c"
OUT = ROOT / "work/film/seam/shot3-4-opening-v4c-720p.mp4"
CONTACT = ROOT / "work/film/seam/shot3-4-opening-v4c-contact.png"
W, H, FPS = 1920, 1080, 30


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


def linescan(img, p):
    arr = np.asarray(img, dtype=np.int16).copy()
    y = int(H * p)
    arr[max(0, y - 3):y + 3] = (arr[max(0, y - 3):y + 3] * 0.45 +
                                np.array([255, 90, 130]) * 0.55).astype(np.int16)
    arr[::4] = (arr[::4] * 0.90).astype(np.int16)
    arr = (arr.astype(np.float32) * 0.90 +
           np.array([255, 30, 80], dtype=np.float32) * 0.10)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def make():
    TMP.mkdir(parents=True, exist_ok=True)
    warn = [Image.open(p).convert("RGB") for p in frames(41.0, 0.6, "warn")]
    cover = [Image.open(p).convert("RGB") for p in frames(42.567, 0.24, "cover")]
    out = []
    for i in range(47):
        out.append(warn[i % len(warn)])
    out += cover[:7]
    assert len(out) == 54
    d = TMP / "out"
    d.mkdir(exist_ok=True)
    for p in d.glob("*.png"):
        p.unlink()
    for i, im in enumerate(out):
        linescan(im, i / 53).save(d / ("f%03d.png" % i))
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(FPS),
         "-start_number", "0", "-i", str(d / "f%03d.png"),
         "-ss", "41.0", "-t", "1.8", "-i", str(V1),
         "-map", "0:v", "-map", "1:a",
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-c:a", "aac", "-b:a", "192k", "-shortest", str(OUT)], check=True)
    tw, th, gap, lab = 300, 169, 8, 26
    cols, rows, header = 6, 9, 46
    sw = cols * tw + (cols + 1) * gap
    sh = header + rows * (th + lab) + (rows + 1) * gap
    sheet = Image.new("RGB", (sw, sh), (12, 10, 20))
    dr = ImageDraw.Draw(sheet)
    fb = ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc', 17, index=2)
    ft = ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', 13, index=2)
    dr.text((gap, 10), 'v4c 41.0-42.8 / 54 frames - one warning source, one red linescan', font=fb, fill=(245, 238, 252))
    for i in range(54):
        im = Image.open(d / ("f%03d.png" % i)).convert('RGB')
        x = gap + (i % cols) * (tw + gap)
        y = header + gap + (i // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        dr.text((x + 2, y + th + 3), 'f%02d  %.3f s' % (i, 41 + i / 30), font=ft, fill=(222, 216, 238))
    sheet.save(CONTACT)
    print(OUT)
    print(CONTACT)


if __name__ == "__main__":
    make()
