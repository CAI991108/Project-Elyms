#!/usr/bin/env python3
"""Cut a real pose animation out of a raw clip (Windows side of Shot 0).

What it does, in order:

1. take source frames ``--start-frame .. --end-frame`` (0-based, inclusive) by
   seeking to the exact frame timestamp and asking ffmpeg for that many frames;
2. resample to ``--fps`` (default 30) by frame duplication -- never interpolation;
3. crop to the native pixel rectangle (default: the portait window used by the
   clip-01 bundles, 420x472 at 1005,265) and **do not scale**;
4. write the PNG sequence twice:
   - ``rgb/``  source pixels, source background, no alpha;
   - ``rgba/`` same pixels with the silhouette alpha from ``tools/habit``'s
     ``fit`` mask (background gradient fitted on the border ring, flood-filled
     from the edges, largest blob kept, eroded ``--mask-erode`` px);
5. write ``manifest.json`` with the exact numbers (frame range, count, duplicate
   frames introduced by the resample, sha256 of every file);
6. optionally ``--sheet`` a contact sheet and ``--preview`` an MP4.

The engine only ever sees the 160x180 PPM bundle that
``tools/shot0/import_pose.py`` builds on Arch; this script just produces honest
frame sequences, so nothing here depends on the contract version.

    python tools/shot0/cut_pose.py \
        --video assets/raw/clips/BV1PWxT6cE4E_p1/01_00m28s-00m37s.mp4 \
        --start-frame 19 --end-frame 55 \
        --out assets/shot0/pose-01 --sheet --preview
"""

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import zlib
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools" / "habit"))

import habit  # noqa: E402

DEFAULT_CROP = "420:472:1005:265"


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        raise SystemExit("command failed: %s" % " ".join(cmd))
    return proc


def probe_rate(video):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
               "-show_entries", "stream=r_frame_rate,avg_frame_rate,nb_frames",
               "-of", "default=noprint_wrappers=1", str(video)]).stdout
    fields = dict(line.split("=", 1) for line in out.strip().splitlines())
    rate = Fraction(fields.get("r_frame_rate") or fields["avg_frame_rate"])
    return rate


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def png_bytes(width, height, rows, channels):
    """Minimal deterministic PNG writer (8-bit RGB or RGBA)."""
    raw = b"".join(b"\x00" + bytes(row) for row in rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    color_type = {3: 2, 4: 6}[channels]
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def ppm_files(directory):
    return sorted(Path(directory).glob("*.ppm"))


def extract_resampled_ppm(video, start_pts, fps, crop, out_dir, count):
    out_dir.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y",
         "-ss", "%.6f" % start_pts, "-i", str(video),
         "-an", "-frames:v", str(count),
         "-vf", "crop=%s,fps=%d" % (crop, fps),
         "-c:v", "ppm", "-f", "image2", str(out_dir / "%04d.ppm")])


def build_mask(mode, width, height, pixels, tol, threshold):
    """Silhouette mask by mode: fit (smooth gradient), bright (character over a dark
    grid), cool (pale character over a red/magenta wall)."""
    if mode == "fit":
        return habit._mask_from_fit(width, height, pixels, tol=tol)
    if mode == "bright":
        return habit._mask_bright(width, height, pixels, threshold=threshold)
    if mode == "cool":
        return habit._mask_cool(width, height, pixels, threshold=threshold)
    raise SystemExit("unknown --mask-mode: %s" % mode)


MASK_METHOD = {
    "fit": "tools/habit fit mask (border-ring quadratic background + "
           "flood fill + largest blob) then erode",
    "bright": "tools/habit bright mask (luma threshold + largest blob + "
              "holes filled) then erode",
    "cool": "tools/habit cool mask (luma threshold + g/b >= r - gap + "
            "largest blob + holes filled) then erode",
}


def write_sequences(frames, rgb_dir, rgba_dir, erode, tol, mode="fit", threshold=110):
    rgb_dir.mkdir(parents=True, exist_ok=True)
    rgba_dir.mkdir(parents=True, exist_ok=True)
    index = {}
    kept = 0
    total = 0
    for number, path in enumerate(frames, 1):
        width, height, pixels = habit.read_ppm(path)
        rows_rgb = [pixels[y * width:(y + 1) * width] for y in range(height)]
        rgb_rows = [[c for px in row for c in px] for row in rows_rgb]
        rgb_path = rgb_dir / ("%04d.png" % number)
        rgb_path.write_bytes(png_bytes(width, height, rgb_rows, 3))
        index[rgb_path.name] = sha256(rgb_path)

        mask = build_mask(mode, width, height, pixels, tol, threshold)
        for _ in range(erode):
            mask = habit._erode_mask(mask, width, height)
        rgba_rows = []
        area = 0
        for y in range(height):
            row = rows_rgb[y]
            line = []
            for x, px in enumerate(row):
                keep = mask[y][x]
                area += 1 if keep else 0
                line.extend((px[0], px[1], px[2], 255 if keep else 0))
            rgba_rows.append(line)
        rgba_path = rgba_dir / ("%04d.png" % number)
        rgba_path.write_bytes(png_bytes(width, height, rgba_rows, 4))
        index[rgba_path.name] = sha256(rgba_path)
        kept += area
        total += width * height
    return index, kept, total


