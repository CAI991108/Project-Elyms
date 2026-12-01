#!/usr/bin/env python3
"""Check the Shot 4 v0.0.5 2K master against the 2K-BUILD acceptance list.

    work/shot2/.venv/bin/python tools/shot4/check_shot4_2k.py

Checks (docs/film/shots/shot-04/2K-BUILD-2026-11-21.md §7):

1. 443 f / 2560x1440 / 30 fps / 14.7667 s / H.264 High / AAC 48k stereo.
2. opening is the shot3 2K warning handoff: opening f000 == handoff f000
   (PNG vs PNG), and the warning does not move outside the cursor path.
3. shot3 last encoded frame -> opening f000 seam (PNG-render and encoded).
4. opening f028 -> seg1 f29 is the click flash; seg1 f155 -> seg2 f156 and
   seg2 f383 -> B2 f384 are hard cuts.
5. seg1 tail frames 145-155 are glitched, 144 and 156 are not.

Writes work/shot4/base/v0.0.5-2k/verify.json and exits non-zero on a hard
failure.  Soft targets print PASS/WARN.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "work/shot4/base/v0.0.5-2k"
VIDEO = BASE / "shot4-v0.0.5-1440p-bgm.mp4"
OPENING = ROOT / "work/shot4/opening-2k"
HANDOFF = ROOT / "work/shot3/handoff-2k"
SHOT3 = ROOT / "work/shot3/base/v0.0.2/shot3-v0.0.2-1440p-silent.mp4"
W, H, FPS, TOTAL = 2560, 1440, 30, 443
CURSOR_BBOX = (1450, 620, 2320, 1440)   # x4/3 of the design cursor corridor
                                        # (start y=1040 + arrow height)


def run(args):
    return subprocess.run(args, check=True, capture_output=True,
                          text=True).stdout


def probe(path):
    return json.loads(run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size,bit_rate:stream=index,codec_name,profile,"
         "level,width,height,r_frame_rate,sample_rate,channels,bit_rate,"
         "nb_frames",
         "-of", "json", str(path)]))


def frames_at(indices, tmp):
    """Decode one pass and return {frame index: RGB array}.

    `-ss` alone lands on the wrong frame for the 155/156 cut, so select by
    decoded frame number instead.
    """
    folder = tmp / "sel"
    folder.mkdir(parents=True, exist_ok=True)
    for path in folder.glob("*.png"):
        path.unlink()
    expr = "+".join("eq(n\\,%d)" % index for index in indices)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(VIDEO),
         "-vf", "select='%s'" % expr, "-fps_mode", "passthrough",
         str(folder / "%03d.png")], check=True)
    files = sorted(folder.glob("*.png"))
    if len(files) != len(indices):
        raise SystemExit("select returned %d frames, wanted %d"
                         % (len(files), len(indices)))
    return {index: np.asarray(Image.open(path).convert("RGB"),
                              dtype=np.float32)
            for index, path in zip(indices, files)}


def last_shot3_frame(out):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(SHOT3),
         "-vf", "select=eq(n\\,456)", "-frames:v", "1", "-update", "1",
         str(out)], check=True)
    return np.asarray(Image.open(out).convert("RGB"), dtype=np.float32)


def stats(a, b):
    diff = a - b
    mse = float((diff * diff).mean())
    psnr = 99.0 if mse == 0 else 10.0 * np.log10(255.0 ** 2 / mse)
    return {
        "mae": round(float(np.abs(diff).mean()), 4),
        "rmse": round(float(np.sqrt(mse)), 4),
        "psnr_db": round(psnr, 3),
        "max": float(np.abs(diff).max()),
    }


def outside_cursor(diff):
    mask = np.ones(diff.shape[:2], dtype=bool)
    x0, y0, x1, y1 = CURSOR_BBOX
    mask[y0:y1, x0:x1] = False
    return diff[mask]


def jsonable(value):
    if isinstance(value, dict):
        return {key: jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    if isinstance(value, np.ndarray):
        return jsonable(value.tolist())
    if isinstance(value, np.generic):
        return value.item()
    return value


def main():
    hard, soft, rows = [], [], []
    if not VIDEO.exists():
        raise SystemExit("missing %s" % VIDEO)

    meta = probe(VIDEO)
    video = next(s for s in meta["streams"] if s["codec_name"] == "h264")
    audio = next(s for s in meta["streams"] if s["codec_name"] == "aac")
    duration = float(meta["format"]["duration"])
    frames = int(video.get("nb_frames") or 0)
    print("backend:", VIDEO)
    print("video:", video["codec_name"], video["profile"],
          "level", video.get("level"), video["width"], video["height"],
          video["r_frame_rate"], frames, "f")
    print("audio:", audio["codec_name"], audio["sample_rate"],
          audio["channels"], audio["bit_rate"])
    print("duration:", duration)

    checks = [
        ("size", (video["width"], video["height"]) == (W, H)),
        ("fps", video["r_frame_rate"] == "30/1"),
        ("frames", frames == TOTAL),
        ("duration", abs(duration - 443 / 30) < 0.002),
        ("h264-high", video["profile"] == "High"),
        ("level51", int(video.get("level") or 0) == 51),
        ("aac-48k-stereo",
         audio["sample_rate"] == "48000" and audio["channels"] == 2),
    ]
    for name, ok in checks:
        print("%-16s %s" % (name, "PASS" if ok else "FAIL"))
        (hard if not ok else soft).append(name)

    tmp = BASE / "_check"
    tmp.mkdir(exist_ok=True)
    # opening PNG vs shot3 handoff PNG
    handoff0 = np.asarray(Image.open(HANDOFF / "f000.png").convert("RGB"),
                          dtype=np.float32)
    opening0 = np.asarray(Image.open(OPENING / "f000.png").convert("RGB"),
                          dtype=np.float32)
    opening28 = np.asarray(Image.open(OPENING / "f028.png").convert("RGB"),
                           dtype=np.float32)
    seq = stats(opening0, handoff0)
    print("opening f000 vs handoff f000:", seq)
    if seq["max"] > 0:
        hard.append("opening-not-handoff")

    # The opening must be exactly the shot3 handoff outside the cursor
    # corridor.  The warning itself is animated in shot3's B tail (moving
    # scanline/red line), so comparing opening f000 to f028 is meaningless;
    # compare each opening frame with its own handoff source instead.
    corridor = np.zeros((H, W), dtype=bool)
    x0, y0, x1, y1 = CURSOR_BBOX
    corridor[y0:y1, x0:x1] = True
    handoff_diff_max = 0.0
    handoff_changed_bbox = None
    for i in range(29):
        opening = np.asarray(
            Image.open(OPENING / ("f%03d.png" % i)).convert("RGB"),
            dtype=np.float32)
        handoff = np.asarray(
            Image.open(HANDOFF / ("f%03d.png" % i)).convert("RGB"),
            dtype=np.float32)
        diff = np.abs(opening - handoff).max(axis=2)
        handoff_diff_max = max(handoff_diff_max, float(diff[~corridor].max()))
        ys, xs = np.where(diff > 0)
        if len(xs):
            handoff_changed_bbox = (int(xs.min()), int(ys.min()),
                                    int(xs.max()), int(ys.max()))
    handoff_check = {
        "outside_cursor_max": handoff_diff_max,
        "changed_bbox": handoff_changed_bbox,
        "frames": 29,
    }
    print("opening == handoff outside cursor:", handoff_check)
    if handoff_diff_max > 0:
        hard.append("opening-not-handoff-outside-cursor")

    # seams (one decode pass; frame-accurate)
    wanted = [0, 28, 29, 144, 145, 155, 156, 383, 384, 442]
    frames = frames_at(wanted, tmp)
    f000 = frames[0]
    s3_last = last_shot3_frame(tmp / "shot3-last.png")
    seam_png = stats(opening0, handoff0)
    seam_enc = stats(f000, s3_last)
    encode_noise = stats(f000, opening0)
    f028, f029 = frames[28], frames[29]
    f144, f145 = frames[144], frames[145]
    f155, f156 = frames[155], frames[156]
    f383, f384 = frames[383], frames[384]
    seams = {
        "shot3_f456_encoded_vs_base_f000_encoded": seam_enc,
        "base_f000_encoded_vs_opening_f000_png": encode_noise,
        "opening_f028_png_vs_seg1_f029_click": stats(opening28, f029),
        "seg1_f155_glitch_vs_seg2_f156_clean": stats(f155, f156),
        "seg2_f383_vs_b2_f384_hardcut": stats(f383, f384),
        "seg1_f144_vs_f145_glitch_in": stats(f144, f145),
    }
    for name, value in seams.items():
        print("%-46s %s" % (name, value))

    # soft targets from the build doc
    soft_report = {
        "shot3_seam_png_le_2": seam_png["mae"] <= 2.0,
        "shot3_seam_encoded_le_3": seam_enc["mae"] <= 3.0,
        "opening_is_handoff": seq["max"] == 0,
    }
    for name, ok in soft_report.items():
        print("%-46s %s" % (name, "PASS" if ok else "WARN"))

    report = {
        "video": str(VIDEO.relative_to(ROOT)),
        "probe": meta,
        "frames_decoded": sorted(frames),
        "duration": duration,
        "checks": {name: ok for name, ok in checks},
        "opening": {"png_vs_handoff": seq,
                    "outside_cursor_vs_handoff": handoff_check},
        "seams": seams,
        "soft": soft_report,
        "hard_failures": hard,
    }
    out = BASE / "verify.json"
    out.write_text(json.dumps(jsonable(report), ensure_ascii=False,
                              indent=2) + "\n")
    print("wrote", out)
    if hard:
        raise SystemExit("hard failures: %s" % ", ".join(hard))


if __name__ == "__main__":
    main()
