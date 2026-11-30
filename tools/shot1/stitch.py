#!/usr/bin/env python3
"""Stitch Shot 1: two recorded segments -> the 584-frame 2K picture master.

The 2K pipeline (2026-11-21, `profile.py` 1440p) records:

* seg1: 148 frames / 4.933 s, silent;
* seg2: 436 frames / 14.533 s, silent;
* 148 + 436 = **584 frames / 19.4667 s**.

The master is the silent picture, because #40 moved BGM to the final mix.
The **delivery base is the no-BGM silent master**; the 720p preview is also
silent.  `--bgm-preview` optionally cuts a review-only BGM version (source
track from 0, 192 kbps AAC, no loudnorm) under `work/shot1/preview/`; it is
not a delivery base and is archived after review.

    python3 tools/shot1/stitch.py                 # master + silent 720p + stills
    python3 tools/shot1/stitch.py --bgm-preview   # + review-only BGM preview
    python3 tools/shot1/stitch.py --preview-only --force  # reuse master, rebuild 720p/stills
    python3 tools/shot1/stitch.py --verify        # rebuild in temp, compare PSNR

`--verify` rebuilds the silent master into a temp file, checks 2560x1440 /
584 frames / no audio, and compares PSNR against the existing master
(default minimum 40 dB).  Use `SHOT1_PROFILE=1080p` for the old 1080p layout.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import profile as prof
from paths import AUDIO, ROOT, WORK

P = prof.get_profile()
RENDERS = WORK / "renders"
TAG = os.environ.get("SHOT1_TAG", "v0.0.2")

SEG1 = RENDERS / ("seg1-%s-%s-silent.mp4" % (TAG, P.label))
SEG2 = RENDERS / ("seg2-%s-%s-silent.mp4" % (TAG, P.label))

BAR = ROOT / "assets/bar/omarchy-shell-bar-2k-1.25x.png"

REVIEW = WORK / "preview"
MASTER = "shot1-%s-%s-silent.mp4" % (TAG, P.label)
BGM_PREVIEW = "shot1-%s-%s-bgm-preview.mp4" % (TAG, P.label)
PREVIEW = "shot1-%s-%s-720p-preview.mp4" % (TAG, P.label)

FPS = 30
FRAMES = P.frames
DURATION = P.duration
STILL_TIMES = ("0.5", "2.0", "4.5", "4.9", "5.0", "8.0", "12.0", "16.0", "19.4")

VIDEO_ARGS = [
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
    "-r", str(FPS), "-movflags", "+faststart",
]


def run(cmd):
    subprocess.run(cmd, check=True)


def probe(path):
    """(frames, duration, width, height, has_audio)."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,nb_frames,width,height,duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    streams = json.loads(out).get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    frames = video.get("nb_frames")
    duration = video.get("duration")
    return (
        int(frames) if frames else None,
        float(duration) if duration else None,
        video.get("width"),
        video.get("height"),
        any(s.get("codec_type") == "audio" for s in streams),
    )


def bgm_path():
    found = sorted(AUDIO.glob("*.mp3"))
    if not found:
        raise SystemExit(f"no BGM in {AUDIO}")
    return found[0]


def build_master(dest):
    """Join the two silent pictures, then paste the 1.25x real shell bar."""
    for p in (SEG1, SEG2, BAR):
        if not p.is_file():
            raise SystemExit(f"missing input: {p}")
    graph = (
        "[0:v][1:v]concat=n=2:v=1:a=0,"
        f"trim=end_frame={FRAMES},setpts=PTS-STARTPTS[v];"
        "[v][2:v]overlay=0:0:shortest=1[out]"
    )
    run(["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(SEG1), "-i", str(SEG2),
         "-loop", "1", "-framerate", str(FPS), "-i", str(BAR),
         "-filter_complex", graph, "-map", "[out]", "-an", *VIDEO_ARGS, str(dest)])


def build_bgm_preview(master, dest):
    """Mux the continuous BGM from 0 for review only; no loudnorm."""
    run(["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(master), "-ss", "0", "-t", "%.4f" % DURATION, "-i", str(bgm_path()),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-t", "%.4f" % DURATION, "-movflags", "+faststart", str(dest)])


def build_preview(source, dest):
    """Silent 720p preview of the no-BGM base."""
    run(["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(source), "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p",
         "-an", "-movflags", "+faststart", str(dest)])


