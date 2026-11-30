#!/usr/bin/env python3
"""Capture the real Omarchy panes for shot 5 on this 3440x1440 monitor.

Why a capture script instead of recording the workspace:
  the monitor is 3440x1440; the film is 1920x1080.  We temporarily switch to
  workspace 9, arrange real foot windows in a 1920x1080 **monitor-local**
  rectangle, and record that region with gpu-screen-recorder:
      - scene: real top bar + foot stage TUI + real btop + real nvim
      - host : real foot 640x432 c02-02 talking cam
  The raw video is then cropped/extracted into work/shot5/archive/v1-real-base/real/{scene,host}.

This script changes the Omarchy theme/wallpaper and workspace for the capture
and restores them in `finally`.  Run only when the desktop can be borrowed for
~25 seconds.  It does not touch any persistent config beyond the theme/background
state that it restores.

Usage:
    work/shot2/.venv/bin/python tools/shot5/capture_real.py --all
    ... --capture     # only record raw scene/host mp4
    ... --extract     # only extract frames from existing raw mp4
"""
import argparse
import json
import shutil
import signal
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VENV = ROOT / "work/shot2/.venv/bin/python"
STAGE = ROOT / "tools/shot5/stage_tui.py"
CAP = ROOT / "work/shot5/archive/v1-real-base/capture"
REAL = ROOT / "work/shot5/archive/v1-real-base/real"
START = Path("/tmp/shot5-start")
ELYMS_BG = Path.home() / ".config/omarchy/themes/elyms/backgrounds/Elyms1.jpg"
RESTORE_BG = Path.home() / ".config/omarchy/backgrounds/catppuccin/nanally wallpaper.jpeg"
FONT = "JetBrainsMono Nerd Font:size=%d"
WORKSPACE = 9

CLASSES = {
    "stage": "elyms-shot5-stage",
    "btop": "elyms-shot5-btop",
    "nvim": "elyms-shot5-nvim",
    "host": "elyms-shot5-host",
}


def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, **kw)


def hypr(dispatch):
    return sh(["hyprctl", "dispatch", dispatch])


def lua(code):
    return sh(["hyprctl", "eval", code])


def clients():
    return json.loads(sh(["hyprctl", "clients", "-j"]).stdout)


def active_ws():
    return json.loads(sh(["hyprctl", "activeworkspace", "-j"]).stdout)["id"]


def wait_window(cls, timeout=12.0):
    end = time.time() + timeout
    while time.time() < end:
        for c in clients():
            if c.get("class") == cls:
                return c
        time.sleep(0.05)
    raise RuntimeError("window did not appear: " + cls)


def close(cls):
    for c in clients():
        if c.get("class") == cls:
            hypr('hl.dsp.window.close({ window = "address:%s" })' % c["address"])


def foot(cls, title, w, h, font_px, cmd):
    args = [
        "foot", "-c", "/dev/null", "-a", cls, "-T", title,
        "-f", FONT % font_px, "-w", "%dx%d" % (w, h),
        "-o", "colors-dark.background=1E1E2E",
        "-o", "colors-dark.foreground=FAF6F8",
        "-o", "colors-dark.regular0=45475A",
        "-o", "colors-dark.regular1=FF5C77",
        "-o", "colors-dark.regular2=AFFF96",
        "-o", "colors-dark.regular3=A1E574",
        "-o", "colors-dark.regular4=6488F0",
        "-o", "colors-dark.regular5=ED91FB",
        "-o", "colors-dark.regular6=00F9E7",
        "-o", "colors-dark.regular7=FAF6F8",
        "-o", "colors-dark.alpha=0.92",
        "-o", "colors-dark.blur=yes",
        "-e",
    ] + cmd
    return subprocess.Popen(args, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True)


def monitor_x():
    mons = json.loads(sh(["hyprctl", "monitors", "-j"]).stdout)
    return next(m["x"] for m in mons if m["focused"])


