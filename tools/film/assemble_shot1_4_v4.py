#!/usr/bin/env python3
"""Assemble the current film progress: Shot 1 + 2 + 3 + 4.

Shot 4 is the v0.0.3 glitch cut.  The audio follows the existing shot1-3
film convention: concat the segment audio, loudnorm I=-16, alimiter 0.95.

Outputs (work/film, not git):
  renders/elyms-shot1-4-1080p-voice-bgm-v4.mp4
  renders/elyms-shot1-4-720p-preview-v4.mp4
  stills/elyms-shot1-4-contact-v4.jpg
  stills/f-*.png
"""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SEGMENTS = [
    ("shot1", ROOT / "work/shot1/renders/shot1-full-1080p-bgm.mp4"),
    ("shot2", ROOT / "work/shot2/renders/shot2-first-contact-1080p-voice-bgm.mp4"),
    ("shot3", ROOT / "work/shot3/base/v0.0.1/shot3-v0.0.1-1080p-bgm.mp4"),
    ("shot4", ROOT / "work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4"),
]
OUT = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm-v4.mp4"
PREVIEW = ROOT / "work/film/renders/elyms-shot1-4-720p-preview-v4.mp4"
STILLS = ROOT / "work/film/stills"
CONTACT = STILLS / "elyms-shot1-4-contact-v4.jpg"
TIMES = [0.0, 19.3, 19.5, 26.3, 26.5, 41.5, 41.7, 46.8, 54.4, 56.3]


def render():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    inputs = []
    for _, path in SEGMENTS:
        if not path.exists():
            raise SystemExit("missing: %s" % path)
        inputs += ["-i", str(path)]
    filters = []
    for i, _ in enumerate(SEGMENTS):
        filters.append(
            "[%d:v]scale=1920:1080:flags=lanczos,setsar=1,fps=30,"
            "format=yuv420p[v%d]" % (i, i))
    concat = "".join("[v%d]" % i for i in range(len(SEGMENTS)))
    audio = "".join("[%d:a]" % i for i in range(len(SEGMENTS)))
    filters.append("%sconcat=n=%d:v=1:a=0[v]" % (concat, len(SEGMENTS)))
    filters.append("%sconcat=n=%d:v=0:a=1[a]" % (audio, len(SEGMENTS)))
    filters.append("[a]loudnorm=I=-16:TP=-1.5:LRA=7,alimiter=limit=0.95[aout]")
    cmd = (["ffmpeg", "-v", "warning", "-y"] + inputs +
           ["-filter_complex", ";".join(filters),
            "-map", "[v]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "slow", "-crf", "16",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
            "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart", str(OUT)])
    subprocess.run(cmd, check=True)
    print(OUT)


def preview():
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(OUT),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", str(PREVIEW)], check=True)
    print(PREVIEW)


def contact():
    STILLS.mkdir(parents=True, exist_ok=True)
    frames = []
    for t in TIMES:
        p = STILLS / ("f-%.1f.png" % t)
        subprocess.run(
            ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % t,
             "-i", str(OUT), "-frames:v", "1", "-update", "1", str(p)],
            check=True)
        frames.append((t, Image.open(p).convert("RGB")))
    tw, th, gap, lab = 384, 216, 10, 24
    cols = 5
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (16, 14, 28))
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 13, index=2)
    for i, (t, im) in enumerate(frames):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 4), "%.1f s" % t, font=ft,
               fill=(225, 218, 240))
    sheet.save(CONTACT, quality=92)
    print(CONTACT)


if __name__ == "__main__":
    render()
    preview()
    contact()
