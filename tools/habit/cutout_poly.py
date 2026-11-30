#!/usr/bin/env python3
"""Build a magenta-key cutout unit from a habit scene with a hand-traced mask.

`habit.py`'s `bright` mask is global: a brightness threshold plus the largest
8-connected blob. That works when the character is the only bright thing on a
dark UI (clip-01 / clip-02 cutouts). clip-03 has a SAVE & LOAD menu behind the
portrait: bright menu text, a trash icon and dark blue grid lines sit next to /
under the hair, so the global mask pulls them in.

This wrapper clamps the mask to a polygon traced around the character and drops
a known icon rectangle, then runs the normal `habit.py build` pipeline (segment
-> extract -> shared palette -> quantize -> bundle). Only the mask is different;
the contract output is identical to a normal unit.

    python tools/habit/cutout_poly.py \
        --spec tools/habit/scenes/elyms-clip03-portrait-cutout-anim-160x90-2026-11-11.json \
        --out assets/bundles/shot0-2026-11-13 \
        --work work/habit/clip-03-cutout

The scene spec carries `mask_polygon` (list of [x, y] in portrait pixels) and
optional `mask_exclude` (list of [x, y, w, h] rectangles). The polygon is in
the *portrait* pixel space, so it is tied to the unit's `portrait` size.
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import habit  # noqa: E402

_POLY = None
_EXCLUDE = []


def _in_polygon(x, y, polygon):
    inside = False
    j = len(polygon) - 1
    for i in range(len(polygon)):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def _excluded(x, y):
    for ex, ey, ew, eh in _EXCLUDE:
        if ex <= x < ex + ew and ey <= y < ey + eh:
            return True
    return False


def _largest_blob(fg, w, h):
    seen = [False] * (w * h)
    best = []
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
        if len(comp) > len(best):
            best = comp
    keep = [False] * (w * h)
    for i in best:
        keep[i] = True
    return keep


def _fill_holes(keep, w, h):
    outside = bytearray(w * h)
    stack = []
    for x in range(w):
        stack.append((x, 0))
        stack.append((x, h - 1))
    for y in range(h):
        stack.append((0, y))
        stack.append((w - 1, y))
    while stack:
        x, y = stack.pop()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        i = y * w + x
        if outside[i] or keep[i]:
            continue
        outside[i] = 1
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [keep[i] or not outside[i] for i in range(w * h)]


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


def _mask_bright_poly(w, h, px, threshold=110, drop_pink=False):
    fg = []
    for y in range(h):
        for x in range(w):
            p = px[y * w + x]
            fg.append(max(p) > threshold
                      and not (drop_pink and habit._is_pink(p))
                      and _in_polygon(x, y, _POLY)
                      and not _excluded(x, y))
    keep = _fill_holes(_largest_blob(fg, w, h), w, h)
    return [[keep[y * w + x] for x in range(w)] for y in range(h)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--work", default="work/habit/build")
    args = parser.parse_args(argv)

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    global _POLY, _EXCLUDE
    _POLY = spec.get("mask_polygon")
    _EXCLUDE = spec.get("mask_exclude") or []
    if not _POLY:
        print("error: scene has no mask_polygon", file=sys.stderr)
        return 2

    habit._mask_bright = _mask_bright_poly
    return habit.main(["build", "--spec", args.spec, "--out", args.out,
                       "--work", args.work])


if __name__ == "__main__":
    sys.exit(main())