def record(path, region, seconds):
    proc = subprocess.Popen(
        ["gpu-screen-recorder", "-w", "region", "-region", region,
         "-f", "30", "-c", "mp4", "-q", "high", "-cursor", "no",
         "-o", str(path)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    START.write_text(str(time.monotonic()))
    time.sleep(seconds)
    proc.send_signal(signal.SIGINT)
    try:
        proc.wait(timeout=6)
    except subprocess.TimeoutExpired:
        proc.kill()
    if not path.exists() or path.stat().st_size < 10000:
        raise RuntimeError("recording failed: " + str(path))


def capture():
    CAP.mkdir(parents=True, exist_ok=True)
    previous_ws = active_ws()
    procs = []
    mx = monitor_x()
    try:
        sh(["omarchy", "theme", "set", "elyms"])
        sh(["omarchy", "theme", "bg", "set", str(ELYMS_BG)])
        hypr("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
        time.sleep(0.8)
        lua('hl.window_rule({ name = "shot5-stage", match = { class = "%s" }, '
            'float = true, move = { 110, 92 }, size = { 900, 848 } })' % CLASSES["stage"])
        lua('hl.window_rule({ name = "shot5-btop", match = { class = "%s" }, '
            'float = true, move = { 1500, 92 }, size = { 360, 328 } })' % CLASSES["btop"])
        lua('hl.window_rule({ name = "shot5-nvim", match = { class = "%s" }, '
            'float = true, move = { 1040, 440 }, size = { 440, 300 } })' % CLASSES["nvim"])
        START.unlink(missing_ok=True)
        procs.append(foot(CLASSES["stage"], "stage://elyms", 900, 848, 6,
                          [str(VENV), str(STAGE), "--mode", "stage",
                           "--start-file", str(START)]))
        procs.append(foot(CLASSES["btop"], "btop", 360, 328, 6, ["btop"]))
        procs.append(foot(CLASSES["nvim"], "nvim", 440, 300, 8,
                          ["nvim", str(Path.home() / ".config/omarchy/themes/elyms/colors.toml")]))
        time.sleep(1.2)
        for cls in (CLASSES["stage"], CLASSES["btop"], CLASSES["nvim"]):
            wait_window(cls)
        record(CAP / "scene-real.mp4", "1920x1080+%d+0" % mx, 7.6)
        for cls in (CLASSES["stage"], CLASSES["btop"], CLASSES["nvim"]):
            close(cls)
        time.sleep(0.6)
        lua('hl.window_rule({ name = "shot5-host", match = { class = "%s" }, '
            'float = true, move = { 110, 92 }, size = { 640, 432 } })' % CLASSES["host"])
        procs.append(foot(CLASSES["host"], "cam://elyms", 640, 432, 8,
                          [str(VENV), str(STAGE), "--mode", "host",
                           "--start-file", str(START)]))
        time.sleep(2.0)
        wait_window(CLASSES["host"])
        record(CAP / "host-real.mp4", "640x432+%d+92" % (mx + 110), 8.1)
        close(CLASSES["host"])
    finally:
        for p in procs:
            try:
                import os
                os.killpg(os.getpgid(p.pid), signal.SIGTERM)
            except Exception:
                pass
        sh(["omarchy", "theme", "set", "catppuccin"])
        sh(["omarchy", "theme", "bg", "set", str(RESTORE_BG)])
        hypr("hl.dsp.focus({ workspace = %d })" % previous_ws)
        print("restored workspace/theme/background")


def extract():
    REAL.mkdir(parents=True, exist_ok=True)
    for name, ss, dur in (("scene", "0.5", "7.38"), ("host", "0.5", "7.85")):
        dst = REAL / name
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", ss, "-t", dur,
             "-i", str(CAP / (name + "-real.mp4")),
             "-vf", "fps=30", "-q:v", "2", str(dst / "%04d.jpg")], check=True)
        print(dst, len(list(dst.glob("*.jpg"))), "frames")
    # the only real pane kept by v2: the 26 px shell bar
    bar = ROOT / "work/shot5/assets/real-shell-bar.png"
    bar.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(REAL / "scene/0001.jpg"),
         "-vf", "crop=1920:26:0:0", str(bar)], check=True)
    print(bar)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", action="store_true")
    ap.add_argument("--extract", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.all or args.capture:
        capture()
    if args.all or args.extract:
        extract()


if __name__ == "__main__":
    main()
