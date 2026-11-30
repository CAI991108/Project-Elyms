#!/usr/bin/env python3
"""Synthesize a long pose buffer from a short real cut (Windows side of Shot 0).

The source cut is too short for a Shot-0 buffer (pose-01 = 1.54 s), but it does
contain a **mouth chart**: one fixed drawing whose only change is the mouth. This
tool rebuilds a longer buffer out of the real frames -- nothing is redrawn, no
in-between frames are invented:

* ``--mode idle``  hold the base drawing, add a very slight boil (luma +-1, an
  occasional 1 px nudge) and a couple of dirty frames (tiny specks). Mouth closed.
* ``--mode talk``  paste mouth shapes from other real frames onto the base
  drawing (pixel-exact: the source frames share the same head) on a deterministic
  talking rhythm, plus the same boil. No dirty frames.
* ``--mode boil``  alternate two or more **real drawings** (``--boil-frames``) every
  ``--boil-hold`` frames: that is the source's own line boil, played back -- no
  synthetic shimmer, no dirt. It is a unit of its own, so the idle can stay still.

Frame swap is legitimate here because the source drawing is identical outside the
mouth box -- the tool verifies this and refuses to run if a chart frame differs
outside ``--mouth-box`` by more than ``--max-outside``.

A pose does not have to have four mouths: ``--states`` names the openness levels
the chart walks (default ``CSMW``; pose-04 passes ``CSW``, pose-06 ``CMW``). The
first state must be C (closed) -- it is the rest pose and the loop seam.

    python tools/shot0/synth_buffer.py \
      --video assets/raw/clips/BV1PWxT6cE4E_p1/01_00m28s-00m37s.mp4 \
      --start-frame 19 --end-frame 55 --base 8 \
      --mode talk --chart "C:8,1;S:2;M:14;W:12,5" --frames 180 \
      --out assets/shot0/pose-01-talk --sheet --preview
"""

import argparse
import hashlib
import json
import random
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
DEFAULT_MOUTH = "168:220:220:262"
STATES = "CSMW"  # closed / small / medium / wide, ordered by openness


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        raise SystemExit("command failed: %s" % " ".join(str(c) for c in cmd))
    return proc


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def png_bytes(width, height, rows, channels):
    raw = b"".join(b"\x00" + bytes(row) for row in rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, {3: 2, 4: 6}[channels], 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def read_flat(path):
    width, height, pixels = habit.read_ppm(path)
    flat = bytearray(width * height * 3)
    index = 0
    for pixel in pixels:
        flat[index] = pixel[0]
        flat[index + 1] = pixel[1]
        flat[index + 2] = pixel[2]
        index += 3
    return width, height, flat


def extract_source(video, start_frame, end_frame, crop, out_dir):
    rate = Fraction(run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=r_frame_rate",
                         "-of", "default=noprint_wrappers=1", str(video)]
                        ).stdout.split("=")[1].strip())
    start_pts = float(start_frame / rate)
    count = end_frame - start_frame + 1
    out_dir.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-ss", "%.6f" % start_pts, "-i", str(video),
         "-an", "-frames:v", str(count), "-vf", "crop=%s" % crop,
         "-c:v", "ppm", "-f", "image2", str(out_dir / "%04d.ppm")])
    return sorted(out_dir.glob("*.ppm")), rate


def shift(data, width, height, dx, dy):
    if dx == 0 and dy == 0:
        return data
    out = bytearray(data)
    stride = width * 3
    for y in range(height):
        source = min(max(y + dy, 0), height - 1)
        base = source * stride
        target = y * stride
        out[target:target + stride] = data[base:base + stride]
    if dx:
        source = bytes(out)
        for y in range(height):
            row = y * stride
            for x in range(width):
                sx = min(max(x + dx, 0), width - 1)
                out[row + x * 3:row + x * 3 + 3] = source[row + sx * 3:row + sx * 3 + 3]
    return out


