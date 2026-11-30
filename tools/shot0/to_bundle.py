#!/usr/bin/env python3
"""把 assets/shot0/<slug> 的 rgb 帧序列装成 ElymsPrism 契约 v3 的内容束。

与旧 tools/shot0/import_pose.py 的区别（那个已经不适用）：
  * 不再写死 160x180 —— **每个单元按自己的裁剪比例**出 grid（cell = 1 列 × 2 像素，
    所以 grid.cols = 输出像素宽、grid.rows = 输出像素高 / 2）；
  * 不再依赖 ImageMagick，缩放 + 调色板量化都走 ffmpeg；
  * 出契约 v3（meta 必带 transparency），旧工具出的是 v2。

契约里**没有**任何 grid 上限（schema 只要求 ≥1）。「L1 ≤160×90 cell」是内容侧
的带宽口径（docs/spec/060-playback-format.md §6），不是格式限制 —— 要不要守由 --cell-width 决定。

用法：
  python tools/shot0/to_bundle.py \
      --unit assets/shot0/c02-pose-04-real --unit assets/shot0/pose-06-talk \
      --cell-width 160 --colors 32 --out work/shot0/bundle-test --public null
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

SOURCE_REPO = "https://github.com/CAI991108/Project-Elyms"
GEN_BY = "shot0-to-bundle 1 (tools/shot0/to_bundle.py)"
FPS = 30


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(" ".join(cmd) + "\n" + p.stderr[-3000:] + "\n")
        raise SystemExit("ffmpeg failed")


def probe_size(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"])


def even(n):
    n = int(round(n))
    return n + 1 if n % 2 else n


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


def frame_names(directory):
    return sorted(f for f in os.listdir(directory)
                  if len(f) == 8 and f.endswith(".ppm") and f[:4].isdigit())


def ppm_actual_size(path):
    """读 P6 头，返回 (w, h, maxval, 数据起点)。"""
    with open(path, "rb") as fh:
        head = fh.read(256)
    if head[:2] != b"P6":
        raise SystemExit("not a P6 PPM: %s" % path)
    i, toks = 2, []
    while len(toks) < 3:
        while i < len(head) and head[i:i + 1].isspace():
            i += 1
        if head[i:i + 1] == b"#":
            while i < len(head) and head[i:i + 1] != b"\n":
                i += 1
            continue
        j = i
        while j < len(head) and not head[j:j + 1].isspace():
            j += 1
        toks.append(int(head[i:j]))
        i = j
    i += 1                      # 头后面那一个空白字符
    return toks[0], toks[1], toks[2], i


def build_unit(unit_dir, frames_dir, cell_w, colors, tmp, public, license_id, note):
    rgb = os.path.join(unit_dir, "rgb")
    src = sorted(f for f in os.listdir(rgb) if f.lower().endswith(".png"))
    if not src:
        raise SystemExit("no png in %s/rgb" % unit_dir)
    w, h = probe_size(os.path.join(rgb, src[0]))

    px_w, px_h = cell_w, even(h * cell_w / float(w))
    grid = {"cols": px_w, "rows": px_h // 2}

    pal = os.path.join(tmp, "pal-%s.png" % os.path.basename(unit_dir))
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
         "-i", os.path.join(rgb, "%04d.png"),
         "-vf", "scale=%d:%d:flags=lanczos,palettegen=max_colors=%d:stats_mode=full"
                % (px_w, px_h, colors), pal])
    os.makedirs(frames_dir)
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
         "-i", os.path.join(rgb, "%04d.png"), "-i", pal,
         "-filter_complex",
         "[0:v]scale=%d:%d:flags=lanczos[a];[a][1:v]paletteuse=dither=none" % (px_w, px_h),
         "-fps_mode", "passthrough", os.path.join(frames_dir, "%04d.ppm")])

    names = frame_names(frames_dir)
    if len(names) != len(src):
        raise SystemExit("%s: expected %d frames, got %d" % (unit_dir, len(src), len(names)))
    for n in names:
        aw, ah, mv, off = ppm_actual_size(os.path.join(frames_dir, n))
        if (aw, ah, mv) != (px_w, px_h, 255):
            raise SystemExit("%s/%s: %dx%d maxval=%d, expected %dx%d 255"
                             % (unit_dir, n, aw, ah, mv, px_w, px_h))
        got = os.path.getsize(os.path.join(frames_dir, n))
        if got != off + aw * ah * 3:
            raise SystemExit("%s/%s: %d bytes, expected %d" % (unit_dir, n, got, off + aw * ah * 3))

    unit_sha = digest_pairs([(n, sha_file(os.path.join(frames_dir, n))) for n in names])
    meta = {
        "version": "3.0",
        "slug": os.path.basename(unit_dir),
        "kind": "pixel-frames+ppm-p6",
        "grid": grid,
        "fps": FPS,
        "frames": len(names),
        "frame_pattern": "frames/%04d.ppm",
        "pixel_format": {"encoding": "ppm-p6", "maxval": 255,
                         "width": px_w, "height": px_h},
        "public": public,
        "license": license_id,
        "source": {"repo": SOURCE_REPO, "note": note},
        "transparency": {"mode": "none"},
        "sha256": unit_sha,
    }
    with open(os.path.join(os.path.dirname(frames_dir), "meta.json"), "w",
              encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return meta, unit_sha, (w, h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unit", action="append", required=True,
                    help="assets/shot0/<slug>，可重复")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cell-width", type=int, default=160,
                    help="cell 宽（= 输出像素宽）。默认 160 = L1 带宽口径")
    ap.add_argument("--colors", type=int, default=32)
    ap.add_argument("--public", choices=["true", "false", "null"], default="null")
    ap.add_argument("--license", dest="license_id", default="unlicensed")
    ap.add_argument("--note", default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if os.path.exists(args.out):
        if not args.force:
            raise SystemExit("output exists; pass --force: %s" % args.out)
        shutil.rmtree(args.out)

    public = {"true": True, "false": False, "null": None}[args.public]
    note = args.note or ("shot0 pose frames from assets/shot0/<slug>/rgb, "
                         "scaled to cell width %d and quantised to %d colours"
                         % (args.cell_width, args.colors))
    units_dir = os.path.join(args.out, "units")
    os.makedirs(units_dir)

    tmp = tempfile.mkdtemp(prefix="to-bundle-")
    index, pairs = [], []
    try:
        for unit in args.unit:
            slug = os.path.basename(unit.rstrip("/\\"))
            fdir = os.path.join(units_dir, slug, "frames")
            meta, unit_sha, native = build_unit(unit, fdir, args.cell_width,
                                                args.colors, tmp, public,
                                                args.license_id, note)
            index.append({"slug": slug, "sha256": unit_sha, "grid": meta["grid"],
                          "fps": meta["fps"], "frames": meta["frames"],
                          "public": meta["public"], "license": meta["license"]})
            pairs.append((slug, unit_sha))
            print("%-24s 原生 %dx%d -> %dx%d px = %dx%d cell / %d 帧  (%s)"
                  % (slug, native[0], native[1],
                     meta["pixel_format"]["width"], meta["pixel_format"]["height"],
                     meta["grid"]["cols"], meta["grid"]["rows"], meta["frames"],
                     ("%.1f MB" % (sum(os.path.getsize(os.path.join(fdir, n))
                                       for n in frame_names(fdir)) / 1048576.0))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bundle = {
        "version": "3.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_by": GEN_BY,
        "source_repo": SOURCE_REPO,
        "source_commit": None,
        "units": index,
        "sha256": digest_pairs(sorted(pairs)),
    }
    with open(os.path.join(args.out, "bundle.json"), "w", encoding="utf-8",
              newline="\n") as fh:
        json.dump(bundle, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("bundle sha256 %s  -> %s" % (bundle["sha256"][:8], args.out))


if __name__ == "__main__":
    main()
