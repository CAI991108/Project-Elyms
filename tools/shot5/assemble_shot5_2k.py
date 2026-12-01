#!/usr/bin/env python3
"""Assemble Shot 5 v0.0.2 2K — 2560x1440 / 30 fps / 457 f / 15.2333 s.

Follows docs/film/shots/shot-05/2K-BUILD-2026-11-22.md (s4 timeline, s5 products, s6
acceptance):

  * tools/shot5/prototype_shot5.py renders all 457 frames with
    Renderer(2560): design px x 4/3, native 2K type, the shot1 2K shell bar
    at 2560x33, no end fade (D1).
  * BGM = the song's 56.380-71.610 s window at 0.88; the SFX stem sits at
    0.85 (amix normalize=0, limiter 0.95) so the mix lands on the v0.0.1
    loudness (-14.0 LUFS / -6.6 dBFS peak) that the film cut already uses.
  * Audio is AAC 48 kHz stereo 320k; 457 f + 15.230 s audio are muxed
    WITHOUT -shortest, so the last frame survives and the container carries
    the 3 ms difference the build doc allows (15.2333 vs 15.230).

Run:
    work/shot2/.venv/bin/python tools/shot5/assemble_shot5_2k.py

Outputs (local, work/ is gitignored):
    work/shot5/base/v0.0.2-2k/shot5-v0.0.2-1440p-bgm.mp4
    work/shot5/base/v0.0.2-2k/manifest.json
    work/shot5/preview-2k/shot5-v0.0.2-720p-preview.mp4
    work/shot5/contact-2k/shot5-v0.0.2-contact.jpg
And the git-tracked index:
    assets/shot5/v0.0.2-1440p/{MANIFEST.json,preview,contact,stills}/
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_shot5 as p5  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "work/shot5/base/v0.0.2-2k"
OUT = BASE / "shot5-v0.0.2-1440p-bgm.mp4"
PREVIEW_WORK = ROOT / "work/shot5/preview-2k"
PREVIEW = PREVIEW_WORK / "shot5-v0.0.2-720p-preview.mp4"
CONTACT_WORK = ROOT / "work/shot5/contact-2k"
CONTACT = CONTACT_WORK / "shot5-v0.0.2-contact.jpg"
ASSETS = ROOT / "assets/shot5/v0.0.2-1440p"
BGM = ROOT / "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"
SFX = ROOT / "work/shot5/sfx/shot5-sfx.wav"
W, H, FPS = 2560, 1440, 30
TOTAL = 457
BGM_IN, BGM_OUT = 56.380, 71.610
BGM_GAIN, SFX_GAIN = 0.85, 0.85
STILL_TIMES = [0.60, 5.70, 8.60, 9.50, 10.20, 13.60]
CONTACT_TIMES = p5.STILL_TIMES


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def render():
    if not BGM.exists():
        raise SystemExit("missing BGM: %s" % BGM)
    if not SFX.exists():
        raise SystemExit("missing SFX: %s" % SFX)
    BASE.mkdir(parents=True, exist_ok=True)
    renderer = p5.Renderer(W)
    graph = (
        "[1:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,volume=%.3f,"
        "afade=t=in:st=0:d=0.004,afade=t=out:st=%.3f:d=0.020[bgm];"
        "[2:a]volume=%.3f[sfx];"
        "[bgm][sfx]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.95[aout]"
        % (BGM_IN, BGM_OUT, BGM_GAIN, (BGM_OUT - BGM_IN) - 0.020, SFX_GAIN)
    )
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
         "-r", str(FPS), "-i", "-",
         "-i", str(BGM), "-i", str(SFX),
         "-filter_complex", graph,
         "-map", "0:v", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16",
         "-profile:v", "high", "-level", "5.1", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         # no -shortest: the 457th frame (pts 15.2) must survive the
         # 15.230 s audio bed; the container then reads 15.2333 s and the
         # 3 ms difference is the one the build doc allows.
         "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE)
    for i in range(TOTAL):
        frame = renderer.frame(i / FPS)
        if frame.size != (W, H):
            frame = frame.resize((W, H), Image.LANCZOS)
        proc.stdin.write(frame.convert("RGB").tobytes())
        if i % 30 == 0:
            print("frame %d / %d" % (i, TOTAL), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(OUT)


def preview():
    PREVIEW_WORK.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-i", str(OUT),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", str(PREVIEW)], check=True)
    dest = ASSETS / "preview"
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / PREVIEW.name
    subprocess.run(["cp", "-f", str(PREVIEW), str(target)], check=True)
    print(target)


def contact():
    CONTACT_WORK.mkdir(parents=True, exist_ok=True)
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
    cols = 4
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (16, 14, 28))
    d = ImageDraw.Draw(sheet)
    font = p5.ps.font(13, True)
    for i, (im, t) in enumerate(zip(frames, CONTACT_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 4), "%.2f  /  %.2f" % (t, BGM_IN + t),
               font=font, fill=(225, 218, 240))
    sheet.save(CONTACT, quality=92)
    dest = ASSETS / "contact"
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / CONTACT.name
    subprocess.run(["cp", "-f", str(CONTACT), str(target)], check=True)
    for path in tmp.glob("*.png"):
        path.unlink()
    tmp.rmdir()
    print(target)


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
        dest = outdir / ("shot5-%.2f.png" % t)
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
    preview_file = ASSETS / "preview" / PREVIEW.name
    contact_file = ASSETS / "contact" / CONTACT.name
    still_files = sorted((ASSETS / "stills").glob("shot5-*.png"))
    verify_file = BASE / "verify.json"
    data = {
        "version": "0.0.2",
        "shot": "shot5",
        "date": "2026-11-22",
        "base": {
            "file": OUT.name,
            "previous": "work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4"
                        " (frozen 1080p review proxy; not superseded)",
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
            "file": "preview/" + PREVIEW.name,
            "size_bytes": preview_file.stat().st_size,
            "sha256": sha256(preview_file),
        },
        "contact": {
            "file": "contact/" + CONTACT.name,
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
            "note": "local acceptance report (probe / bar / fade / seams)",
            "exists": verify_file.exists(),
        },
        "segments": [
            {"role": "handoff / shot4 2K tail -> [ 好呀 ] -> collapse",
             "duration": 0.300, "frames": 9,
             "source": "work/shot5/assets/shot4-last-2k.png"},
            {"role": "seg1 / 拍 (stage + 4 stalls + shots + annotate)",
             "duration": 7.100, "frames": 213,
             "source": "tools/shot5/prototype_shot5.py scene_stage"},
            {"role": "seg2 / 留 (scrapbook + transcode + screensaver)",
             "duration": 2.767, "frames": 83,
             "source": "tools/shot5/prototype_shot5.py scene_keep"},
            {"role": "desktop (photo wall + live cam + selfie + widget)",
             "duration": 5.067, "frames": 152,
             "source": "tools/shot5/prototype_shot5.py scene_desktop"},
        ],
        "total": round(TOTAL / FPS, 6),
        "scale": "S = 4/3 (1080p design layout x 4/3, native 2K type; "
                 "c2 pose NEAREST)",
        "bar": {
            "source": "assets/bar/omarchy-shell-bar-2k-1.25x.png",
            "size": "2560x33 native (1080p proxy 1920x26 = 0.75x)",
            "date": "周六 21 11月",
            "clock": "14:32 (0.30-10.17) -> 14:47 (10.17-15.23)",
            "patch": "baked 16:01 glyph box only (2K x 1206-1352); the "
                     "coffee cup and the four weather icons stay",
        },
        "decisions": "D1 no end fade / D2 shot1 2K bar 14:32-14:47 / "
                     "D3 144px widget toast + 13.60 click / "
                     "D4 I LIKE ELYMS BTW 64px / D5 photo wall "
                     "14:32:07-14:45:46 / D7 3 clipboard shots / "
                     "D8 cam://elyms / D9 OCR text in the screenshot",
        "bgm": {
            "source": "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨"
                      "Here we are again.mp3",
            "range": "%.3f-%.3f" % (BGM_IN, BGM_OUT),
            "gain": BGM_GAIN,
            "sfx": "work/shot5/sfx/shot5-sfx.wav",
            "sfx_gain": SFX_GAIN,
            "mix": "amix normalize=0, alimiter 0.95, AAC 320k",
            "voice": False,
        },
        "build_doc": "docs/film/shots/shot-05/2K-BUILD-2026-11-22.md",
        "code": "tools/shot5/prototype_shot5.py",
        "assemble": "tools/shot5/assemble_shot5_2k.py",
        "check": "tools/shot5/check_shot5_2k.py",
        "review": "work/shot5/review-2k/ (local)",
        "docs": "docs/film/shots/shot-05.md",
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
