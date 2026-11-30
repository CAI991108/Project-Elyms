#!/usr/bin/env python3
"""Build the seg2 character FX bundles A/B/C.

One 436-frame unit per variant, one foot window. The transparent background is
the exact #FF00FF key (the engine paints it with SGR 49, so foot's alpha shows
through). The rewritten background is an explicit cell background colour (SGR
48), which foot's alpha-mode=default keeps opaque. That is how a single
terminal goes from glass to a solid rendered card without a second window.

Effects (all baked per frame, deterministic):
- persistent scanline + moiré + 1px jitter / dirty rows;
- pose-04-talk from the tail, big glitch / linescan at the move, then
  pose-06-talk;
- pulses during window moves, new windows, menu and aether stages;
- at T_REWRITE the background materialises (linescan / block / tear depending
  on the variant) with a strong glitch burst.

Usage: ./seg2-make-fx.py [a|b|c]
"""

import hashlib
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

from paths import ROOT, WORK

HERE = Path(__file__).resolve().parent
KEYED = ROOT / "work/shot0/keyed-preview-2026-11-13/units"
OPAQUE = ROOT / "assets/bundles/shot0-2026-11-13/units"
OUT = WORK / "bundles"

W, H = 160, 180
TICKS = 436
FPS = 30
KEY = (255, 0, 255)
KEY_B = bytes(KEY)
POSE_FRAMES = 180
POSE5_FRAMES = 88
POSE_COUNTS = {4: POSE_FRAMES, 6: POSE_FRAMES, 5: POSE5_FRAMES}
T_POSE = 14       # 0.467 s, mid char slide
T_CARD = 236      # 7.867 s, background fully opaque
T_POSE5 = 326     # 10.867 s, pose-06-talk held 3 s on the card -> pose-05-boil
T_POSE4B = T_POSE5 + POSE5_FRAMES  # 414 (13.80 s) boil played once -> back to pose-04-talk
T_REWRITE = 222   # 7.400 s
REWRITE_LEN = 14  # 0.467 s
BUCKETS = 32
BUCKET_LO = 0.80
BUCKET_STEP = 0.011

VARIANTS = {
    "a": {
        "name": "scanline",
        "seed": 11,
        "shake": 1.1,
        "tears": 5,
        "blocks": 2,
        "ghost": 1,
        "moire": 0.030,
        "scan": 4,
        "scan_floor": 0.955,
        "rgb": False,
        "scanline_burst": True,
        "flash": False,
    },
    "b": {
        "name": "dirty-blocks",
        "seed": 22,
        "shake": 1.7,
        "tears": 4,
        "blocks": 12,
        "ghost": 4,
        "moire": 0.050,
        "scan": 6,
        "scan_floor": 0.970,
        "rgb": True,
        "scanline_burst": False,
        "flash": False,
    },
    "mix": {
        "name": "mix",
        "seed": 44,
        "shake": 1.0,
        "tears": 3,
        "blocks": 7,
        "ghost": 3,
        "moire": 0.030,
        "scan": 5,
        "scan_floor": 0.970,
        "rgb": True,
        "rgb_threshold": 0.55,
        "rgb_alpha": 0.12,
        "scanline_burst": True,
        "flash": False,
        "mix_rewrite": True,
        "jitter_step": 8,
    },
    "mix2": {
        "name": "mix2",
        "seed": 55,
        "shake": 0.5,
        "tears": 1,
        "tear_amp": 2,
        "blocks": 5,
        "ghost": 1,
        "moire": 0.028,
        "scan": 5,
        "scan_floor": 0.972,
        "rgb": True,
        "rgb_threshold": 0.55,
        "rgb_alpha": 0.10,
        "scanline_burst": True,
        "flash": False,
        "mix_rewrite": True,
        "jitter_step": 20,
    },
    "mix3": {
        "name": "mix3",
        "seed": 66,
        "shake": 0.5,
        "tears": 1,
        "tear_amp": 2,
        "blocks": 5,
        "ghost": 1,
        "moire": 0.028,
        "scan": 5,
        "scan_floor": 0.972,
        "rgb": True,
        "rgb_threshold": 0.55,
        "rgb_alpha": 0.10,
        "scanline_burst": True,
        "flash": False,
        "mix_rewrite": True,
        "jitter_step": 20,
        "card_fx": True,
        "card_scan_floor": 0.948,
        "card_scan": 5,
        "card_moire": 0.032,
        "card_row_step": 22,
        "card_block_step": 30,
    },
    "c": {
        "name": "tear-shake",
        "seed": 33,
        "shake": 2.8,
        "tears": 12,
        "blocks": 3,
        "ghost": 2,
        "moire": 0.025,
        "scan": 5,
        "scan_floor": 0.950,
        "rgb": False,
        "scanline_burst": True,
        "flash": True,
    },
}

