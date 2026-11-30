#!/usr/bin/env python3
"""Assemble the A1 full 3:44 EP: approved shot 1-6 cut + A1 screensaver coda.

Video
  stream-copy the approved 79.000 s master, then append the A1 coda
  rendered by tools/film/a1_coda.py.  2370 + 4350 = 6720 frames = 224.000 s.

Sound
  reuse work/film/renders/_ep-2k-mix.wav (built from the source track at
  0.010 s, one continuous BGM, -14.5 LUFS / TP -1.93).  The visual coda does
  not change the audio; the approved first 79 s audio is the same mix.

Outputs
  work/film/renders/elyms-ep-a1-1440p-voice-bgm.mp4
  work/film/renders/elyms-ep-a1-720p-preview.mp4
  work/film/renders/verify-ep-a1-2k.json
  work/film/stills/ep-a1/
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RENDERS = ROOT / "work/film/renders"
STILLS = ROOT / "work/film/stills/ep-a1"
MASTER = RENDERS / "elyms-shot1-6-1440p-voice-bgm.mp4"
CODA = RENDERS / "_coda-a1-2k-silent.mp4"
MIX = RENDERS / "_ep-2k-mix.wav"
VIDEO = RENDERS / "_ep-a1-2k-video.mp4"
OUT = RENDERS / "elyms-ep-a1-1440p-voice-bgm.mp4"
PREVIEW = RENDERS / "elyms-ep-a1-720p-preview.mp4"
VERIFY = RENDERS / "verify-ep-a1-2k.json"
DUR = 224.0
FRAMES = 6720
CONTACT = [0.5, 19.5, 41.6, 56.4, 71.6, 78.9, 79.5, 85.0, 100.0,
           110.0, 120.0, 135.0, 150.0, 165.0, 180.0, 195.0, 210.0,
           218.0, 223.5]


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def probe(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,nb_read_frames,r_frame_rate,"
         "profile,level,pix_fmt,color_space,color_transfer,color_primaries",
         "-show_entries", "format=duration,size,bit_rate", "-of", "json",
         str(path)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def measure_i(path):
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-af", "loudnorm=I=-14.5:TP=-1.5:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True)
    t = p.stderr
    h = t[t.rfind("{"):]
    d = json.loads(h[:h.rfind("}") + 1])
    return float(d["input_i"]), float(d["input_tp"]), float(d["input_lra"])


def frame(path, t, out):
    run(["ffmpeg", "-v", "error", "-y", "-ss", "%.4f" % t, "-i", str(path),
         "-frames:v", "1", "-update", "1", str(out)])
    return Image.open(out).convert("RGB")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_video():
    lst = RENDERS / "_ep-a1-concat.txt"
    lst.write_text("file '%s'\nfile '%s'\n" % (MASTER, CODA), encoding="utf-8")
    run(["ffmpeg", "-v", "warning", "-y", "-f", "concat", "-safe", "0",
         "-i", lst, "-c", "copy", "-an", VIDEO])


def mux():
    run(["ffmpeg", "-v", "warning", "-y", "-i", VIDEO, "-i", MIX,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", OUT])
    run(["ffmpeg", "-v", "warning", "-y", "-i", OUT, "-vf", "scale=1280:720",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", PREVIEW])


def stills_contact():
    STILLS.mkdir(parents=True, exist_ok=True)
    for t in CONTACT:
        im = frame(OUT, t, STILLS / ("ep-a1-%07.2f.png" % t))
        im.save(STILLS / ("ep-a1-%07.2f.png" % t))
    cols, rows = 5, 4
    tw, th, gap, lab = 480, 270, 10, 26
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(
        "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf", 16)
    for i, t in enumerate(CONTACT):
        im = Image.open(STILLS / ("ep-a1-%07.2f.png" % t)).convert("RGB")
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 5), "%.2f s" % t, font=f,
               fill=(235, 225, 250))
    sheet.save(STILLS / "ep-a1-contact.jpg", quality=92)


def verify():
    final = probe(OUT)
    prev = probe(PREVIEW)
    coda = probe(CODA)
    seams = {}
    for a, b in ((78.9, 79.0), (79.0, 79.033), (79.033, 79.1)):
        fa = frame(OUT, a, RENDERS / "_a1-seam-a.png")
        fb = frame(OUT, b, RENDERS / "_a1-seam-b.png")
        import numpy as np
        d = np.abs(np.asarray(fa, dtype=np.int16) - np.asarray(fb, dtype=np.int16))
        seams["%.3f->%.3f" % (a, b)] = {
            "mae": round(float(d.mean()), 3), "max": int(d.max())}
    fa = frame(OUT, 41.6, RENDERS / "_a1-first-a.png")
    fb = frame(MASTER, 41.6, RENDERS / "_a1-first-b.png")
    import numpy as np
    d = np.abs(np.asarray(fa, dtype=np.int16) - np.asarray(fb, dtype=np.int16))
    first79 = {"mae": round(float(d.mean()), 3), "max": int(d.max())}
    black = frame(OUT, 223.9, RENDERS / "_a1-black.png")
    import numpy as np
    black_mean = round(float(np.asarray(black).mean()), 2)
    i, tp, lra = measure_i(OUT)
    return dict(
        film="elyms-ep-a1-1440p-voice-bgm.mp4",
        duration=DUR, frames=FRAMES, fps=30,
        video=final, preview=prev, coda=coda,
        audio=dict(mix=str(MIX.relative_to(ROOT)), duration=224.0,
                   source="one continuous BGM; -14.5 LUFS target"),
        audio_measured=dict(i=i, tp=tp, lra=lra),
        seams=seams, first79_streamcopy=first79,
        black_223_9_mean=black_mean,
        sha256=sha256(OUT), bytes=OUT.stat().st_size,
        cuts_seconds=[0.0, 79.0, 224.0],
        sources=[str(MASTER.relative_to(ROOT)), str(CODA.relative_to(ROOT))],
    )


def main():
    for p in (MASTER, CODA, MIX):
        if not p.exists():
            raise SystemExit("missing %s" % p)
    print("frame axis", FRAMES, "frames", DUR, "s")
    build_video()
    mux()
    stills_contact()
    v = verify()
    VERIFY.write_text(json.dumps(v, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v[k] for k in
                      ("duration", "frames", "audio_measured", "seams",
                       "first79_streamcopy", "black_223_9_mean")}, indent=2))
    print(OUT)
    print(PREVIEW)
    print(VERIFY)


if __name__ == "__main__":
    main()
