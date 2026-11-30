#!/usr/bin/env python3
"""Build a magenta-key cutout unit from a habit scene with a fixed silhouette mask.

`habit.py`'s per-frame masks (`edge` / `fit` / `bright` / `cool`) decide each
frame independently; on a busy glitch background that flickers, the silhouette
wobbles. For a static close-up the cleanest result is one hand-checked silhouette
applied to every frame of the unit.

This wrapper patches `habit._masked_copy` to use the same black/white PPM mask
for every key, then runs the normal build pipeline (segment -> extract -> shared
palette -> quantize -> bundle). Only the mask is different; the contract output
is identical to a normal unit.

    python tools/habit/cutout_static.py \
        --spec tools/habit/scenes/elyms-clip06-portrait-cutout-anim-160x90-2026-11-11.json \
        --out assets/bundles/shot0-2026-11-13 \
        --work work/habit/clip-06-cutout

The scene spec carries `mask_file` (a P6 PPM in the unit's `portrait` pixel
space; white = keep, black = transparent). `mask_erode` is honoured if the
scene asks for it.
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

import habit  # noqa: E402
from chatbox import read_ppm, write_ppm  # noqa: E402

_MASK = None


def _load_mask(path):
    w, h, px = read_ppm(path)
    return [[max(px[y * w + x]) > 127 for x in range(w)] for y in range(h)]


def _masked_copy_static(src, dst, erode=0, mode="edge", threshold=110,
                        drop_pink=False, *args, **kwargs):
    w, h, px = read_ppm(src)
    mask = _MASK
    if (w, h) != (len(mask[0]), len(mask)):
        raise SystemExit("mask is %dx%d, frame is %dx%d"
                         % (len(mask[0]), len(mask), w, h))
    for _ in range(erode):
        mask = habit._erode_mask(mask, w, h)
    out = [habit.MAGENTA if not mask[y][x] else px[y * w + x]
           for y in range(h) for x in range(w)]
    write_ppm(dst, w, h, out)
    return sum(1 for row in mask for v in row if v)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--work", default="work/habit/build")
    parser.add_argument("--mask", default=None)
    args = parser.parse_args(argv)

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    mask_path = args.mask or spec.get("mask_file")
    if not mask_path:
        print("error: scene has no mask_file (or pass --mask)", file=sys.stderr)
        return 2
    mask_path = Path(mask_path)
    if not mask_path.is_absolute():
        mask_path = ROOT / mask_path
    global _MASK
    _MASK = _load_mask(mask_path)

    habit._masked_copy = _masked_copy_static
    return habit.main(["build", "--spec", args.spec, "--out", args.out,
                       "--work", args.work])


if __name__ == "__main__":
    sys.exit(main())
