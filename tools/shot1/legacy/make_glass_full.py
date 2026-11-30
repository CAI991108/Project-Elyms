#!/usr/bin/env python3
"""Full glass character bundle: keyed awake-loading + three keyed talk poses."""

import json
import shutil
from pathlib import Path

import make_character_contact as cc
import make_glass_char as gc

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/zcai/项目/Project-Elyms")
SOURCE = ROOT / "work/shot0/keyed-preview-2026-11-13/units"
OUT = HERE / "bundles/shot1-char-glass-full"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    units_dir = OUT / "units"
    units_dir.mkdir(parents=True)

    a = [cc.dark(SOURCE / "pose-03-idle/frames" / ("%04d.ppm" % (i + 1))) for i in range(90)]
    b = [cc.dark(SOURCE / "pose-04-idle/frames" / ("%04d.ppm" % (i + 1))) for i in range(90)]
    loading = [cc.loading_frame(a[i], i) for i in range(90)]
    transition = cc.glitch_scanline_frames(loading[-1], b[0])
    clear = [
        gc.subtle(cc.read_ppm(SOURCE / "pose-04-idle/frames" / ("%04d.ppm" % (i + 1)))[2], i)
        for i in range(40)
    ]
    awake = [gc.to_key(frame) for frame in loading] + [gc.to_key(frame) for frame in transition] + clear

    sequences = {
        "awake-loading": awake,
        "pose-01-talk": gc.talk_frames("pose-01-talk"),
        "pose-04-talk": gc.talk_frames("pose-04-talk"),
        "pose-06-talk": gc.talk_frames("pose-06-talk"),
    }

    index_units = []
    pairs = []
    for slug, frames in sequences.items():
        frames_dir = units_dir / slug / "frames"
        frames_dir.mkdir(parents=True)
        for index, pixels in enumerate(frames, 1):
            gc.write_ppm(frames_dir / ("%04d.ppm" % index), pixels)
        meta = gc.unit_meta(slug, len(frames))
        names = sorted(path.name for path in frames_dir.iterdir() if path.suffix == ".ppm")
        unit_sha = gc.digest_pairs([(name, gc.sha_file(frames_dir / name)) for name in names])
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
        "generated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "generated_by": "glass-full 1 (work/shot1/make_glass_full.py)",
        "source_repo": "https://github.com/CAI991108/Project-Elyms",
        "source_commit": None,
        "units": index_units,
        "sha256": gc.digest_pairs(sorted(pairs)),
    }
    (OUT / "bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    axis = {
        "version": 1,
        "fps": 30,
        "ticks": 584,
        "tracks": [
            {
                "name": "char",
                "segments": [
                    {"unit": "awake-loading", "start": 0, "end": 148, "t0": 0, "t1": 148, "fill": "hold"},
                    {"unit": "pose-01-talk", "start": 0, "end": 145, "t0": 148, "t1": 293, "fill": "hold"},
                    {"unit": "pose-04-talk", "start": 0, "end": 145, "t0": 293, "t1": 438, "fill": "hold"},
                    {"unit": "pose-06-talk", "start": 0, "end": 146, "t0": 438, "t1": 584, "fill": "hold"},
                ],
            }
        ],
    }
    (HERE / "shot1-axis-glass-full.json").write_text(
        json.dumps(axis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("bundle", OUT, bundle["sha256"][:8])


if __name__ == "__main__":
    main()
