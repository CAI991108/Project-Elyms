#!/usr/bin/env python3
"""Assemble Shot 4 2K (v0.0.5) — 2560x1440 / 30 fps / 443 f.

Follows docs/film/shots/shot-04/2K-BUILD-2026-11-21.md §7:

    0-28    work/shot4/opening-2k/f000..f028.png     (29 f, shot3 handoff
            + cursor approach; click ripple is seg1's own)
    29-155  Seg1Stage(2560, "overload").frame(i/30)  (127 f)
    156-383 Seg2Stage(2560).frame((i-156)/30)        (228 f, 4/3 reflow)
    384-442 Stage(2560, "b2").frame((i-384)/30)      (59 f, 4/3 reflow)

The only transition is the seg1 tail glitch (global frames 145-155), now
parameterised for 2K: 2560x1440, 48x27 cells x 4/3 = 64x36, 4/3 block
sizes, scanline step 5, 2-4 px shake.  seg2 and B2 stay hard cuts.

Run:
    work/shot2/.venv/bin/python tools/shot4/assemble_shot4_2k.py

Outputs (local, work/ is gitignored):
    work/shot4/base/v0.0.5-2k/shot4-v0.0.5-1440p-bgm.mp4
    work/shot4/base/v0.0.5-2k/manifest.json
And the git-tracked index:
    assets/shot4/v0.0.5-1440p/{MANIFEST.json,preview,contact,stills}/
"""

import hashlib
import json
import random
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
W, H, FPS = 2560, 1440, 30
K = W / 1920.0
# Global frame indices: opening 0-28, seg1 29-155, seg2 156-383,
# B2 384-442.  seg1's stage clock starts at film t=0, so its first 29
# frames are the ones replaced by the opening handoff.
N_OPEN = 29
SEG1_END, SEG2_END, TOTAL = 156, 384, 443
N2, N3 = SEG2_END - SEG1_END, TOTAL - SEG2_END
OPENING = ROOT / "work/shot4/opening-2k"
BASE = ROOT / "work/shot4/base/v0.0.5-2k"
OUT = BASE / "shot4-v0.0.5-1440p-bgm.mp4"
BGM = ROOT / "work/shot4/base/v0.0.3/shot4-bgm.wav"
ASSETS = ROOT / "assets/shot4/v0.0.5-1440p"
GLITCH_START, GLITCH_END = 145, 155
CONTACT_TIMES = [0.0, 1.0, 2.5, 4.0, 5.1, 5.3, 6.5, 8.0,
                 9.5, 11.0, 12.5, 12.9, 13.4, 14.0, 14.7]