def build_stills(master, prefix):
    made = []
    for t in STILL_TIMES:
        dest = RENDERS / f"{prefix}-still-{t}.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", t, "-i", str(master),
             "-frames:v", "1", str(dest)])
        made.append(dest)
    return made


def check_output(path, want_frames=FRAMES, want_audio=False):
    frames, duration, w, h, has_audio = probe(path)
    problems = []
    if frames != want_frames:
        problems.append(f"frames {frames} != {want_frames}")
    if (w, h) != (P.out_w, P.out_h):
        problems.append(f"size {w}x{h} != {P.out_w}x{P.out_h}")
    if has_audio != want_audio:
        problems.append("has_audio=%s != %s" % (has_audio, want_audio))
    if problems:
        raise SystemExit(f"{path.name}: " + "; ".join(problems))
    print(f"{path.name}: {frames} frames / {duration:.3f}s / {w}x{h} / "
          f"{'audio' if has_audio else 'no audio'}")
    return duration


def psnr(reference, candidate):
    """Mean PSNR on normalised timestamps (frame-indexed, 30 fps)."""
    out = subprocess.run(
        ["ffmpeg", "-loglevel", "info", "-i", str(candidate), "-i", str(reference),
         "-lavfi",
         f"[0:v]setpts=N/{FPS}/TB,trim=end_frame={FRAMES}[a];"
         f"[1:v]setpts=N/{FPS}/TB,trim=end_frame={FRAMES}[b];[a][b]psnr",
         "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    for line in reversed(out.splitlines()):
        if "PSNR" in line and "average:" in line:
            return float(line.split("average:")[1].split()[0])
    raise SystemExit("could not parse PSNR from ffmpeg output")


def write(dest, force):
    if dest.exists() and not force:
        raise SystemExit(f"{dest} exists; pass --force to overwrite")
    dest.parent.mkdir(parents=True, exist_ok=True)
    return dest


def main():
    global BAR
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", help="silent master path")
    parser.add_argument("--bar", default=str(BAR), help="1.25x shell-bar strip PNG")
    parser.add_argument("--no-preview", action="store_true", help="skip the 720p preview")
    parser.add_argument("--bgm-preview", action="store_true",
                        help="also build a review-only BGM preview under work/shot1/preview/")
    parser.add_argument("--preview-only", action="store_true",
                        help="reuse the existing silent master and rebuild preview/stills")
    parser.add_argument("--no-stills", action="store_true", help="skip the stills")
    parser.add_argument("--force", action="store_true", help="overwrite existing renders")
    parser.add_argument("--verify", action="store_true",
                        help="rebuild in a temp dir and compare to the existing master")
    parser.add_argument("--min-psnr", type=float, default=40.0,
                        help="minimum PSNR against the reference for --verify (default 40)")
    args = parser.parse_args()

    BAR = Path(args.bar)

    if args.verify:
        reference = RENDERS / MASTER
        if not reference.is_file():
            raise SystemExit(f"no reference to verify against: {reference}")
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp) / MASTER
            build_master(candidate)
            check_output(candidate)
            value = psnr(reference, candidate)
        if value < args.min_psnr:
            raise SystemExit(f"PSNR {value:.2f} dB < {args.min_psnr} dB - recipe drifted")
        print(f"verify: PSNR {value:.2f} dB vs {reference.name} (min {args.min_psnr})")
        return

    if args.preview_only:
        dest = RENDERS / MASTER
        if not dest.is_file():
            raise SystemExit(f"no master to preview: {dest}")
        check_output(dest)
    else:
        dest = write(Path(args.out) if args.out else RENDERS / MASTER, args.force)
        build_master(dest)
        check_output(dest)

    if args.bgm_preview:
        REVIEW.mkdir(parents=True, exist_ok=True)
        bgm_dest = write(REVIEW / BGM_PREVIEW, args.force)
        build_bgm_preview(dest, bgm_dest)
        check_output(bgm_dest, want_audio=True)
        print("bgm preview (review only)", bgm_dest)

    if not args.no_preview:
        preview = write(RENDERS / PREVIEW, args.force)
        build_preview(dest, preview)
        print("preview", preview)

    if not args.no_stills:
        for still in build_stills(dest, "shot1-%s-%s" % (TAG, P.label)):
            print("still", still)


if __name__ == "__main__":
    main()
