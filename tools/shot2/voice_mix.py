#!/usr/bin/env python3
"""Mix the two trimmed voice clips into the silent shot2 master.

The voice sources live under work/shot2/audio/ (not tracked):
  hello-trim.mp3     — 'hello hello'   ~0.75 s
  greeting-trim.mp3  — '镜头对面的人 你好呀' ~2.31 s

Per #40 the base is **voice only** (no BGM); the BGM+voice mix is a
review-only preview.  Both audible voices sit at -12 dB; the BGM preview
sidechains the music under them so it can be listened to without the voice
disappearing.

Usage:
    python3 voice_mix.py
    python3 voice_mix.py --skip-bgm
"""

import argparse
import subprocess
from pathlib import Path

from paths import AUDIO, WORK
from profile import get_profile

P = get_profile()
DURATION = P.duration
HELLO_AT = 2.28       # voice starts inside the hello scramble; text locks 2.95
GREETING_AT = 3.36    # first bubble 3.35; voice ends ~5.63
HELLO_SIDECHAIN = 0.75
GREETING_SIDECHAIN = 0.60
VOICE_DB = -12.0
BGM_VOLUME = 0.78


def run(args):
    print(" ".join(str(a) for a in args))
    subprocess.run([str(a) for a in args], check=True)


def prepare_bgm():
    path = WORK / "audio/shot2-bgm.m4a"
    if path.exists():
        return path
    source = sorted(AUDIO.glob("*.mp3"))[0]
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", "19.45", "-t", "%.6f" % DURATION, "-i", str(source),
         "-vn", "-af",
         "afade=t=in:st=0:d=0.003,afade=t=out:st=%.6f:d=0.015"
         % (DURATION - 0.015),
         "-c:a", "aac", "-b:a", "320k", str(path)])
    return path


def build_voice_mix(hello, greeting, out):
    delay1 = int(HELLO_AT * 1000)
    delay2 = int(GREETING_AT * 1000)
    gain = 10 ** (VOICE_DB / 20.0)
    graph = (
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,"
        "adelay=%d|%d,volume=%.6f[v1];"
        "[1:a]aresample=48000,aformat=channel_layouts=stereo,"
        "adelay=%d|%d,volume=%.6f[v2];"
        "[v1][v2]amix=inputs=2:duration=longest:normalize=0,"
        "apad=whole_dur=%.6f,atrim=0:%.6f[a]"
    ) % (delay1, delay1, gain, delay2, delay2, gain, DURATION, DURATION)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(hello), "-i", str(greeting),
         "-filter_complex", graph, "-map", "[a]",
         "-c:a", "aac", "-b:a", "320k", str(out)])


def build_bgm_preview(voice_mix, bgm, out):
    graph = (
        "[0:a]volume=%.2f[bgm];"
        "[1:a]asplit=2[voice][sc];"
        "[bgm][sc]sidechaincompress=threshold=0.03:ratio=4:"
        "attack=10:release=300[bgmduck];"
        "[bgmduck][voice]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.95,apad=whole_dur=%.6f,atrim=0:%.6f[a]"
    ) % (BGM_VOLUME, DURATION, DURATION)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(bgm), "-i", str(voice_mix),
         "-filter_complex", graph, "-map", "[a]",
         "-c:a", "aac", "-b:a", "320k", str(out)])


def mux(silent, audio, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
         "-t", "%.6f" % DURATION, "-movflags", "+faststart", str(out)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hello", default=str(WORK / "audio/hello-trim.mp3"))
    ap.add_argument("--greeting", default=str(WORK / "audio/greeting-trim.mp3"))
    ap.add_argument("--silent", default=str(P.render("silent")))
    ap.add_argument("--skip-bgm", action="store_true")
    args = ap.parse_args()

    silent = Path(args.silent)
    if not silent.exists():
        raise SystemExit("missing silent master: " + str(silent))

    voice_mix = WORK / "audio/shot2-voice-mix.m4a"
    build_voice_mix(args.hello, args.greeting, voice_mix)
    voice = P.render("voice")
    mux(silent, voice_mix, voice)
    print("voice base:", voice)

    if not args.skip_bgm:
        bgm = prepare_bgm()
        bgm_mix = WORK / "audio/shot2-bgm-preview-mix.m4a"
        build_bgm_preview(voice_mix, bgm, bgm_mix)
        preview = P.render("bgm-preview")
        mux(silent, bgm_mix, preview)
        print("bgm preview:", preview)

    # 720p review copy from the voice base (no BGM).
    p720 = P.render("720p-preview")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(voice),
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
         str(p720)])
    print("720p preview:", p720)


if __name__ == "__main__":
    main()