STILL_TIMES = [0.00, 4.60, 9.90, 12.87, 14.70]


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def glitch(img, p, seed):
    """2K version of assemble_shot4_v3.glitch(): all px lengths x4/3."""
    rng = random.Random(seed)
    gw, gh = int(round(48 * K)), int(round(27 * K))
    arr = np.asarray(img.convert("RGB"), dtype=np.int16).copy()
    # chunky pixels
    block = max(1, int(round((1 + 15 * p) * K)))
    if block > 1:
        small = img.resize((max(1, W // block), max(1, H // block)),
                           Image.BILINEAR)
        arr = np.asarray(small.resize((W, H), Image.NEAREST),
                         dtype=np.int16).copy()
    src = arr.copy()
    cw, ch = W // gw, H // gh
    out = src.copy()
    for gy in range(gh):
        for gx in range(gw):
            threshold = rng.random() * 0.75
            local = 0.0 if p <= threshold else (p - threshold) / (
                1.0 - threshold)
            if local <= 0:
                continue
            # cells stay ~40 px (48x27 -> 64x36), so the per-cell
            # displacement keeps its 1080p px value instead of x4/3;
            # otherwise the scatter swamps the face.
            amp = int((2 + 12 * p) * local)
            dx = rng.randint(-amp, amp) if amp else 0
            dy = (rng.randint(-max(1, amp // 2), max(1, amp // 2))
                  if amp else 0)
            sx = min(max(0, gx * cw + dx), W - cw)
            sy = min(max(0, gy * ch + dy), H - ch)
            x, y = gx * cw, gy * ch
            out[y:y + ch, x:x + cw] = src[sy:sy + ch, sx:sx + cw]
    arr = out
    # horizontal slice tears
    for _ in range(int(round((2 + 7 * p) * K))):
        y = rng.randrange(max(1, H - int(10 * K)))
        height = rng.randint(int(round(2 * K)), int(round(9 * K)))
        limit = int(round((4 + 20 * p) * K))
        dx = rng.randint(-limit, limit)
        arr[y:y + height] = np.roll(arr[y:y + height], dx, axis=1)
    # global RGB split
    sh = int(round((1 + 5 * p) * K))
    arr[:, :, 0] = np.roll(arr[:, :, 0], sh, axis=1)
    arr[:, :, 2] = np.roll(arr[:, :, 2], -sh, axis=1)
    # particles / grain (density follows area)
    for _ in range(int(round(220 * p * K * K))):
        x = rng.randrange(W)
        y = rng.randrange(H)
        size = max(1, int(round(rng.randint(1, 4) * K)))
        color = src[y, x] if rng.random() < 0.55 else (
            np.array([240, 240, 255], dtype=np.int16) if rng.random() < 0.5
            else np.array([20, 16, 32], dtype=np.int16))
        arr[y:y + size, x:x + size] = color
    # scanline breath, step 4 -> 5 at 2K
    if p > 0.05:
        arr[::max(1, int(round(4 * K)))] = (
            arr[::max(1, int(round(4 * K)))] * (0.92 - 0.12 * p)).astype(
                np.int16)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    # whole-frame shake: 1-3 px -> 2-4 px
    amp = max(2, int(round((1 + 2 * p) * K)))
    dx = rng.randint(-amp, amp)
    dy = rng.randint(-amp, amp)
    if dx or dy:
        canvas = Image.new("RGB", (W, H), (0, 0, 0))
        canvas.paste(img, (dx, dy))
        img = canvas
    return img


def opening_frames():
    paths = [OPENING / ("f%03d.png" % i) for i in range(N_OPEN)]
    missing = [p for p in paths if not p.exists()]
    if missing:
        raise SystemExit(
            "missing opening frames (%d): run "
            "work/shot2/.venv/bin/python tools/shot4/make_opening_2k.py"
            % len(missing))
    frames = [Image.open(p).convert("RGB") for p in paths]
    bad = [p.name for p, im in zip(paths, frames) if im.size != (W, H)]
    if bad:
        raise SystemExit("opening frames are not %dx%d: %s"
                         % (W, H, ", ".join(bad)))
    return frames


def ensure_seg2_tail(seg2):
    if not fb.TAIL_2K.exists():
        tail = seg2.frame((N2 - 1) / FPS)
        tail.save(fb.TAIL_2K)
        print("wrote", fb.TAIL_2K)


def render():
    openings = opening_frames()
    seg1 = s1.Seg1Stage(W, "overload")
    seg2 = s2.Seg2Stage(W)
    ensure_seg2_tail(seg2)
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
         "-profile:v", "high", "-level", "5.1", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-shortest", "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE)
    for i in range(TOTAL):
        if i < N_OPEN:
            frame = openings[i]
        elif i < SEG1_END:
            frame = seg1.frame(i / FPS)
        elif i < SEG2_END:
            frame = seg2.frame((i - SEG1_END) / FPS)
        else:
            frame = b2.frame((i - SEG2_END) / FPS)
        if frame.size != (W, H):
            frame = frame.resize((W, H), Image.LANCZOS)
        if GLITCH_START <= i <= GLITCH_END:
            p = (i - GLITCH_START) / float(GLITCH_END - GLITCH_START)
            frame = glitch(frame, p, i)
        proc.stdin.write(frame.convert("RGB").tobytes())
        if i % 30 == 0:
            print("frame %d / %d" % (i, TOTAL), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(OUT)


def preview():
    ASSETS.mkdir(parents=True, exist_ok=True)
    out = ASSETS / "preview/shot4-v0.0.5-720p-preview.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(OUT),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", str(out)], check=True)
    print(out)


def contact():
    out = ASSETS / "contact/shot4-contact.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = BASE / "_contact"
    tmp.mkdir(exist_ok=True)
    frames = []
    for i, t in enumerate(CONTACT_TIMES):
        path = tmp / ("%02d.png" % i)
        subprocess.run(
            ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % t,
             "-i", str(OUT), "-frames:v", "1", "-update", "1",
             str(path)], check=True)
        frames.append(Image.open(path).convert("RGB"))
    tw, th = 384, 216
    gap, label = 10, 24
    cols = 5
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (16, 14, 28))
    d = ImageDraw.Draw(sheet)
    ft = ImageFont.truetype(
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 13, index=2)
    for i, (im, t) in enumerate(zip(frames, CONTACT_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 4), "%.1f s" % t, font=ft,
               fill=(225, 218, 240))
    sheet.save(out, quality=92)
    for path in tmp.glob("*.png"):
        path.unlink()
    tmp.rmdir()
    print(out)


