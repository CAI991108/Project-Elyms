#!/usr/bin/env python3
"""Build or verify assets/shot2: MANIFEST + contact JPG + 720p preview.

The 2560x1440 bytes stay in work/shot2/renders (git-ignored).  Only the index,
one contact sheet and one 720p preview enter git.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from paths import WORK
from profile import get_profile

P = get_profile()
ASSETS = P.assets_dir
CONTACT_SRC = P.stills_dir / "shot2-contact-final.png"
CONTACT_OUT = ASSETS / "contact/shot2-contact-final.jpg"
PREVIEW_SRC = P.render("720p-preview")
PREVIEW_OUT = ASSETS / "preview/shot2-720p-preview.mp4"

RENDERS_MANIFEST = [
    (P.render("voice").name, "base-voice", "voice"),
    (P.render("silent").name, "silent", "none"),
    (P.render("bgm-preview").name, "preview-bgm", "voice+bgm"),
    (P.render("720p-preview").name, "preview", "voice"),
    (P.render("poster-hello").with_suffix(".png").name, "poster", "none"),
    (P.render("poster-greeting").with_suffix(".png").name, "poster", "none"),
]

STILL_MANIFEST = [
    ("shot2-final-02.80.png", "hello"),
    ("shot2-final-04.20.png", "greeting"),
    ("shot2-final-06.80.png", "tail"),
]

AUDIO_MANIFEST = [
    ("shot2-bgm.m4a", "bgm-bed"),
    ("shot2-voice-mix.m4a", "voice-mix"),
    ("shot2-bgm-preview-mix.m4a", "bgm-preview-mix"),
    ("hello-trim.mp3", "voice-trim"),
    ("greeting-trim.mp3", "voice-trim"),
    ("hello-trim-12db.mp3", "voice-reference-12db"),
    ("greeting-trim-12db.mp3", "voice-reference-12db"),
    ("source/hello.mp4", "source"),
    ("source/greeting.mp4", "source"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    out = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_frames,"
        "sample_rate,channels:format=duration,size",
        "-of", "json", str(path),
    ], capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    info = {
        "bytes": int(data["format"]["size"]),
        "duration_s": round(float(data["format"]["duration"]), 6),
        "sha256": sha256(path),
    }
    if video:
        rate = video.get("r_frame_rate", "0/1")
        num, den = rate.split("/")
        info.update({
            "width": int(video["width"]),
            "height": int(video["height"]),
            "fps": round(int(num) / int(den), 3) if int(den) else None,
            "frames": int(video["nb_frames"]) if video.get("nb_frames") else None,
            "video_codec": video.get("codec_name"),
        })
    if audio:
        info.update({
            "audio_codec": audio.get("codec_name"),
            "sample_rate": int(audio["sample_rate"]),
            "channels": int(audio["channels"]),
        })
    return info


def image_info(path):
    width = None
    height = None
    if path.suffix.lower() == ".png":
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
            width = int.from_bytes(head[16:20], "big")
            height = int.from_bytes(head[20:24], "big")
    if width is None:
        from PIL import Image
        with Image.open(path) as img:
            width, height = img.width, img.height
    return {
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
        "width": width,
        "height": height,
    }


def build():
    from PIL import Image
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "contact").mkdir(exist_ok=True)
    (ASSETS / "preview").mkdir(exist_ok=True)
    (ASSETS / "stills").mkdir(exist_ok=True)
    Image.open(CONTACT_SRC).convert("RGB").save(
        CONTACT_OUT, "JPEG", quality=90, optimize=True)
    shutil.copy2(PREVIEW_SRC, PREVIEW_OUT)

    manifest = {
        "version": 1,
        "note": ("Index only. 2560x1440 bytes stay in work/shot2/renders; "
                 "audio stays in work/shot2/audio; rebuild and verify with "
                 "tools/shot2/make_index.py."),
        "generated_by": "tools/shot2/make_index.py",
        "shot": "shot2",
        "title": "First Contact",
        "tag": P.tag,
        "span_s": [19.45, 26.38],
        "duration_s": P.duration,
        "fps": 30,
        "frames": P.frames,
        "resolution": [P.out_w, P.out_h],
        "profile": P.name,
        "base_versions": {
            "voice": P.render("voice").name,
            "silent": P.render("silent").name,
        },
        "preview_bgm": P.render("bgm-preview").name,
        "pipeline": {
            "render": "python3 tools/shot2/render.py --video --preview",
            "mix": "python3 tools/shot2/voice_mix.py",
            "post": "python3 tools/shot2/post.py",
            "voices": {
                "hello": {"file": "hello-trim.mp3", "at_s": 2.28,
                          "gain_db": -12.0},
                "greeting": {"file": "greeting-trim.mp3", "at_s": 3.36,
                             "gain_db": -12.0},
                "bgm": "preview only, not in base",
            },
        },
        "renders": [],
        "stills": [],
        "audio": [],
        "contact": image_info(CONTACT_OUT),
        "preview": probe(PREVIEW_OUT),
    }
    manifest["contact"]["file"] = str(CONTACT_OUT.relative_to(ASSETS))
    manifest["preview"]["file"] = str(PREVIEW_OUT.relative_to(ASSETS))

    for name, role, audio in RENDERS_MANIFEST:
        path = WORK / "renders" / name
        if not path.exists():
            raise SystemExit("missing render: " + str(path))
        entry = {"file": name, "role": role, "audio": audio}
        entry.update(probe(path) if path.suffix != ".png" else image_info(path))
        manifest["renders"].append(entry)

    for name, role in STILL_MANIFEST:
        src = P.stills_dir / name
        if not src.exists():
            raise SystemExit("missing still: " + str(src))
        out = ASSETS / "stills" / name
        shutil.copy2(src, out)
        entry = {"file": "stills/" + name, "role": role}
        entry.update(image_info(out))
        manifest["stills"].append(entry)

    for name, role in AUDIO_MANIFEST:
        path = WORK / "audio" / name
        if not path.exists():
            raise SystemExit("missing audio: " + str(path))
        entry = {"file": name, "role": role}
        entry.update(probe(path))
        manifest["audio"].append(entry)

    out = ASSETS / "MANIFEST.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(out)
    print("renders %d / audio %d" % (len(manifest["renders"]),
                                     len(manifest["audio"])))


def check():
    path = ASSETS / "MANIFEST.json"
    if not path.exists():
        raise SystemExit("missing manifest: " + str(path))
    manifest = json.loads(path.read_text())
    failures = []
    for entry in manifest["renders"]:
        file = entry["file"]
        local = WORK / "renders" / file
        if not local.exists():
            failures.append("missing " + str(local))
            continue
        info = (image_info(local) if local.suffix == ".png" else probe(local))
        if info["sha256"] != entry["sha256"]:
            failures.append("sha256 " + file)
        if info["bytes"] != entry["bytes"]:
            failures.append("bytes " + file)
    for entry in manifest["audio"]:
        file = entry["file"]
        local = WORK / "audio" / file
        if not local.exists():
            failures.append("missing " + str(local))
            continue
        if sha256(local) != entry["sha256"]:
            failures.append("sha256 " + file)
    for entry in manifest.get("stills", []):
        local = ASSETS / entry["file"]
        if not local.exists():
            failures.append("missing " + str(local))
        elif sha256(local) != entry["sha256"]:
            failures.append("sha256 " + entry["file"])
    for key in ("contact", "preview"):
        entry = manifest[key]
        local = ASSETS / entry["file"]
        if not local.exists():
            failures.append("missing " + str(local))
        elif sha256(local) != entry["sha256"]:
            failures.append("sha256 " + entry["file"])
    if failures:
        print("FAIL")
        for item in failures:
            print(" ", item)
        raise SystemExit(1)
    print("OK: shot2 %s — %d renders / %d stills / %d audio / contact / preview" % (
        manifest["tag"], len(manifest["renders"]), len(manifest["stills"]),
        len(manifest["audio"])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    check() if args.check else build()


if __name__ == "__main__":
    main()
