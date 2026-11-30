#!/usr/bin/env python3
"""Derive a keyed transparency preview bundle from an opaque shot0 bundle.

This is a *preview* tool, not the official exporter. It re-derives one binary
silhouette mask per unit from the unit's already-quantised bundle frame, using
the same mask helpers the source pipeline used, then replaces every pixel
outside the silhouette with the key colour. The official path should use the
original `rgba/` alpha when those pixels are available.

Usage:
  python work/shot0/derive_keyed_preview.py \
      --source assets/bundles/shot0-2026-11-13 \
      --out work/shot0/keyed-preview-2026-11-13
"""
import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "habit"))
import habit  # noqa: E402

KEY = b"\xff\x00\xff"


def read_ppm(path):
    data = Path(path).read_bytes()
    parts = data.split(b"\n", 3)
    if len(parts) != 4 or parts[0] != b"P6":
        raise SystemExit("not a P6 PPM: %s" % path)
    width, height = map(int, parts[1].split())
    if parts[2].strip() != b"255":
        raise SystemExit("maxval must be 255: %s" % path)
    raster = parts[3]
    if len(raster) != width * height * 3:
        raise SystemExit("bad raster length: %s" % path)
    return width, height, raster


def write_ppm(path, width, height, raster):
    Path(path).write_bytes(b"P6\n%d %d\n255\n" % (width, height) + bytes(raster))


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def digest_pairs(pairs):
    h = hashlib.sha256()
    for name, value in pairs:
        h.update(("%s %s\n" % (name, value)).encode("utf-8"))
    return h.hexdigest()


def flat_mask(mask, width, height):
    return bytes(1 if mask[y][x] else 0 for y in range(height) for x in range(width))


def mask_for(pixels, width, height, mode, tol, threshold, erode):
    if mode == "fit":
        mask = habit._mask_from_fit(width, height, pixels, tol=tol)
    elif mode == "bright":
        mask = habit._mask_bright(width, height, pixels, threshold=threshold)
    elif mode == "cool":
        mask = habit._mask_cool(width, height, pixels, threshold=threshold)
    else:
        raise SystemExit("unknown mask mode: %s" % mode)
    for _ in range(erode):
        mask = habit._erode_mask(mask, width, height)
    coverage = sum(1 for row in mask for value in row if value) / (width * height)
    return mask, coverage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--assets", default=str(REPO / "assets" / "shot0"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    out = Path(args.out).resolve()
    assets = Path(args.assets).resolve()
    if not (source / "bundle.json").is_file():
        raise SystemExit("source bundle not found: %s" % source)
    if out.exists():
        if not args.force:
            raise SystemExit("output exists; pass --force: %s" % out)
        shutil.rmtree(out)

    bundle_in = json.loads((source / "bundle.json").read_text(encoding="utf-8"))
    (out / "units").mkdir(parents=True)
    index = []
    stats = []

    for entry in bundle_in["units"]:
        slug = entry["slug"]
        unit_in = source / "units" / slug
        meta_in = json.loads((unit_in / "meta.json").read_text(encoding="utf-8"))
        manifest_path = assets / slug / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
        alpha = manifest.get("alpha", {})
        mode = alpha.get("mask_mode", "fit")
        target = alpha.get("coverage")
        tol = alpha.get("mask_tol", 32)
        threshold = alpha.get("mask_threshold", 110)

        frame_names = sorted(p.name for p in (unit_in / "frames").glob("*.ppm"))
        width, height, raster = read_ppm(unit_in / "frames" / frame_names[0])
        pixels = [(raster[i], raster[i + 1], raster[i + 2]) for i in range(0, len(raster), 3)]

        choices = []
        for erode in (0, 1, 2):
            mask, coverage = mask_for(pixels, width, height, mode, tol, threshold, erode)
            choices.append((coverage, erode, mask))
        if target is None:
            coverage, erode, mask = min(choices, key=lambda c: abs(c[1] - (1 if mode == "fit" else 0)))
        else:
            coverage, erode, mask = min(choices, key=lambda c: abs(c[0] - target))
        keep = flat_mask(mask, width, height)
        key_collisions = sum(1 for i in range(0, len(raster), 3)
                             if raster[i:i + 3] == KEY)

        unit_out = out / "units" / slug
        (unit_out / "frames").mkdir(parents=True)
        frame_pairs = []
        for name in frame_names:
            _, _, src = read_ppm(unit_in / "frames" / name)
            dst = bytearray(src)
            for i, is_keep in enumerate(keep):
                if not is_keep:
                    pos = i * 3
                    dst[pos:pos + 3] = KEY
            write_ppm(unit_out / "frames" / name, width, height, dst)
            frame_pairs.append((name, sha_file(unit_out / "frames" / name)))

        unit_sha = digest_pairs(frame_pairs)
        meta = dict(meta_in)
        meta["transparency"] = {"mode": "key", "color": "#FF00FF"}
        meta["sha256"] = unit_sha
        meta["source"] = dict(meta_in.get("source", {}))
        note = meta["source"].get("note", "")
        meta["source"]["note"] = (note + " | derived keyed preview: mask re-derived from the "
                                  "quantised bundle frame, not the official rgba alpha").strip()
        (unit_out / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        index.append({
            "slug": slug,
            "sha256": unit_sha,
            "grid": meta["grid"],
            "fps": meta["fps"],
            "frames": meta["frames"],
            "public": meta["public"],
            "license": meta["license"],
        })
        stats.append({
            "slug": slug,
            "grid": meta["grid"],
            "frames": meta["frames"],
            "mask_mode": mode,
            "erode": erode,
            "coverage_source": target,
            "coverage_derived": round(coverage, 4),
            "key_collisions": key_collisions,
        })
        print("%-24s %dx%-3d %4d frames  %-6s erode=%d  coverage %s -> %.4f  collisions=%d"
              % (slug, meta["grid"]["cols"], meta["grid"]["rows"], meta["frames"],
                 mode, erode, target, coverage, key_collisions))

    bundle = {
        "version": "3.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": "elymsprism/transparency-preview (derived mask)",
        "source_repo": bundle_in["source_repo"],
        "source_commit": None,
        "units": index,
        "sha256": digest_pairs(sorted((item["slug"], item["sha256"]) for item in index)),
    }
    (out / "bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out.parent / (out.name + "-report.json")).write_text(
        json.dumps({
            "note": "preview only: masks are re-derived from the quantised bundle, not the official rgba alpha",
            "source_bundle": str(source),
            "units": stats,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("bundle sha256 %s -> %s" % (bundle["sha256"][:8], out))


if __name__ == "__main__":
    main()
