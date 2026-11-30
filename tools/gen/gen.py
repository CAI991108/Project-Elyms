#!/usr/bin/env python3
"""Program-generated asset families (stdlib only, no PIL/numpy).

Discrete frames, drawn with primitives, packaged as a contract-v2 content
bundle (docs/CONTRACT.md in ElymsPrism). Nothing here is interpolated: every
frame is a state, not a sample of a curve.

  python tools/gen/gen.py list
  python tools/gen/gen.py build --out work/gen/bundle [--only signal,glitch]
  python tools/gen/gen.py preview --bundle work/gen/bundle --out work/gen/preview.ansi
"""

import argparse
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from contract import (CONTRACT_VERSION, FRAME_PATTERN, bundle_digest,
                      sha256_bytes, unit_digest)

INK = (255, 255, 255)
COBALT = (45, 90, 255)
COBALT_DEEP = (0, 56, 140)
PINK = (255, 111, 165)
DIM = (26, 28, 36)
BLACK = (0, 0, 0)

class Canvas(object):
    def __init__(self, w, h, bg=BLACK):
        self.w = w
        self.h = h
        self.buf = bytearray()
        for _ in range(w * h):
            self.buf.extend(bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            self.buf[o:o + 3] = bytes(c)

    def hline(self, y, x0, x1, c):
        for x in range(max(0, x0), min(self.w - 1, x1) + 1):
            self.px(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            self.px(x, y, c)

    def rect(self, x, y, w, h, c, fill=True):
        if fill:
            for yy in range(y, y + h):
                self.hline(yy, x, x + w - 1, c)
        else:
            self.hline(y, x, x + w - 1, c)
            self.hline(y + h - 1, x, x + w - 1, c)
            self.vline(x, y, y + h - 1, c)
            self.vline(x + w - 1, y, y + h - 1, c)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            return tuple(self.buf[o:o + 3])
        return BLACK

    def ppm(self):
        return b"P6\n%d %d\n255\n" % (self.w, self.h) + bytes(self.buf)


def rnd(seed, n):
    x = (seed * 2654435761 + 12345) & 0xFFFFFFFF or 0x9E3779B9
    for _ in range(n):
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        x &= 0xFFFFFFFF
    return x


def _name(s):
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest()[:8], 16)


def base_grid(c):
    for y in range(2, c.h - 2, 4):
        for x in range(2, c.w - 2, 4):
            c.px(x, y, (18, 20, 28))


def brackets(c, x0, y0, x1, y1, n, col):
    """Four L-shaped corner brackets inside (x0, y0)-(x1, y1)."""
    c.hline(y0, x0, x0 + n - 1, col)
    c.vline(x0, y0, y0 + n - 1, col)
    c.hline(y0, x1 - n + 1, x1, col)
    c.vline(x1, y0, y0 + n - 1, col)
    c.hline(y1, x0, x0 + n - 1, col)
    c.vline(x0, y1 - n + 1, y1, col)
    c.hline(y1, x1 - n + 1, x1, col)
    c.vline(x1, y1 - n + 1, y1, col)


def test_card(w, h):
    """A broadcast-style test card: horizontal bands, vertical rules, target."""
    c = Canvas(w, h)
    bands = [BLACK, DIM, COBALT_DEEP, COBALT, INK, PINK, COBALT, BLACK]
    bh = max(1, h // len(bands))
    for i, col in enumerate(bands):
        c.rect(0, i * bh, w, bh, col)
    for x in range(0, w, 12):
        c.vline(x, 0, h - 1, BLACK)
    cx, cy = w // 2, h // 2
    c.rect(cx - 7, cy - 7, 14, 14, BLACK)
    c.rect(cx - 5, cy - 5, 10, 10, PINK)
    c.rect(cx - 3, cy - 3, 6, 6, BLACK)
    c.rect(cx - 1, cy - 1, 2, 2, INK)
    for x in range(3, w, 8):
        c.vline(x, 1, 4, INK)
        c.vline(x, h - 5, h - 2, INK)
    return c


# ---- families: each returns a list of Canvas, one per discrete frame ----

def fam_signal(w, h):
    frames = []
    for t in range(5):
        c = Canvas(w, h)
        base_grid(c)
        n = 5
        bw = max(2, w // (n * 2 + 2))
        gap = max(1, bw // 2)
        total = n * bw + (n - 1) * gap
        x0 = (w - total) // 2
        yb = h - 4
        for i in range(n):
            level = i + 1
            bh = max(2, (h - 10) * level // n)
            x = x0 + i * (bw + gap)
            on = i <= t
            col = INK if i == t else (COBALT if on else COBALT_DEEP)
            if i == t:
                col = PINK
            c.rect(x, yb - bh, bw, bh, col)
        frames.append(c)
    return frames


def fam_glitch(w, h):
    frames = []
    for t in range(6):
        c = Canvas(w, h)
        c.rect(0, 0, w, h, BLACK)
        bands = 7
        for b in range(bands):
            y0 = b * h // bands
            y1 = (b + 1) * h // bands
            r = rnd(_name("glitch") + t * 31 + b, 1)
            dx = (r % 9) - 4
            col = (COBALT, DIM, COBALT_DEEP, PINK)[r % 4]
            for y in range(y0, y1):
                off = dx if (y - y0) < max(1, (y1 - y0) // 3) else 0
                for x in range(w):
                    sx = (x - off) % w
                    if (x + y * 3 + t) % 17 < 3:
                        c.px(x, y, col)
                    elif rnd(_name("g%d-%d-%d" % (t, b, y * w + x)), 1) % 23 == 0:
                        c.px(x, y, INK)
        c.hline(0, 0, w - 1, PINK if t % 2 else COBALT)
        c.hline(h - 1, 0, w - 1, COBALT if t % 2 else PINK)
        frames.append(c)
    return frames


def fam_scan(w, h):
    frames = []
    positions = list(range(0, h, max(1, h // 6)))[:6]
    for t, y in enumerate(positions):
        c = Canvas(w, h)
        base_grid(c)
        c.rect(1, 1, w - 2, h - 2, (40, 44, 60), fill=False)
        c.hline(y, 0, w - 1, INK)
        c.hline(y - 1, 0, w - 1, COBALT)
        c.hline(y + 1, 0, w - 1, COBALT_DEEP)
        for x in range(0, w, 6):
            c.vline(x, max(0, y - 3), y - 2, (30, 34, 48))
        frames.append(c)
    return frames


def fam_static(w, h):
    frames = []
    for t in range(4):
        c = Canvas(w, h)
        for y in range(h):
            for x in range(w):
                r = rnd(_name("static-%d-%d-%d" % (t, x, y)), 1)
                v = r % 100
                if v < 6:
                    c.px(x, y, INK)
                elif v < 12:
                    c.px(x, y, COBALT_DEEP)
                elif v < 15:
                    c.px(x, y, PINK)
        c.rect(0, h // 2 - 1, w, 2, BLACK)
        frames.append(c)
    return frames


def fam_pulse(w, h):
    """A discrete radar ping: one square ring per frame, older rings linger."""
    frames = []
    cx, cy = w // 2, h // 2
    step = max(4, (min(w, h) // 2 - 2) // 5)
    for t in range(6):
        c = Canvas(w, h)
        base_grid(c)
        c.hline(cy, 0, w - 1, DIM)
        c.vline(cx, 0, h - 1, DIM)
        for d in (8, 14):
            c.hline(cy, cx - d, cx - d + 2, COBALT_DEEP)
            c.hline(cy, cx + d - 2, cx + d, COBALT_DEEP)
            c.vline(cx, cy - d, cy - d + 2, COBALT_DEEP)
            c.vline(cx, cy + d - 2, cy + d, COBALT_DEEP)
        c.rect(cx - 1, cy - 1, 2, 2, INK)
        c.hline(cy, cx - 3, cx - 2, PINK)
        c.hline(cy, cx + 1, cx + 2, PINK)
        c.vline(cx, cy - 3, cy - 2, PINK)
        c.vline(cx, cy + 1, cy + 2, PINK)
        for k in range(t + 1):
            r = 3 + k * step
            age = t - k
            if age == 0:
                col = PINK
            elif age == 1:
                col = COBALT
            elif age == 2:
                col = COBALT_DEEP
            else:
                col = DIM
            x0, x1 = cx - r, cx + r
            y0, y1 = cy - r, cy + r
            c.hline(y0, x0, x1, col)
            c.hline(y0 + 1, x0, x1, col)
            c.hline(y1 - 1, x0, x1, col)
            c.hline(y1, x0, x1, col)
            c.vline(x0, y0, y1, col)
            c.vline(x0 + 1, y0, y1, col)
            c.vline(x1 - 1, y0, y1, col)
            c.vline(x1, y0, y1, col)
            if age == 0:
                c.rect(cx - 2, y0, 5, 2, PINK)
                c.rect(cx - 2, y1 - 1, 5, 2, PINK)
                c.rect(x0, cy - 2, 2, 5, PINK)
                c.rect(x1 - 1, cy - 2, 2, 5, PINK)
                c.rect(cx, y0 - 1, 2, 2, INK)
        frames.append(c)
    return frames


def fam_tear(w, h):
    """A vertical tear: the right half is displaced up/down by a discrete offset."""
    frames = []
    src = test_card(w, h)
    shifts = (3, -4, 5, -2, 4, -5)
    for t in range(6):
        c = Canvas(w, h)
        seam = w // 2 + (t % 3 - 1) * 5
        dy = shifts[t]
        for y in range(h):
            for x in range(w):
                if x < seam:
                    c.px(x, y, src.get(x, y))
                else:
                    c.px(x, y, src.get(x, (y + dy) % h))
        for y in range(0, h, 2):
            jog = 1 if (y // 2 + t) % 3 == 0 else 0
            sx = max(1, min(w - 2, seam + jog))
            c.vline(sx - 1, y, y + 1, BLACK)
            c.vline(sx, y, y + 1, INK)
            c.vline(sx + 1, y, y + 1, PINK if (y // 4 + t) % 2 == 0 else COBALT)
        for i, yy in enumerate((9, 25, 41)):
            ln = 3 + (t + i) % 6
            c.hline(yy, max(0, seam - ln), min(w - 1, seam + ln),
                    INK if i % 2 else PINK)
        for i in range(3):
            yy = rnd(_name("tear-line-%d-%d" % (t, i)), 1) % h
            c.hline(yy, 0, w - 1, BLACK if i % 2 else DIM)
        frames.append(c)
    return frames


def fam_blocks(w, h):
    """Macroblock corruption: independent 12x12 blocks shifted or filled."""
    frames = []
    src = test_card(w, h)
    bw, bh = 12, 12
    for t in range(5):
        c = Canvas(w, h)
        for y in range(h):
            for x in range(w):
                c.px(x, y, src.get(x, y))
        for by in range(h // bh):
            for bx in range(w // bw):
                seed = _name("blocks-%d-%d-%d" % (t, bx, by))
                r = rnd(seed, 1)
                if r % 3:
                    continue
                x0, y0 = bx * bw, by * bh
                mode = (r // 3) % 4
                if mode == 0:
                    dx = ((rnd(seed + 1, 1) % 3) + 1) * (1 if rnd(seed + 3, 1) & 1 else -1)
                    dy = ((rnd(seed + 2, 1) % 4) + 2) * (1 if rnd(seed + 4, 1) & 1 else -1)
                    for yy in range(bh):
                        for xx in range(bw):
                            c.px(x0 + xx, y0 + yy,
                                 src.get((x0 + xx - dx) % w, (y0 + yy - dy) % h))
                elif mode == 1:
                    for yy in range(bh):
                        for xx in range(bw):
                            v = rnd(seed + 10 + yy * bw + xx, 1) % 100
                            if v < 25:
                                c.px(x0 + xx, y0 + yy, INK)
                            elif v < 45:
                                c.px(x0 + xx, y0 + yy, PINK)
                            elif v < 65:
                                c.px(x0 + xx, y0 + yy, COBALT)
                            else:
                                c.px(x0 + xx, y0 + yy, BLACK)
                elif mode == 2:
                    c.rect(x0, y0, bw, bh, COBALT_DEEP)
                    for yy in range(2, bh, 3):
                        c.hline(y0 + yy, x0, x0 + bw - 1, BLACK)
                else:
                    c.rect(x0, y0, bw, bh, PINK)
                    c.rect(x0, y0 + bh // 2 - 1, bw, 2, BLACK)
        for i in range(3):
            yy = rnd(_name("blocks-line-%d-%d" % (t, i)), 1) % h
            c.hline(yy, 0, w - 1, BLACK if i % 2 else PINK)
        frames.append(c)
    return frames


def fam_beacon(w, h):
    """A discrete lamp cycle: on, afterglow, dim, off. No sine, no easing."""
    frames = []
    cx, cy = w // 2, h // 2
    x0, y0, x1, y1 = cx - 7, cy - 8, cx + 7, cy + 8
    for t in range(4):
        c = Canvas(w, h)
        base_grid(c)
        c.vline(cx, y0 - 6, y0 - 1, COBALT_DEEP)
        c.rect(cx - 1, y0 - 8, 2, 2, PINK if t < 2 else DIM)
        c.rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, COBALT_DEEP, fill=False)
        brackets(c, x0, y0, x1, y1, 4, INK)
        c.rect(x0 + 2, y0 + 2, x1 - x0 - 3, y1 - y0 - 3, BLACK)
        lx, ly = cx - 3, cy - 3
        if t == 0:
            c.rect(lx - 1, ly - 1, 8, 8, PINK)
            c.rect(lx, ly, 6, 6, INK)
            c.hline(cy, x0 - 5, x0 - 1, PINK)
            c.hline(cy, x1 + 1, x1 + 5, PINK)
            c.vline(cx, y0 - 12, y0 - 9, PINK)
            c.px(x0 - 2, y0 - 2, PINK)
            c.px(x1 + 2, y0 - 2, PINK)
            c.px(x0 - 2, y1 + 2, PINK)
            c.px(x1 + 2, y1 + 2, PINK)
        elif t == 1:
            c.rect(lx - 1, ly - 1, 8, 8, COBALT)
            c.rect(lx, ly, 6, 6, PINK)
            c.hline(cy, x0 - 3, x0 - 1, COBALT_DEEP)
            c.hline(cy, x1 + 1, x1 + 3, COBALT_DEEP)
        elif t == 2:
            c.rect(lx + 1, ly + 1, 4, 4, COBALT_DEEP)
            c.rect(lx + 2, ly + 2, 2, 2, DIM)
        else:
            c.rect(lx + 1, ly + 1, 4, 4, DIM, fill=False)
            c.rect(lx + 2, ly + 2, 2, 2, DIM)
        c.rect(cx - 2, y1 + 1, 4, 6, COBALT_DEEP)
        c.rect(cx - 5, y1 + 7, 10, 2, INK)
        frames.append(c)
    return frames


def fam_pane(w, h):
    """A reusable single-frame pane: corner brackets, title notch, divider."""
    c = Canvas(w, h)
    base_grid(c)
    c.rect(0, 0, w, h, COBALT_DEEP, fill=False)
    c.rect(2, 2, w - 4, h - 4, DIM, fill=False)
    brackets(c, 0, 0, w - 1, h - 1, 7, INK)
    c.rect(8, 0, 12, 3, BLACK)
    c.hline(3, 8, 19, PINK)
    c.hline(3, 20, 26, COBALT_DEEP)
    c.hline(h - 6, 4, w - 5, COBALT_DEEP)
    c.rect(w // 2 - 2, h - 7, 5, 3, PINK)
    c.rect(w - 7, 4, 3, 3, PINK)
    c.rect(w - 11, 4, 2, 2, COBALT)
    return [c]


FAMILIES = {
    "beacon": (fam_beacon, 4),
    "blocks": (fam_blocks, 5),
    "glitch": (fam_glitch, 6),
    "pane": (fam_pane, 1),
    "pulse": (fam_pulse, 6),
    "scan": (fam_scan, 6),
    "signal": (fam_signal, 5),
    "static": (fam_static, 4),
    "tear": (fam_tear, 6),
}


def build(out, only, cols, rows):
    units_root = os.path.join(out, "units")
    os.makedirs(units_root, exist_ok=True)
    index = []
    names = only or sorted(FAMILIES)
    for name in names:
        fn, nframes = FAMILIES[name]
        frames = fn(cols, rows * 2)
        assert len(frames) == nframes, (name, len(frames), nframes)
        udir = os.path.join(units_root, name)
        fdir = os.path.join(udir, "frames")
        os.makedirs(fdir, exist_ok=True)
        pairs = []
        for i, cv in enumerate(frames, 1):
            fname = "%04d.ppm" % i
            data = cv.ppm()
            with open(os.path.join(fdir, fname), "wb") as fh:
                fh.write(data)
            pairs.append((fname, sha256_bytes(data)))
        unit_sha = unit_digest(pairs)
        meta = {
            "version": CONTRACT_VERSION,
            "slug": name,
            "kind": "pixel-frames+ppm-p6",
            "grid": {"cols": cols, "rows": rows},
            "fps": 8,
            "frames": nframes,
            "frame_pattern": FRAME_PATTERN,
            "pixel_format": {"encoding": "ppm-p6", "maxval": 255,
                             "width": cols, "height": rows * 2},
            "public": None,  # 三态：未判定（口径未定），不是 false
            "license": "self-made",
            "source": {"repo": "https://github.com/CAI991108/Project-Elyms",
                       "note": "program-generated by tools/gen/gen.py"},
            "sha256": unit_sha,
        }
        with open(os.path.join(udir, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=2)
        index.append({
            "slug": name, "sha256": unit_sha,
            "grid": {"cols": cols, "rows": rows},
            "fps": 8, "frames": nframes, "public": None, "license": "self-made",
        })
    bundle_sha = bundle_digest([(u["slug"], u["sha256"]) for u in index])
    bundle = {
        "version": CONTRACT_VERSION,
        "generated_at": "2026-11-09T23:59:00+08:00",
        "generated_by": "project-elyms/tools/gen 0.2",
        "source_repo": "https://github.com/CAI991108/Project-Elyms",
        "source_commit": None,
        "units": index,
        "sha256": bundle_sha,
    }
    with open(os.path.join(out, "bundle.json"), "w", encoding="utf-8") as fh:
        json.dump(bundle, fh, ensure_ascii=False, indent=2)
    return bundle


def read_ppm(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"P6":
        raise SystemExit("not P6: %s" % path)
    i = 2
    toks = []
    while len(toks) < 3:
        while i < len(data) and data[i:i + 1].isspace():
            i += 1
        j = i
        while j < len(data) and not data[j:j + 1].isspace():
            j += 1
        toks.append(data[i:j])
        i = j
    i += 1
    return int(toks[0]), int(toks[1]), data[i:]


def preview(bundle_dir, out, mode):
    b = json.load(open(os.path.join(bundle_dir, "bundle.json"), encoding="utf-8"))
    chunks = [b"\x1b[?25l"]
    for u in b["units"]:
        udir = os.path.join(bundle_dir, "units", u["slug"])
        for i in range(1, u["frames"] + 1):
            w, h, px = read_ppm(os.path.join(udir, "frames", "%04d.ppm" % i))
            lines = []
            if mode == "block":
                for y in range(0, h, 2):
                    row = []
                    for x in range(w):
                        o1 = (y * w + x) * 3
                        o2 = ((y + 1) * w + x) * 3
                        top = px[o1:o1 + 3]
                        bot = px[o2:o2 + 3]
                        row.append("\x1b[38;2;%d;%d;%dm\x1b[48;2;%d;%d;%dm\u2580"
                                   % (top[0], top[1], top[2], bot[0], bot[1], bot[2]))
                    lines.append("".join(row))
            else:
                ramp = " .:-=+*#%@"
                for y in range(0, h, 2):
                    row = []
                    for x in range(w):
                        o1 = (y * w + x) * 3
                        o2 = ((y + 1) * w + x) * 3
                        lum = (px[o1] + px[o1 + 1] + px[o1 + 2] +
                               px[o2] + px[o2 + 1] + px[o2 + 2]) / 6.0
                        row.append(ramp[min(9, int(lum / 25.6))])
                    lines.append("".join(row))
            chunks.append(("\x1b[H" + "\r\n".join(lines) + "\x1b[0m").encode("utf-8"))
    chunks.append(b"\x1b[?25h\x1b[0m\r\n")
    data = b"".join(chunks)
    with open(out, "wb") as fh:
        fh.write(data)
    return len(b["units"]), sum(u["frames"] for u in b["units"]), len(data)


def main(argv):
    ap = argparse.ArgumentParser(description="program-generated asset family")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("build")
    p.add_argument("--out", required=True)
    p.add_argument("--only", default="")
    p.add_argument("--grid", default="48x24")
    q = sub.add_parser("preview")
    q.add_argument("--bundle", required=True)
    q.add_argument("--out", required=True)
    q.add_argument("--mode", default="block", choices=["block", "ascii"])
    args = ap.parse_args(argv[1:])

    if args.cmd == "list":
        for name in sorted(FAMILIES):
            print("%-8s %d frames" % (name, FAMILIES[name][1]))
        return 0
    if args.cmd == "build":
        cols, rows = [int(v) for v in args.grid.lower().split("x")]
        only = [s.strip() for s in args.only.split(",") if s.strip()] or None
        bundle = build(args.out, only, cols, rows)
        print("bundle: %s" % args.out)
        print("units : %s" % ", ".join(u["slug"] for u in bundle["units"]))
        print("sha256: %s" % bundle["sha256"])
        return 0
    if args.cmd == "preview":
        u, f, n = preview(args.bundle, args.out, args.mode)
        print("preview: %d unit(s), %d frame(s), %d bytes -> %s" % (u, f, n, args.out))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
