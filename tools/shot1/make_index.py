#!/usr/bin/env python3
"""Build `assets/shot1/`: the tracked index for the Shot 1 deliverables.

Renders live in `work/shot1/renders/` (git-ignored, ~108 MB). This tool turns
them into something the repo can verify without carrying the pixels, following
the `assets/shot0/` precedent: a MANIFEST with per-file sha256 + probe data and a
downscaled contact sheet per segment.

Previews are the expensive part, so only the ones listed in `PREVIEW_GROUPS` are
copied. See `assets/shot1/README.md` §18 段的索引政策.

    python3 tools/shot1/make_index.py            # rebuild index + contact sheets
    python3 tools/shot1/make_index.py --check    # verify, write nothing

`--check` recomputes every sha256 and exits non-zero on any drift, so the
tracked index can be audited against the local renders at any time.

See docs/film/shots/shot-01/ for the decisions behind these files.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from paths import ROOT, WORK

RENDERS = WORK / "renders"
OUT = ROOT / "assets" / "shot1"
PREVIEW = OUT / "preview"
CONTACT = OUT / "contact"

# Only these segments get their 720p preview copied into git. Contact sheets are
# cheap (~0.2 MB) and always ship; previews are ~4 MB each, so a 18-shot film
# would cost ~70 MB. Rule: one preview per *shot* -- its composite.
PREVIEW_GROUPS = {"full"}
MANIFEST = OUT / "MANIFEST.json"

# One entry per segment of the film. `prefix` selects the canonical renders;
# `cli` is the command that produced them (see tools/shot1/README.md).
GROUPS = (
    {
        "segment": "seg1",
        "prefix": "seg1-wide-prism",
        "span": [0.00, 4.94],
        "cli": "SEG1_TAG=wide-prism ./seg1.py",
    },
    {
        "segment": "seg2",
        "prefix": "seg2-aether-voice",
        "span": [4.94, 19.45],
        "cli": "SEG2_TAG=aether-voice ./seg2.py",
    },
    {
        "segment": "full",
        "prefix": "shot1-full",
        "span": [0.00, 19.45],
        "cli": "python3 tools/shot1/stitch.py",
    },
)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    """Return (width, height, duration_s) via ffprobe; None when unavailable."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height:format=duration",
             "-of", "json", str(path)],
            capture_output=True, check=True, text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    data = json.loads(out)
    stream = (data.get("streams") or [{}])[0]
    duration = data.get("format", {}).get("duration")
    return (
        stream.get("width"),
        stream.get("height"),
        round(float(duration), 3) if duration else None,
    )


def role_of(path, prefix):
    """Classify one render by filename so the manifest is self-describing."""
    name = path.name
    if name.endswith("1080p-bgm.mp4"):
        return "master"
    if name.endswith("1080p-silent.mp4"):
        return "silent"
    if name.endswith("720p-preview.mp4"):
        return "preview"
    if "bgm-seg-audio" in name:
        return "control-segmented-audio"
    if name.endswith("-contact.png"):
        return "contact-legacy"
    if name.endswith("-first.png"):
        return "first-frame"
    if "-still-" in name:
        return "still"
    return "other"


def canonical_renders(prefix):
    return sorted(p for p in RENDERS.glob(f"{prefix}*") if p.is_file())


def contact_sheet(video, dest, frames=6):
    """6 evenly spaced frames, scaled down and tiled 3x2."""
    info = probe(video)
    duration = info[2] if info else None
    if not duration:
        print(f"  skip contact sheet, no duration: {video.name}", file=sys.stderr)
        return False
    rate = frames / duration
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
        "-vf", f"fps={rate:.6f},scale=480:-2,tile=3x2",
        "-frames:v", "1", "-q:v", "3", str(dest),
    ]
    subprocess.run(cmd, check=True)
    return True


def build():
    if not RENDERS.is_dir():
        raise SystemExit(f"no renders directory: {RENDERS}")

    entries, missing = [], []
    for group in GROUPS:
        prefix = group["prefix"]
        files = canonical_renders(prefix)
        if not files:
            missing.append(prefix)
            continue
        for path in files:
            info = probe(path) if path.suffix == ".mp4" else None
            entry = {
                "segment": group["segment"],
                "file": path.name,
                "role": role_of(path, prefix),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            }
            if info:
                entry["width"], entry["height"], entry["duration_s"] = info
            entries.append(entry)
        print(f"{group['segment']}: {len(files)} file(s)")

    if missing:
        raise SystemExit(f"missing render groups: {', '.join(missing)}")

    # Previews: the small copies that make the deliverables watchable in a clone.
    PREVIEW.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        if entry["role"] != "preview" or entry["segment"] not in PREVIEW_GROUPS:
            continue
        src = RENDERS / entry["file"]
        dst = PREVIEW / entry["file"]
        shutil.copy2(src, dst)
        print(f"preview -> {dst.relative_to(ROOT)}  ({entry['bytes'] / 1e6:.1f} MB)")

    # Contact sheets: one per segment, from the silent picture master when the
    # segment has one, otherwise from the master (the full composite bakes its
    # audio in).
    CONTACT.mkdir(parents=True, exist_ok=True)
    for group in GROUPS:
        same = [e for e in entries if e["segment"] == group["segment"]]
        source = ([e for e in same if e["role"] == "silent"]
                  or [e for e in same if e["role"] == "master"])
        if not source:
            continue
        dest = CONTACT / f"{group['prefix']}-contact.jpg"
        if contact_sheet(RENDERS / source[0]["file"], dest):
            print(f"contact -> {dest.relative_to(ROOT)}  ({dest.stat().st_size / 1e3:.0f} kB)")

    manifest = {
        "version": 1,
        "note": "Index only. The 1920x1080 render bytes stay in work/shot1/renders "
                "(git-ignored); rebuild them with tools/shot1/ and verify with --check.",
        "generated_by": "tools/shot1/make_index.py",
        "segments": [
            {
                "segment": g["segment"],
                "render_prefix": g["prefix"],
                "span_s": g["span"],
                "cli": g["cli"],
            }
            for g in GROUPS
        ],
        "renders": entries,
    }
    MANIFEST.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    total = sum(e["bytes"] for e in entries)
    print(f"MANIFEST -> {MANIFEST.relative_to(ROOT)}  "
          f"({len(entries)} files / {total / 1e6:.1f} MB accounted for)")


def check():
    if not MANIFEST.is_file():
        raise SystemExit(f"no manifest yet: {MANIFEST}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    bad = []
    for entry in manifest["renders"]:
        path = RENDERS / entry["file"]
        if not path.is_file():
            bad.append(f"missing: {entry['file']}")
        elif sha256(path) != entry["sha256"]:
            bad.append(f"sha256 drift: {entry['file']}")
        elif path.stat().st_size != entry["bytes"]:
            bad.append(f"size drift: {entry['file']}")
    if bad:
        print("\n".join(bad), file=sys.stderr)
        raise SystemExit(f"{len(bad)} problem(s): index does not match renders")
    print(f"OK: {len(manifest['renders'])} render(s) match the index")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="verify the index against the renders, write nothing")
    args = parser.parse_args()
    check() if args.check else build()


if __name__ == "__main__":
    main()
