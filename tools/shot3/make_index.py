#!/usr/bin/env python3
"""Build or verify assets/shot3/v0.0.2-1440p: MANIFEST + contact + 720p.

The 2560x1440 bytes stay in work/shot3/base/v0.0.2 (git-ignored).  Only the
index, one contact sheet, three stills and one 720p preview enter git.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from profile import get_profile  # noqa: E402

P = get_profile()
ASSETS = P.assets_dir
CONTACT_SRC = P.contact_src
CONTACT_OUT = ASSETS / "contact" / "shot3-contact.jpg"
PREVIEW_SRC = P.render("720p-preview")
PREVIEW_OUT = ASSETS / "preview" / "shot3-v0.0.2-720p.mp4"
STILLS = [
    ("shot3-00.20.png", "inherited-tail"),
    ("shot3-06.35.png", "sticker"),
    ("shot3-15.20.png", "warning-tail"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def entry(path, role, audio, rel=None):
    return {
        "file": rel or path.name,
        "role": role,
        "audio": audio,
        "size_bytes": path.stat().st_size,
        "sha256": sha256(path),
    }


def build():
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "contact").mkdir(exist_ok=True)
    (ASSETS / "preview").mkdir(exist_ok=True)
    (ASSETS / "stills").mkdir(exist_ok=True)
    img = Image.open(CONTACT_SRC).convert("RGB")
    img.save(CONTACT_OUT, quality=92)
    shutil.copyfile(PREVIEW_SRC, PREVIEW_OUT)
    still_entries = []
    for name, role in STILLS:
        src = P.stills_dir / name
        dst = ASSETS / "stills" / name
        shutil.copyfile(src, dst)
        still_entries.append(entry(dst, role, "none",
                                          "stills/%s" % name))
    base = []
    for role, audio in (("silent", "none"), ("sfx", "sfx"),
                        ("bgm-preview", "bgm+sfx (review only)")):
        path = P.render(role)
        if not path.exists():
            raise SystemExit("missing %s" % path)
        base.append(entry(path, role, audio))
    manifest = {
        "version": "0.0.2",
        "shot": "shot3",
        "date": "2026-11-21",
        "canvas": "2560x1440",
        "fps": 30,
        "frames": P.frames,
        "duration": P.duration,
        "tag": P.tag,
        "base": base,
        "preview": entry(PREVIEW_OUT, "720p", "bgm+sfx (review only)",
                         "preview/%s" % PREVIEW_OUT.name),
        "contact": entry(CONTACT_OUT, "contact", "none",
                         "contact/%s" % CONTACT_OUT.name),
        "stills": still_entries,
        "segments": [
            {"role": "A / fake close", "duration": 10.0,
             "bgm": "26.383-36.383"},
            {"role": "B / close handoff", "duration": 5.2,
             "bgm": "36.383-41.583"},
        ],
        "tail_hold": 0.033333,
        "shot4_start": "41.61",
        "warning_handoff": {
            "dir": "work/shot3/handoff-2k",
            "frames": 29,
            "start_global": 41.610,
            "note": "shot4 2K opening consumes these frames; not part of shot3 base",
        },
        "code": "tools/shot3/",
        "docs": "docs/film/shots/shot-03/",
        "work": "work/shot3/",
        "note": "2K base stays local; preview, contact, stills and this index are in git.",
    }
    out = ASSETS / "MANIFEST.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(out)
    return manifest


def check():
    path = ASSETS / "MANIFEST.json"
    if not path.exists():
        raise SystemExit("missing %s" % path)
    m = json.loads(path.read_text())
    bad = []
    def verify(entry):
        p = ASSETS / entry["file"]
        if not p.exists():
            bad.append("missing %s" % p); return
        if sha256(p) != entry["sha256"]:
            bad.append("sha mismatch %s" % p)
    for e in m["base"]:
        local = P.render(e["role"])
        if not local.exists():
            bad.append("missing local %s" % local)
        elif local.stat().st_size != e["size_bytes"] or sha256(local) != e["sha256"]:
            bad.append("local mismatch %s" % local)
    for key in ("preview", "contact"):
        verify(m[key])
    for e in m["stills"]:
        verify(e)
    if bad:
        for b in bad:
            print("FAIL", b)
        raise SystemExit(1)
    print("OK", path, "base=%d stills=%d" % (len(m["base"]), len(m["stills"])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        check()
    else:
        build()


if __name__ == "__main__":
    main()
