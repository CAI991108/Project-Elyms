#!/usr/bin/env python3
"""Build the Shot 1 character bundle: awake-loading + pose-04-idle."""

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import make_character_contact as cc

from paths import ROOT, WORK

HERE = Path(__file__).resolve().parent
SOURCE = ROOT / "work/shot0/keyed-preview-2026-11-13/units"
OUT = WORK / "bundles/shot1-char-v1"
W, H = 160, 180
KEY = "#FF00FF"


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


def unit_meta(slug, frames, transparency, note):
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
        "source": {"repo": "https://github.com/CAI991108/Project-Elyms", "note": note},
        "transparency": transparency,
    }


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    units_dir = OUT / "units"
    units_dir.mkdir(parents=True)

    a = [cc.dark(SOURCE / "pose-03-idle/frames" / ("%04d.ppm" % (i + 1))) for i in range(90)]
    b = [cc.dark(SOURCE / "pose-04-idle/frames" / ("%04d.ppm" % (i + 1))) for i in range(90)]
    loading = [cc.loading_frame(a[i], i) for i in range(90)]
    transition = cc.glitch_scanline_frames(loading[-1], b[0])
    full = loading + transition + b

    loading_dir = units_dir / "awake-loading/frames"
    loading_dir.mkdir(parents=True)
    for index, pixels in enumerate(full, 1):
        write_ppm(loading_dir / ("%04d.ppm" % index), pixels)
    loading_meta = unit_meta(
        "awake-loading",
        len(full),
        {"mode": "none"},
        "pose-03-idle loading glitch -> glitch+scanline -> pose-04-idle clear; generated for Shot 1",
    )

    pose_dir = units_dir / "pose-04-idle/frames"
    pose_dir.mkdir(parents=True)
    for index in range(90):
        src = SOURCE / "pose-04-idle/frames" / ("%04d.ppm" % (index + 1))
        shutil.copyfile(src, pose_dir / ("%04d.ppm" % (index + 1)))
    pose_meta = unit_meta(
        "pose-04-idle",
        90,
        {"mode": "key", "color": KEY},
        "shot0 keyed preview pose-04-idle; clear idle loop for Shot 1",
    )

    index_units = []
    pairs = []
    for slug, meta in (("awake-loading", loading_meta), ("pose-04-idle", pose_meta)):
        frames_dir = units_dir / slug / "frames"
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
        print("%-16s %d frames  %s" % (slug, meta["frames"], unit_sha[:8]))

    bundle = {
        "version": "3.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": "shot1-char 1 (work/shot1/make_shot1_char_bundle.py)",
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
