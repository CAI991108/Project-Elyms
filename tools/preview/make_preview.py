#!/usr/bin/env python3
"""Optional preview generator for a committed contract-v2 bundle.

This is a convenience / reference tool, not the renderer and not the terminal
player. It reads only `bundle.json`, `meta.json` and `frames/*.ppm` -- it never
needs `assets/raw`.

    python tools/preview/make_preview.py assets/bundles/shot0-2026-11-13 \
        --unit elyms-clip02-portrait-anim-160x90-2026-11-11
    python tools/preview/make_preview.py assets/bundles/shot0-2026-11-13 \
        --unit elyms-clip02-portrait-cutout-anim-160x90-2026-11-11 --ansi
    python tools/preview/make_preview.py assets/bundles/shot0-2026-11-13 --all

Outputs go to `work/preview/<bundle>/` by default (ignored by git):
  - `<slug>-anim.gif` / `<slug>-anim.mp4`
  - `<slug>-sheet.png`
  - if the unit uses the magenta key: `<slug>-key.gif`, `<slug>-checker.gif`,
    `<slug>-checker.mp4`, `<slug>-dark.mp4`
  - with `--ansi`: `<slug>.ansi` (via `play_bundle.py --dump`; can be large)

Requires ffmpeg on PATH. This tool is deliberately small: it exists so the
same previews can be regenerated on another machine, not to replace
`play_bundle.py` (which is the L1 terminal readback).
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from play_bundle import load_bundle, read_ppm  # noqa: E402

MAGENTA = b"\xff\x00\xff"


def run(cmd):
    print("+ " + " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


def has_key(unit):
    w, h, raw = read_ppm(unit["dir"] / "frames" / "0001.ppm")
    return any(raw[i:i + 3] == MAGENTA for i in range(0, len(raw), 3))


def write_checker(path, w, h, cell=16):
    a, b = (44, 44, 52), (68, 68, 78)
    out = bytearray()
    for y in range(h):
        for x in range(w):
            out += bytes(a if ((x // cell) + (y // cell)) % 2 == 0 else b)
    path.write_bytes(b"P6\n%d %d\n255\n" % (w, h) + bytes(out))


def scale_filter(w, h, scale):
    return "scale=%d:%d:flags=neighbor" % (w * scale, h * scale)


def make_gif(frames_pattern, fps, count, vf, out):
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", fps,
         "-i", frames_pattern, "-vf",
         vf + ",split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse",
         "-frames:v", count, "-loop", "0", out])


def make_mp4(frames_pattern, fps, count, vf, out):
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", fps,
         "-i", frames_pattern, "-vf", vf, "-frames:v", count,
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", out])


def make_sheet(frames_pattern, fps, count, vf, cols, out):
    rows = (count + cols - 1) // cols
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", fps,
         "-i", frames_pattern, "-vf", vf + ",tile=%dx%d" % (cols, rows),
         "-frames:v", "1", out])


def make_sheet_with_inputs(in0, in1, filter_complex, count, cols, out):
    rows = (count + cols - 1) // cols
    run(["ffmpeg", "-y", "-loglevel", "error"] + in0 + in1 +
        ["-filter_complex", filter_complex + ",tile=%dx%d" % (cols, rows),
         "-frames:v", "1", out])


def make_keyed(unit, w, h, fps, count, scale, out_dir, prefix, tmp, cols):
    tmp = Path(tmp)
    frames_pattern = str(unit["dir"] / "frames" / "%04d.ppm")
    checker = tmp / "checker.ppm"
    write_checker(checker, w, h)

    # raw key frames (magenta visible) -- useful to inspect the key itself
    make_gif(frames_pattern, fps, count, scale_filter(w, h, scale),
             out_dir / (prefix + "-key.gif"))

    # checkerboard composite: loop the checker image and key out magenta
    checker_input = ["-loop", "1", "-framerate", fps, "-i", str(checker)]
    frames_input = ["-framerate", fps, "-i", frames_pattern]
    overlay = ("[1:v]colorkey=0xFF00FF:0.01:0.0[fg];"
               "[0:v][fg]overlay=shortest=1," + scale_filter(w, h, scale))
    make_gif_with_inputs(checker_input, frames_input, overlay, count,
                         out_dir / (prefix + "-checker.gif"))
    make_mp4_with_inputs(checker_input, frames_input, overlay, count,
                         out_dir / (prefix + "-checker.mp4"))
    make_sheet_with_inputs(checker_input, frames_input,
                           "[1:v]colorkey=0xFF00FF:0.01:0.0[fg];"
                           "[0:v][fg]overlay=shortest=1",
                           count, cols, out_dir / (prefix + "-sheet.png"))

    # dark terminal-like composite
    dark_input = ["-f", "lavfi", "-i",
                  "color=c=0x101018:s=%dx%d:r=%s" % (w, h, fps)]
    make_mp4_with_inputs(dark_input, frames_input, overlay, count,
                         out_dir / (prefix + "-dark.mp4"))


def make_gif_with_inputs(in0, in1, filter_complex, count, out):
    run(["ffmpeg", "-y", "-loglevel", "error"] + in0 + in1 +
        ["-filter_complex",
         filter_complex + ",split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse",
         "-frames:v", count, "-loop", "0", out])


def make_mp4_with_inputs(in0, in1, filter_complex, count, out):
    run(["ffmpeg", "-y", "-loglevel", "error"] + in0 + in1 +
        ["-filter_complex", filter_complex, "-frames:v", count,
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", out])


def preview_unit(bundle, unit, out_dir, scale, fps_override, sheet_cols, ansi, no_key):
    meta = unit["meta"]
    w = meta["pixel_format"]["width"]
    h = meta["pixel_format"]["height"]
    fps = fps_override or meta["fps"]
    fps_s = ("%g" % fps)
    count = meta["frames"]
    prefix = unit["slug"]
    frames_pattern = str(unit["dir"] / "frames" / "%04d.ppm")
    scale = scale or (1 if w >= 400 else 2)
    vf = scale_filter(w, h, scale)
    out_dir.mkdir(parents=True, exist_ok=True)

    cols = sheet_cols or (4 if count <= 8 else 5 if count <= 15 else 6)

    if has_key(unit) and not no_key:
        with tmpdir(out_dir) as tmp:
            make_keyed(unit, w, h, fps_s, count, scale, out_dir, prefix, tmp, cols)
    else:
        make_gif(frames_pattern, fps_s, count, vf, out_dir / (prefix + "-anim.gif"))
        make_mp4(frames_pattern, fps_s, count, vf, out_dir / (prefix + "-anim.mp4"))
        make_sheet(frames_pattern, fps_s, count, scale_filter(w, h, 1), cols,
                   out_dir / (prefix + "-sheet.png"))

    if ansi:
        dump = out_dir / (prefix + ".ansi")
        run([sys.executable, HERE / "play_bundle.py", bundle,
             "--unit", unit["slug"], "--dump", dump])


def tmpdir(parent):
    import tempfile
    return tempfile.TemporaryDirectory(dir=str(parent), prefix=".tmp-")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Optional previews for a contract-v2 bundle")
    parser.add_argument("bundle", help="bundle directory (contains bundle.json)")
    parser.add_argument("--unit", default=None, help="unit slug; default: first")
    parser.add_argument("--all", action="store_true", help="all units in the bundle")
    parser.add_argument("--out", default=None, help="output dir (default: work/preview/<bundle>)")
    parser.add_argument("--scale", type=int, default=0, help="integer upscale; 0 = auto (2 for 160x, 1 for >=400 px)")
    parser.add_argument("--fps", type=float, default=None, help="override the unit fps")
    parser.add_argument("--sheet-cols", type=int, default=0, help="contact-sheet columns; 0 = auto")
    parser.add_argument("--ansi", action="store_true", help="also dump a play_bundle.py ANSI replay")
    parser.add_argument("--no-key", action="store_true", help="skip key/checker/dark outputs")
    args = parser.parse_args(argv)

    if not shutil.which("ffmpeg"):
        print("error: ffmpeg not found on PATH", file=sys.stderr)
        return 1
    if args.unit and args.all:
        parser.error("--unit and --all are mutually exclusive")
    if args.scale < 0 or args.sheet_cols < 0:
        parser.error("--scale / --sheet-cols must be >= 0")
    if args.fps is not None and args.fps <= 0:
        parser.error("--fps must be > 0")

    root = Path(args.bundle)
    index, units = load_bundle(root)
    if args.unit:
        units = [u for u in units if u["slug"] == args.unit]
        if not units:
            parser.error("unit %r not found" % args.unit)
    if not args.all:
        units = units[:1]

    out_dir = Path(args.out) if args.out else Path("work/preview") / root.name
    for unit in units:
        print("[%s]" % unit["slug"])
        preview_unit(root, unit, out_dir, args.scale, args.fps,
                     args.sheet_cols, args.ansi, args.no_key)
    print("wrote", out_dir)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as exc:
        print("error: ffmpeg failed: %s" % exc, file=sys.stderr)
        sys.exit(1)
