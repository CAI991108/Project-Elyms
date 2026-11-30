#!/usr/bin/env python3
"""Map a chroma-key bundle to the terminal's default background color.

This is not post-production keying. It prepares a bundle whose key-colored
pixels equal the terminal background, so foot's alpha/alpha-mode can show the
terminal's native translucency and Hyprland blur behind the character.

Usage:
  python3 make_termbg_bundle.py <src-bundle> <dst-bundle> [--key FF00FF] [--bg 1E1E2E]
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import sys
from datetime import datetime, timezone

FRAME_RE = re.compile(r"^([0-9]{4})\.ppm$")


def read_ppm(path):
    data = open(path, "rb").read()
    parts = []
    i = 0
    while len(parts) < 4:
        while i < len(data) and data[i:i+1].isspace():
            i += 1
        if data[i:i+1] == b"#":
            while i < len(data) and data[i:i+1] not in (b"\n", b"\r"):
                i += 1
            continue
        j = i
        while j < len(data) and not data[j:j+1].isspace():
            j += 1
        parts.append(data[i:j])
        i = j
    while i < len(data) and data[i:i+1].isspace():
        i += 1
    magic, w, h, maxv = parts[0], int(parts[1]), int(parts[2]), int(parts[3])
    if magic != b"P6" or maxv != 255:
        raise SystemExit("only P6/maxval 255 is supported: %s" % path)
    raw = data[i:]
    if len(raw) != w * h * 3:
        raise SystemExit("bad raster size: %s" % path)
    return w, h, raw


def write_ppm(path, w, h, raw):
    with open(path, "wb") as f:
        f.write(b"P6\n%d %d\n255\n" % (w, h))
        f.write(raw)


def keyed(pixel, key, bg, t0, t1):
    r, g, b = pixel
    kr, kg, kb = key
    d = math.sqrt((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2)
    if d <= t0:
        return bg
    if d < t1:
        t = (d - t0) / (t1 - t0)
        return tuple(round(bg[i] * (1.0 - t) + pixel[i] * t) for i in range(3))
    return pixel


def frame_digest(frames):
    lines = []
    for name in sorted(frames):
        digest = hashlib.sha256(open(frames[name], "rb").read()).hexdigest()
        lines.append("%s %s\n" % (name, digest))
    return hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--key", default="FF00FF")
    ap.add_argument("--bg", default="1E1E2E")
    ap.add_argument("--t0", type=float, default=40.0)
    ap.add_argument("--t1", type=float, default=120.0)
    args = ap.parse_args()

    key = tuple(int(args.key[i:i+2], 16) for i in (0, 2, 4))
    bg = tuple(int(args.bg[i:i+2], 16) for i in (0, 2, 4))

    if os.path.exists(args.dst):
        shutil.rmtree(args.dst)
    shutil.copytree(args.src, args.dst)

    bundle_path = os.path.join(args.dst, "bundle.json")
    bundle = json.load(open(bundle_path))

    for index, unit in enumerate(bundle["units"]):
        slug = unit["slug"]
        unit_dir = os.path.join(args.dst, "units", slug)
        frame_dir = os.path.join(unit_dir, "frames")
        frames = {}
        for name in sorted(os.listdir(frame_dir)):
            if not FRAME_RE.match(name):
                continue
            path = os.path.join(frame_dir, name)
            w, h, raw = read_ppm(path)
            out = bytearray(raw)
            for i in range(0, len(out), 3):
                out[i:i+3] = bytes(keyed((out[i], out[i+1], out[i+2]), key, bg, args.t0, args.t1))
            write_ppm(path, w, h, bytes(out))
            frames[name] = path

        unit_sha = frame_digest(frames)
        unit["sha256"] = unit_sha
        meta_path = os.path.join(unit_dir, "meta.json")
        meta = json.load(open(meta_path))
        meta["sha256"] = unit_sha
        meta["source"]["note"] = meta["source"].get("note", "") + " | termbg key mapped to #%s" % args.bg
        json.dump(meta, open(meta_path, "w"), ensure_ascii=False, indent=2)
        open(meta_path, "a").write("\n")

    unit_lines = "".join("%s %s\n" % (u["slug"], u["sha256"]) for u in sorted(bundle["units"], key=lambda u: u["slug"]))
    bundle["sha256"] = hashlib.sha256(unit_lines.encode("utf-8")).hexdigest()
    bundle["generated_at"] = datetime.now(timezone.utc).isoformat()
    bundle["generated_by"] = "shot0-termbg"
    json.dump(bundle, open(bundle_path, "w"), ensure_ascii=False, indent=2)
    open(bundle_path, "a").write("\n")
    print(args.dst)


if __name__ == "__main__":
    main()
