#!/usr/bin/env python3
"""Overlay the cursor approach onto shot3's 2K warning handoff frames.

Shot 3's 2K handoff (``work/shot3/handoff-2k/``) is 29 warning frames at
``t = 5.2 + i/30`` (2560x1440), i.e. exactly what shot4's opening needs.
Those frames contain no cursor; shot4's own seg1 has the cursor path
0.50 -> 0.92 -> click at 0.967, but v0.0.4 replaced 0-0.933 with the
warning loop, which is why the 1080p cut loses the approach (P1-1).

This script recomposites the same cursor path on top of the 29 handoff
frames, so the 2K opening has:

    0.000-0.500  warning only
    0.500-0.933  cursor moves (1150,780) -> (1640,545)  [design px]
    0.967        seg1's own click ripple takes over

Run with the Pillow venv:

    work/shot2/.venv/bin/python tools/shot4/make_opening_2k.py

Outputs ``work/shot4/opening-2k/f000..f028.png`` + ``manifest.json``
(local, not in git).
"""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "work/shot3/handoff-2k"
OUT = ROOT / "work/shot4/opening-2k"
DESIGN_W = 1920
FPS = 30
CURSOR_KEYS = ((0.50, (1150, 780)), (0.92, (1640, 545)))


def clamp(value, low, high):
    return max(low, min(high, value))


def smoothstep(u):
    u = clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, p):
    return a + (b - a) * p


def cursor_pos(t):
    if t <= CURSOR_KEYS[0][0]:
        return CURSOR_KEYS[0][1]
    if t >= CURSOR_KEYS[-1][0]:
        return CURSOR_KEYS[-1][1]
    k = smoothstep((t - CURSOR_KEYS[0][0]) /
                   (CURSOR_KEYS[1][0] - CURSOR_KEYS[0][0]))
    return (lerp(CURSOR_KEYS[0][1][0], CURSOR_KEYS[1][1][0], k),
            lerp(CURSOR_KEYS[0][1][1], CURSOR_KEYS[1][1][1], k))


def draw_cursor(base, t, s):
    """Same arrow as prototype_stack.Stage._cursor, scaled for 2K."""
    if not (0.50 <= t <= 1.45):
        return base
    x, y = cursor_pos(t)
    x *= s
    y *= s
    scale = 1.25 * s
    pts = [(0, 0), (0, 24), (6, 18), (10, 28), (15, 26), (11, 16),
           (19, 16)]
    poly = [(x + px * scale, y + py * scale) for px, py in pts]
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.polygon([(px + 4 * s, py + 5 * s) for px, py in poly],
               fill=(0, 0, 0, 110))
    ld.polygon(poly, fill=(245, 245, 250, 245),
               outline=(15, 15, 22, 255), width=max(1, int(s)))
    base.alpha_composite(layer)
    return base


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", default=str(SRC))
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--frames", type=int, default=29)
    args = parser.parse_args()

    src = Path(args.src)
    files = sorted(src.glob("f*.png"))
    if len(files) < args.frames:
        raise SystemExit("need %d frames in %s, found %d"
                         % (args.frames, src, len(files)))
    files = files[:args.frames]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    width, height = Image.open(files[0]).size
    s = width / DESIGN_W
    for i, path in enumerate(files):
        t = i / FPS
        base = Image.open(path).convert("RGBA")
        base = draw_cursor(base, t, s)
        base.convert("RGB").save(out / ("f%03d.png" % i))
    manifest = {
        "source": str(src),
        "frames": len(files),
        "fps": FPS,
        "width": width,
        "height": height,
        "clock": "t = 5.2 + i/30 (shot3 B local)",
        "cursor": {
            "keys": [[k, list(p)] for k, p in CURSOR_KEYS],
            "design_width": DESIGN_W,
            "note": "same path as prototype_stack.Stage._cursor; click at 0.967 "
                    "is drawn by seg1",
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print("done · %d frames · %dx%d · %s" % (len(files), width, height, out))


if __name__ == "__main__":
    main()
