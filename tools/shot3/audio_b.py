#!/usr/bin/env python3
"""Shot3B audio: BGM bed + close/collapse/terminal SFX.  No voice."""

import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shot3"))

import audio_mix as am  # noqa: E402

WORK_B = HERE.parents[1] / "work/shot3"
RENDERS = WORK_B / "renders"
DURATION = 5.2
BGM_START = 36.383
BGM_VOLUME = 0.55
SFX_VOLUME = 0.60


def build_sfx():
    buf = np.zeros(int(DURATION * am.SR) + am.SR, dtype=np.float32)
    # ONLY the character-exit SFX; no click / no collapse / no warning beeps.
    am.place(buf, am.glitch(0.35, 0.16), 1.85)
    am.place(buf, am.sweep(900, 90, 0.55, 0.12), 1.85)
    am.place(buf, am.whoosh(0.40, 0.10), 1.85)
    am.place(buf, am.click(1500, 0.04, 0.10), 1.90)
    am.place(buf, am.sweep(1200, 2400, 0.08, 0.05), 1.90)
    am.write_wav(WORK_B / "audio/shot3b-sfx.wav",
                 buf[:int(DURATION * am.SR)])


def run(args):
    print(" ".join(str(a) for a in args))
    subprocess.run([str(a) for a in args], check=True)


def main():
    (WORK_B / "audio").mkdir(parents=True, exist_ok=True)
    build_sfx()
    bgm_src = sorted((HERE.parents[1] / "assets/audio").glob("*.mp3"))[0]
    bgm = WORK_B / "audio/shot3b-bgm.m4a"
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", "%.3f" % BGM_START, "-t", "%.6f" % DURATION,
         "-i", bgm_src, "-vn", "-ar", "48000",
         "-af", "afade=t=in:st=0:d=0.004,"
                "afade=t=out:st=%.6f:d=0.020" % (DURATION - 0.020),
         "-c:a", "aac", "-b:a", "320k", bgm])
    sfx = WORK_B / "audio/shot3b-sfx.wav"
    mix = WORK_B / "audio/shot3b-mix.m4a"
    graph = ("[0:a]volume=%.3f[bgm];[1:a]volume=%.3f[sfx];"
             "[bgm][sfx]amix=inputs=2:duration=first:normalize=0,"
             "alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=7[aout]"
             ) % (BGM_VOLUME, SFX_VOLUME)
    run(["ffmpeg", "-v", "error", "-y", "-i", bgm, "-i", sfx,
         "-filter_complex", graph, "-map", "[aout]",
         "-t", "%.6f" % DURATION, "-ar", "48000",
         "-c:a", "aac", "-b:a", "320k", mix])
    silent = RENDERS / "shot3b-close-1080p-silent.mp4"
    out = RENDERS / "shot3b-close-1080p-bgm.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", mix,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
         "-shortest", "-movflags", "+faststart", out])
    bgm_only = RENDERS / "shot3b-close-1080p-bgm-only.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", bgm,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
         "-shortest", "-movflags", "+faststart", bgm_only])
    preview = RENDERS / "shot3b-close-720p-preview.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", out,
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-c:a", "copy", "-movflags", "+faststart", preview])
    print(out)


if __name__ == "__main__":
    main()
