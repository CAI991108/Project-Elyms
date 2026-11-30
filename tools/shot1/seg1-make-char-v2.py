#!/usr/bin/env python3
"""Build shot1-char-v2: same motion as v1, background keyed for glass.

The v1 awake-loading unit was flattened onto #101018, so it paints an opaque
plate behind the character. For the glass pass we keep the same frames but
replace the flat backdrop #101018 with the key colour, so foot's alpha/blur
can show the desktop wallpaper through the character terminal. The #09090D
scanline bands stay opaque on purpose: they are the persistent glitch.

pose-04-idle is already keyed in v1 and is copied unchanged.

Usage: ./seg1-make-char-v2.py
"""

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from paths import WORK

HERE = Path(__file__).resolve().parent
SRC = WORK / "bundles/shot1-char-v1"
OUT = WORK / "bundles/shot1-char-v2"
KEY = (255, 0, 255)
BACKDROP = (16, 16, 24)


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


def read_ppm(path):
    data = path.read_bytes()
    head, body = data.split(b"\n255\n", 1)
    magic, size = head.split(b"\n", 1)
    width, height = map(int, size.split())
    assert magic == b"P6"
    assert len(body) == width * height * 3
    return width, height, bytearray(body)


def write_ppm(path, width, height, body):
    path.write_bytes(b"P6\n%d %d\n255\n" % (width, height) + bytes(body))


def key_backdrop(body):
    key = bytes(KEY)
    backdrop = bytes(BACKDROP)
    replaced = 0
    for index in range(0, len(body), 3):
        if body[index : index + 3] == backdrop:
            body[index : index + 3] = key
            replaced += 1
    return replaced


def unit_meta(slug, frames, transparency, note):
    return {
        "version": "3.0",
        "slug": slug,
        "kind": "pixel-frames+ppm-p6",
        "grid": {"cols": 160, "rows": 90},
        "fps": 30,
        "frames": frames,
        "frame_pattern": "frames/%04d.ppm",
        "pixel_format": {"encoding": "ppm-p6", "maxval": 255, "width": 160, "height": 180},
        "public": True,
        "license": "unlicensed",
        "source": {"repo": "https://github.com/CAI991108/Project-Elyms", "note": note},
        "transparency": transparency,
    }


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    units = OUT / "units"
    units.mkdir(parents=True)

    src_loading = SRC / "units/awake-loading/frames"
    dst_loading = units / "awake-loading/frames"
    dst_loading.mkdir(parents=True)
    names = sorted(path.name for path in src_loading.glob("*.ppm"))
    total = 0
    for name in names:
        width, height, body = read_ppm(src_loading / name)
        total += key_backdrop(body)
        write_ppm(dst_loading / name, width, height, body)
    loading_meta = unit_meta(
        "awake-loading",
        len(names),
        {"mode": "key", "color": "#FF00FF"},
        "v1 awake-loading with the #101018 backdrop keyed for glass; "
        "#09090D scanline bands kept opaque as persistent glitch",
    )

    src_pose = SRC / "units/pose-04-idle"
    dst_pose = units / "pose-04-idle"
    shutil.copytree(src_pose, dst_pose)
    pose_meta = json.loads((dst_pose / "meta.json").read_text(encoding="utf-8"))
    pose_meta["source"]["note"] = pose_meta["source"]["note"] + " (copied unchanged from v1)"

    index = []
    pairs = []
    for slug, meta in (("awake-loading", loading_meta), ("pose-04-idle", pose_meta)):
        frames_dir = units / slug / "frames"
        names = sorted(path.name for path in frames_dir.iterdir() if path.suffix == ".ppm")
        unit_sha = digest_pairs([(name, sha_file(frames_dir / name)) for name in names])
        meta["sha256"] = unit_sha
        (units / slug / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        index.append(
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
        "generated_by": "seg1-make-char-v2.py (work/shot1)",
        "source_repo": "https://github.com/CAI991108/Project-Elyms",
        "source_commit": None,
        "units": index,
        "sha256": digest_pairs(sorted(pairs)),
    }
    (OUT / "bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("keyed backdrop pixels", total)
    print("bundle", OUT, bundle["sha256"][:8])


if __name__ == "__main__":
    main()