def stills():
    outdir = ASSETS / "stills"
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = BASE / "_still"
    tmp.mkdir(exist_ok=True)
    for t in STILL_TIMES:
        path = tmp / ("%.2f.png" % t)
        subprocess.run(
            ["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % t,
             "-i", str(OUT), "-frames:v", "1", "-update", "1",
             str(path)], check=True)
        dest = outdir / ("shot4-%.2f.png" % t)
        Image.open(path).convert("RGB").save(dest)
        print(dest)
    for path in tmp.glob("*.png"):
        path.unlink()
    tmp.rmdir()


def probe():
    meta = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate:stream=index,codec_name,profile,"
         "level,width,height,r_frame_rate,sample_rate,channels,bit_rate,"
         "nb_frames",
         "-of", "json", str(OUT)]).decode())
    video = next(s for s in meta["streams"] if s["codec_name"] == "h264")
    audio = next(s for s in meta["streams"] if s["codec_name"] == "aac")
    return meta, video, audio


def manifest():
    meta, video, audio = probe()
    preview_file = ASSETS / "preview/shot4-v0.0.5-720p-preview.mp4"
    contact_file = ASSETS / "contact/shot4-contact.jpg"
    still_files = sorted((ASSETS / "stills").glob("shot4-*.png"))
    verify_file = BASE / "verify.json"
    data = {
        "version": "0.0.5",
        "shot": "shot4",
        "date": "2026-11-22",
        "base": {
            "file": OUT.name,
            "previous": "work/shot4/base/v0.0.4/shot4-v0.0.4-1080p-bgm.mp4"
                        " (frozen 1080p cut; not superseded in git history)",
            "local_path": str(OUT.relative_to(ROOT)),
            "duration": round(float(meta["format"]["duration"]), 6),
            "frames": TOTAL,
            "size_bytes": int(meta["format"]["size"]),
            "sha256": sha256(OUT),
            "video": "h264 High 2560x1440 30fps level 5.1",
            "audio": "aac 48000 stereo 320k",
            "bit_rate": int(video.get("bit_rate", 0)),
        },
        "preview": {
            "file": "preview/shot4-v0.0.5-720p-preview.mp4",
            "size_bytes": preview_file.stat().st_size,
            "sha256": sha256(preview_file),
        },
        "contact": {
            "file": "contact/shot4-contact.jpg",
            "size_bytes": contact_file.stat().st_size,
            "sha256": sha256(contact_file),
        },
        "stills": [
            {
                "file": "stills/" + path.name,
                "size_bytes": path.stat().st_size,
                "sha256": sha256(path),
            }
            for path in still_files
        ],
        "verify": {
            "file": "verify.json",
            "note": "local acceptance report (seams / probe / opening)",
            "exists": verify_file.exists(),
        },
        "segments": [
            {"role": "opening / shot3 2K warning handoff + cursor",
             "duration": 0.967, "frames": N_OPEN,
             "source": "work/shot4/opening-2k/f000..f028.png"},
            {"role": "seg1 / overload",
             "duration": round((SEG1_END - N_OPEN) / FPS, 6),
             "frames": SEG1_END - N_OPEN,
             "source": "tools/shot4/prototype_seg1.py (overload, 2560)"},
            {"role": "seg2 / glass Hyprland + pose", "duration": 7.59,
             "frames": N2,
             "source": "tools/shot4/prototype_seg2.py (4/3 reflow, 2560)"},
            {"role": "friendship B2 on seg2 tail", "duration": 1.98,
             "frames": N3,
             "source": "tools/shot4/prototype_friendship_b2.py "
                       "(4/3 reflow, 2560)"},
        ],
        "total": round(TOTAL / FPS, 6),
        "scale": "S = 4/3 (1080p layout x 4/3, native 2K type)",
        "transition": {
            "kind": "global pixel/particle glitch + 2-4 px shake",
            "range": "seg1 frames 145-155 (4.833-5.166 s)",
            "seg2_start": "untouched; hard cut at 5.200",
            "seg2_friendship": "hard cut; no animation",
        },
        "bgm": {
            "source": "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨"
                      "Here we are again.mp3",
            "range": "41.610-56.380",
            "file": "shot4-bgm.wav",
        },
        "build_doc": "docs/film/shots/shot-04/2K-BUILD-2026-11-21.md",
        "code": "tools/shot4/assemble_shot4_2k.py",
        "docs": "docs/film/shots/shot-04.md",
        "work": "work/shot4/",
        "note": "Base stays local; preview, contact, stills and this index "
                "are in git.",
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
    stills()
    manifest()