VARIANTS["base"] = dict(VARIANTS["mix3"])
VARIANTS["base"]["name"] = "base"


def read_ppm(path):
    data = Path(path).read_bytes()
    parts = data.split(b"\n", 3)
    if len(parts) != 4 or parts[0] != b"P6":
        raise SystemExit("bad PPM: %s" % path)
    w, h = map(int, parts[1].split())
    if parts[2].strip() != b"255" or len(parts[3]) != w * h * 3:
        raise SystemExit("bad PPM raster: %s" % path)
    return w, h, parts[3]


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


def clamp8(value):
    return int(clamp(value, 0, 255))


def clamp(value, lo, hi):
    return lo if value < lo else hi if value > hi else value


def scale_color(color, factor):
    return bytes(
        (clamp(int(color[0] * factor), 0, 255),
         clamp(int(color[1] * factor), 0, 255),
         clamp(int(color[2] * factor), 0, 255))
    )


def load_pose(pose, count=POSE_FRAMES):
    keyed = []
    opaque = []
    for index in range(1, count + 1):
        _, _, k = read_ppm(KEYED / pose / "frames" / ("%04d.ppm" % index))
        _, _, o = read_ppm(OPAQUE / pose / "frames" / ("%04d.ppm" % index))
        keyed.append(k)
        opaque.append(o)
    return keyed, opaque


def build_palette(sources):
    colors = set()
    for pose in sources:
        keyed, opaque = sources[pose]
        for k, o in zip(keyed, opaque):
            for i in range(0, len(k), 3):
                if k[i:i + 3] == KEY_B:
                    colors.add(bytes(o[i:i + 3]))
                else:
                    colors.add(bytes(k[i:i + 3]))
    palette = sorted(colors)
    if len(palette) > 255:
        raise SystemExit("palette too large: %d" % len(palette))
    return palette


def build_indexes(sources, palette):
    color_index = {color: index + 1 for index, color in enumerate(palette)}
    char = {pose: [] for pose in sources}
    bgfull = {pose: [] for pose in sources}
    for pose in sources:
        keyed, opaque = sources[pose]
        for k, o in zip(keyed, opaque):
            ci = bytearray(W * H)
            bg = bytearray(W * H * 3)
            previous = None
            for y in range(H):
                base = y * W
                positions = []
                colors = []
                for x in range(W):
                    j = (base + x) * 3
                    if k[j:j + 3] == KEY_B:
                        positions.append(x)
                        colors.append(o[j:j + 3])
                    else:
                        ci[base + x] = color_index[bytes(k[j:j + 3])]
                row = bytearray(W * 3)
                if positions:
                    for x in range(positions[0]):
                        row[x * 3:x * 3 + 3] = colors[0]
                    for index, x in enumerate(positions):
                        row[x * 3:x * 3 + 3] = colors[index]
                    for index in range(len(positions) - 1):
                        x0, x1 = positions[index], positions[index + 1]
                        c0, c1 = colors[index], colors[index + 1]
                        span = x1 - x0
                        for x in range(x0 + 1, x1):
                            u = (x - x0) / span
                            row[x * 3:x * 3 + 3] = bytes(
                                int(c0[c] * (1 - u) + c1[c] * u) for c in range(3)
                            )
                    for x in range(positions[-1] + 1, W):
                        row[x * 3:x * 3 + 3] = colors[-1]
                elif previous is not None:
                    row = bytearray(previous)
                else:
                    row = bytearray(bytes((30, 30, 46)) * W)
                bg[base * 3:(base + W) * 3] = row
                previous = row
            char[pose].append(ci)
            bgfull[pose].append(bg)
    return char, bgfull


def build_grids(cfg):
    grids = []
    for phase in range(8):
        grid = bytearray(W * H)
        for y in range(H):
            scan = cfg["scan_floor"] if y % cfg["scan"] == 0 else 1.0
            base = y * W
            for x in range(W):
                moire = 1.0 + cfg["moire"] * math.sin(
                    x * 0.33 + y * 0.57 + phase * 0.8
                )
                bucket = int((scan * moire - BUCKET_LO) / BUCKET_STEP)
                grid[base + x] = clamp(bucket, 0, BUCKETS - 1)
        grids.append(grid)
    return grids