def shimmer_ink(data, ink, delta):
    """Nudge only the drawn lines a few levels: a redraw boil, not a move."""
    out = bytearray(data)
    for index, is_ink in enumerate(ink):
        if not is_ink:
            continue
        pos = index * 3
        for c in range(3):
            v = out[pos + c] + delta
            out[pos + c] = 0 if v < 0 else (255 if v > 255 else v)
    return out


def composite_masked(base, moved, moved_mask, width, height):
    """Keep the background from ``base``; take the character from ``moved``."""
    out = bytearray(base)
    for y in range(height):
        row = y * width
        for x in range(width):
            if moved_mask[y][x]:
                pos = (row + x) * 3
                out[pos:pos + 3] = moved[pos:pos + 3]
    return out


def paste_mouth(base, width, height, mouth, cand, feather):
    x0, y0, x1, y1 = mouth
    out = bytearray(base)
    for y in range(y0, y1):
        edge_y = min(y - y0, y1 - 1 - y)
        for x in range(x0, x1):
            edge = min(edge_y, x - x0, x1 - 1 - x)
            a = 1.0 if edge >= feather else edge / feather
            pos = (y * width + x) * 3
            if a >= 1.0:
                out[pos:pos + 3] = cand[pos:pos + 3]
            else:
                for c in range(3):
                    out[pos + c] = int(base[pos + c] + (cand[pos + c] - base[pos + c]) * a)
    return out


def outside_diff(a, b, width, height, mouth):
    x0, y0, x1, y1 = mouth
    total = 0
    count = 0
    for y in range(height):
        if y0 <= y < y1:
            spans = [(0, x0), (x1, width)]
        else:
            spans = [(0, width)]
        for start, stop in spans:
            base = (y * width + start) * 3
            end = (y * width + stop) * 3
            for i in range(base, end):
                total += abs(a[i] - b[i])
            count += end - base
    return total / max(count, 1)


def parse_levels(spec):
    """Openness levels the chart walks, e.g. "CSMW" (default) or "CSW"."""
    raw = spec.replace(",", " ").replace(";", " ").strip()
    if not raw:
        raise SystemExit("--states is empty")
    # "CSW" and "C S W" both mean three mouths, in that order.
    levels = raw.split() if " " in raw else list(raw)
    unknown = [s for s in levels if s not in STATES]
    if unknown:
        raise SystemExit("--states has unknown states: %s (known: %s)"
                         % (",".join(unknown), STATES))
    if len(set(levels)) != len(levels):
        raise SystemExit("--states repeats a state: %s" % ",".join(levels))
    if levels[0] != "C":
        raise SystemExit("--states must start with C (closed); the seam and the "
                         "rest frames are the closed mouth")
    if len(levels) < 2:
        raise SystemExit("--states needs at least two mouths to talk")
    return levels


def parse_chart(spec, levels):
    chart = {}
    for part in spec.split(";"):
        if not part.strip():
            continue
        key, frames = part.split(":", 1)
        key = key.strip()
        if key not in STATES:
            raise SystemExit("unknown mouth state in --chart: %s" % key)
        chart[key] = [int(v) for v in frames.split(",") if v.strip()]
    missing = [s for s in levels if s not in chart]
    if missing:
        raise SystemExit("chart is missing states: %s" % ",".join(missing))
    extra = [s for s in chart if s not in levels]
    if extra:
        raise SystemExit("chart has states outside --states: %s" % ",".join(extra))
    return chart


def talk_runs(frames, rng, levels):
    """Deterministic talking rhythm as runs of (state, hold), openness walk."""
    runs = [(0, rng.randint(3, 5))]              # start on a closed rest
    current = 0
    total = runs[0][1]
    while total < frames:
        if current == 0:
            delta = rng.choice([0, 1, 1, 2])
        elif current == len(levels) - 1:
            delta = rng.choice([-1, -1, -2])
        else:
            delta = rng.choice([-1, 1, 1, 2, -2])
        nxt = max(0, min(len(levels) - 1, current + delta))
        if nxt == current and current != 0:
            nxt = max(0, current - 1)
        current = nxt
        hold = {"C": rng.randint(2, 6), "S": rng.randint(2, 4),
                "M": rng.randint(2, 4), "W": rng.randint(2, 4)}[levels[current]]
        runs.append((current, hold))
        total += hold
    out = []
    left = frames
    for state, hold in runs:
        take = min(hold, left)
        if take <= 0:
            break
        out.append((state, take))
        left -= take
    if left > 0:
        out.append((0, left))
    return out


