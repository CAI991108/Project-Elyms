#!/usr/bin/env python3
"""Shot 6 review SFX stem (48 kHz stereo, 7.4 s).

One tick per beat landing + three fill gestures + the shutter.  Levels are low
(-22 dBFS-ish) so the BGM stays in front.  `--map` prints the event table.

Run:
    work/shot2/.venv/bin/python tools/shot6/make_sfx.py
Output:
    work/shot6/sfx/shot6-sfx.wav
    work/shot6/sfx/shot6-sfx-events.json
"""
import json
import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "work/shot6/sfx/shot6-sfx.wav"
EVENTS = ROOT / "work/shot6/sfx/shot6-sfx-events.json"
SR = 48000
DUR = 7.400
N = int(round(SR * DUR))
rng = np.random.default_rng(60)
FPS = 30


def env(n, attack=0.002, decay=0.09, power=2.0):
    t = np.arange(n) / SR
    a = np.clip(t / max(1e-6, attack), 0, 1)
    return a * np.exp(-t / max(1e-6, decay)) ** power


def noise(n):
    return rng.normal(0, 1, n)


def place(buf, x, at):
    i = int(round(at * SR))
    if i >= len(buf):
        return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n, None]


def pop(f0=520.0, dur=0.09):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = 0.5 * np.sin(2 * np.pi * f0 * t * (1 + 0.6 * t)) * env(n, 0.001, 0.03)
    x += 0.25 * noise(n) * env(n, 0.0005, 0.008, 1.0)
    return x


def tick(f0=2600.0):
    n = int(0.02 * SR)
    t = np.arange(n) / SR
    return 0.45 * np.sin(2 * np.pi * f0 * t) * env(n, 0.0004, 0.004, 1.0)


def chime():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = 0.30 * np.sin(2 * np.pi * 988 * t) * env(n, 0.003, 0.16)
    x += 0.22 * np.sin(2 * np.pi * 1319 * t) * env(n, 0.003, 0.13)
    x += 0.10 * np.sin(2 * np.pi * 1976 * t) * env(n, 0.002, 0.09)
    return x


def whoosh(f0=180.0, dur=0.30):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = noise(n) * env(n, 0.06, 0.12, 1.0)
    x = x * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t))
    return 0.5 * x


def down_sweep(dur=0.28):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 6) + 120
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.10)
    return 0.5 * x


def shutter():
    n = int(0.10 * SR)
    t = np.arange(n) / SR
    x = 0.55 * noise(n) * env(n, 0.0005, 0.010, 1.0)
    x += 0.45 * noise(n) * env(n, 0.0005, 0.006, 1.0) * (t > 0.045)
    x += 0.30 * np.sin(2 * np.pi * 140 * t) * env(n, 0.001, 0.02)
    return x


def card():
    n = int(0.18 * SR)
    return 0.3 * noise(n) * env(n, 0.02, 0.04, 1.0)


LAND = [3, 17, 31, 44, 58, 72, 86, 100, 113, 127, 142, 155, 169]
# per landing: (kind, gain)
KINDS = [("tick", 0.5), ("pop", 0.8), ("chime", 0.55), ("pop", 0.8),
         ("tick", 0.5), ("pop", 0.8), ("whoosh", 0.5), ("pop", 0.7),
         ("pop", 0.7), ("pop", 0.6), ("tick", 0.55), ("tick", 0.5),
         ("pop", 0.8)]


def main():
    buf = np.zeros((N, 2), dtype=np.float64)
    events = []
    for fr, (kind, gain) in zip(LAND, KINDS):
        t = fr / FPS
        if kind == "pop":
            x = pop(420 + 40 * (fr % 5))
        elif kind == "tick":
            x = tick()
        elif kind == "chime":
            x = chime()
        else:
            x = whoosh()
        place(buf, gain * 0.5 * x, t)
        events.append({"t": round(t, 3), "frame": fr, "kind": kind})
    for t, kind, x, gain in [
        (123 / FPS, "clear", down_sweep(), 0.8),
        (176 / FPS, "dim", whoosh(150, 0.5), 0.7),
        (186 / FPS, "stop", tick(1800), 0.6),
        (197 / FPS, "shutter", shutter(), 0.9),
        (197.5 / FPS, "card", card(), 0.7),
    ]:
        place(buf, gain * 0.5 * x, t)
        events.append({"t": round(t, 3), "frame": round(t * FPS), "kind": kind})
    peak = float(np.max(np.abs(buf))) or 1.0
    buf = buf / peak * 0.35
    stereo = np.stack([buf[:, 0], buf[:, 0]], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(OUT), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    EVENTS.write_text(json.dumps(events, indent=2), encoding="utf-8")
    print(OUT)
    print(EVENTS)


if __name__ == "__main__":
    main()