def build_lut(palette):
    lut = []
    for bucket in range(BUCKETS):
        factor = BUCKET_LO + bucket * BUCKET_STEP
        lut.append([b""] + [scale_color(color, factor) for color in palette])
    return lut


def build_bg_lut():
    lut = []
    for bucket in range(BUCKETS):
        factor = BUCKET_LO + bucket * BUCKET_STEP
        table = bytes(clamp(int(value * factor), 0, 255) for value in range(256))
        lut.append(table)
    return lut


def shift_map(src, dx, dy):
    out = bytearray(W * H)
    for y in range(H):
        sy = y - dy
        if sy < 0 or sy >= H:
            continue
        row = src[sy * W:(sy + 1) * W]
        if dx >= 0:
            out[y * W + dx:y * W + W] = row[:W - dx]
        else:
            out[y * W:y * W + W + dx] = row[-dx:]
    return out


def tear_rows(src, y0, rows, dx):
    for y in range(y0, min(H, y0 + rows)):
        row = src[y * W:(y + 1) * W]
        if dx >= 0:
            src[y * W + dx:y * W + W] = row[:W - dx]
            src[y * W:y * W + dx] = bytes(dx)
        else:
            src[y * W:y * W + W + dx] = row[-dx:]
            src[y * W + W + dx:y * W + W] = bytes(-dx)


def copy_block(dst, src, sx, sy, bw, bh, dx, dy):
    for y in range(bh):
        ty = dy + y
        syy = sy + y
        if not (0 <= ty < H and 0 <= syy < H):
            continue
        tx = dx
        sxx = sx
        if tx < 0 or sxx < 0:
            cut = max(-tx, -sxx)
            tx += cut
            sxx += cut
            bw2 = bw - cut
        else:
            bw2 = bw
        if tx + bw2 > W or sxx + bw2 > W:
            bw2 = min(W - tx, W - sxx)
        if bw2 <= 0:
            continue
        dst[ty * W + tx:ty * W + tx + bw2] = src[syy * W + sxx:syy * W + sxx + bw2]


def pulse(t, start, end, peak):
    if t < start or t > end:
        return 0.0
    u = (t - start) / (end - start)
    return peak * math.sin(math.pi * u)


PULSES = (
    (0.10, 0.55, 0.30),
    (0.26, 0.68, 0.45),
    (0.40, 0.60, 0.55),
    (0.60, 0.88, 0.40),
    (0.88, 1.55, 0.18),
    (1.92, 2.15, 0.30),
    (2.55, 2.90, 0.28),
    (2.95, 7.30, 0.05),
    (3.50, 3.75, 0.14),
    (4.80, 5.05, 0.14),
    (6.00, 6.25, 0.15),
    (7.35, 7.95, 0.65),
    (7.80, 8.02, 0.35),
    (8.00, 8.40, 0.18),
    (10.78, 11.02, 0.50),
    (13.70, 13.94, 0.55),
)


def intensity(t):
    value = 0.12
    for start, end, peak in PULSES:
        value += pulse(t, start, end, peak)
    return min(1.0, value)


def rewrite_progress(tick):
    return clamp((tick - T_REWRITE) / REWRITE_LEN, 0.0, 1.0)


def block_thresholds(tick):
    rng = random.Random(9000 + tick)
    return bytes(int(rng.random() * 255) for _ in range(8 * 9))


def overlay_band(out, y, color, alpha, rows=2):
    for yy in range(max(0, y), min(H, y + rows)):
        base = yy * W * 3
        for x in range(W):
            j = base + x * 3
            for c in range(3):
                out[j + c] = int(out[j + c] * (1 - alpha) + color[c] * alpha)


def flash(out, color, alpha):
    for j in range(0, len(out), 3):
        for c in range(3):
            out[j + c] = int(out[j + c] * (1 - alpha) + color[c] * alpha)


def color_split_overlay(out, ci, grid, lut, dx, channel, alpha):
    shifted = shift_map(ci, dx, 0)
    lut_only = [None] * BUCKETS
    for b in range(BUCKETS):
        row = [b""]
        for color in lut[b][1:]:
            tint = [0, 0, 0]
            tint[channel] = color[channel]
            row.append(bytes(tint))
        lut_only[b] = row
    for i in range(W * H):
        idx = shifted[i]
        if not idx or ci[i]:
            continue
        j = i * 3
        tint = lut_only[grid[i]][idx]
        for c in range(3):
            out[j + c] = int(out[j + c] * (1 - alpha) + tint[c] * alpha)


