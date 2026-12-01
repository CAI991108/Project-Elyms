#!/usr/bin/env python3
"""Package the shot6 v0.0.2 2K base (#40 split: silent / sfx / bgm preview).

Inputs
  work/shot6/prototype/shot6-v2-p1-2k-1440p-silent.mp4   renderer master
  work/shot6/prototype/shot6-sfx.wav                     SFX stem (7.4 s)
  work/shot6/assets/shot5-2k-last.png                    shot5 2K f456
  assets/audio/...mp3                                    BGM source
  work/shot6/prototype/stills/ + shot6-v2-p1-2k-contact.png + -sheet.png

Outputs (base local; preview/contact/stills indexed in git)
  work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4
  work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-sfx.mp4       (base per #40)
  work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-bgm-preview.mp4
  work/shot6/base/v0.0.2-2k/shot6-v0.0.2-720p-preview.mp4
  work/shot6/base/v0.0.2-2k/stills/ + sheet + manifest.json + verify.json
  assets/shot6/v0.0.2-1440p/{MANIFEST.json,README.md,preview,contact,stills}
  assets/shot6/MANIFEST.json (updated)
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PROTO = ROOT / "work/shot6/prototype"
BASE = ROOT / "work/shot6/base/v0.0.2-2k"
ASSETS = ROOT / "assets/shot6/v0.0.2-1440p"
SILENT = PROTO / "shot6-v2-p1-2k-1440p-silent.mp4"
SFX = ROOT / "work/shot6/sfx/shot6-sfx.wav"
SEAM = ROOT / "work/shot6/assets/shot5-2k-last.png"
SRC = ROOT / "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"
CONTACT = PROTO / "shot6-v2-p1-2k-contact.png"
SHEET = PROTO / "shot6-v2-p1-2k-sheet.png"
STILLS = PROTO / "stills"
STILL_PICKS = [0, 35, 76, 130, 174, 186]
BGM_START = 71.610
BGM_GAIN = 0.832
SFX_GAIN = 0.832
FPS = 30
FRAMES = 222


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries",
         "stream=width,height,nb_read_frames,r_frame_rate,profile,level,pix_fmt",
         "-show_entries", "format=duration,size,bit_rate", "-of", "json",
         str(path)], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def frames(path):
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
        capture_output=True, text=True)
    return out


def extract(path, n, dest):
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf",
         "select=eq(n\\,%d)" % n, "-frames:v", "1", dest])
    return np.asarray(Image.open(dest).convert("RGB"), dtype=np.int16)


def main():
    for p in (SILENT, SFX, SEAM, SRC, CONTACT):
        if not p.exists():
            raise SystemExit("missing: " + str(p))
    BASE.mkdir(parents=True, exist_ok=True)
    (BASE / "stills").mkdir(exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "preview").mkdir(exist_ok=True)
    (ASSETS / "contact").mkdir(exist_ok=True)
    (ASSETS / "stills").mkdir(exist_ok=True)

    silent = BASE / "shot6-v0.0.2-1440p-silent.mp4"
    sfx = BASE / "shot6-v0.0.2-1440p-sfx.mp4"
    bgm_prev = BASE / "shot6-v0.0.2-1440p-bgm-preview.mp4"
    preview = BASE / "shot6-v0.0.2-720p-preview.mp4"
    shutil.copyfile(SILENT, silent)

    # #40 base: picture + SFX only, no BGM
    run(["ffmpeg", "-v", "warning", "-y", "-i", silent, "-i", SFX,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
         "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags",
         "+faststart", sfx])

    # preview only: the film's shot6 bed (BGM 71.610 + SFX) at film gains
    run(["ffmpeg", "-v", "warning", "-y", "-ss", "%.3f" % BGM_START,
         "-t", "%.3f" % (FRAMES / FPS), "-i", SRC, "-i", SFX,
         "-filter_complex",
         "[0:a]volume=%.4f[a];[1:a]volume=%.4f[b];"
         "[a][b]amix=inputs=2:normalize=0,alimiter=limit=0.95[out]"
         % (BGM_GAIN, SFX_GAIN),
         "-map", "[out]", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         BASE / "_shot6-preview.wav.m4a"])
    run(["ffmpeg", "-v", "warning", "-y", "-i", silent, "-i",
         BASE / "_shot6-preview.wav.m4a", "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags",
         "+faststart", bgm_prev])
    (BASE / "_shot6-preview.wav.m4a").unlink()

    run(["ffmpeg", "-v", "warning", "-y", "-i", bgm_prev, "-vf",
         "scale=1280:720", "-c:v", "libx264", "-preset", "medium", "-crf",
         "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", preview])

    # stills (2K native)
    for f in STILL_PICKS:
        src = STILLS / ("shot6-v2-p1-2k-%03d.png" % f)
        if not src.exists():
            raise SystemExit("missing still: " + str(src))
        dst = BASE / "stills" / ("shot6-%05.2fs-f%03d.png" % (f / FPS, f))
        shutil.copyfile(src, dst)
    shutil.copyfile(SHEET, BASE / "shot6-v0.0.2-sheet.png")

    # contact: the 4x4 2K review contact -> jpg for git
    contact = BASE / "shot6-v0.0.2-contact.jpg"
    Image.open(CONTACT).convert("RGB").save(contact, quality=92)

    # ---------- verify ----------
    p = probe(silent)
    stream = p["streams"][0]
    tmp = BASE / "_check.png"
    f0 = extract(silent, 0, tmp)
    tail = np.asarray(Image.open(SEAM).convert("RGB"), dtype=np.int16)
    seam_mae = float(np.abs(f0 - tail).mean())
    # clock stop: the bar clock area is identical on f186 and f190
    a = extract(silent, 186, tmp)[10:33, 1260:1380]
    b = extract(silent, 190, tmp)[10:33, 1260:1380]
    stop_mae = float(np.abs(a - b).mean())
    tmp.unlink(missing_ok=True)
    loud = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", bgm_prev, "-af",
         "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True).stderr
    head = loud[loud.rfind("{"):]
    loud = json.loads(head[:head.rfind("}") + 1])
    verify = dict(
        base="shot6-v0.0.2-1440p-sfx.mp4",
        silent=dict(file=silent.name, **{k: stream[k] for k in
                    ("width", "height", "profile", "level", "pix_fmt")},
                    frames=int(stream["nb_read_frames"]),
                    duration=float(p["format"]["duration"]),
                    size_bytes=int(p["format"]["size"]),
                    sha256=sha(silent)),
        sfx=dict(file=sfx.name, size_bytes=sfx.stat().st_size,
                 sha256=sha(sfx)),
        bgm_preview=dict(file=bgm_prev.name, size_bytes=bgm_prev.stat().st_size,
                         sha256=sha(bgm_prev), integrated_lufs=float(
                             loud["input_i"]), true_peak=float(loud["input_tp"])),
        preview=dict(file=preview.name, size_bytes=preview.stat().st_size,
                     sha256=sha(preview)),
        seam=dict(ref="work/shot6/assets/shot5-2k-last.png (shot5 2K f456)",
                  mae=round(seam_mae, 6)),
        clock_stop=dict(frames="186 vs 190", clock_area_mae=round(stop_mae, 6)),
        bar=dict(source="assets/bar/omarchy-shell-bar-2k-1.25x.png",
                 size="2560x33", date="周六 21 11月",
                 clock="14:47 -> 23:59 (f186 stopped)"),
        audio=dict(base="SFX only (7.4 s, no BGM) per #40",
                   preview="BGM 71.610 + SFX, film gains %.3f/%.3f"
                           % (BGM_GAIN, SFX_GAIN)),
    )
    (BASE / "verify.json").write_text(json.dumps(verify, indent=2) + "\n",
                                      encoding="utf-8")

    # manifest for the local base
    manifest = dict(
        version="0.0.2", shot="shot6", date="2026-11-22", resolution="2K",
        base=dict(file=sfx.name,
                  local_path=str(sfx.relative_to(ROOT)),
                  note="no-BGM base per #40 (picture + SFX)",
                  frames=FRAMES, duration=FRAMES / FPS,
                  size_bytes=sfx.stat().st_size, sha256=sha(sfx),
                  video="h264 High 2560x1440 30fps level 5.1",
                  audio="aac 48000 stereo 320k (SFX only)"),
        silent=dict(file=silent.name, local_path=str(silent.relative_to(ROOT)),
                    size_bytes=silent.stat().st_size, sha256=sha(silent)),
        bgm_preview=dict(file=bgm_prev.name,
                         local_path=str(bgm_prev.relative_to(ROOT)),
                         note="review only; the film lays the BGM once"),
        preview=dict(file=preview.name, size_bytes=preview.stat().st_size,
                     sha256=sha(preview)),
        contact=dict(file=contact.name, size_bytes=contact.stat().st_size,
                     sha256=sha(contact)),
        stills=[dict(file=str(dst.relative_to(BASE)),
                     size_bytes=dst.stat().st_size, sha256=sha(dst))
                for dst in sorted((BASE / "stills").glob("*.png"))],
        scale="S = 4/3: 1080p design layout x 4/3, native 2K glyphs",
        bar=verify["bar"],
        timeline=dict(frames="f3 still / f17 fastfetch / "
                      "f31 reminder / f44 cliamp / f58 photos2 / f72 nvim / "
                      "f86 nightlight / f100 notices / f113 btop+cmatrix / "
                      "f123 clear / f130 live / f142 ascii / f155 cava / "
                      "f169 photos3 13/16 / f176 dim / f186 stop clock / "
                      "f197 shutter / f215 sheet"),
        sound=dict(bgm_source=str(SRC.relative_to(ROOT)),
                   bgm_range="71.610-79.0 (film bed; base itself is SFX only)",
                   sfx="work/shot6/sfx/shot6-sfx.wav"),
        code="tools/shot6/prototype_shot6.py --pass1 --2k --master",
        build="tools/shot6/assemble_shot6_2k.py",
        previous="work/shot6/base/v0.0.1/shot6-v0.0.1-1080p-bgm-sfx.mp4 "
                 "(frozen; not superseded)",
        tag="pending review (shot6-v0.0.2)",
    )
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                        encoding="utf-8")

    # ---------- git-side assets ----------
    shutil.copyfile(preview, ASSETS / "preview/shot6-v0.0.2-720p-preview.mp4")
    shutil.copyfile(contact, ASSETS / "contact/shot6-v0.0.2-contact.jpg")
    for dst in sorted((BASE / "stills").glob("*.png")):
        shutil.copyfile(dst, ASSETS / "stills" / dst.name)
    amanifest = dict(
        version="0.0.2", shot="shot6", date="2026-11-22",
        base=dict(file=sfx.name, local_path=str(sfx.relative_to(ROOT)),
                  frames=FRAMES, duration=FRAMES / FPS,
                  size_bytes=sfx.stat().st_size, sha256=sha(sfx),
                  video="h264 High 2560x1440 30fps level 5.1",
                  audio="aac 48000 stereo 320k (SFX only, no BGM)"),
        silent=dict(file=silent.name, size_bytes=silent.stat().st_size,
                    sha256=sha(silent)),
        preview=dict(file="preview/shot6-v0.0.2-720p-preview.mp4",
                     size_bytes=(ASSETS / "preview" /
                                 "shot6-v0.0.2-720p-preview.mp4").stat().st_size,
                     sha256=sha(ASSETS / "preview" /
                                "shot6-v0.0.2-720p-preview.mp4")),
        contact=dict(file="contact/shot6-v0.0.2-contact.jpg",
                     size_bytes=(ASSETS / "contact" /
                                 "shot6-v0.0.2-contact.jpg").stat().st_size,
                     sha256=sha(ASSETS / "contact" /
                                "shot6-v0.0.2-contact.jpg")),
        stills=[dict(file="stills/" + dst.name, size_bytes=dst.stat().st_size,
                     sha256=sha(dst))
                for dst in sorted((ASSETS / "stills").glob("*.png"))],
        scale="S = 4/3 (1080p design layout, native 2K glyphs and bar)",
        bar=verify["bar"],
        sound="base = SFX only (#40); BGM is laid once in the film",
        code="tools/shot6/prototype_shot6.py --pass1 --2k --master",
        build="tools/shot6/assemble_shot6_2k.py",
        docs="docs/film/shots/shot-06.md + docs/film/shots/shot-06/2K-RENDER-2026-11-22.md",
        note="Base stays local; preview/contact/stills and this index are in git.",
    )
    (ASSETS / "MANIFEST.json").write_text(
        json.dumps(amanifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(verify, indent=2))
    print(manifest["base"])
    print(contact)


if __name__ == "__main__":
    main()
