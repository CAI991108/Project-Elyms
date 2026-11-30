#!/usr/bin/env python3
"""Glass character bundle for the glass test: keyed talk frames with a
key-aware subtle moiré and 5-frame switch tear. Background stays #FF00FF so
the transparent terminal can show the wallpaper through it."""

import hashlib
import json
import math
import shutil
from datetime import datetime, timezone
from pathlib import Path

import make_character_contact as cc

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/zcai/项目/Project-Elyms")
SOURCE = ROOT / "work/shot0/keyed-preview-2026-11-13/units"
OUT = HERE / "bundles/shot1-char-glass"
W, H = 160, 180
KEY = (255, 0, 255)
KEY_HEX = "#FF00FF"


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


def write_ppm(path, pixels):
    header = ("P6\n%d %d\n255\n" % (W, H)).encode("ascii")
    body = bytearray(W * H * 3)
    for index, color in enumerate(pixels):
        body[index * 3:index * 3 + 3] = bytes(color)
    path.write_bytes(header + bytes(body))


def to_key(frame):
    return [KEY if color == cc.BG else color for color in frame]


def subtle(frame, index):
    out = list(frame)
    phase = index * 0.37
    for y in range(H):
        for x in range(W):
            i = y * W + x
            color = out[i]
            if color == KEY:
                continue
            m = 0.94 + 0.06 * (0.5 + 0.5 * math.sin(x * 0.55 + y * 0.85 + phase))
            out[i] = (int(color[0] * m), int(color[1] * m), int(color[2] * m))
    if index % 4 == 0:
        split = list(out)
        for y in range(H):
            for x in range(W):
                i = y * W + x
                if out[i] == KEY:
                    continue
                right = out[y * W + (x + 1) % W]
                left = out[y * W + (x - 1) % W]
                r = out[i][0] if right == KEY else right[0]
                b = out[i][2] if left == KEY else left[2]
                split[i] = (r, out[i][1], b)
        out = split
    for y in range(index % 4, H, 4):
        for x in range(W):
            i = y * W + x
            c = out[i]
            if c != KEY:
                out[i] = (int(c[0] * 0.97), int(c[1] * 0.97), int(c[2] * 0.97))
    return out


def switch_effect(frame, index, count=5):
    k = (count - index) / count
    out = list(frame)
    for y in range(0, H, 11):
        shift = int(4 * k * math.sin(y * 0.3 + index * 2.0))
        row = out[y * W:(y + 1) * W]
        out[y * W:(y + 1) * W] = row[shift:] + row[:shift]
    off = int(3 * k)
    split = list(out)
    for y in range(H):
        for x in range(W):
            i = y * W + x
            if out[i] == KEY:
                continue
            right = out[y * W + (x + off) % W]
            left = out[y * W + (x - off) % W]
            r = out[i][0] if right == KEY else right[0]
            b = out[i][2] if left == KEY else left[2]
            split[i] = (r, out[i][1], b)
    out = split
    y0 = int((index + 1) / count * H)
    for y in range(max(0, y0 - 4), min(H, y0 + 4)):
        for x in range(W):
            i = y * W + x
            if out[i] != KEY:
                out[i] = cc.blend(out[i], (200, 245, 255), 0.4 * k + 0.15)
    if index == 0:
        out = [
            c if c == KEY else cc.blend(c, (230, 245, 255), 0.12)
            for c in out
        ]
    return out


def talk_frames(slug):
    frames = [cc.read_ppm(SOURCE / slug / "frames" / ("%04d.ppm" % (i + 1)))[2] for i in range(180)]
    out = []
    for index, frame in enumerate(frames):
        if index < 5:
            out.append(subtle(switch_effect(frame, index), index))
        else:
            out.append(subtle(frame, index))
    return out


def unit_meta(slug, frames):
    return {
        "version": "3.0",
        "slug": slug,
        "kind": "pixel-frames+ppm-p6",
        "grid": {"cols": W, "rows": H // 2},
        "fps": 30,
        "frames": frames,
        "frame_pattern": "frames/%04d.ppm",
        "pixel_format": {"encoding": "ppm-p6", "maxval": 255, "width": W, "height": H},
        "public": True,
        "license": "unlicensed",
        "source": {
            "repo": "https://github.com/CAI991108/Project-Elyms",
            "note": "glass test: keyed talk frames with subtle moiré and 5-frame switch tear",
        },
        "transparency": {"mode": "key", "color": KEY_HEX},
    }


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    units_dir = OUT / "units"
    units_dir.mkdir(parents=True)
    sequences = {
        "pose-01-talk": talk_frames("pose-01-talk"),
        "pose-04-talk": talk_frames("pose-04-talk"),
    }
    index_units = []
    pairs = []
    for slug, frames in sequences.items():
        frames_dir = units_dir / slug / "frames"
        frames_dir.mkdir(parents=True)
        for index, pixels in enumerate(frames, 1):
            write_ppm(frames_dir / ("%04d.ppm" % index), pixels)
        meta = unit_meta(slug, len(frames))
        names = sorted(path.name for path in frames_dir.iterdir() if path.suffix == ".ppm")
        unit_sha = digest_pairs([(name, sha_file(frames_dir / name)) for name in names])
        meta["sha256"] = unit_sha
        (units_dir / slug / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        index_units.append(
            {
                "slug": slug,
                "sha256": unit_sha,
                "grid": meta["grid"],
                "fps": meta["fps"],
                "frames": meta["frames"],
                "public": meta["public"],
                "license": meta["license"],
            }
        )
        pairs.append((slug, unit_sha))
        print("%-16s %d frames  %s" % (slug, len(frames), unit_sha[:8]))
    bundle = {
        "version": "3.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": "glass-char 1 (work/shot1/make_glass_char.py)",
        "source_repo": "https://github.com/CAI991108/Project-Elyms",
        "source_commit": None,
        "units": index_units,
        "sha256": digest_pairs(sorted(pairs)),
    }
    (OUT / "bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("bundle", OUT, bundle["sha256"][:8])


if __name__ == "__main__":
    main()