def make_frame(cfg, state, tick, palette, char_idx, bgfull):
    t = tick / FPS
    if tick < T_POSE:
        pose = 4
        src = tick % POSE_COUNTS[4]
    elif tick < T_POSE5:
        pose = 6
        src = (tick - T_POSE) % POSE_COUNTS[6]
    elif tick < T_POSE4B:
        pose = 5
        src = tick - T_POSE5
    else:
        pose = 4
        src = (tick - T_POSE4B) % POSE_COUNTS[4]
    ci = bytearray(char_idx[pose][src])
    inten = intensity(t)
    rng = random.Random(cfg["seed"] * 100000 + tick)

    # persistent jitter + burst shake
    amp = cfg["shake"] * inten
    dx = 0
    dy = 0
    if inten > 0.22:
        dx = int(round(rng.uniform(-amp, amp)))
        dy = int(round(rng.uniform(-amp * 0.5, amp * 0.5)))
    elif "jitter_step" in cfg:
        if tick % cfg["jitter_step"] == 0:
            dx = rng.choice((-1, 1))
    else:
        dx = rng.choice((-1, 0, 0, 1))
    if dx or dy:
        ci = shift_map(ci, dx, dy)

    # tears (row bands), stronger with intensity
    tear_count = int(cfg["tears"] * inten)
    for _ in range(tear_count):
        y0 = rng.randrange(0, H)
        rows = rng.randrange(1, 7)
        shift = int(round(rng.uniform(-1, 1) * (1 + cfg.get("tear_amp", 4) * inten)))
        tear_rows(ci, y0, rows, shift)

    # dirty buffer: stale rows from the previous frame
    ghost_count = int(cfg["ghost"] * inten)
    for _ in range(ghost_count):
        y0 = rng.randrange(0, H)
        rows = rng.randrange(1, 5)
        ci[y0 * W:(y0 + rows) * W] = state["prev"][y0 * W:(y0 + rows) * W]

    # blocks: displaced character / stale blocks
    block_count = int(cfg["blocks"] * inten)
    for _ in range(block_count):
        bw = rng.choice((4, 8, 8, 12, 16))
        bh = rng.choice((4, 8, 8, 12))
        sx = rng.randrange(0, W - bw)
        sy = rng.randrange(0, H - bh)
        tx = clamp(sx + rng.randrange(-6, 7), 0, W - bw)
        ty = clamp(sy + rng.randrange(-6, 7), 0, H - bh)
        if rng.random() < 0.5:
            copy_block(ci, state["prev"], sx, sy, bw, bh, tx, ty)
        else:
            copy_block(ci, ci, sx, sy, bw, bh, tx, ty)
    if "jitter_step" in cfg and tick % 15 == 0:
        bw, bh = 4, 4
        sx = rng.randrange(0, W - bw - 1)
        sy = rng.randrange(0, H - bh - 1)
        copy_block(ci, state["prev"], sx, sy, bw, bh, sx, sy)

    state["prev"] = bytes(ci)

    progress = rewrite_progress(tick)
    colored_all = progress >= 1.0
    if progress <= 0.0:
        colored_rows = -1
    elif cfg.get("mix_rewrite"):
        colored_rows = int(progress * H)
    elif cfg["name"] == "scanline" or cfg["name"] == "tear-shake":
        colored_rows = int(progress * H)
        if cfg["name"] == "tear-shake":
            colored_rows += int(3 * math.sin(tick * 1.7))
    else:
        colored_rows = -2  # block mode, handled below

    grid = cfg["grids"][(tick // 2) % 8]
    lut = cfg["lut"]
    out = bytearray(W * H * 3)

    bg = bgfull[pose][src]
    bg_lut = cfg["bg_lut"]
    if cfg.get("mix_rewrite") and progress > 0.0:
        thresholds = block_thresholds(tick)
        boundary = int(progress * H)
        for y in range(H):
            by = y // 20
            base = y * W
            for x in range(W):
                j = (base + x) * 3
                bx = x // 20
                colored = y < boundary or progress >= 1.0 or (
                    (progress * 255.0) > thresholds[by * 8 + bx]
                )
                if colored:
                    bucket = grid[base + x]
                    out[j] = bg_lut[bucket][bg[j]]
                    out[j + 1] = bg_lut[bucket][bg[j + 1]]
                    out[j + 2] = bg_lut[bucket][bg[j + 2]]
                else:
                    out[j:j + 3] = KEY_B
    elif cfg["name"] == "dirty-blocks" and progress > 0.0:
        thresholds = block_thresholds(tick)
        for y in range(H):
            by = y // 20
            base = y * W
            for x in range(W):
                j = (base + x) * 3
                bx = x // 20
                if progress >= 1.0 or (progress * 255.0) > thresholds[by * 8 + bx]:
                    bucket = grid[base + x]
                    out[j] = bg_lut[bucket][bg[j]]
                    out[j + 1] = bg_lut[bucket][bg[j + 1]]
                    out[j + 2] = bg_lut[bucket][bg[j + 2]]
                else:
                    out[j:j + 3] = KEY_B
    else:
        for y in range(H):
            base = y * W
            if y < colored_rows:
                for x in range(W):
                    j = (base + x) * 3
                    bucket = grid[base + x]
                    out[j] = bg_lut[bucket][bg[j]]
                    out[j + 1] = bg_lut[bucket][bg[j + 1]]
                    out[j + 2] = bg_lut[bucket][bg[j + 2]]
            else:
                out[base * 3:(base + W) * 3] = KEY_B * W

    for i in range(W * H):
        idx = ci[i]
        if idx:
            j = i * 3
            out[j:j + 3] = lut[grid[i]][idx]

    # spatial RGB split on strong frames (dirty variant)
    if cfg["rgb"] and inten > cfg.get("rgb_threshold", 0.75):
        alpha = cfg.get("rgb_alpha", 0.16)
        color_split_overlay(out, ci, grid, lut, 2, 0, alpha)
        color_split_overlay(out, ci, grid, lut, -2, 2, alpha)

    # scanline band sweeps
    if cfg["scanline_burst"] and inten > 0.35:
        sweep = int((t * 3.0) % 1.0 * H)
        overlay_band(out, sweep, (205, 214, 244), min(0.8, inten), rows=2)
    # the pose switch gets its own full-height linescan sweep
    if cfg["scanline_burst"] and 11 <= tick <= 22:
        sweep = int((tick - 11) / 11.0 * H)
        overlay_band(out, sweep, (196, 210, 255), 0.95, rows=4)
    # the switch to pose-05-boil gets the same linescan mask
    if cfg["scanline_burst"] and T_POSE5 - 5 <= tick <= T_POSE5 + 6:
        sweep = int((tick - (T_POSE5 - 5)) / 11.0 * H)
        overlay_band(out, sweep, (196, 210, 255), 0.95, rows=4)
    # and the switch back to pose-04-talk after the boil finishes
    if cfg["scanline_burst"] and T_POSE4B - 5 <= tick <= T_POSE4B + 6:
        sweep = int((tick - (T_POSE4B - 5)) / 11.0 * H)
        overlay_band(out, sweep, (196, 210, 255), 0.95, rows=4)

    # rewrite boundary line
    if 0.0 < progress < 1.0 and cfg["name"] != "dirty-blocks":
        overlay_band(out, max(0, colored_rows), (180, 190, 254), 0.75, rows=2)

    # tear variant flash at pose switch and rewrite start
    if cfg["flash"]:
        if tick == 14:
            flash(out, (232, 236, 245), 1.0)
        elif tick in (13, 15):
            flash(out, (232, 236, 245), 0.45)
        if tick == T_REWRITE:
            flash(out, (232, 236, 245), 1.0)
        elif tick in (T_REWRITE - 1, T_REWRITE + 1):
            flash(out, (232, 236, 245), 0.5)

    # persistent texture on the opaque card after the rewrite
    if cfg.get("card_fx") and progress >= 1.0:
        floor = cfg.get("card_scan_floor", 0.942)
        period = cfg.get("card_scan", 5)
        moire = cfg.get("card_moire", 0.038)
        for y in range(H):
            row_mul = floor if (y % period == 0) else 1.0
            base = y * W
            for x in range(W):
                j = (base + x) * 3
                factor = row_mul * (1.0 + moire * math.sin(x * 0.33 + y * 0.17 + tick * 0.04))
                out[j] = clamp8(out[j] * factor)
                out[j + 1] = clamp8(out[j + 1] * factor)
                out[j + 2] = clamp8(out[j + 2] * factor)
        prev_rgb = state.get("prev_rgb")
        if prev_rgb:
            if tick % cfg.get("card_row_step", 10) == 0:
                y = rng.randrange(1, H - 2)
                shift = rng.choice((-1, 1))
                base = y * W
                for x in range(W):
                    sx = min(W - 1, max(0, x + shift))
                    src = (base + sx) * 3
                    dst = (base + x) * 3
                    out[dst] = clamp8(prev_rgb[src] * 0.965)
                    out[dst + 1] = clamp8(prev_rgb[src + 1] * 0.965)
                    out[dst + 2] = clamp8(prev_rgb[src + 2] * 0.965)
            if tick % cfg.get("card_block_step", 14) == 0:
                bw, bh = rng.choice(((6, 3), (8, 4), (4, 4)))
                sx = rng.randrange(0, W - bw)
                sy = rng.randrange(0, H - bh)
                for yy in range(bh):
                    for xx in range(bw):
                        src = ((sy + yy) * W + (sx + xx)) * 3
                        dst = src
                        out[dst] = clamp8(prev_rgb[src] * 0.95)
                        out[dst + 1] = clamp8(prev_rgb[src + 1] * 0.95)
                        out[dst + 2] = clamp8(prev_rgb[src + 2] * 0.95)

    state["prev_rgb"] = bytes(out)
    return out


def build_variant(tag, palette, char_idx, bgrow):
    cfg = VARIANTS[tag]
    cfg["grids"] = build_grids(cfg)
    cfg["lut"] = build_lut(palette)
    cfg["bg_lut"] = build_bg_lut()
    out = OUT / ("seg2-fx-" + tag)
    if out.exists():
        import shutil
        shutil.rmtree(out)
    frames_dir = out / "units/char/frames"
    frames_dir.mkdir(parents=True)
    state = {"prev": bytes(W * H)}
    for tick in range(TICKS):
        rgb = make_frame(cfg, state, tick, palette, char_idx, bgrow)
        (frames_dir / ("%04d.ppm" % (tick + 1))).write_bytes(
            b"P6\n%d %d\n255\n" % (W, H) + bytes(rgb)
        )
        if tick % 50 == 0:
            print(tag, "frame", tick, "/", TICKS, flush=True)

    names = sorted(path.name for path in frames_dir.iterdir() if path.suffix == ".ppm")
    unit_sha = digest_pairs([(name, sha_file(frames_dir / name)) for name in names])
    meta = {
        "version": "3.0",
        "slug": "char",
        "kind": "pixel-frames+ppm-p6",
        "grid": {"cols": W, "rows": H // 2},
        "fps": FPS,
        "frames": TICKS,
        "frame_pattern": "frames/%04d.ppm",
        "pixel_format": {
            "encoding": "ppm-p6",
            "maxval": 255,
            "width": W,
            "height": H,
        },
        "public": True,
        "license": "unlicensed",
        "source": {
            "repo": "https://github.com/CAI991108/Project-Elyms",
            "note": "seg2 FX variant %s (%s): pose-04-talk -> pose-06-talk, "
                    "transparent key -> opaque background rewrite"
                    % (tag, cfg["name"]),
        },
        "transparency": {"mode": "key", "color": "#FF00FF"},
        "sha256": unit_sha,
    }
    (out / "units/char/meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    bundle = {
        "version": "3.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": "seg2-make-fx.py (work/shot1)",
        "source_repo": "https://github.com/CAI991108/Project-Elyms",
        "source_commit": None,
        "units": [{
            "slug": "char",
            "sha256": unit_sha,
            "grid": meta["grid"],
            "fps": FPS,
            "frames": TICKS,
            "public": True,
            "license": "unlicensed",
        }],
        "sha256": digest_pairs([("char", unit_sha)]),
    }
    (out / "bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("%s -> %s  palette %d  unit %s"
          % (tag, out.name, len(palette), unit_sha[:8]), flush=True)


def main():
    tags = sys.argv[1:] or ["base"]
    print("loading sources", flush=True)
    sources = {4: load_pose("pose-04-talk"), 6: load_pose("pose-06-talk"),
               5: load_pose("pose-05-boil", POSE5_FRAMES)}
    palette = build_palette(sources)
    print("palette", len(palette), flush=True)
    char_idx, bgrow = build_indexes(sources, palette)
    print("indexes built", flush=True)
    for tag in tags:
        build_variant(tag, palette, char_idx, bgrow)


if __name__ == "__main__":
    main()
