#!/usr/bin/env python3
"""Generate the shot-5 review SFX stem (48 kHz stereo, 15.23 s).

Small UI sounds only: shutter, card slide, pop, chime, whoosh, spring, tick.
No voice.  Levels are deliberately low (-20 dBFS-ish peak) so the BGM stays
in front; the mix can be dialled per taste.

Run:
    work/shot2/.venv/bin/python tools/shot5/make_sfx.py
Output:
    work/shot5/sfx/shot5-sfx.wav
    work/shot5/sfx/shot5-sfx-events.json
"""
import json
import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "work/shot5/sfx/shot5-sfx.wav"
EVENTS = ROOT / "work/shot5/sfx/shot5-sfx-events.json"
SR = 48000
DUR = 15.230
N = int(round(SR * DUR))
rng = np.random.default_rng(5)


def env(n, attack=0.002, decay=0.12, power=2.0):
    t = np.arange(n) / SR
    a = np.clip(t / max(1e-6, attack), 0, 1)
    d = np.exp(-t / max(1e-6, decay))
    return a * d ** power


def noise(n):
    return rng.normal(0, 1, n)


def click():
    n = int(0.012 * SR)
    x = 0.55 * noise(n) * env(n, 0.001, 0.004, 1.0)
    x += 0.45 * np.sin(2 * np.pi * 1800 * np.arange(n) / SR) * env(n, 0.001, 0.003, 1.0)
    return x


def shutter():
    n = int(0.075 * SR)
    t = np.arange(n) / SR
    x = 0.55 * noise(n) * env(n, 0.001, 0.012, 1.0)
    x += 0.45 * np.sin(2 * np.pi * 95 * t) * env(n, 0.001, 0.035, 1.2)
    x += 0.25 * np.sin(2 * np.pi * 240 * t) * env(n, 0.001, 0.020, 1.2)
    return x


def slide():
    n = int(0.13 * SR)
    t = np.arange(n) / SR
    x = noise(n)
    # cheap band-pass: difference of two moving averages
    k1, k2 = 6, 28
    x = np.convolve(x, np.ones(k1) / k1, mode="same") - np.convolve(x, np.ones(k2) / k2, mode="same")
    x *= np.sin(np.pi * np.clip(t / 0.13, 0, 1)) ** 1.5
    return x


def pop():
    n = int(0.055 * SR)
    t = np.arange(n) / SR
    f = 700 + 520 * (t / 0.055)
    x = np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.018, 1.2)
    return x


def chime():
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    x = 0.55 * np.sin(2 * np.pi * 880 * t) * env(n, 0.003, 0.11, 1.0)
    x += 0.35 * np.sin(2 * np.pi * 1320 * t) * env(n, 0.003, 0.08, 1.0)
    x += 0.20 * np.sin(2 * np.pi * 1760 * t) * env(n, 0.003, 0.06, 1.0)
    return x


def whoosh():
    n = int(0.30 * SR)
    t = np.arange(n) / SR
    x = noise(n)
    x = np.convolve(x, np.ones(40) / 40, mode="same")
    x *= np.sin(np.pi * np.clip(t / 0.30, 0, 1)) ** 2
    return x


def spring():
    n = int(0.24 * SR)
    t = np.arange(n) / SR
    f = 190 - 70 * (t / 0.24)
    x = np.sin(2 * np.pi * f * t) * env(n, 0.002, 0.09, 1.0)
    x += 0.20 * noise(n) * env(n, 0.001, 0.02, 1.0)
    return x


def tick():
    n = int(0.010 * SR)
    t = np.arange(n) / SR
    x = 0.5 * noise(n) * env(n, 0.001, 0.003, 1.0)
    x += 0.5 * np.sin(2 * np.pi * 2600 * t) * env(n, 0.001, 0.003, 1.0)
    return x


def crt():
    n = int(0.26 * SR)
    t = np.arange(n) / SR
    x = 0.45 * noise(n) * env(n, 0.001, 0.08, 1.0)
    x += 0.35 * np.sin(2 * np.pi * 60 * t) * env(n, 0.002, 0.13, 1.0)
    x += 0.20 * np.sin(2 * np.pi * 2400 * t) * env(n, 0.001, 0.02, 1.0)
    return x


SOUNDS = {"click": click, "shutter": shutter, "slide": slide, "pop": pop,
          "chime": chime, "whoosh": whoosh, "spring": spring, "tick": tick,
          "crt": crt}

EVENT_LIST = [
    (0.080, "click", 0.65), (0.100, "whoosh", 0.45),
    (1.850, "shutter", 0.80), (1.860, "slide", 0.40),
    (2.770, "shutter", 0.72), (2.780, "slide", 0.38),
    (3.450, "shutter", 0.80), (3.460, "tick", 0.45),
    (4.280, "pop", 0.52), (4.450, "tick", 0.28), (4.600, "tick", 0.24),
    (4.620, "pop", 0.42),
    (5.550, "spring", 0.55), (5.760, "spring", 0.42),
    (6.320, "chime", 0.50),
    (7.382, "whoosh", 0.55),
    (8.150, "tick", 0.30), (8.300, "tick", 0.26), (8.450, "tick", 0.22),
    (9.230, "crt", 0.50), (9.300, "whoosh", 0.32),
    (10.150, "pop", 0.48), (10.180, "chime", 0.30),
    (12.350, "shutter", 0.80), (12.360, "slide", 0.40),
    (13.550, "chime", 0.45),
]


def main():
    buf = np.zeros(N, np.float32)
    for at, name, gain in EVENT_LIST:
        x = SOUNDS[name]().astype(np.float32)
        i = int(round(at * SR))
        j = min(N, i + len(x))
        if j > i:
            buf[i:j] += x[:j - i] * gain
    # gentle high-pass to remove DC / sub rumble below ~30 Hz
    buf = buf - np.convolve(buf, np.ones(64) / 64, mode="same")
    peak = float(np.max(np.abs(buf))) or 1.0
    buf *= 0.22 / peak
    # stereo: slightly widen clicks, keep mono body
    left = buf
    right = np.roll(buf, 3) * 0.85 + buf * 0.15
    stereo = np.stack([left, right], axis=1)
    pcm = np.clip(stereo, -1, 1)
    data = (pcm * 32767).astype("<i2")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    EVENTS.write_text(json.dumps(
        [{"t": t, "sound": s, "gain": g} for t, s, g in EVENT_LIST],
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(OUT)
    print(EVENTS)
    print("peak %.3f  events %d" % (0.22, len(EVENT_LIST)))


if __name__ == "__main__":
    main()
