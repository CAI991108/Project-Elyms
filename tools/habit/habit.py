#!/usr/bin/env python3
"""Habit chain: a video segment -> discrete key poses -> a contract-v2 unit.

Three steps, each one command:

  python tools/habit/habit.py shots --src <video> --start 28.2 --end 37.3 \
      --out work/habit/shots.json
  python tools/habit/habit.py build --spec work/habit/chatbox.scene.json \
      --out work/habit/bundle --work work/habit/build \
      --table docs/habit/2026-11-10-chatbox.md

shots records the cuts ffmpeg sees. build cuts the segment, extracts the
hand-picked key frames, pulls the silhouette out of the gradient background,
quantizes the portrait to one shared palette across all keys, composes the
chat-window frame (see chatbox.py), and writes a contract-v2 bundle that the
engine's checker can validate.

Only ffmpeg is external. No video model, no rembg: the silhouette is a
background-difference mask, and the redraw is a palette quantization plus a
from-scratch window layout. See README.md for what that means for public.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from contract import (CONTRACT_VERSION, FRAME_PATTERN, bundle_digest,
                      digest_pairs, sha256_bytes)
from chatbox import read_ppm, write_ppm, draw_frame, draw_card

SOURCE_REPO = "https://github.com/CAI991108/Project-Elyms"
GENERATED_BY = "tools/habit/habit.py 1.0"
UNIT_KIND = "pixel-frames+ppm-p6"
MAGENTA = (255, 0, 255)


class HabitError(RuntimeError):
    pass


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise HabitError("command failed (%s): %s" % (
            proc.returncode, proc.stderr.decode("utf-8", "replace").strip()[-1500:]))
    return proc


def ffmpeg_version():
    out = run(["ffmpeg", "-version"]).stdout.decode("utf-8", "replace")
    return out.splitlines()[0].split()[2] if out else "unknown"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rfc3339_utc(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def dumps(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


# --- silhouette + palette ----------------------------------------------------

def _dist(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def silhouette(w, h, px, threshold=34):
    """Largest connected foreground blob, holes filled, opened by one pixel."""
    bg = []
    for y in range(h):
        edge = sorted((px[y * w + x] for x in (0, 1, w - 2, w - 1)), key=sum)
        bg.append(edge[len(edge) // 2])
    mask = [[_dist(px[y * w + x], bg[y]) > threshold for x in range(w)]
            for y in range(h)]

    def morph(m, dilate):
        out = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                hits = 0
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and m[yy][xx]:
                            hits += 1
                out[y][x] = hits >= 1 if dilate else hits >= 5
        return out

    mask = morph(morph(mask, True), False)

    exterior = [[False] * w for _ in range(h)]
    stack = []
    for x in range(w):
        for y in (0, h - 1):
            if not mask[y][x] and not exterior[y][x]:
                exterior[y][x] = True
                stack.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not mask[y][x] and not exterior[y][x]:
                exterior[y][x] = True
                stack.append((x, y))
    while stack:
        x, y = stack.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if 0 <= xx < w and 0 <= yy < h and not mask[yy][xx] and not exterior[yy][xx]:
                exterior[yy][xx] = True
                stack.append((xx, yy))
    for y in range(h):
        for x in range(w):
            if not mask[y][x] and not exterior[y][x]:
                mask[y][x] = True

    seen = [[False] * w for _ in range(h)]
    best = []
    for y in range(h):
        for x in range(w):
            if mask[y][x] and not seen[y][x]:
                comp = []
                stack = [(x, y)]
                seen[y][x] = True
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            xx, yy = cx + dx, cy + dy
                            if (0 <= xx < w and 0 <= yy < h and mask[yy][xx]
                                    and not seen[yy][xx]):
                                seen[yy][xx] = True
                                stack.append((xx, yy))
                if len(comp) > len(best):
                    best = comp
    out = [[False] * w for _ in range(h)]
    for x, y in best:
        out[y][x] = True
    return out


def read_palette(path):
    _, _, px = read_ppm(path)
    palette = []
    for p in px:
        if p != MAGENTA and p not in palette:
            palette.append(p)
    if not palette:
        raise HabitError("palette from %s is empty" % path)
    return palette


def quantize(w, h, px, palette):
    cache = {}

    def nearest(p):
        key = (p[0] >> 3, p[1] >> 3, p[2] >> 3)
        if key not in cache:
            cache[key] = min(palette, key=lambda c: (
                (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2 + (c[2] - p[2]) ** 2))
        return cache[key]

    out = []
    for p in px:
        out.append(p if p == MAGENTA else nearest(p))
    return out


# --- commands ----------------------------------------------------------------

def cmd_shots(args):
    src = Path(args.src).expanduser()
    if not src.is_file():
        raise HabitError("source not found: %s" % src)
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "info",
           "-ss", "%.3f" % args.start, "-t", "%.3f" % (args.end - args.start),
           "-i", str(src), "-vf", "select='gt(scene,%.3f)',showinfo" % args.threshold,
           "-an", "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise HabitError("ffmpeg scene detection failed: %s" % (
            proc.stderr.decode("utf-8", "replace").strip()[-1200:]))
    cuts = []
    for line in proc.stderr.decode("utf-8", "replace").splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            cuts.append(round(float(m.group(1)), 3))
    doc = {
        "source": str(src).replace("\\", "/"),
        "range": [args.start, args.end],
        "threshold": args.threshold,
        "cuts": cuts,
        "note": "cuts are showinfo pts_time of frames selected by gt(scene,threshold)",
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(dumps(doc), encoding="utf-8")
    print("cuts: %s" % ", ".join("%.2fs" % c for c in cuts) if cuts else "cuts: none")
    print("-> %s" % args.out)


def _cut_segment(src, start, end, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
         "-ss", "%.3f" % start, "-t", "%.3f" % (end - start), "-i", str(src),
         "-map", "0:v:0", "-an", "-sn", "-dn",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", "-y", str(out)])


def _extract_key(segment, t, crop, size, out):
    vf = ("crop=%d:%d:%d:%d,scale=%d:%d:flags=area"
          % (crop["w"], crop["h"], crop["x"], crop["y"], size[0], size[1]))
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
         "-ss", "%.3f" % t, "-i", str(segment), "-frames:v", "1",
         "-vf", vf, "-f", "image2", "-c:v", "ppm", "-y", str(out)])


def _masked_copy(src, dst, erode=0, mode="edge", threshold=110, drop_pink=False,
                 g_gap=40, b_gap=20):
    w, h, px = read_ppm(src)
    if mode == "fit":
        m = _mask_from_fit(w, h, px)
    elif mode == "bright":
        m = _mask_bright(w, h, px, threshold, drop_pink)
    elif mode == "cool":
        m = _mask_cool(w, h, px, threshold, g_gap, b_gap)
    else:
        m = silhouette(w, h, px)
    for _ in range(erode):
        m = _erode_mask(m, w, h)
    out = [MAGENTA if not m[y][x] else px[y * w + x]
           for y in range(h) for x in range(w)]
    write_ppm(dst, w, h, out)
    return sum(1 for row in m for v in row if v)


# --- background fit (for cut-outs: the pane gradient is smooth, the character is not) ---

_FIT_BASIS = (
    lambda x, y, w, h: 1.0,
    lambda x, y, w, h: x / w,
    lambda x, y, w, h: y / h,
    lambda x, y, w, h: (x / w) * (y / h),
    lambda x, y, w, h: (x / w) ** 2,
    lambda x, y, w, h: (y / h) ** 2,
)


def _solve6(A, b):
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12:
            continue
        for r in range(n):
            if r == c:
                continue
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(n)]


def _fit_background(w, h, px, ring=6, iters=3, drop=18):
    """Quadratic surface fitted to the border ring, reweighted to drop the character."""
    pts = []
    for y in range(h):
        for x in range(w):
            if x < ring or x >= w - ring or y < ring or y >= h - ring:
                pts.append((x, y, px[y * w + x]))
    weights = [1.0] * len(pts)
    coef = None
    for _ in range(iters):
        A = [[0.0] * 6 for _ in range(6)]
        b = [[0.0] * 6 for _ in range(3)]
        for wgt, (x, y, c) in zip(weights, pts):
            if wgt <= 0:
                continue
            f = [B(x, y, w, h) for B in _FIT_BASIS]
            for i in range(6):
                for j in range(6):
                    A[i][j] += wgt * f[i] * f[j]
                for ch in range(3):
                    b[ch][i] += wgt * f[i] * c[ch]
        coef = [_solve6(A, b[ch]) for ch in range(3)]
        weights = []
        for (x, y, c) in pts:
            f = [B(x, y, w, h) for B in _FIT_BASIS]
            pred = [sum(coef[ch][i] * f[i] for i in range(6)) for ch in range(3)]
            weights.append(0.0 if max(abs(pred[ch] - c[ch]) for ch in range(3)) > drop else 1.0)
    bg = [None] * (w * h)
    for y in range(h):
        for x in range(w):
            f = [B(x, y, w, h) for B in _FIT_BASIS]
            bg[y * w + x] = tuple(
                int(round(sum(coef[ch][i] * f[i] for i in range(6)))) for ch in range(3))
    return bg


def _mask_from_fit(w, h, px, tol=16):
    """Background = pixels close to the fitted gradient and reachable from the border."""
    bg = _fit_background(w, h, px)
    like = [_dist(px[i], bg[i]) <= tol for i in range(w * h)]
    filled = bytearray(w * h)
    stack = [(x, y) for x in range(w) for y in (0, h - 1)]
    stack += [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        i = y * w + x
        if filled[i] or not like[i]:
            continue
        filled[i] = 1
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    mask = [[not filled[y * w + x] for x in range(w)] for y in range(h)]
    # keep the largest blob: drops speckles the flood could not reach
    seen = [[False] * w for _ in range(h)]
    best = []
    for y in range(h):
        for x in range(w):
            if mask[y][x] and not seen[y][x]:
                comp, st = [], [(x, y)]
                seen[y][x] = True
                while st:
                    cx, cy = st.pop()
                    comp.append((cx, cy))
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            xx, yy = cx + dx, cy + dy
                            if 0 <= xx < w and 0 <= yy < h and mask[yy][xx] and not seen[yy][xx]:
                                seen[yy][xx] = True
                                st.append((xx, yy))
                if len(comp) > len(best):
                    best = comp
    out = [[False] * w for _ in range(h)]
    for x, y in best:
        out[y][x] = True
    return out


def _is_pink(p):
    r, g, b = p
    return r > 120 and b > 80 and g < r - 40 and b > g + 20


def _mask_bright(w, h, px, threshold=110, drop_pink=False):
    """Foreground = bright pixels, largest blob, holes filled.

    For a bright character over a dark grid: a global brightness threshold
    separates the character from the grid; the pink UI pixel chunks are
    dropped by colour; the largest 8-connected blob removes the rest; holes
    (eyes, tie, hair shadows) are filled by flooding the outside.
    """
    fg = [max(p) > threshold and not (drop_pink and _is_pink(p)) for p in px]
    keep = _fill_holes(_largest_blob(fg, w, h), w, h)
    return [[keep[y * w + x] for x in range(w)] for y in range(h)]


def _mask_cool(w, h, px, threshold=110, g_gap=40, b_gap=20):
    """Foreground = bright and cool-toned pixels, largest blob, holes filled.

    For a pale blue/white character over a red/magenta glitch wall: the wall's
    red channel sits far above green/blue, so `g >= r - g_gap` and
    `b >= r - b_gap` drops it while keeping white hair, skin and the blue coat.
    The largest 8-connected blob removes detached cyan hands / blue labels;
    holes (eyes, tie, ribbon) are filled by flooding the outside.
    """
    fg = [max(p) > threshold and p[1] >= p[0] - g_gap and p[2] >= p[0] - b_gap
          for p in px]
    keep = _fill_holes(_largest_blob(fg, w, h), w, h)
    return [[keep[y * w + x] for x in range(w)] for y in range(h)]


def _largest_blob(fg, w, h):
    """Keep the largest 8-connected foreground component."""
    seen = [False] * (w * h)
    best = []
    for start in range(w * h):
        if not fg[start] or seen[start]:
            continue
        comp = []
        stack = [start]
        seen[start] = True
        while stack:
            i = stack.pop()
            comp.append(i)
            x, y = i % w, i // w
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h:
                        j = yy * w + xx
                        if fg[j] and not seen[j]:
                            seen[j] = True
                            stack.append(j)
        if len(comp) > len(best):
            best = comp
    keep = [False] * (w * h)
    for i in best:
        keep[i] = True
    return keep


def _fill_holes(keep, w, h):
    """Fill enclosed non-foreground areas by flooding the outside first."""
    outside = bytearray(w * h)
    stack = []
    for x in range(w):
        stack.append((x, 0))
        stack.append((x, h - 1))
    for y in range(h):
        stack.append((0, y))
        stack.append((w - 1, y))
    while stack:
        x, y = stack.pop()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        i = y * w + x
        if outside[i] or keep[i]:
            continue
        outside[i] = 1
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [keep[i] or not outside[i] for i in range(w * h)]


def _erode_mask(m, w, h):
    """4-neighbour erosion: drops the 1 px blend ring the downscale leaves behind."""
    out = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not m[y][x]:
                continue
            keep = True
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if not (0 <= yy < h and 0 <= xx < w) or not m[yy][xx]:
                    keep = False
                    break
            out[y][x] = keep
    return out


def _make_palette(paths, colors, out):
    strip = out.parent / "strip.ppm"
    inputs = []
    for p in paths:
        inputs += ["-i", str(p)]
    n = len(paths)
    filt = "".join("[%d:v]" % i for i in range(n)) + "hstack=inputs=%d" % n
    run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
         *inputs, "-filter_complex", filt, "-frames:v", "1", "-y", str(strip)])
    run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
         "-i", str(strip), "-vf", "palettegen=max_colors=%d:stats_mode=full" % colors,
         "-frames:v", "1", "-y", str(out)])
    return read_palette(out)


def _write_table(path, spec, unit_slug, frame_files, src_sha, palette, ffver):
    rows = []
    for i, key in enumerate(spec["keys"]):
        rows.append("| %d | %s | %.2fs | %s | %s | %s | %s | %s |" % (
            i + 1, frame_files[i], key["t"], key.get("pose", ""),
            key.get("situation", ""), key.get("action", ""),
            key.get("energy", ""), key.get("flow", "")))
    lines = [
        "# 动作表：%s" % unit_slug,
        "",
        "> 由 tools/habit/habit.py build 生成；改这张表要改 scene 规格，不要手改。",
        "",
        "- 单元：%s（契约 %s，%d×%d cell / %d×%d px，%d 帧）" % (
            unit_slug, CONTRACT_VERSION, spec["grid"]["cols"], spec["grid"]["rows"],
            spec["grid"]["cols"], spec["grid"]["rows"] * 2, len(frame_files)),
        "- 源：%s（%s 类；%s）" % (
            spec["source"]["path"], spec["source"]["class"],
            spec["source"].get("note", "")),
        "- 源 sha256：%s；ffmpeg %s；调色板 %d 色" % (src_sha, ffver, len(palette)),
        "- 方法：切段 → 按时间抽帧 → %s → 全帧共享调色板量化 → %s" % (
            "背景差分抠剪影" if spec.get("mask", True) else "直接裁窗内真图（不抠剪影）",
            "手写聊天窗合成" if spec.get("layout") != "portrait" else "按画幅铺底"),
        "- 明确不是：手绘；是外部渲染提炼 + 网格量化，按 ADR-0001 修订第 2 条算候选",
        "- public：%s" % json.dumps(spec.get("public")),
        "- 校验：python ../ElymsPrism/tools/check_bundle.py %s" % spec.get("output_hint", ""),
        "",
        "| # | 帧 | 时间 | 姿态 | 情境（触发） | 动作（习惯） | 能量 | 入场 → 出场 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ] + rows + [
        "",
        "## 说明",
        "",
        "每一帧是一个离散状态：不进插值、不连续播放，由采样器按「情境」挑。",
        "同一个习惯可以在片子里重复出现；重复本身就是动量。",
    ] + ((["", "## 备注"] + ["- " + n for n in spec["notes"]]) if spec.get("notes") else []) + [""]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(lines), encoding="utf-8")

def _load_spec(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    src = Path(spec["source"]["path"])
    if not src.is_file():
        raise HabitError("source not found: %s" % src)
    slug = spec["slug"]
    if not re.match(r"^[a-z0-9][a-z0-9-]{0,63}$", slug):
        raise HabitError("bad slug: %r" % slug)
    scale = spec.get("scale", 1)
    cols, rows = spec["grid"]["cols"], spec["grid"]["rows"]
    pw, ph = spec["portrait"]["w"], spec["portrait"]["h"]
    if spec.get("layout") == "portrait":
        if cols != pw or rows * 2 != ph:
            raise HabitError("scene %s: portrait card wants grid %dx%d, got %dx%d"
                             % (slug, pw, ph // 2, cols, rows))
    else:
        if cols != 320 * scale or rows not in (90 * scale, 120 * scale):
            raise HabitError("scene %s: chatbox wants %d cols and %d/%d rows, got %dx%d"
                             % (slug, 320 * scale, 90 * scale, 120 * scale, cols, rows))
        if pw > 195 * scale or ph > 189 * scale:
            raise HabitError("scene %s: portrait %dx%d does not fit the %dx%d pane"
                             % (slug, pw, ph, 195 * scale, 189 * scale))
    max_keys = 120 if spec.get("sequence") else 8
    if not 1 <= len(spec["keys"]) <= max_keys:
        raise HabitError("scene %s: need 1..%d keys" % (slug, max_keys))
    return spec


def _prepare_unit(spec, work):
    """Segment + scene cuts + key extraction + shared palette + quantization."""
    src = Path(spec["source"]["path"])
    work.mkdir(parents=True, exist_ok=True)
    src_sha = sha256_file(src)
    ffver = ffmpeg_version()
    print("[%s] source sha256: %s" % (spec["slug"], src_sha))

    segment = work / "segment.mp4"
    _cut_segment(src, spec["segment"]["start"], spec["segment"]["end"], segment)
    print("[%s] segment: %s (%.2fs)" % (
        spec["slug"], segment, spec["segment"]["end"] - spec["segment"]["start"]))

    shots_path = work / "shots.json"
    ns = argparse.Namespace(src=str(segment), start=0.0,
                            end=spec["segment"]["end"] - spec["segment"]["start"],
                            threshold=0.25, out=str(shots_path))
    cmd_shots(ns)

    keys_dir = work / "keys"
    keys_dir.mkdir(parents=True, exist_ok=True)
    crop = spec["crop"]
    size = (spec["portrait"]["w"], spec["portrait"]["h"])
    offset = spec["segment"]["start"]
    masked = []
    for i, key in enumerate(spec["keys"]):
        local_t = key["t"] - offset
        if not 0 <= local_t < spec["segment"]["end"] - offset:
            raise HabitError("[%s] key %d at %.2fs is outside the segment"
                             % (spec["slug"], i + 1, key["t"]))
        raw = keys_dir / ("k%02d.ppm" % i)
        _extract_key(segment, local_t, crop, size, raw)
        if spec.get("mask", True):
            m = keys_dir / ("k%02dm.ppm" % i)
            filled = _masked_copy(raw, m, spec.get("mask_erode", 0),
                                  spec.get("mask_mode", "edge"),
                                  spec.get("mask_threshold", 110),
                                  spec.get("mask_pink", False),
                                  spec.get("mask_g_gap", 40),
                                  spec.get("mask_b_gap", 20))
            masked.append(m)
            print("[%s] key %d @ %.2fs -> %d silhouette px"
                  % (spec["slug"], i + 1, key["t"], filled))
        else:
            masked.append(raw)

    palette = _make_palette(masked, spec.get("palette_colors", 16),
                            work / "palette.ppm")
    print("[%s] palette: %d colours" % (spec["slug"], len(palette)))

    quantized = []
    for i, m in enumerate(masked):
        w, h, px = read_ppm(m)
        q = keys_dir / ("k%02dq.ppm" % i)
        write_ppm(q, w, h, quantize(w, h, px, palette))
        quantized.append(q)
    return quantized, palette, src_sha, ffver


def _write_unit(spec, quantized, staging, src_sha, ffver, palette):
    slug = spec["slug"]
    cols, rows = spec["grid"]["cols"], spec["grid"]["rows"]
    unit_dir = staging / "units" / slug
    (unit_dir / "frames").mkdir(parents=True)
    frame_pairs = []
    frame_files = []
    for i, (key, q) in enumerate(zip(spec["keys"], quantized)):
        if spec.get("background") == "key":
            w, h, px = read_ppm(q)
            if (w, h) != (cols, rows * 2):
                raise HabitError("[%s] keyed frame is %dx%d, grid wants %dx%d"
                                 % (slug, w, h, cols, rows * 2))
        elif spec.get("layout") == "portrait":
            w, h, px = draw_card(q, cols, rows)
        else:
            w, h, px = draw_frame(q, key.get("messages", []), bool(key.get("cursor")),
                                  cols, rows, scale=spec.get("scale", 1))
        name = FRAME_PATTERN % (i + 1)
        data = b"P6\n%d %d\n255\n" % (w, h) + b"".join(bytes(p) for p in px)
        (unit_dir / "frames" / ("%04d.ppm" % (i + 1))).write_bytes(data)
        frame_pairs.append(("%04d.ppm" % (i + 1), sha256_bytes(data)))
        frame_files.append(name)
    unit_sha = digest_pairs(frame_pairs)
    note = ("quantized from source sha256 %s with ffmpeg %s; crop %d,%d %dx%d; "
            "%s; %d palette colours; %s%s"
            % (src_sha, ffver, spec["crop"]["x"], spec["crop"]["y"],
               spec["crop"]["w"], spec["crop"]["h"],
               "silhouette-masked" if spec.get("mask", True) else "direct crop, no matte",
               len(palette),
               "%g fps sequence sampled from the source, no interpolation"
               % spec["fps"] if spec.get("sequence")
               else "discrete key poses, no interpolation",
               "; background is the key colour #FF00FF (magenta), erode %d"
               % spec.get("mask_erode", 0) if spec.get("background") == "key" else ""))
    meta = {
        "version": CONTRACT_VERSION,
        "slug": slug,
        "kind": UNIT_KIND,
        "grid": {"cols": cols, "rows": rows},
        "fps": spec.get("fps", 1),
        "frames": len(frame_pairs),
        "frame_pattern": FRAME_PATTERN,
        "pixel_format": {"encoding": "ppm-p6", "maxval": 255,
                         "width": cols, "height": rows * 2},
        "public": spec.get("public"),
        "license": spec["source"].get("license", "unlicensed"),
        "source": {"repo": SOURCE_REPO, "note": note},
        "sha256": unit_sha,
    }
    (unit_dir / "meta.json").write_text(dumps(meta), encoding="utf-8")
    index = {"slug": slug, "sha256": unit_sha,
             "grid": {"cols": cols, "rows": rows},
             "fps": meta["fps"], "frames": meta["frames"],
             "public": meta["public"], "license": meta["license"]}
    return index, meta, frame_files


def cmd_build(args):
    specs = [_load_spec(p) for p in args.spec]
    if args.table and len(specs) != 1:
        raise HabitError("--table only works with a single --spec; put \"table\" in each spec")
    slugs = [s["slug"] for s in specs]
    if len(set(slugs)) != len(slugs):
        raise HabitError("duplicate slug in --spec list")

    work = Path(args.work)
    out = Path(args.out)
    staging = out.parent / (".%s.staging" % out.name)
    if staging.exists():
        import shutil
        shutil.rmtree(staging)

    units = []
    mtimes = []
    for spec in specs:
        work_unit = work / spec["slug"]
        quantized, palette, src_sha, ffver = _prepare_unit(spec, work_unit)
        index, meta, frame_files = _write_unit(spec, quantized, staging,
                                               src_sha, ffver, palette)
        units.append({"index": index, "meta": meta, "spec": spec,
                      "frames": frame_files, "src_sha": src_sha,
                      "palette": palette, "ffver": ffver})
        mtimes.append(Path(spec["source"]["path"]).stat().st_mtime)

    units.sort(key=lambda u: u["index"]["slug"])
    bundle_sha = bundle_digest([(u["index"]["slug"], u["index"]["sha256"])
                                for u in units])
    bundle = {
        "version": CONTRACT_VERSION,
        "generated_at": rfc3339_utc(max(mtimes)),
        "generated_by": GENERATED_BY,
        "source_repo": SOURCE_REPO,
        "source_commit": None,
        "units": [u["index"] for u in units],
        "sha256": bundle_sha,
    }
    (staging / "bundle.json").write_text(dumps(bundle), encoding="utf-8")
    if out.exists():
        import shutil
        shutil.rmtree(out)
    staging.rename(out)
    print("bundle: %s" % out)
    for u in units:
        print("unit: %s (%d frames, %dx%d cells)"
              % (u["index"]["slug"], u["index"]["frames"],
                 u["index"]["grid"]["cols"], u["index"]["grid"]["rows"]))
    print("sha256: %s" % bundle_sha)

    for u in units:
        table = args.table if args.table else u["spec"].get("table")
        if table:
            _write_table(table, u["spec"], u["index"]["slug"], u["frames"],
                         u["src_sha"], u["palette"], u["ffver"])
            print("table: %s" % table)
    print("check: python ../ElymsPrism/tools/check_bundle.py %s" % out)
    return 0

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("shots", help="list ffmpeg scene cuts in a time range")
    p.add_argument("--src", required=True)
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--end", type=float, required=True)
    p.add_argument("--threshold", type=float, default=0.25)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_shots)

    p = sub.add_parser("build", help="build one contract-v2 unit from a scene spec")
    p.add_argument("--spec", action="append", required=True,
                   help="scene spec; repeat for several units in one bundle")
    p.add_argument("--out", required=True)
    p.add_argument("--work", default="work/habit/build")
    p.add_argument("--table", default=None)
    p.set_defaults(func=cmd_build)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HabitError as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(2)
