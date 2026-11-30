#!/usr/bin/env python3
"""Assemble the current film progress: Shot 1-4 v4 + Shot 5 v0.0.1.

Video is concatenated with stream copy (both sources are 1920x1080/30fps
H.264 High L4.2).  The shot5 AAC has ~40 ms of priming at its head, which
shows up as a silence gap at the shot4→5 seam; the audio is therefore rebuilt
from the two source tracks with a 0.06 s acrossfade and padded to the video
duration.

Outputs (work/film, not git):
  renders/elyms-shot1-5-1080p-voice-bgm.mp4
  renders/elyms-shot1-5-720p-preview.mp4
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "work/film/renders/elyms-shot1-4-1080p-voice-bgm-v4.mp4"
B = ROOT / "work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4"
OUT = ROOT / "work/film/renders/elyms-shot1-5-1080p-voice-bgm.mp4"
PREVIEW = ROOT / "work/film/renders/elyms-shot1-5-720p-preview.mp4"
TMP = ROOT / "work/film/renders/_shot1-5-video-copy.mp4"
LIST = ROOT / "work/film/shot1-5-concat.txt"
DUR = 71.618
A_DUR = 56.366667
B_DUR = 15.230


def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def main():
    for p in (A, B):
        if not p.exists():
            raise SystemExit("missing: " + str(p))
    LIST.write_text("file '%s'\nfile '%s'\n" % (A, B), encoding="utf-8")
    run(["ffmpeg", "-v", "warning", "-y", "-f", "concat", "-safe", "0",
         "-i", str(LIST), "-c", "copy", str(TMP)])
    filt = (
        "[1:a]atrim=0:%.6f,asetpts=PTS-STARTPTS[a0];"
        "[2:a]atrim=0:%.6f,asetpts=PTS-STARTPTS[a1];"
        "[a0][a1]acrossfade=d=0.06:c1=tri:c2=tri,"
        "apad=whole_dur=%.3f[a]" % (A_DUR, B_DUR, DUR)
    )
    run(["ffmpeg", "-v", "warning", "-y", "-i", str(TMP), "-i", str(A),
         "-i", str(B), "-filter_complex", filt,
         "-map", "0:v", "-map", "[a]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
         "-t", "%.3f" % DUR, "-movflags", "+faststart", str(OUT)])
    run(["ffmpeg", "-v", "warning", "-y", "-i", str(OUT),
         "-vf", "scale=1280:720", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(PREVIEW)])
    TMP.unlink(missing_ok=True)
    print(OUT)
    print(PREVIEW)


if __name__ == "__main__":
    main()
