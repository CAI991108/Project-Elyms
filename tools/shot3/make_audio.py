#!/usr/bin/env python3
"""Build Shot 3 v0.0.2 audio deliverables.

    work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-sfx.mp4       (base: picture+SFX)
    work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-bgm-preview.mp4
    work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-720p-preview.mp4
    work/shot3/base/v0.0.2/shot3-v0.0.2-sfx.wav

No BGM in the base (per #40).  The BGM preview reuses the already-mixed
v0.0.1 A/B preview mixes; it is review-only and is not the film bed.
"""

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from profile import get_profile  # noqa: E402
from paths import WORK  # noqa: E402

P = get_profile()
SILENT = P.render("silent")
SFX = P.render("sfx")
BGM_PREVIEW = P.render("bgm-preview")
PV = P.render("720p-preview")
AUDIO = WORK / "audio"
STEM = P.base_dir / ("%s-sfx.wav" % P.render_prefix)
TAIL = 0.033333


def run(args):
    print(" ".join(str(a) for a in args))
    subprocess.run([str(a) for a in args], check=True)


def build_stem():
    # 10.0 s A + 5.2 s B + 0.033 s tail = 15.233 s
    run(["ffmpeg", "-v", "error", "-y",
         "-i", str(AUDIO / "shot3-sfx.wav"),
         "-i", str(AUDIO / "shot3b-sfx.wav"),
         "-filter_complex",
         "[0:a][1:a]concat=n=2:v=0:a=1,aresample=48000,"
         "apad=pad_dur=%.6f[a]" % TAIL,
         "-map", "[a]", "-t", "%.6f" % P.duration,
         "-c:a", "pcm_s16le", str(STEM)])
    print(STEM)


def build_bgm_preview_audio():
    out = P.base_dir / ("%s-bgm-preview.m4a" % P.render_prefix)
    run(["ffmpeg", "-v", "error", "-y",
         "-i", str(AUDIO / "shot3-mix.m4a"),
         "-i", str(AUDIO / "shot3b-mix.m4a"),
         "-filter_complex",
         "[0:a][1:a]concat=n=2:v=0:a=1,aresample=48000,"
         "apad=pad_dur=%.6f[a]" % TAIL,
         "-map", "[a]", "-t", "%.6f" % P.duration,
         "-c:a", "aac", "-b:a", "320k", str(out)])
    print(out)
    return out


def mux(video, audio, out):
    run(["ffmpeg", "-v", "error", "-y",
         "-i", str(video), "-i", str(audio),
         "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-shortest", "-movflags", "+faststart", str(out)])
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-stem", action="store_true")
    args = ap.parse_args()
    if not SILENT.exists():
        raise SystemExit("missing silent master: %s" % SILENT)
    if not args.skip_stem:
        build_stem()
    mux(SILENT, STEM, SFX)
    preview_audio = build_bgm_preview_audio()
    mux(SILENT, preview_audio, BGM_PREVIEW)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(BGM_PREVIEW),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
         str(PV)])
    print(PV)


if __name__ == "__main__":
    main()
