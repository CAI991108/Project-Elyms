#!/usr/bin/env python3
"""Build a magenta-key cutout unit for a busy glitch background.

`habit.py`'s `bright` mask (a global brightness threshold + largest blob) works
when the character is the only bright thing on a dark UI. It does not work for
clip-05: the hand group, the cyan/magenta lightning and the glitch blocks are as
bright and about as saturated as the character, and some of them touch her.

This wrapper keeps the same build pipeline but swaps the mask for a two-stage
"light + low saturation" matte:

1. foreground = max(R,G,B) > threshold AND max-min <= sat_max
   (the saturated magenta/red/blue glitch is dropped; her lavender/white body
   stays);
2. drop tiny components, close one pixel, keep components >= second_min
   (rebuilds the torso broken by the glitch bands);
3. fill holes, trim the frame border (glitch strips), drop specks.

It is a rough matte, not a model: the glass shard in front of her hand stays,
and the outline is binary. Use it for compositing previews; for a clean matte,
wait for contract v3 alpha or a real matting chain.

    python tools/habit/cutout_glitch.py \
        --spec tools/habit/scenes/elyms-clip05-portrait-cutout-anim-160x90-2026-11-11.json \
        --out assets/bundles/shot0-2026-11-13 \
        --work work/habit/clip-05-cutout
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import habit  # noqa: E402

VMIN = 150
SAT_MAX = 110
FIRST_MIN = 200
CLOSE = 1
SECOND_MIN = 1500
BORDER = 4
SPECK = 40


def _comps(fg, w, h):
    seen = [False] * (w * h)
    out = []
    for start in range(w * h):
        if not fg[start] or seen[start]:
            continue
        comp = []
        stack = [start]
        seen[start] = True
        while stack:
            i = stack.pop()
            comp.append(i)
            x, y = i % w, i // w
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h:
                        j = yy * w + xx
                        if fg[j] and not seen[j]:
                            seen[j] = True
                            stack.append(j)
        out.append(comp)
    return out


def _keep(fg, w, h, min_size):
    keep = [False] * (w * h)
    for comp in _comps(fg, w, h):
        if len(comp) >= min_size:
            for i in comp:
                keep[i] = True
    return keep


def _dilate(m, w, h):
    out = [False] * (w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if not m[i]:
                continue
            for dy, dx in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
                           (1, 1), (1, -1), (-1, 1), (-1, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w:
                    out[yy * w + xx] = True
    return out


def _erode(m, w, h):
    out = [False] * (w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if not m[i]:
                continue
            ok = True
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if not (0 <= yy < h and 0 <= xx < w) or not m[yy * w + xx]:
                    ok = False
                    break
            out[i] = ok
    return out


def _fill(m, w, h):
    outside = bytearray(w * h)
    stack = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
    stack += [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    while stack:
        x, y = stack.pop()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        i = y * w + x
        if outside[i] or m[i]:
            continue
        outside[i] = 1
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [m[i] or not outside[i] for i in range(w * h)]


def _mask_glitch(w, h, px, threshold=None, drop_pink=False):
    vmin = threshold if threshold is not None else VMIN
    fg = []
    for y in range(h):
        for x in range(w):
            p = px[y * w + x]
            hi, lo = max(p), min(p)
            fg.append(hi > vmin and hi - lo <= SAT_MAX)
    keep = _keep(fg, w, h, FIRST_MIN)
    for _ in range(CLOSE):
        keep = _dilate(keep, w, h)
    for _ in range(CLOSE):
        keep = _erode(keep, w, h)
    keep = _keep(keep, w, h, SECOND_MIN)
    keep = _fill(keep, w, h)
    for y in range(h):
        for x in range(w):
            if x < BORDER or y < BORDER or x >= w - BORDER or y >= h - BORDER:
                keep[y * w + x] = False
    keep = _keep(keep, w, h, SPECK)
    return [[keep[y * w + x] for x in range(w)] for y in range(h)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--work", default="work/habit/build")
    args = parser.parse_args(argv)
    habit._mask_bright = _mask_glitch
    return habit.main(["build", "--spec", args.spec, "--out", args.out,
                       "--work", args.work])


if __name__ == "__main__":
    sys.exit(main())
