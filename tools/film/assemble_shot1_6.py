#!/usr/bin/env python3
"""Assemble the current film progress: Shot 1-4 v4 + Shot 5 v0.0.1 + Shot 6 v0.0.1.

Video is concatenated with stream copy (all sources are 1920x1080/30fps H.264
High L4.2).

Audio is rebuilt in numpy from the three source tracks, placed back-to-back so
the music never leaves a hole:
  A (shot1-4)   at 0
  B (shot5)     at the end of A's *decoded* audio (A's AAC is ~68 ms shorter
                than its video; that is the same overlap the 1-5 cut used)
  C (shot6)     at the end of B
and padded to the video's 2369 frames with a 5 ms fade at each join (no click).

Do NOT use ffmpeg's acrossfade with [0:a]: input 0 is the concatenated video
file, so its audio is the whole film, not segment A.  That mistake put shot1's
music under shot5 and shot5's under shot6 in the first cut (v1).

Outputs (work/film, not git):
  renders/elyms-shot1-6-1080p-voice-bgm.mp4
  renders/elyms-shot1-6-720p-preview.mp4
  stills/elyms-shot1-6-contact.jpg
  stills/f-{...}.png
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm-v4.mp4"
B = ROOT / "work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4"
C = ROOT / "work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4"
OUT = ROOT / "work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4"
PREVIEW = ROOT / "work/film/renders/elyms-shot1-6-720p-preview.mp4"
TMP = ROOT / "work/film/renders/_shot1-6-video-copy.mp4"
LIST = ROOT / "work/film/shot1-6-concat.txt"
AUDIO = ROOT / "work/film/renders/_shot1-6-mix.wav"
STILLS = ROOT / "work/film/stills"
SR = 48000
FRAMES = 2369          # 1691 + 456 + 222
VIDEO_DUR = FRAMES / 30.0

CONTACT = [0.5, 10.0, 19.4, 26.3, 41.6, 46.8, 54.4, 56.3,
           58.0, 60.0, 63.7, 67.5, 71.6, 73.5, 75.7, 78.3]


def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def decode(path):
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                           "-ar", str(SR), "-f", "f32le", "-"],
                          capture_output=True, check=True)
    return np.frombuffer(proc.stdout, dtype=np.float32).reshape(-1, 2).copy()


def build_audio():
    a, b, c = decode(A), decode(B), decode(C)
    on = round(VIDEO_DUR * SR)
    total = len(a) + len(b) + len(c)
    print("A %.3f s  B %.3f s  C %.3f s  -> %.3f s (video %.3f s)" % (
        len(a) / SR, len(b) / SR, len(c) / SR, total / SR, VIDEO_DUR))
    out = np.zeros((max(total, on), 2), dtype=np.float32)
    out[:len(a)] += a
    out[len(a):len(a) + len(b)] += b
    out[len(a) + len(b):total] += c
    f = int(0.005 * SR)
    for at in (len(a), len(a) + len(b)):
        out[at - f:at] *= np.linspace(1, 0, f)[:, None]
        out[at:at + f] *= np.linspace(0, 1, f)[:, None]
    pcm = (np.clip(out[:on], -1, 1) * 32767).astype(np.int16)
    with wave.open(str(AUDIO), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return AUDIO


def main():
    for p in (A, B, C):
        if not p.exists():
            raise SystemExit("missing: " + str(p))
    LIST.write_text("file '%s'\nfile '%s'\nfile '%s'\n" % (A, B, C),
                    encoding="utf-8")
    run(["ffmpeg", "-v", "warning", "-y", "-f", "concat", "-safe", "0",
         "-i", str(LIST), "-an", "-c", "copy", str(TMP)])
    build_audio()
    run(["ffmpeg", "-v", "warning", "-y", "-i", str(TMP), "-i", str(AUDIO),
         "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-t", "%.6f" % VIDEO_DUR, "-movflags", "+faststart", str(OUT)])
    run(["ffmpeg", "-v", "warning", "-y", "-i", str(OUT),
         "-vf", "scale=1280:720", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(PREVIEW)])
    TMP.unlink(missing_ok=True)
    print(OUT)
    print(PREVIEW)
    STILLS.mkdir(parents=True, exist_ok=True)
    for t in CONTACT:
        run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", str(OUT),
             "-frames:v", "1", str(STILLS / ("f-%.1f.png" % t))])
    make_contact()


def make_contact():
    from PIL import Image, ImageDraw
    import sys
    sys.path.insert(0, str(ROOT / "tools/shot4"))
    import prototype_stack as ps
    tw, th = 384, 216
    gap, label = 10, 22
    cols = 4
    rows = (len(CONTACT) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(CONTACT):
        im = Image.open(STILLS / ("f-%.1f.png" % t)).convert("RGB")
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 4), "%.1f s" % t, font=ps.font(14, True),
               fill=(235, 225, 250))
    out = STILLS / "elyms-shot1-6-contact.jpg"
    sheet.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
