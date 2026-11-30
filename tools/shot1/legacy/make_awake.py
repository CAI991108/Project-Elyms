#!/usr/bin/env python3
"""Build the Shot 1 awake unit: a keyed character materialization.

Source is the keyed preview frame (pose-01-idle, frame 0001). The output is a
contract-v3 bundle with one unit, 148 frames at 30 fps, transparency key
#FF00FF. The character is revealed in 8x8 pixel blocks with a scanning band;
early reveals are tinted, late reveals are full colour, and the last frames
glitch/flash before the first drum.

Usage:
    python3 work/shot1/make_awake.py
    python3 tools/check_bundle.py work/shot1/bundles/awake-v0
"""

import hashlib
import json
import math
import random
import shutil
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/zcai/项目/Project-Elyms")
SOURCE = ROOT / "work/shot0/keyed-preview-2026-11-13/units/pose-01-idle/frames/0001.ppm"
OUT = HERE / "bundles/awake-v0"
SLUG = "awake-01"
FPS = 30
FRAMES = 148
W, H = 160, 180
KEY = (255, 0, 255)
SEED = 20261116
TINTS = [(240, 246, 255), (120, 220, 255), (120, 255, 210), (255, 190, 100)]
SOURCE_REPO = "https://github.com/CAI991108/Project-Elyms"


def read_ppm(path):
    data = path.read_bytes()
    if data[:2] != b"P6":
        raise SystemExit("not a P6 PPM: %s" % path)
    i = 2
    toks = []
    while len(toks) < 3:
        while data[i:i + 1].isspace():
            i += 1
        if data[i:i + 1] == b"#":
            while data[i:i + 1] != b"\n":
                i += 1
            continue
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        toks.append(int(data[i:j]))
        i = j
    i += 1
    w, h, maxval = toks
    if maxval != 255 or len(data) - i != w * h * 3:
        raise SystemExit("bad PPM: %s" % path)
    return w, h, data[i:]


def write_ppm(path, width, height, pixels):
    header = ("P6\n%d %d\n255\n" % (width, height)).encode("ascii")
    path.write_bytes(header + bytes(pixels))


def sha_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest_pairs(pairs):
    digest = hashlib.sha256()
    for name, value in pairs:
        digest.update(("%s %s\n" % (name, value)).encode("utf-8"))
    return digest.hexdigest()


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] * (1.0 - t) + b[i] * t)) for i in range(3))


def main():
    width, height, source = read_ppm(SOURCE)
    if (width, height) != (W, H):
        raise SystemExit("unexpected source size %dx%d" % (width, height))

    mask = bytearray(W * H)
    rgb = [None] * (W * H)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            color = (source[i], source[i + 1], source[i + 2])
            index = y * W + x
            rgb[index] = color
            mask[index] = 0 if color == KEY else 1

    rng = random.Random(SEED)
    block_priority = {}
    for by in range(0, H, 8):
        for bx in range(0, W, 8):
            block_priority[(bx, by)] = rng.random()
    pixel_priority = [rng.random() for _ in range(W * H)]

    if OUT.exists():
        shutil.rmtree(OUT)
    frames_dir = OUT / "units" / SLUG / "frames"
    frames_dir.mkdir(parents=True)

    for frame in range(FRAMES):
        p = frame / (FRAMES - 1)
        reveal = min(1.0, p / 0.92)
        ease = reveal * reveal * (3.0 - 2.0 * reveal)
        scan_y = int(ease * (H + 24)) - 12
        out = bytearray(bytes(KEY) * (W * H))

        for y in range(H):
            for x in range(W):
                index = y * W + x
                if not mask[index]:
                    continue
                block = block_priority[(x // 8 * 8, y // 8 * 8)]
                priority = 0.72 * block + 0.28 * pixel_priority[index]
                scan = abs(y - scan_y) <= 3
                if not scan and ease < priority * 0.98 + 0.01:
                    continue

                color = rgb[index]
                if ease < 0.55:
                    level = min(3, int((color[0] * 0.299 + color[1] * 0.587 + color[2] * 0.114) / 64.0))
                    tint = TINTS[level]
                    color = mix(tint, color, 0.25 * (ease / 0.55))
                else:
                    color = mix(color, (255, 255, 255), 0.25 * (1.0 - (ease - 0.55) / 0.45))
                if scan:
                    color = mix(color, (255, 255, 255), 0.8)

                offset = (y * W + x) * 3
                out[offset:offset + 3] = bytes(color)

        # Late glitch: shift some rows and drop a bright block.
        if p > 0.82 and frame != FRAMES - 1:
            shift = int(math.sin(frame * 1.7) * 3)
            key_bytes = bytes(KEY)
            for y in range(H):
                if y % 7 != 0 or shift == 0:
                    continue
                row = out[y * W * 3:(y + 1) * W * 3]
                if shift > 0:
                    row = key_bytes * shift + row[: (W - shift) * 3]
                else:
                    s = -shift
                    row = row[s * 3:] + key_bytes * s
                out[y * W * 3:(y + 1) * W * 3] = row
            gx = rng.randrange(0, W - 8)
            gy = rng.randrange(0, H - 8)
            glitch = TINTS[rng.randrange(len(TINTS))]
            for yy in range(gy, gy + 8):
                for xx in range(gx, gx + 8):
                    offset = (yy * W + xx) * 3
                    out[offset:offset + 3] = bytes(glitch)

        # One white flash frame, then the full character on the last frame.
        if frame == FRAMES - 2:
            for index in range(W * H):
                if mask[index]:
                    offset = index * 3
                    out[offset:offset + 3] = b"\xf5\xf7\xff"

        write_ppm(frames_dir / ("%04d.ppm" % (frame + 1)), W, H, out)

    names = sorted(path.name for path in frames_dir.iterdir() if path.suffix == ".ppm")
    unit_sha = digest_pairs([(name, sha_file(frames_dir / name)) for name in names])
    meta = {
        "version": "3.0",
        "slug": SLUG,
        "kind": "pixel-frames+ppm-p6",
        "grid": {"cols": W, "rows": H // 2},
        "fps": FPS,
        "frames": len(names),
        "frame_pattern": "frames/%04d.ppm",
        "pixel_format": {"encoding": "ppm-p6", "maxval": 255, "width": W, "height": H},
        "public": True,
        "license": "unlicensed",
        "source": {
            "repo": SOURCE_REPO,
            "note": "derived from keyed preview pose-01-idle frame 0001; generated materialization for Shot 1 awake v0",
        },
        "transparency": {"mode": "key", "color": "#FF00FF"},
        "sha256": unit_sha,
    }
    (OUT / "units" / SLUG / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    bundle = {
        "version": "3.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": "shot1-awake 1 (work/shot1/make_awake.py)",
        "source_repo": SOURCE_REPO,
        "source_commit": None,
        "units": [
            {
                "slug": SLUG,
                "sha256": unit_sha,
                "grid": meta["grid"],
                "fps": meta["fps"],
                "frames": meta["frames"],
                "public": meta["public"],
                "license": meta["license"],
            }
        ],
        "sha256": digest_pairs([(SLUG, unit_sha)]),
    }
    (OUT / "bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("wrote %d frames to %s" % (len(names), OUT))
    print("unit sha256   %s" % unit_sha)
    print("bundle sha256 %s" % bundle["sha256"])


if __name__ == "__main__":
    main()
