#!/usr/bin/env python3
"""Assemble Shot 4 v0.0.2 — 14.77 s / 1080p30 / BGM + CRT cuts.

Same three segments as v0.0.1, with the approved 5-frame CRT switch at
5.200 and 12.800 (collapse -> flash -> expand).  Total stays 443 frames.

Run:
    work/shot2/.venv/bin/python tools/shot4/assemble_shot4.py
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_friendship_b2 as fb  # noqa: E402
import prototype_seg1 as s1  # noqa: E402
import prototype_seg2 as s2  # noqa: E402

ROOT = s1.ROOT
W, H, FPS = 1920, 1080, 30
N1, N2, N3 = 156, 228, 59
TOTAL = N1 + N2 + N3
BASE = ROOT / "work/shot4/base/v0.0.2"
ASSETS = ROOT / "assets/shot4"
OUT = BASE / "shot4-v0.0.2-1080p-bgm.mp4"
BGM = BASE / "shot4-bgm.wav"
PREVIEW = ASSETS / "preview/shot4-v0.0.2-720p-preview.mp4"
CONTACT = ASSETS / "contact/shot4-contact.jpg"
CONTACT_TIMES = [0.0, 1.0, 2.5, 4.0, 5.1, 5.3, 6.5, 8.0,
                 9.5, 11.0, 12.5, 12.9, 13.4, 14.0, 14.7]
CRT_A = {154: ("strip", 0.35), 155: ("strip", 0.10),
         156: ("flash", (255, 255, 255)),
         157: ("strip", 0.10), 158: ("strip", 0.35)}
CRT_B = {382: ("strip", 0.35), 383: ("strip", 0.10),
         384: ("flash", (255, 240, 248)),
         385: ("strip", 0.10), 386: ("strip", 0.35)}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def crt_strip(img, amount):
    h = max(2, int(H * amount))
    strip = img.resize((W, h), Image.LANCZOS).convert("RGB")
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    canvas.paste(strip, (0, (H - h) // 2))
    d = ImageDraw.Draw(canvas)
    d.line((0, H // 2 - 1, W, H // 2 - 1), fill=(255, 255, 255), width=2)
    d.line((0, H // 2 + 1, W, H // 2 + 1), fill=(190, 230, 255), width=1)
    return canvas


def crt_flash(color):
    return Image.new("RGB", (W, H), color)


def render():
    seg1 = s1.Seg1Stage(W, "overload")
    seg2 = s2.Seg2Stage()
    b2 = fb.Stage(W, "b2")
    BASE.mkdir(parents=True, exist_ok=True)
    if not BGM.exists():
        import shutil
        shutil.copy2(ROOT / "work/shot4/base/v0.0.1/shot4-bgm.wav", BGM)
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
         "-r", str(FPS), "-i", "-",
         "-i", str(BGM),
         "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16",
         "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-shortest", "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE)
    for i in range(TOTAL):
        if i < N1:
            frame = seg1.frame(i / FPS)
        elif i < N1 + N2:
            frame = seg2.frame((i - N1) / FPS)
        else:
            frame = b2.frame((i - N1 - N2) / FPS)
        if frame.size != (W, H):
            frame = frame.resize((W, H), Image.LANCZOS)
        for crt in (CRT_A, CRT_B):
            if i in crt:
                mode, value = crt[i]
                frame = (crt_flash(value) if mode == "flash"
                         else crt_strip(frame, value))
                break
        proc.stdin.write(frame.convert("RGB").tobytes())
        if i % 60 == 0:
            print("frame %d / %d" % (i, TOTAL), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(OUT)


def preview():
    ASSETS.mkdir(parents=True, exist_ok=True)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(OUT),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", str(PREVIEW)], check=True)
    print(PREVIEW)


def contact():
    CONTACT.parent.mkdir(parents=True, exist_ok=True)
    tmp = BASE / "_contact"
    tmp.mkdir(exist_ok=True)
    frames = []
    for i, t in enumerate(CONTACT_TIMES):
        p = tmp / ("%02d.png" % i)
        subprocess.run(
            ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % t,
             "-i", str(OUT), "-frames:v", "1", str(p)], check=True)
        frames.append(Image.open(p).convert("RGB"))
    tw, th = 384, 216
    gap, lab = 10, 24
    cols = 5
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (16, 14, 28))
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 13, index=2)
    for i, (im, t) in enumerate(zip(frames, CONTACT_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 4), "%.1f s" % t, font=ft,
               fill=(225, 218, 240))
    sheet.save(CONTACT, quality=92)
    for p in tmp.glob("*.png"):
        p.unlink()
    tmp.rmdir()
    print(CONTACT)


def manifest():
    import subprocess as sp
    meta = json.loads(sp.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate:stream=index,codec_name,width,height,"
         "r_frame_rate,sample_rate,channels,bit_rate",
         "-of", "json", str(OUT)]).decode())
    v = next(s for s in meta["streams"] if s["codec_name"] == "h264")
    a = next(s for s in meta["streams"] if s["codec_name"] == "aac")
    data = {
        "version": "0.0.2",
        "shot": "shot4",
        "date": "2026-11-20",
        "base": {
            "file": OUT.name,
            "previous": "work/shot4/base/v0.0.1/shot4-v0.0.1-1080p-bgm.mp4",
            "local_path": str(OUT.relative_to(ROOT)),
            "duration": round(float(meta["format"]["duration"]), 3),
            "size_bytes": int(meta["format"]["size"]),
            "sha256": sha256(OUT),
            "video": "h264 1920x1080 30fps",
            "audio": "aac 48000 stereo 320k",
            "bit_rate": int(v.get("bit_rate", 0)),
        },
        "preview": {
            "file": "preview/shot4-v0.0.1-720p-preview.mp4",
            "size_bytes": PREVIEW.stat().st_size,
            "sha256": sha256(PREVIEW),
        },
        "contact": {
            "file": "contact/shot4-contact.jpg",
            "size_bytes": CONTACT.stat().st_size,
            "sha256": sha256(CONTACT),
        },
        "segments": [
            {"role": "seg1 / overload", "duration": 5.2, "frames": N1,
             "source": "tools/shot4/prototype_seg1.py (overload)"},
            {"role": "seg2 / glass Hyprland + pose", "duration": 7.59,
             "frames": N2, "source": "tools/shot4/prototype_seg2.py (v3.3)"},
            {"role": "friendship B2 on seg2 tail", "duration": 1.98,
             "frames": N3,
             "source": "tools/shot4/prototype_friendship_b2.py (b2)"},
        ],
        "total": 14.77,
        "transitions": {
            "crt_a": "5-frame CRT at 5.133-5.267 (seg1 clean face -> seg2)",
            "crt_b": "5-frame CRT at 12.733-12.867 (Elyms1 -> friendship B2)",
        },
        "bgm": {
            "source": "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3",
            "range": "41.610-56.380",
            "file": "shot4-bgm.wav",
        },
        "code": "tools/shot4/assemble_shot4.py",
        "docs": "docs/film/shots/shot-04.md",
        "work": "work/shot4/",
        "note": "Base stays local; preview, contact and this index are in git.",
    }
    (BASE / "manifest.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    (ASSETS / "MANIFEST.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(BASE / "manifest.json")
    print(ASSETS / "MANIFEST.json")


if __name__ == "__main__":
    render()
    preview()
    contact()
    manifest()
