#!/usr/bin/env python3
"""Asset funnel: ffmpeg -> contract-v2 content bundle -> ANSI. Standard library only.

Writes the bundle shape defined by ElymsPrism docs/CONTRACT.md (major 2):

  <out>/bundle.json
  <out>/units/<slug>/meta.json
  <out>/units/<slug>/frames/0001.ppm ...

Full conformance is checked by ElymsPrism tools/check_bundle.py; this tool produces
the contract, it does not define it. The old private per-unit meta shape (frame
hashes, absolute source path, ffmpeg block) is gone.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from contract import (CONTRACT_VERSION, FRAME_PATTERN, bundle_digest,
                      digest_pairs, sha256_bytes, sha256_file)

GENERATED_BY = "project-elyms/tools/funnel 0.2"
SOURCE_REPO = "https://github.com/CAI991108/Project-Elyms"
UNIT_KIND = "pixel-frames+ppm-p6"
DEFAULT_LICENSE = "self-made"
GRADIENT = " .:-=+*#%@"

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
GRID_RE = re.compile(r"^(\d{1,4})x(\d{1,4})$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
VERSION_RE = re.compile(r"^([0-9]+)\.[0-9]+$")
RFC3339_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")

BUNDLE_KEYS = {"version", "generated_at", "generated_by", "source_repo",
               "source_commit", "units", "sha256"}
INDEX_KEYS = {"slug", "sha256", "grid", "fps", "frames", "public", "license"}
META_KEYS = {"version", "slug", "kind", "grid", "fps", "frames", "frame_pattern",
             "pixel_format", "public", "license", "source", "sha256"}
PIXEL_KEYS = {"encoding", "maxval", "width", "height"}
SOURCE_KEYS = {"repo", "note"}


class FunnelError(Exception):
    pass


class ContractError(FunnelError):
    pass


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def load_json(path, where):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise ContractError(f"{where}: cannot read: {exc}") from exc
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ContractError(f"{where}: invalid JSON: {exc}") from exc


def _exact_keys(obj, allowed, where):
    if not isinstance(obj, dict):
        raise ContractError(f"{where} must be an object")
    unknown = sorted(set(obj) - allowed)
    missing = sorted(allowed - set(obj))
    if unknown:
        raise ContractError(f"{where} has unknown field(s): {', '.join(unknown)}")
    if missing:
        raise ContractError(f"{where} is missing field(s): {', '.join(missing)}")


def _int(value, where, minimum=1):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ContractError(f"{where} must be an integer >= {minimum}")
    return value


def _number(value, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ContractError(f"{where} must be a positive number")
    return value


def _hex(value, where):
    if not isinstance(value, str) or not HEX64_RE.match(value):
        raise ContractError(f"{where} must be 64 lowercase hex chars")
    return value


def _text(value, where):
    if not isinstance(value, str) or not value:
        raise ContractError(f"{where} must be a non-empty string")
    return value


def _public(value, where):
    if not (isinstance(value, bool) or value is None):
        raise ContractError(f"{where} must be true, false or null")
    return value


def _check_version(value, where):
    if not isinstance(value, str):
        raise ContractError(f"{where} must be a string")
    match = VERSION_RE.match(value)
    if not match:
        raise ContractError(f"{where} must be MAJOR.MINOR, got {value!r}")
    if match.group(1) != CONTRACT_VERSION.split(".")[0]:
        raise ContractError(f"{where}: contract {value} is not supported (this tool writes {CONTRACT_VERSION})")


def _check_grid(grid, where):
    _exact_keys(grid, {"cols", "rows"}, where)
    _int(grid["cols"], where + ".cols")
    _int(grid["rows"], where + ".rows")


def _check_index(idx, where):
    _exact_keys(idx, INDEX_KEYS, where)
    slug = idx["slug"]
    if not isinstance(slug, str) or not SLUG_RE.match(slug):
        raise ContractError(f"{where}.slug is invalid: {slug!r}")
    _hex(idx["sha256"], where + ".sha256")
    _check_grid(idx["grid"], where + ".grid")
    _number(idx["fps"], where + ".fps")
    _int(idx["frames"], where + ".frames")
    _public(idx["public"], where + ".public")
    _text(idx["license"], where + ".license")
    return slug


def _check_meta(meta, slug, where):
    _exact_keys(meta, META_KEYS, where)
    _check_version(meta["version"], where + ".version")
    if meta["slug"] != slug:
        raise ContractError(f"{where}.slug {meta['slug']!r} does not match directory {slug!r}")
    if meta["kind"] != UNIT_KIND:
        raise ContractError(f"{where}.kind is unsupported: {meta['kind']!r}")
    _check_grid(meta["grid"], where + ".grid")
    _number(meta["fps"], where + ".fps")
    _int(meta["frames"], where + ".frames")
    if meta["frame_pattern"] != FRAME_PATTERN:
        raise ContractError(f"{where}.frame_pattern must be {FRAME_PATTERN!r}")
    pixel = meta["pixel_format"]
    _exact_keys(pixel, PIXEL_KEYS, where + ".pixel_format")
    if pixel["encoding"] != "ppm-p6":
        raise ContractError(f"{where}.pixel_format.encoding must be 'ppm-p6'")
    if pixel["maxval"] != 255:
        raise ContractError(f"{where}.pixel_format.maxval must be 255")
    if pixel["width"] != meta["grid"]["cols"]:
        raise ContractError(f"{where}.pixel_format.width must equal grid.cols")
    if pixel["height"] != meta["grid"]["rows"] * 2:
        raise ContractError(f"{where}.pixel_format.height must equal grid.rows * 2")
    _public(meta["public"], where + ".public")
    _text(meta["license"], where + ".license")
    _exact_keys(meta["source"], SOURCE_KEYS, where + ".source")
    _text(meta["source"]["repo"], where + ".source.repo")
    _text(meta["source"]["note"], where + ".source.note")
    _hex(meta["sha256"], where + ".sha256")


def _check_consistency(idx, meta, slug):
    for field in ("grid", "fps", "frames", "public", "license", "sha256"):
        if meta[field] != idx[field]:
            raise ContractError(
                f"units/{slug}: meta.{field} does not match bundle index "
                f"(meta={meta[field]!r} index={idx[field]!r})")


def parse_ppm(data, where):
    if data[:2] != b"P6":
        raise ContractError(f"{where}: not a P6 PPM")
    i = 2
    tokens = []
    while len(tokens) < 3:
        while i < len(data) and data[i:i + 1].isspace():
            i += 1
        if i < len(data) and data[i:i + 1] == b"#":
            while i < len(data) and data[i:i + 1] != b"\n":
                i += 1
            continue
        j = i
        while j < len(data) and not data[j:j + 1].isspace():
            j += 1
        if j == i:
            raise ContractError(f"{where}: truncated PPM header")
        tokens.append(data[i:j])
        i = j
    if i >= len(data) or not data[i:i + 1].isspace():
        raise ContractError(f"{where}: malformed PPM header")
    try:
        width, height, maxval = (int(token) for token in tokens)
    except ValueError as exc:
        raise ContractError(f"{where}: non-numeric PPM header") from exc
    pixels = data[i + 1:]
    if len(pixels) != width * height * 3:
        raise ContractError(
            f"{where}: payload is {len(pixels)} bytes, expected {width * height * 3}")
    return width, height, maxval, pixels


def validate_bundle(root, deep=False):
    root = Path(root)
    if not root.is_dir():
        raise ContractError(f"bundle dir not found: {root}")
    bundle = load_json(root / "bundle.json", "bundle.json")
    _exact_keys(bundle, BUNDLE_KEYS, "bundle")
    _check_version(bundle["version"], "bundle.version")
    _text(bundle["generated_at"], "bundle.generated_at")
    _text(bundle["generated_by"], "bundle.generated_by")
    _text(bundle["source_repo"], "bundle.source_repo")
    if bundle["source_commit"] is not None and not isinstance(bundle["source_commit"], str):
        raise ContractError("bundle.source_commit must be a string or null")
    if not isinstance(bundle["units"], list) or not bundle["units"]:
        raise ContractError("bundle.units must be a non-empty array")
    _hex(bundle["sha256"], "bundle.sha256")

    units = []
    seen = set()
    for n, idx in enumerate(bundle["units"]):
        where = f"bundle.units[{n}]"
        slug = _check_index(idx, where)
        if slug in seen:
            raise ContractError(f"{where}: duplicate slug {slug!r}")
        seen.add(slug)
        unit_dir = root / "units" / slug
        if not unit_dir.is_dir():
            raise ContractError(f"{where}: unit dir not found: {unit_dir}")
        meta = load_json(unit_dir / "meta.json", f"units/{slug}/meta.json")
        _check_meta(meta, slug, f"units/{slug}/meta.json")
        _check_consistency(idx, meta, slug)
        units.append((idx, meta, unit_dir))

    if deep:
        pairs = []
        for idx, meta, unit_dir in units:
            slug = idx["slug"]
            frames_dir = unit_dir / "frames"
            if not frames_dir.is_dir():
                raise ContractError(f"units/{slug}: frames dir not found")
            names = sorted(p.name for p in frames_dir.iterdir() if p.is_file())
            expected = [f"{i:04d}.ppm" for i in range(1, meta["frames"] + 1)]
            if names != expected:
                raise ContractError(
                    f"units/{slug}: frame names are not contiguous 0001..{meta['frames']:04d}")
            width = meta["pixel_format"]["width"]
            height = meta["pixel_format"]["height"]
            frame_pairs = []
            for name in names:
                data = (frames_dir / name).read_bytes()
                w, h, maxval, _ = parse_ppm(data, f"units/{slug}/{name}")
                if (w, h, maxval) != (width, height, 255):
                    raise ContractError(
                        f"units/{slug}/{name}: header {w}x{h} maxval={maxval}, "
                        f"expected {width}x{height} maxval=255")
                frame_pairs.append((name, sha256_bytes(data)))
            unit_sha = digest_pairs(frame_pairs)
            if unit_sha != idx["sha256"]:
                raise ContractError(
                    f"units/{slug}: unit sha256 mismatch (computed {unit_sha}, index {idx['sha256']})")
            pairs.append((slug, unit_sha))
        bundle_sha = bundle_digest(pairs)
        if bundle_sha != bundle["sha256"]:
            raise ContractError(
                f"bundle: sha256 mismatch (computed {bundle_sha}, declared {bundle['sha256']})")
    return bundle, units


def ppm_bytes(width, height, pixels):
    return f"P6\n{width} {height}\n255\n".encode("ascii") + pixels


def _utc_rfc3339(epoch_seconds):
    return datetime.fromtimestamp(epoch_seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_generated_at(src, explicit):
    if explicit is not None:
        if not RFC3339_RE.match(explicit):
            raise FunnelError(f"--generated-at must be RFC3339, got {explicit!r}")
        return explicit
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        try:
            return _utc_rfc3339(int(epoch))
        except ValueError as exc:
            raise FunnelError("SOURCE_DATE_EPOCH must be integer seconds") from exc
    # No wall clock in the output: the same source file rebuilds byte-for-byte.
    return _utc_rfc3339(src.stat().st_mtime)


_FFMPEG = None
_FFMPEG_VERSION = None


def ffmpeg_exe():
    global _FFMPEG
    if _FFMPEG is None:
        _FFMPEG = shutil.which("ffmpeg")
        if not _FFMPEG:
            raise FunnelError("ffmpeg not found on PATH")
    return _FFMPEG


def ffmpeg_version():
    global _FFMPEG_VERSION
    if _FFMPEG_VERSION is None:
        proc = subprocess.run([ffmpeg_exe(), "-version"], capture_output=True,
                              text=True, encoding="utf-8", errors="replace")
        lines = proc.stdout.splitlines()
        if proc.returncode != 0 or not lines:
            raise FunnelError("ffmpeg -version failed")
        parts = lines[0].split()
        _FFMPEG_VERSION = parts[2] if len(parts) > 2 else lines[0]
    return _FFMPEG_VERSION


def _prepare_out(out, slug):
    if not out.exists():
        return
    if not out.is_dir():
        raise FunnelError(f"refusing to overwrite non-directory: {out}")
    if not any(out.iterdir()):
        return
    try:
        bundle, _ = validate_bundle(out, deep=False)
    except (ContractError, OSError) as exc:
        raise FunnelError(
            f"refusing to overwrite {out}: not a readable contract-v2 bundle ({exc})") from exc
    foreign = [unit["slug"] for unit in bundle["units"] if unit["slug"] != slug]
    if foreign:
        raise FunnelError(
            f"refusing to drop unit(s) {foreign} from {out}; use a fresh --out")


def _swap_into_place(staging, out):
    trash = None
    if out.exists():
        trash = out.parent / f".{out.name}.trash-{os.getpid()}"
        if trash.exists():
            shutil.rmtree(trash)
        os.replace(out, trash)
    try:
        os.replace(staging, out)
    except OSError:
        if trash is not None and not out.exists():
            os.replace(trash, out)
        raise
    if trash is not None:
        shutil.rmtree(trash, ignore_errors=True)


def make_bundle(src, out, slug, cols, rows, fps, seconds, generated_at=None):
    if not SLUG_RE.match(slug):
        raise FunnelError(f"invalid slug: {slug!r}")
    if cols < 1 or rows < 1:
        raise FunnelError("grid sides must be positive")
    if fps < 1 or seconds <= 0:
        raise FunnelError("--fps must be >= 1 and --seconds must be > 0")
    src = Path(src).expanduser()
    if not src.is_file():
        raise FunnelError(f"source is not a regular file: {src}")
    src = src.resolve()
    out = Path(out).expanduser().resolve()
    _prepare_out(out, slug)
    generated_at = resolve_generated_at(src, generated_at)
    src_sha = sha256_file(src)

    width, height = cols, rows * 2
    wanted = max(1, round(fps * seconds))
    proc = subprocess.run([
        ffmpeg_exe(), "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(src),
        "-map", "0:v:0", "-an", "-sn", "-dn",
        "-vf", f"fps={fps},scale={width}:{height}:flags=lanczos,format=rgb24",
        "-frames:v", str(wanted), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ], capture_output=True)
    if proc.returncode != 0:
        message = proc.stderr.decode("utf-8", "replace").strip()
        raise FunnelError(f"ffmpeg failed (exit {proc.returncode}): {message[-1500:]}")
    frame_bytes = width * height * 3
    if len(proc.stdout) % frame_bytes:
        raise FunnelError(
            f"ffmpeg output {len(proc.stdout)} bytes is not a whole number of frames")
    count = len(proc.stdout) // frame_bytes
    if count == 0:
        raise FunnelError("ffmpeg produced no frames")
    if count < wanted:
        print(f"warning: source only yielded {count}/{wanted} frames", file=sys.stderr)

    staging = out.parent / f".{out.name}.staging-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    try:
        frames_dir = staging / "units" / slug / "frames"
        frames_dir.mkdir(parents=True)
        frame_pairs = []
        for index in range(1, count + 1):
            chunk = proc.stdout[(index - 1) * frame_bytes:index * frame_bytes]
            data = ppm_bytes(width, height, chunk)
            name = f"{index:04d}.ppm"
            (frames_dir / name).write_bytes(data)
            frame_pairs.append((name, sha256_bytes(data)))
        unit_sha = digest_pairs(frame_pairs)
        note = f"decoded from source sha256 {src_sha} with ffmpeg {ffmpeg_version()}"
        meta = {
            "version": CONTRACT_VERSION,
            "slug": slug,
            "kind": UNIT_KIND,
            "grid": {"cols": cols, "rows": rows},
            "fps": fps,
            "frames": count,
            "frame_pattern": FRAME_PATTERN,
            "pixel_format": {"encoding": "ppm-p6", "maxval": 255,
                             "width": width, "height": height},
            "public": None,
            "license": DEFAULT_LICENSE,
            "source": {"repo": SOURCE_REPO, "note": note},
            "sha256": unit_sha,
        }
        unit_dir = staging / "units" / slug
        (unit_dir / "meta.json").write_text(dumps(meta), encoding="utf-8")
        index = [{
            "slug": slug,
            "sha256": unit_sha,
            "grid": {"cols": cols, "rows": rows},
            "fps": fps,
            "frames": count,
            "public": None,
            "license": DEFAULT_LICENSE,
        }]
        bundle = {
            "version": CONTRACT_VERSION,
            "generated_at": generated_at,
            "generated_by": GENERATED_BY,
            "source_repo": SOURCE_REPO,
            "source_commit": None,
            "units": index,
            "sha256": bundle_digest([(slug, unit_sha)]),
        }
        (staging / "bundle.json").write_text(dumps(bundle), encoding="utf-8")
        _swap_into_place(staging, out)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
    return bundle, out


def parse_grid(text):
    match = GRID_RE.match(text)
    if not match:
        raise FunnelError(f"grid must look like 80x24, got {text!r}")
    cols, rows = int(match.group(1)), int(match.group(2))
    if not (1 <= cols <= 4096 and 1 <= rows <= 4096):
        raise FunnelError("grid sides must be in 1..4096")
    return cols, rows


def cmd_make(args):
    cols, rows = parse_grid(args.grid)
    bundle, out = make_bundle(Path(args.src), Path(args.out), args.slug,
                              cols, rows, args.fps, args.seconds,
                              generated_at=args.generated_at)
    unit = bundle["units"][0]
    print(f"bundle: {out}")
    print(f"unit: {unit['slug']} ({unit['frames']} frames, {cols}x{rows} cells)")
    print(f"sha256: {bundle['sha256']}")
    return 0


def load_unit(root, slug):
    _, units = validate_bundle(root, deep=False)
    for idx, meta, unit_dir in units:
        if idx["slug"] == slug:
            return idx, meta, unit_dir
    raise FunnelError(f"unit {slug!r} not found in bundle {root}")


def frame_pixels(unit_dir, meta, index):
    total = meta["frames"]
    if not 1 <= index <= total:
        raise FunnelError(f"frame must be in 1..{total}, got {index}")
    path = unit_dir / "frames" / f"{index:04d}.ppm"
    if not path.is_file():
        raise FunnelError(f"frame file not found: {path}")
    width, height, maxval, pixels = parse_ppm(path.read_bytes(), str(path))
    expected = (meta["pixel_format"]["width"], meta["pixel_format"]["height"], 255)
    if (width, height, maxval) != expected:
        raise FunnelError(
            f"frame {index:04d} header {width}x{height} maxval={maxval} "
            f"does not match {expected[0]}x{expected[1]} maxval=255")
    return pixels


def render(pixels, cols, rows, mode):
    lines = []
    for row in range(rows):
        top = row * 2 * cols * 3
        parts = []
        for col in range(cols):
            i = top + col * 3
            j = top + (cols + col) * 3
            r1, g1, b1 = pixels[i:i + 3]
            r2, g2, b2 = pixels[j:j + 3]
            if mode == "block":
                parts.append(f"\x1b[38;2;{r1};{g1};{b1}m\x1b[48;2;{r2};{g2};{b2}m\u2580")
            else:
                lum = (2126 * (r1 + r2) + 7152 * (g1 + g2) + 722 * (b1 + b2)) // 20000
                char = GRADIENT[min(9, lum * 10 // 256)]
                parts.append(f"\x1b[38;2;{(r1 + r2) // 2};{(g1 + g2) // 2};{(b1 + b2) // 2}m{char}")
        lines.append("".join(parts) + "\x1b[0m")
    return ("\r\n".join(lines) + "\r\n").encode()


def cmd_render(args):
    root = Path(args.bundle).expanduser()
    idx, meta, unit_dir = load_unit(root, args.slug)
    pixels = frame_pixels(unit_dir, meta, args.frame)
    data = render(pixels, meta["grid"]["cols"], meta["grid"]["rows"], args.mode)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"frame {args.frame:04d}/{idx['frames']} {args.mode} -> {out} ({len(data)} bytes)")
    return 0


def cmd_preview(args):
    root = Path(args.bundle).expanduser()
    idx, meta, unit_dir = load_unit(root, args.slug)
    cols, rows = meta["grid"]["cols"], meta["grid"]["rows"]
    parts = [b"\x1b[?1049h\x1b[?25l"]
    sizes = []
    for index in range(1, meta["frames"] + 1):
        body = render(frame_pixels(unit_dir, meta, index), cols, rows, args.mode)
        sizes.append(len(body))
        parts += [b"\x1b[H", body]
    parts.append(b"\x1b[0m\x1b[?25h\x1b[?1049l")
    data = b"".join(parts)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    for index, size in enumerate(sizes, 1):
        print(f"frame {index:04d}: {size} bytes")
    print(f"total: {len(sizes)} frames, {len(data)} bytes -> {out}")
    return 0


def cmd_verify(args):
    root = Path(args.bundle).expanduser().resolve()
    bundle, units = validate_bundle(root, deep=True)
    print(f"bundle: {root}")
    print(f"units: {len(units)}, frames: {sum(meta['frames'] for _, meta, _ in units)}")
    print(f"contract: {bundle['version']}, sha256: {bundle['sha256']}")
    if not args.src:
        print("determinism: skipped (pass --src to rebuild and compare bundle.json)")
        return 0
    if len(units) != 1:
        print("determinism: skipped (rebuild supports one unit per bundle)")
        return 1
    idx, meta, _ = units[0]
    src = Path(args.src).expanduser()
    if not src.is_file():
        print(f"determinism: FAIL (source not found: {src})")
        return 1
    with tempfile.TemporaryDirectory(prefix="funnel-verify-") as tmp:
        rebuilt_root = Path(tmp) / "bundle"
        make_bundle(src, rebuilt_root, idx["slug"],
                    meta["grid"]["cols"], meta["grid"]["rows"], meta["fps"],
                    meta["frames"] / float(meta["fps"]),
                    generated_at=bundle["generated_at"])
        left = (root / "bundle.json").read_bytes()
        right = (rebuilt_root / "bundle.json").read_bytes()
        same = left == right
        print(f"determinism: {'PASS' if same else 'FAIL'} (rebuilt {src.name})")
        if not same:
            print(f"  original: {sha256_bytes(left)}")
            print(f"  rebuilt : {sha256_bytes(right)}")
            return 1
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="funnel.py",
        description="Asset funnel: ffmpeg -> contract-v2 content bundle -> ANSI (stdlib only)")
    sub = parser.add_subparsers(dest="command", required=True)

    make = sub.add_parser("make", help="decode a source into a contract-v2 bundle")
    make.add_argument("--src", required=True)
    make.add_argument("--out", required=True)
    make.add_argument("--slug", default="demo")
    make.add_argument("--grid", default="80x24")
    make.add_argument("--fps", type=int, default=8)
    make.add_argument("--seconds", type=float, default=2.0)
    make.add_argument("--generated-at", default=None,
                      help="RFC3339 override; default is source mtime (deterministic)")
    make.set_defaults(func=cmd_make)

    p_render = sub.add_parser("render", help="render one frame as ANSI text")
    p_render.add_argument("--bundle", required=True)
    p_render.add_argument("--slug", required=True)
    p_render.add_argument("--out", required=True)
    p_render.add_argument("--mode", choices=("block", "ascii"), default="block")
    p_render.add_argument("--frame", type=int, required=True)
    p_render.set_defaults(func=cmd_render)

    preview = sub.add_parser("preview", help="concatenate all frames into one ANSI stream")
    preview.add_argument("--bundle", required=True)
    preview.add_argument("--slug", required=True)
    preview.add_argument("--out", required=True)
    preview.add_argument("--mode", choices=("block", "ascii"), default="block")
    preview.set_defaults(func=cmd_preview)

    verify = sub.add_parser("verify", help="check the bundle and optionally rebuild it")
    verify.add_argument("--bundle", required=True)
    verify.add_argument("--src", default=None)
    verify.set_defaults(func=cmd_verify)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FunnelError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