def flat_to_pixels(data, width, height):
    pixels = []
    for i in range(0, width * height * 3, 3):
        pixels.append((data[i], data[i + 1], data[i + 2]))
    return pixels


def punch_dirt(data, width, height, mask, specks):
    out = bytearray(data)
    for (x, y, size, strength) in specks:
        for dy in range(size):
            for dx in range(size):
                px, py = x + dx, y + dy
                if not (0 <= px < width and 0 <= py < height):
                    continue
                if not mask[py][px]:
                    continue
                pos = (py * width + px) * 3
                for c in range(3):
                    out[pos + c] = int(out[pos + c] * strength)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--video", required=True)
    parser.add_argument("--start-frame", type=int, required=True)
    parser.add_argument("--end-frame", type=int, required=True)
    parser.add_argument("--crop", default=DEFAULT_CROP)
    parser.add_argument("--base", type=int, required=True)
    parser.add_argument("--mode", choices=["idle", "talk", "boil"], required=True)
    parser.add_argument("--chart", default=None)
    parser.add_argument("--boil-frames", default="",
                        help="1-based ids inside the cut of the real drawings to "
                             "alternate, e.g. 3,4 (--mode boil)")
    parser.add_argument("--boil-hold", type=int, default=4,
                        help="output frames per drawing in --mode boil "
                             "(source runs at ~8 drawings/s ; 4 frames at 30 fps "
                             "= 7.5/s)")
    parser.add_argument("--states", default=STATES,
                        help="mouth states the chart walks, in openness order; "
                             "default %s (closed/small/medium/wide). A pose with "
                             "fewer mouths passes e.g. CSW." % STATES)
    parser.add_argument("--mouth-box", default=DEFAULT_MOUTH)
    parser.add_argument("--feather", type=int, default=4)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--mask-tol", type=int, default=32)
    parser.add_argument("--mask-erode", type=int, default=2)
    parser.add_argument("--mask-mode", choices=["fit", "bright", "cool"],
                        default="fit",
                        help="silhouette source for rgba/: fit (smooth gradient, "
                             "default), bright (character over a dark grid), cool "
                             "(pale character over a magenta wall)")
    parser.add_argument("--mask-threshold", type=int, default=110,
                        help="luma threshold for --mask-mode bright/cool")
    parser.add_argument("--dirt", default="", help="comma list of output frame numbers")
    parser.add_argument("--dirt-region", default="0:300:420:462",
                        help="x0:y0:x1:y1 where specks may land (keep off the face)")
    parser.add_argument("--nudges", type=int, default=0,
                        help="1 px nudges across the buffer (0 = none)")
    parser.add_argument("--paste", action="store_true",
                        help="composite the mouth onto the base instead of using the "
                             "whole real frame (only for borrowed mouths)")
    parser.add_argument("--seam", type=int, default=4,
                        help="frames at the end locked to frame 1 for a clean loop")
    parser.add_argument("--max-outside", type=float, default=0.6)
    parser.add_argument("--out", required=True)
    parser.add_argument("--sheet", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    levels = parse_levels(args.states)
    if args.mode == "talk" and not args.chart:
        raise SystemExit("--mode talk needs --chart")
    if args.mode == "boil" and not args.boil_frames.strip():
        raise SystemExit("--mode boil needs --boil-frames (e.g. 3,4)")

    out = Path(args.out)
    if out.exists():
        if not args.force:
            raise SystemExit("output exists; pass --force: %s" % out)
        shutil.rmtree(out)
    (out / "rgb").mkdir(parents=True)
    (out / "rgba").mkdir(parents=True)

    mouth = tuple(int(v) for v in args.mouth_box.split(":"))
    dirt_region = tuple(int(v) for v in args.dirt_region.split(":"))
    tmp = out / "_src"
    sources, rate = extract_source(args.video, args.start_frame, args.end_frame,
                                   args.crop, tmp)
    if not (1 <= args.base <= len(sources)):
        raise SystemExit("--base out of range 1..%d" % len(sources))

    width, height, base = read_flat(sources[args.base - 1])
    chart_frames = {}
    if args.mode == "talk":
        chart = parse_chart(args.chart, levels)
        for state, ids in chart.items():
            for frame_id in ids:
                if not (1 <= frame_id <= len(sources)):
                    raise SystemExit("chart frame %d out of range" % frame_id)
                _, _, data = read_flat(sources[frame_id - 1])
                diff = outside_diff(base, data, width, height, mouth)
                if diff > args.max_outside:
                    raise SystemExit(
                        "chart frame %d differs outside the mouth box by %.2f "
                        "(> %.2f) -- it is not the same drawing"
                        % (frame_id, diff, args.max_outside))
                chart_frames.setdefault(state, []).append((frame_id, data))

    pixels = flat_to_pixels(base, width, height)
    if args.mask_mode == "fit":
        mask = habit._mask_from_fit(width, height, pixels, tol=args.mask_tol)
    elif args.mask_mode == "bright":
        mask = habit._mask_bright(width, height, pixels,
                                  threshold=args.mask_threshold)
    elif args.mask_mode == "cool":
        mask = habit._mask_cool(width, height, pixels,
                                threshold=args.mask_threshold)
    else:
        raise SystemExit("unknown --mask-mode: %s" % args.mask_mode)
    for _ in range(args.mask_erode):
        mask = habit._erode_mask(mask, width, height)
    coverage = sum(1 for row in mask for v in row if v) / (width * height)

    boil_ids = []
    boil_frames = []
    if args.mode == "boil":
        boil_ids = [int(v) for v in args.boil_frames.replace(",", " ").split()
                    if v.strip()]
        if len(boil_ids) < 2:
            raise SystemExit("--mode boil needs at least two --boil-frames")
        if args.boil_hold < 1:
            raise SystemExit("--boil-hold must be >= 1")
        for frame_id in boil_ids:
            if not (1 <= frame_id <= len(sources)):
                raise SystemExit("boil frame %d out of range 1..%d"
                                 % (frame_id, len(sources)))
            _, _, data = read_flat(sources[frame_id - 1])
            # One mask for the whole unit (the base drawing's): the two drawings
            # differ by ~2 pp in silhouette, and a per-frame mask would make the
            # alpha breathe at the flip rate -- visible once #37 composites on it.
            boil_frames.append((data, mask))
        period = args.boil_hold * len(boil_frames)
        if args.frames % period:
            sys.stderr.write(
                "note: %d frames is not a multiple of hold*drawings = %d; the loop "
                "point will not fall on a flip boundary\n" % (args.frames, period))

    rng = random.Random(args.seed)
    sequence = []
    if args.mode == "talk":
        for run_index, (state, hold) in enumerate(talk_runs(args.frames, rng, levels)):
            sequence.extend([(state, run_index)] * hold)
        sequence = sequence[:args.frames]
        for tail in range(1, 5):                   # close the loop on a shut mouth
            sequence[-tail] = (0, sequence[-tail][1])
    else:
        sequence = [(0, 0)] * args.frames

    dirt = {int(v) for v in args.dirt.split(",") if v.strip()}
    ink = bytearray(width * height)
    for y in range(height):
        for x in range(width):
            pos = (y * width + x) * 3
            v = (base[pos] * 299 + base[pos + 1] * 587 + base[pos + 2] * 114) // 1000
            ink[y * width + x] = 1 if v < 100 else 0

    # Boil = line shimmer (the ink pixels shift a few levels) plus a couple of
    # 1 px nudges spread across the buffer. Both are meant to read as "alive",
    # not as motion.
    runs = []
    index = 0
    while index < args.frames:
        hold = rng.randint(6, 9)
        runs.append((min(hold, args.frames - index), rng.choice([0, 1, 2, 1, 2, 3])))
        index += hold
    offsets = [(0, 0)] * len(runs)
    pairs = max(0, args.nudges // 2)
    points = []
    if len(runs) > 10 and pairs:
        slots = list(range(5, len(runs) - 3))
        rng.shuffle(slots)
        points = sorted(slots[:pairs * 2])
    steps = {}
    pending = None
    for position, run_index in enumerate(points):
        if position % 2 == 0:
            axis = rng.choice([0, 1])
            sign = rng.choice([-1, 1])
            pending = (axis, sign)
            steps[run_index] = (sign, 0) if axis == 0 else (0, sign)
        else:
            axis, sign = pending
            steps[run_index] = (-sign, 0) if axis == 0 else (0, -sign)
    current = (0, 0)
    for run_index in range(len(runs)):
        if run_index in steps:
            current = (current[0] + steps[run_index][0],
                       current[1] + steps[run_index][1])
        offsets[run_index] = current

    plan = []
    for run_index, (hold, shimmer) in enumerate(runs):
        plan.extend([(shimmer, offsets[run_index])] * hold)
    plan = plan[:args.frames]

    if args.seam > 0:
        plan[-args.seam:] = [plan[0]] * min(args.seam, len(plan))
        if args.mode == "talk":
            sequence[-args.seam:] = [sequence[0]] * min(args.seam, len(sequence))

    index_map = {}
    dirt_log = []
    for number in range(1, args.frames + 1):
        shimmer, offset = plan[number - 1]
        dx, dy = offset
        if args.mode == "boil":
            # The real drawings are the boil already: alternate them on their own
            # ~8 drawings/s rhythm, no synthetic shimmer, no dirt, no nudge.
            # The loop point is a normal flip, so --seam does not apply here: pick
            # a frame count that is a multiple of hold * drawings for a metrical
            # loop, and the last frame hands over to the first one like any flip.
            pick = (number - 1) // args.boil_hold
            frame, moved_mask = boil_frames[pick % len(boil_frames)]
        else:
            frame = base
            moved_mask = mask
            state, run_index = sequence[number - 1]
            if args.mode == "talk":
                options = chart_frames[levels[state]]
                frame_id, candidate = options[run_index % len(options)]
                # Default: use the real frame as-is. The chart frames are
                # byte-identical to the base outside the mouth box, so pasting
                # would only add a blend ring -- paste is kept for borrowed mouths.
                frame = (paste_mouth(base, width, height, mouth, candidate,
                                     args.feather) if args.paste else candidate)
            if shimmer:
                frame = shimmer_ink(frame, ink, [0, 2, -2, 3][shimmer])
            if dx or dy:
                moved = shift(frame, width, height, dx, dy)
                moved_mask = [[mask[min(max(y + dy, 0), height - 1)]
                                   [min(max(x + dx, 0), width - 1)]
                               for x in range(width)] for y in range(height)]
                frame = composite_masked(base, moved, moved_mask, width, height)
        if number in dirt:
            specks = []
            rx0, ry0, rx1, ry1 = dirt_region
            for _ in range(2):
                for _attempt in range(400):
                    x = rng.randint(rx0, max(rx0, rx1 - 4))
                    y = rng.randint(ry0, max(ry0, ry1 - 4))
                    if mask[y][x] and mask[y + 2][x + 2]:
                        specks.append((x, y, rng.choice([2, 3]),
                                       rng.choice([0.72, 0.8])))
                        break
            frame = punch_dirt(frame, width, height, mask, specks)
            dirt_log.append({"frame": number, "specks": specks})
        rows = [frame[y * width * 3:(y + 1) * width * 3] for y in range(height)]
        (out / "rgb" / ("%04d.png" % number)).write_bytes(
            png_bytes(width, height, rows, 3))

        shifted_mask = moved_mask
        rgba_rows = []
        for y in range(height):
            line = bytearray(width * 4)
            for x in range(width):
                pos = (y * width + x) * 3
                line[x * 4:x * 4 + 3] = frame[pos:pos + 3]
                line[x * 4 + 3] = 255 if shifted_mask[y][x] else 0
            rgba_rows.append(line)
        (out / "rgba" / ("%04d.png" % number)).write_bytes(
            png_bytes(width, height, rgba_rows, 4))

        index_map["rgb/%04d.png" % number] = sha256(out / "rgb" / ("%04d.png" % number))
        index_map["rgba/%04d.png" % number] = sha256(out / "rgba" / ("%04d.png" % number))

    digest = hashlib.sha256()
    for key in sorted(index_map):
        digest.update(("%s %s\n" % (key, index_map[key])).encode("utf-8"))

    sheet = preview = None
    if args.sheet:
        columns = 10
        sheet = out / "contact-sheet.jpg"
        run(["ffmpeg", "-v", "error", "-y", "-framerate", str(args.fps),
             "-i", str(out / "rgb" / "%04d.png"),
             "-vf", "scale=170:-2:flags=lanczos,tile=%dx%d:padding=2:margin=2"
                    % (columns, (args.frames + columns - 1) // columns),
             "-frames:v", "1", str(sheet)])
    if args.preview:
        preview = out / "preview.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-framerate", str(args.fps),
             "-i", str(out / "rgb" / "%04d.png"),
             "-c:v", "libx264", "-preset", "slow", "-crf", "14",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(preview)])

    manifest = {
        "tool": "tools/shot0/synth_buffer.py",
        "source": {
            "path": Path(args.video).as_posix(),
            "sha256": sha256(args.video),
            "frame_rate": str(rate),
            "cut": {"start_frame": args.start_frame, "end_frame": args.end_frame,
                    "frames": len(sources)},
        },
        "buffer": {
            "mode": args.mode,
            "base_frame": args.base,
            "fps": args.fps,
            "frames": args.frames,
            "seconds": round(args.frames / args.fps, 4),
            "crop": args.crop,
            "scaled": False,
            "mouth_box": list(mouth),
            "feather": args.feather,
            "states": "".join(levels) if args.mode == "talk" else None,
        },
        "compose": ("paste" if args.paste else "whole-frame") if args.mode == "talk" else None,
        "chart": ({state: [f for f, _ in frames] for state, frames in chart_frames.items()}
                  if args.mode == "talk" else None),
        "boil": ({"real_frames": boil_ids,
                  "hold": args.boil_hold,
                  "drawings_per_second": round(args.fps / args.boil_hold, 2),
                  "note": "the source's own drawings alternate, played back as-is; "
                          "no synthetic shimmer, no dirt"}
                 if args.mode == "boil" else
                 {"ink_shimmer": [0, 2, -2, 3],
                  "runs": len(runs),
                  "nudges": args.nudges,
                  "note": "ink pixels shift a few levels every 6-9 frames; "
                          "the whole drawing nudges 1 px a few times",
                  "seed": args.seed}),
        "dirt": {"frames": dirt_log, "region": list(dirt_region),
                 "note": "2-3 px specks at 72-80% brightness, kept off the face"},
        "alpha": {"mask_from": "base frame", "mask_mode": args.mask_mode,
                  "mask_tol": args.mask_tol,
                  "mask_threshold": args.mask_threshold,
                  "mask_erode": args.mask_erode, "coverage": round(coverage, 4)},
        "sha256": {"rollup": digest.hexdigest(), "files": index_map},
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.rmtree(tmp)

    print("%s: %s %d frames / %.2fs, alpha %d%%, dirt %d, rollup %s"
          % (out.as_posix(), args.mode, args.frames, args.frames / args.fps,
             round(100 * coverage), len(dirt_log), digest.hexdigest()))


if __name__ == "__main__":
    main()
