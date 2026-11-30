#!/usr/bin/env python3
"""Play a contract-v2 unit in the terminal (half blocks + truecolor, stdlib only).

    python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13
    python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13 --loop 3
    python tools/preview/play_bundle.py <bundle> --unit <slug> --fps 12 --zoom 2

This is the L1 view the engine aims at: every pixel is one half of a character
cell, so a 160x90 cell unit needs a 160x90 terminal. Nothing here is a renderer
feature -- it is a straight readback of `frames/*.ppm`, useful to eyeball a unit
before it reaches ElymsPrism.

Frame timing comes from the unit's own `fps` (contract v2 has one rate per unit).
The magenta key (#FF00FF) is drawn as the terminal's default background, so a
cut-out unit composites onto whatever the terminal shows behind it.
"""

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

MAGENTA = (255, 0, 255)
UPPER = "\u2580"  # upper half block
LOWER = "\u2584"  # lower half block


class PlayError(RuntimeError):
    pass


def read_ppm(path):
    data = path.read_bytes()
    if data[:2] != b"P6":
        raise PlayError("%s is not a P6 PPM" % path)
    i, vals = 2, []
    while len(vals) < 3:
        while data[i] in b" \t\r\n":
            i += 1
        if data[i:i + 1] == b"#":
            while data[i:i + 1] not in (b"\n", b"\r"):
                i += 1
            continue
        j = i
        while data[j] not in b" \t\r\n":
            j += 1
        vals.append(int(data[i:j]))
        i = j
    if data[i] in b" \t\r\n":
        i += 1
    w, h, maxval = vals
    if maxval != 255:
        raise PlayError("%s: maxval must be 255" % path)
    raw = data[i:i + w * h * 3]
    if len(raw) != w * h * 3:
        raise PlayError("%s: truncated pixel data" % path)
    return w, h, raw


def load_bundle(root):
    index = json.loads((root / "bundle.json").read_text(encoding="utf-8"))
    units = []
    for entry in index["units"]:
        slug = entry["slug"]
        meta = json.loads((root / "units" / slug / "meta.json").read_text(encoding="utf-8"))
        units.append({"slug": slug, "index": entry, "meta": meta,
                      "dir": root / "units" / slug})
    return index, units


def has_key(root, unit):
    w, h, raw = read_ppm(unit["dir"] / "frames" / "0001.ppm")
    key = bytes(MAGENTA)
    return any(raw[i:i + 3] == key for i in range(0, len(raw), 3))


def encode_frame(w, h, raw, zoom=1, key=False):
    """One frame -> bytes: each character cell is 1 px wide, 2 px tall."""
    cols = w // zoom
    rows = h // (2 * zoom)
    lines = []
    for row in range(rows):
        y0 = row * 2 * zoom
        parts = []
        for col in range(cols):
            x = col * zoom
            t = (y0 * w + x) * 3
            b = ((y0 + zoom) * w + x) * 3
            top = (raw[t], raw[t + 1], raw[t + 2])
            bot = (raw[b], raw[b + 1], raw[b + 2])
            top_key = key and top == MAGENTA
            bot_key = key and bot == MAGENTA
            if top_key and bot_key:
                parts.append("\x1b[49m ")
            elif top_key:
                parts.append("\x1b[49m\x1b[38;2;%d;%d;%dm%s" % (bot + (LOWER,)))
            elif bot_key:
                parts.append("\x1b[49m\x1b[38;2;%d;%d;%dm%s" % (top + (UPPER,)))
            else:
                parts.append("\x1b[38;2;%d;%d;%dm\x1b[48;2;%d;%d;%dm%s" % (top + bot + (UPPER,)))
        lines.append("".join(parts) + "\x1b[0m")
    return ("\r\n".join(lines) + "\r\n").encode("utf-8")


def enable_vt():
    if os.name != "nt":
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def run(args):
    root = Path(args.bundle).expanduser()
    if not (root / "bundle.json").is_file():
        raise PlayError("no bundle.json under %s" % root)
    index, units = load_bundle(root)
    if args.unit:
        units = [u for u in units if u["slug"] == args.unit]
        if not units:
            raise PlayError("unit %r not found; have: %s"
                            % (args.unit, ", ".join(u["slug"] for u in units) if units else "none"))
    unit = units[0]
    meta = unit["meta"]
    w = meta["pixel_format"]["width"]
    h = meta["pixel_format"]["height"]
    fps = args.fps or meta["fps"]
    key = args.key if args.key is not None else has_key(root, unit)
    zoom = max(1, args.zoom)

    term = shutil.get_terminal_size((80, 24))
    if not args.dump and not args.force:
        auto = max(1, -(-w // max(1, term.columns)), -(-h // max(1, 2 * term.lines)))
        if auto > zoom:
            zoom = auto
            print("note: terminal is %dx%d cells; unit is %dx%d -- showing at zoom %d"
                  % (term.columns, term.lines, w, h // 2, zoom), file=sys.stderr)
    need_cols = w // zoom
    need_rows = h // (2 * zoom)
    if not args.dump and not args.force and (need_cols > term.columns or need_rows > term.lines):
        raise PlayError(
            "terminal is %dx%d, unit needs %dx%d cells (use --zoom %d or --force)"
            % (term.columns, term.lines, need_cols, need_rows,
               max(2, (w + term.columns - 1) // term.columns)))

    frames = [encode_frame(w, h, read_ppm(unit["dir"] / "frames" / ("%04d.ppm" % (i + 1)))[2],
                           zoom=zoom, key=key)
              for i in range(meta["frames"])]

    if args.dump:
        out = Path(args.dump)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b"\x1b[?1049h\x1b[?25l" + b"".join(b"\x1b[H" + f for f in frames)
                        + b"\x1b[0m\x1b[?25h\x1b[?1049l")
        print("dumped %d frames -> %s" % (len(frames), out))
        return 0

    enable_vt()
    sys.stdout.buffer.write(b"\x1b[?1049h\x1b[?25l")
    sys.stdout.buffer.flush()
    delay = 1.0 / float(fps)
    loops = args.loop if args.loop > 0 else 10 ** 9
    if not 1 <= meta["frames"] <= 8:
        loops = args.loop if args.loop > 0 else 1  # long units do not loop forever by default
    try:
        for _ in range(loops):
            for frame in frames:
                start = time.perf_counter()
                sys.stdout.buffer.write(b"\x1b[H" + frame)
                sys.stdout.buffer.flush()
                rest = delay - (time.perf_counter() - start)
                if rest > 0:
                    time.sleep(rest)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.buffer.write(b"\x1b[0m\x1b[?25h\x1b[?1049l")
        sys.stdout.buffer.flush()
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("bundle", help="bundle dir (contains bundle.json)")
    parser.add_argument("--unit", default=None, help="unit slug; default: first in bundle.json")
    parser.add_argument("--fps", type=float, default=None, help="override the unit fps")
    parser.add_argument("--loop", type=int, default=0,
                        help="loops; 0 = forever for short units, 1 for long ones")
    parser.add_argument("--zoom", type=int, default=1, help="integer downscale for small terminals")
    parser.add_argument("--key", dest="key", action="store_true", default=None,
                        help="treat #FF00FF as transparent (default: auto-detect)")
    parser.add_argument("--no-key", dest="key", action="store_false",
                        help="draw the magenta key as-is")
    parser.add_argument("--dump", default=None, help="write an ANSI replay file instead of playing")
    parser.add_argument("--force", action="store_true", help="play even if the terminal is too small")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except PlayError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
