#!/usr/bin/env python3
"""Shot3 audio: BGM bed + UI sound effects.  No voice in this version.

The three raw voice clips are retired; the click/pop/error palette from the
first cut is reused and extended with heavier impacts for clicks 4-6, the
sticker send, and the final dead click.
"""

import subprocess
import wave
from pathlib import Path

import numpy as np

from paths import AUDIO, RENDERS, WORK

DURATION = 10.0
BGM_START = 26.383
BGM_VOLUME = 0.55
SFX_VOLUME = 0.60
CLICKS = [1.75, 2.10, 2.45, 3.10, 3.50, 3.90]
POPS = [1.89, 2.24, 2.80, 3.22, 3.62, 3.96]
STICKER_PLACE0 = 5.90
STICKER_AT = 6.05
STICKER_LOCK = 6.35
SR = 44100


def write_wav(path, a, sr=SR):
    a = np.clip(a, -1, 1)
    w = wave.open(str(path), "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((a * 32767).astype("<i2").tobytes())
    w.close()


def place(buf, sound, at):
    i = int(at * SR)
    j = min(len(buf), i + len(sound))
    if i < len(buf):
        buf[i:j] += sound[:j - i]


def click(freq=1300, dur=0.045, amp=0.18):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 90)
    noise = np.random.default_rng(int(freq)).normal(0, 1, n) * np.exp(-t * 260)
    return amp * (0.75 * np.sin(2 * np.pi * freq * t) + 0.45 * noise) * env


def pop(freq=560, dur=0.075, amp=0.16):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq + 160 * (t / dur)
    phase = 2 * np.pi * np.cumsum(f) / SR
    return amp * np.sin(phase) * np.exp(-t * 55)


def error(dur=0.14, amp=0.10):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 22)
    return amp * (np.sign(np.sin(2 * np.pi * 200 * t)) * 0.5 +
                  np.sign(np.sin(2 * np.pi * 267 * t)) * 0.3) * env


def sweep(f0, f1, dur, amp=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur)
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2
    return amp * np.sin(phase) * env


def thud(dur=0.22, amp=0.26):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 18)
    return amp * (np.sin(2 * np.pi * 78 * t) * 0.8 +
                  np.sin(2 * np.pi * 117 * t) * 0.25) * env


def boom(dur=0.55, amp=0.34):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 7)
    return amp * (np.sin(2 * np.pi * 52 * t) * 0.85 +
                  np.sin(2 * np.pi * 104 * t) * 0.30) * env


def glitch(dur=0.32, amp=0.20):
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(9)
    noise = rng.normal(0, 1, n)
    # crude sample-and-hold for a digital stutter
    hold = np.repeat(noise[::40], 40)[:n]
    env = np.exp(-t * 9) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t) ** 2)
    return amp * hold * env


def whoosh(dur=0.40, amp=0.14):
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(21)
    noise = rng.normal(0, 1, n)
    kernel = np.ones(80) / 80
    noise = np.convolve(noise, kernel, "same")
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return amp * noise * env


def build_sfx():
    buf = np.zeros(int(DURATION * SR) + SR, dtype=np.float32)
    for i, at in enumerate(CLICKS):
        place(buf, click(1250 + 90 * i, amp=0.17 + 0.01 * i), at)
        if i >= 3:
            place(buf, thud(amp=0.20 + 0.05 * (i - 3)), at)
    for i, at in enumerate(POPS):
        place(buf, pop(520 + 40 * i, amp=0.15 + 0.01 * i), at)
    place(buf, sweep(600, 120, 0.30, 0.13), 2.45)
    place(buf, error(), 2.72)
    place(buf, sweep(320, 900, 0.08, 0.08), 2.77)
    place(buf, boom(0.55, 0.30), 3.90)
    place(buf, glitch(0.34, 0.18), 3.90)
    place(buf, sweep(900, 180, 0.22, 0.12), 3.90)
    place(buf, sweep(1400, 2000, 0.10, 0.06), STICKER_PLACE0)
    place(buf, glitch(0.18, 0.10), STICKER_AT)
    place(buf, pop(430, 0.10, 0.16), STICKER_LOCK)
    place(buf, thud(0.14, 0.10), STICKER_LOCK)
    for at in (7.20, 7.30, 7.40):
        place(buf, click(1800, dur=0.025, amp=0.04), at)
    write_wav(WORK / "audio/shot3-sfx.wav", buf[:int(DURATION * SR)])


def run(args):
    print(" ".join(str(a) for a in args))
    subprocess.run([str(a) for a in args], check=True)


def main():
    build_sfx()
    bgm_src = sorted(AUDIO.glob("*.mp3"))[0]
    bgm = WORK / "audio/shot3-bgm.m4a"
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", "%.3f" % BGM_START, "-t", "%.6f" % DURATION,
         "-i", bgm_src, "-vn", "-ar", "48000",
         "-af", "afade=t=in:st=0:d=0.004,"
                "afade=t=out:st=%.6f:d=0.020" % (DURATION - 0.020),
         "-c:a", "aac", "-b:a", "320k", bgm])

    sfx = WORK / "audio/shot3-sfx.wav"
    mix = WORK / "audio/shot3-mix.m4a"
    graph = (
        "[0:a]volume=%.3f[bgm];"
        "[1:a]volume=%.3f[sfx];"
        "[bgm][sfx]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=7[aout]"
    ) % (BGM_VOLUME, SFX_VOLUME)
    run(["ffmpeg", "-v", "error", "-y", "-i", bgm, "-i", sfx,
         "-filter_complex", graph, "-map", "[aout]",
         "-t", "%.6f" % DURATION, "-ar", "48000",
         "-c:a", "aac", "-b:a", "320k", mix])

    silent = RENDERS / "shot3-fake-close-1080p-silent.mp4"
    out = RENDERS / "shot3-fake-close-1080p-bgm.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", mix,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
         "-shortest", "-movflags", "+faststart", out])
    bgm_only = RENDERS / "shot3-fake-close-1080p-bgm-only.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", bgm,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
         "-shortest", "-movflags", "+faststart", bgm_only])
    preview = RENDERS / "shot3-fake-close-720p-preview.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", out,
         "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-c:a", "copy", "-movflags", "+faststart", preview])
    print("bgm+sfx  :", out)
    print("bgm-only :", bgm_only)
    print("preview  :", preview)


if __name__ == "__main__":
    main()
