#!/usr/bin/env python3
"""Two 0.8 s CRT switch previews for the Shot 4 cuts.

Cut A: 5.200 s  seg1 clean face -> seg2 clean pose desktop
Cut B: 12.800 s seg2 clean Elyms1 -> friendship B2 first frame

The CRT is 5 frames at 30 fps (0.167 s):
  -2  outgoing collapses to a 35% strip
  -1  outgoing collapses to a 10% strip
   0  full-frame flash (white A / pink-white B)
  +1  incoming expands to a 10% strip
  +2  incoming expands to a 35% strip

Run:
    work/shot2/.venv/bin/python tools/shot4/preview_crt.py
"""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "work/shot4/base/v0.0.1/shot4-v0.0.1-1080p-bgm.mp4"
OUT = ROOT / "work/shot4/transitions"
W, H, FPS = 1920, 1080, 30
CLIP = 0.8
CUT_LOCAL = 0.4


def crt_strip(img, amount, line=True):
    """amount = fraction of the frame height that remains."""
    h = max(2, int(H * amount))
    strip = img.resize((W, h), Image.LANCZOS).convert("RGB")
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    y = (H - h) // 2
    canvas.paste(strip, (0, y))
    if line:
        d = ImageDraw.Draw(canvas)
        d.line((0, H // 2 - 1, W, H // 2 - 1), fill=(255, 255, 255), width=2)
        d.line((0, H // 2 + 1, W, H // 2 + 1), fill=(190, 230, 255), width=1)
    return canvas


def crt_flash(color):
    return Image.new("RGB", (W, H), color)


def make(name, start, flash_color):
    cut_frame = int(round(CUT_LOCAL * FPS))
    tmp = OUT / ("_%s" % name)
    tmp.mkdir(parents=True, exist_ok=True)
    for p in tmp.glob("*"):
        p.unlink()
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % start,
         "-t", "%.3f" % CLIP, "-i", str(BASE),
         "-vf", "fps=%d" % FPS, "-frames:v", str(int(CLIP * FPS)),
         "-start_number", "0", str(tmp / "f%02d.png")], check=True)
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % start,
         "-t", "%.3f" % CLIP, "-i", str(BASE), "-vn",
         "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le",
         str(tmp / "audio.wav")], check=True)
    frames = []
    for k in range(int(CLIP * FPS)):
        img = Image.open(tmp / ("f%02d.png" % k)).convert("RGB")
        if k == cut_frame - 2:
            img = crt_strip(img, 0.35)
        elif k == cut_frame - 1:
            img = crt_strip(img, 0.10)
        elif k == cut_frame:
            img = crt_flash(flash_color)
        elif k == cut_frame + 1:
            img = crt_strip(img, 0.10)
        elif k == cut_frame + 2:
            img = crt_strip(img, 0.35)
        frames.append(img)
    video = OUT / ("%s.mp4" % name)
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
         "-i", str(tmp / "audio.wav"), "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k",
         "-shortest", "-movflags", "+faststart", str(video)],
        stdin=subprocess.PIPE)
    for img in frames:
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed: %s" % name)
    # 6x4 strip of the 24 frames, cut/transition frames boxed
    tw, th = 384, 216
    gap, lab = 8, 22
    cols, rows = 6, 4
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (14, 12, 24))
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 12, index=2)
    for k, img in enumerate(frames):
        x = gap + (k % cols) * (tw + gap)
        y = gap + (k // cols) * (th + lab + gap)
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 3, y + th + 3),
               "f%02d  %.3f s" % (k, start + k / FPS), font=ft,
               fill=(220, 214, 238))
        if cut_frame - 2 <= k <= cut_frame + 2:
            d.rectangle((x - 1, y - 1, x + tw, y + th),
                        outline=(255, 190, 120), width=2)
    strip = OUT / ("%s-strip.jpg" % name)
    sheet.save(strip, quality=92)
    for p in tmp.glob("*"):
        p.unlink()
    tmp.rmdir()
    print(video)
    print(strip)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make("crt-A-seg1-seg2", 4.8, (255, 255, 255))
    make("crt-B-seg2-friendship", 12.4, (255, 240, 248))
