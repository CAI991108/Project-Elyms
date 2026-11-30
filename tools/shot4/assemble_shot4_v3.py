#!/usr/bin/env python3
"""Assemble Shot 4 v0.0.3 — rebase v0.0.1 + seg1-tail glitch.

Only the seg1 -> seg2 cut gets a transition.  The last 11 seg1 frames
(145-155, 4.833-5.166 s) break up into chunky pixels/particles with a
global RGB/slice glitch and a 1-3 px monitor shake.  The seg2 first frame
and its full tiling animation are untouched; seg2 -> friendship stays a
hard cut.

seg1 overload 5.20 + seg2 v3.3 7.59 + friendship B2 1.98.
No CRT.  Glitch A only, entirely inside seg1's tail.

Run:
    work/shot2/.venv/bin/python tools/shot4/assemble_shot4.py
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import random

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
BASE = ROOT / "work/shot4/base/v0.0.3"
ASSETS = ROOT / "assets/shot4"
OUT = BASE / "shot4-v0.0.3-1080p-bgm.mp4"
BGM = BASE / "shot4-bgm.wav"
PREVIEW = ASSETS / "preview/shot4-v0.0.3-720p-preview.mp4"
CONTACT = ASSETS / "contact/shot4-contact.jpg"
CONTACT_TIMES = [0.0, 1.0, 2.5, 4.0, 5.1, 5.3, 6.5, 8.0,
                 9.5, 11.0, 12.5, 12.9, 13.4, 14.0, 14.7]
GLITCH_START, GLITCH_END = 145, 155
GLITCH_STRIP = ASSETS / "contact/shot4-glitch-strip.jpg"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def glitch(img, p, seed):
    rng = random.Random(seed)
    arr = np.asarray(img.convert("RGB"), dtype=np.int16).copy()
    # chunky pixels
    block = max(1, int(1 + 15 * p))
    if block > 1:
        small = img.resize((max(1, W // block), max(1, H // block)),
                           Image.BILINEAR)
        arr = np.asarray(small.resize((W, H), Image.NEAREST),
                         dtype=np.int16).copy()
    src = arr.copy()
    # block scatter: each cell has its own threshold, so the face
    # breaks up progressively rather than all at once.
    gw, gh = 48, 27
    cw, ch = W // gw, H // gh
    out = src.copy()
    for gy in range(gh):
        for gx in range(gw):
            th = rng.random() * 0.75
            local = 0.0 if p <= th else (p - th) / (1.0 - th)
            if local <= 0:
                continue
            amp = int((2 + 12 * p) * local)
            dx = rng.randint(-amp, amp) if amp else 0
            dy = rng.randint(-max(1, amp // 2), max(1, amp // 2)) if amp else 0
            sx = min(max(0, gx * cw + dx), W - cw)
            sy = min(max(0, gy * ch + dy), H - ch)
            x, y = gx * cw, gy * ch
            out[y:y + ch, x:x + cw] = src[sy:sy + ch, sx:sx + cw]
    arr = out
    # horizontal slice tears
    for _ in range(int(2 + 7 * p)):
        y = rng.randrange(max(1, H - 8))
        h = rng.randint(2, 9)
        dx = rng.randint(-int(4 + 20 * p), int(4 + 20 * p))
        arr[y:y + h] = np.roll(arr[y:y + h], dx, axis=1)
    # global RGB split
    sh = int(1 + 5 * p)
    arr[:, :, 0] = np.roll(arr[:, :, 0], sh, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -sh, axis=1)
    # particles / grain
    for _ in range(int(220 * p)):
        x = rng.randrange(W)
        y = rng.randrange(H)
        s = rng.randint(1, 4)
        c = src[y, x] if rng.random() < 0.55 else (
            np.array([240, 240, 255], dtype=np.int16) if rng.random() < 0.5
            else np.array([20, 16, 32], dtype=np.int16))
        arr[y:y + s, x:x + s] = c
    # scanline breath
    if p > 0.05:
        arr[::4] = (arr[::4] * (0.92 - 0.12 * p)).astype(np.int16)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    # very slight whole-frame shake
    amp = int(1 + 2 * p)
    dx = rng.randint(-amp, amp)
    dy = rng.randint(-amp, amp)
    if dx or dy:
        canvas = Image.new("RGB", (W, H), (0, 0, 0))
        canvas.paste(img, (dx, dy))
        img = canvas
    return img


def render():
    seg1 = s1.Seg1Stage(W, "overload")
    seg2 = s2.Seg2Stage()
    b2 = fb.Stage(W, "b2")
    BASE.mkdir(parents=True, exist_ok=True)
    if not BGM.exists():
        raise SystemExit("missing BGM: %s" % BGM)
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
        if GLITCH_START <= i <= GLITCH_END:
            p = (i - GLITCH_START) / float(GLITCH_END - GLITCH_START)
            frame = glitch(frame, p, i)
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


def glitch_strip():
    # Render the 11 glitched seg1 frames directly; seeking into the encoded
    # base at 5.167 can land on the seg2 frame, so avoid it for the strip.
    stage = s1.Seg1Stage(W, "overload")
    frames = []
    for k, i in enumerate(range(GLITCH_START, GLITCH_END + 1)):
        p = (i - GLITCH_START) / float(GLITCH_END - GLITCH_START)
        im = glitch(stage.frame(i / FPS), p, i)
        frames.append((i, i / FPS, im))
    tw, th, gap, lab = 320, 180, 8, 20
    cols, rows = 6, 2
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + lab) + gap * (rows + 1)),
                      (14, 12, 24))
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 12, index=2)
    for k, (i, t, im) in enumerate(frames):
        x = gap + (k % cols) * (tw + gap)
        y = gap + (k // cols) * (th + lab + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 3, y + th + 3), "f%03d  %.3f s" % (i, t), font=ft,
               fill=(225, 218, 240))
    sheet.save(GLITCH_STRIP, quality=92)
    print(GLITCH_STRIP)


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
        "version": "0.0.3",
        "shot": "shot4",
        "date": "2026-11-20",
        "base": {
            "file": OUT.name,
            "previous": "work/shot4/base/v0.0.1/shot4-v0.0.1-1080p-bgm.mp4",
            "rejected": "work/shot4/base/v0.0.2/shot4-v0.0.2-1080p-bgm.mp4 (CRT)",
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
        "transition": {
            "kind": "global pixel/particle glitch + 1-3 px shake",
            "range": "seg1 frames 145-155 (4.833-5.166 s)",
            "seg2_start": "untouched; hard cut at 5.200",
            "seg2_friendship": "hard cut; no animation",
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
    glitch_strip()
    manifest()