def make_sheet(rgb_dir, out_path, columns=8, tile=200):
    files = sorted(rgb_dir.glob("*.png"))
    if not files:
        return None
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "30",
         "-i", str(rgb_dir / "%04d.png"),
         "-vf", "scale=%d:-2:flags=lanczos,tile=%dx%d:padding=3:margin=3"
                % (tile, columns, (len(files) + columns - 1) // columns),
         "-frames:v", "1", str(out_path)])
    return out_path


def make_preview(rgb_dir, out_path, fps):
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps),
         "-i", str(rgb_dir / "%04d.png"),
         "-c:v", "libx264", "-preset", "slow", "-crf", "14",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_path)])
    return out_path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--video", required=True)
    parser.add_argument("--start-frame", type=int, required=True)
    parser.add_argument("--end-frame", type=int, required=True)
    parser.add_argument("--crop", default=DEFAULT_CROP)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--out", required=True)
    parser.add_argument("--mask-erode", type=int, default=2)
    parser.add_argument("--mask-tol", type=int, default=16)
    parser.add_argument("--mask-mode", choices=["fit", "bright", "cool"],
                        default="fit",
                        help="silhouette source for rgba/: fit (smooth gradient, "
                             "default), bright (character over a dark grid), cool "
                             "(pale character over a magenta wall)")
    parser.add_argument("--mask-threshold", type=int, default=110,
                        help="luma threshold for --mask-mode bright/cool")
    parser.add_argument("--sheet", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    video = Path(args.video)
    if not video.is_file():
        raise SystemExit("no such video: %s" % video)
    if args.end_frame < args.start_frame:
        raise SystemExit("--end-frame must be >= --start-frame")

    out = Path(args.out)
    if out.exists():
        if not args.force:
            raise SystemExit("output exists; pass --force: %s" % out)
        shutil.rmtree(out)
    out.mkdir(parents=True)

    rate = probe_rate(video)
    source_count = args.end_frame - args.start_frame + 1
    start_pts = float(args.start_frame / rate)
    span = float(source_count / rate)
    out_count = int(round(span * args.fps))

    tmp = out / "_ppm"
    extract_resampled_ppm(video, start_pts, args.fps, args.crop, tmp, out_count)
    frames = ppm_files(tmp)
    if len(frames) != out_count:
        raise SystemExit("ffmpeg produced %d frames, expected %d"
                         % (len(frames), out_count))

    index, kept, total = write_sequences(frames, out / "rgb", out / "rgba",
                                         args.mask_erode, args.mask_tol,
                                         args.mask_mode, args.mask_threshold)

    unique = len({sha256(p) for p in frames})
    digest = hashlib.sha256()
    for name in sorted(index):
        digest.update(("%s %s\n" % (name, index[name])).encode("utf-8"))

    sheet = make_sheet(out / "rgb", out / "contact-sheet.jpg") if args.sheet else None
    preview = make_preview(out / "rgb", out / "preview.mp4", args.fps) if args.preview else None

    manifest = {
        "tool": "tools/shot0/cut_pose.py",
        "source": {
            "path": video.as_posix(),
            "sha256": sha256(video),
            "bytes": video.stat().st_size,
            "frame_rate": str(rate),
        },
        "cut": {
            "start_frame": args.start_frame,
            "end_frame": args.end_frame,
            "source_frames": source_count,
            "start_seconds": round(start_pts, 6),
            "span_seconds": round(span, 6),
            "crop": args.crop,
            "scaled": False,
            "fps": args.fps,
            "frames": out_count,
            "seconds": round(out_count / args.fps, 4),
            "unique_frames": unique,
            "duplicated_frames": out_count - unique,
            "interpolated": False,
        },
        "alpha": {
            "method": MASK_METHOD[args.mask_mode],
            "mask_mode": args.mask_mode,
            "mask_tol": args.mask_tol,
            "mask_threshold": args.mask_threshold,
            "mask_erode": args.mask_erode,
            "coverage": round(kept / total, 4),
        },
        "outputs": {
            "rgb": "rgb/%04d.png (RGB, source background)",
            "rgba": "rgba/%04d.png (same pixels, silhouette alpha)",
            "contact_sheet": sheet.name if sheet else None,
            "preview": preview.name if preview else None,
        },
        "sha256": {
            "rollup": digest.hexdigest(),
            "files": index,
        },
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    shutil.rmtree(tmp)
    print("%s: %d frames, %.3fs, %d unique, alpha %d%%"
          % (out.as_posix(), out_count, out_count / args.fps, unique,
             round(100 * kept / total)))
    print("rollup %s" % digest.hexdigest())


if __name__ == "__main__":
    main()
