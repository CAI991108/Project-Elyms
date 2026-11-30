#!/usr/bin/env python3
"""Shot 1 awake v0, non-overlapping 1920x1080 grid.

Layout (all windows are adjacent, none overlap):

    640x528 p1 | 640x528 p2 | 640x1080 character
    640x528 p3 | 640x528 p4 |
    1280x24 status strip   |

The scene is 1920x1080, centred on the desktop. The character terminal is on
the right; the left is the 2x2 TUI cockpit plus a one-row status strip.
"""

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import run as host

HERE = Path(__file__).resolve().parent
ENGINE = Path("/home/zcai/项目/ElymsPrism/target/release/examples/shot_play")
BUNDLE = HERE / "bundles/shot1-char-glass-full"
AXIS = HERE / "shot1-axis-glass-full.json"
TUI = HERE / "shot1-tui.py"
OUT = HERE / "renders"
BGM = sorted(Path("/home/zcai/项目/Project-Elyms/assets/audio").glob("*.mp3"))[0]
WORKSPACE = 9
FONT_TERM = "JetBrainsMono Nerd Font:size=12"
FONT_CHAR = "JetBrainsMono Nerd Font:size=5.5"
SCENE_W = 1920
SCENE_H = 1080
DURATION = 19.45
MONITOR = "DP-1"
CHAR_CLASS = "elyms-awake-char"


def monitor_geometry():
    result = host.sh(["hyprctl", "monitors", "-j"])
    monitors = json.loads(result.stdout)
    monitor = next(item for item in monitors if item["name"] == MONITOR)
    return monitor["x"], monitor["y"], monitor["width"], monitor["height"]


def scene_geometry():
    mx, my, mw, mh = monitor_geometry()
    scene_x = mx + (mw - SCENE_W) // 2
    scene_y = my + (mh - SCENE_H) // 2
    return scene_x, scene_y, mx, my


def panes(scene_x, scene_y):
    return [
        ("p1", "elyms-awake-p1", "ELYMS // BOOT", 80, 22, scene_x, scene_y),
        ("p2", "elyms-awake-p2", "ELYMS // DIAL", 80, 22, scene_x + 640, scene_y),
        ("p3", "elyms-awake-p3", "ELYMS // WEIGHTS", 80, 22, scene_x, scene_y + 528),
        ("p4", "elyms-awake-p4", "ELYMS // RUNTIME", 80, 22, scene_x + 640, scene_y + 528),
        ("status", "elyms-awake-status", "ELYMS // STATUS", 160, 1, scene_x, scene_y + 1056),
    ]


def foot_common(cls, title, cols, rows, font):
    return [
        "foot",
        "-c",
        "/dev/null",
        "-a",
        cls,
        "-T",
        title,
        "-f",
        font,
        "-W",
        "%dx%d" % (cols, rows),
        "-o",
        "colors-dark.background=1E1E2E",
        "-o",
        "colors-dark.foreground=FFFFFF",
    ]


def launch_pane(pane, cls, title, cols, rows, x, y, start_file, ready_dir):
    log_path = OUT / (pane + ".log")
    log = open(log_path, "ab")
    process = subprocess.Popen(
        foot_common(cls, title, cols, rows, FONT_TERM)
        + [
            "-o",
            "colors-dark.alpha=0.62",
            "-o",
            "colors-dark.blur=yes",
            "-e",
            "python3",
            str(TUI),
            "--pane",
            pane,
            "--start-file",
            str(start_file),
            "--ready",
            str(ready_dir / pane),
        ],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    log.close()
    address = host.wait_window(cls)
    host.move(address, x, y)
    process.address = address
    print("opened %s at %d,%d" % (pane, x, y))
    return process


def launch_char(start_file, ready_dir, x, y):
    command = [
        str(ENGINE),
        "--bundle",
        str(BUNDLE),
        "--timeline",
        str(AXIS),
        "--track",
        "char",
        "--wait-for",
        str(start_file),
        "--ready",
        str(ready_dir / "char"),
        "--hold-ms",
        "700",
    ]
    log_path = OUT / "awake-char.log"
    log = open(log_path, "ab")
    process = subprocess.Popen(
        foot_common(CHAR_CLASS, "ELYMS // AWAKE", 160, 90, FONT_CHAR)
        + [
            "-o",
            "colors-dark.alpha=0.62",
            "-o",
            "colors-dark.blur=yes",
            "-e",
            *command,
        ],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    log.close()
    address = host.wait_window(CHAR_CLASS)
    host.move(address, x, y)
    process.address = address
    print("opened char at %d,%d" % (x, y))
    return process


def wait_ready(ready_dir, processes, timeout=60.0):
    deadline = time.monotonic() + timeout
    while True:
        missing = [
            name
            for name in ["p1", "p2", "p3", "p4", "status", "char"]
            if not (ready_dir / name).exists()
        ]
        if not missing:
            return
        failed = [path.pid for path in processes if path.poll() is not None]
        if failed:
            raise RuntimeError("process exited before ready: %s" % failed)
        if time.monotonic() > deadline:
            raise RuntimeError("not ready: %s" % ", ".join(missing))
        time.sleep(0.1)


def wait_until(epoch):
    while True:
        remaining = epoch - time.time()
        if remaining <= 0:
            return
        time.sleep(min(remaining, 0.01))


def record(start_file, crop_x, crop_y):
    OUT.mkdir(exist_ok=True)
    raw = OUT / "shot1-v3-glass-raw.mp4"
    if raw.exists():
        raw.unlink()
    recorder = subprocess.Popen(
        [
            "gpu-screen-recorder",
            "-w",
            MONITOR,
            "-c",
            "mp4",
            "-f",
            "30",
            "-cursor",
            "no",
            "-o",
            str(raw),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    record_t0 = time.time()
    time.sleep(0.6)
    start_at = time.time() + 0.8
    start_file.write_text("%.6f\n" % start_at)
    print("start_at %.6f" % start_at)
    wait_until(start_at + DURATION + 0.4)
    recorder.send_signal(signal.SIGINT)
    try:
        recorder.wait(timeout=15)
    except subprocess.TimeoutExpired:
        recorder.kill()
    print("raw", raw)

    pre_roll = max(0.0, start_at - record_t0 - 0.4)
    trim = OUT / "shot1-v3-glass-trim.mp4"
    scene = OUT / "shot1-v3-glass-scene.mp4"
    audio = OUT / "shot1-v3-glass-audio.mp4"
    preview = OUT / "shot1-v3-glass-1280.mp4"
    common = ["ffmpeg", "-y", "-v", "error"]
    subprocess.run(
        common
        + [
            "-ss",
            "%.3f" % pre_roll,
            "-t",
            "%.3f" % DURATION,
            "-i",
            str(raw),
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-preset",
            "veryfast",
            "-an",
            str(trim),
        ],
        check=False,
    )
    subprocess.run(
        common
        + [
            "-i",
            str(trim),
            "-vf",
            "crop=%d:%d:%d:%d" % (SCENE_W, SCENE_H, crop_x, crop_y),
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-preset",
            "veryfast",
            "-an",
            str(scene),
        ],
        check=False,
    )
    subprocess.run(
        common
        + [
            "-i",
            str(scene),
            "-ss",
            "0",
            "-t",
            "%.3f" % DURATION,
            "-i",
            str(BGM),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(audio),
        ],
        check=False,
    )
    subprocess.run(
        common
        + [
            "-i",
            str(audio),
            "-vf",
            "scale=1280:720",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-preset",
            "veryfast",
            "-c:a",
            "copy",
            str(preview),
        ],
        check=False,
    )
    for seconds in (0.5, 3.0, 4.9, 6.0, 8.0, 10.0, 12.0, 15.0, 17.0, 19.0):
        subprocess.run(
            common
            + [
                "-ss",
                "%.2f" % seconds,
                "-i",
                str(audio),
                "-frames:v",
                "1",
                str(OUT / ("shot1-v3-glass-still-%04.1f.png" % seconds)),
            ],
            check=False,
        )
    print("trim", trim)
    print("scene", scene)
    print("audio", audio)
    print("preview", preview)


def main():
    OUT.mkdir(exist_ok=True)
    no_record = os.environ.get("AWAKE_NO_RECORD") == "1"

    scene_x, scene_y, monitor_x, monitor_y = scene_geometry()
    specs = panes(scene_x, scene_y)
    print("scene at %d,%d on monitor %d,%d" % (scene_x, scene_y, monitor_x, monitor_y))

    host.close_prefix("elyms-awake-")
    for spec in specs:
        host.rule(spec[1], False)
    for spec in specs:
        host.rule(spec[1], True)
    host.rule(CHAR_CLASS, False)
    host.rule(CHAR_CLASS, True)

    previous_ws = None
    result = host.sh(["hyprctl", "activeworkspace", "-j"])
    if result.returncode == 0:
        previous_ws = json.loads(result.stdout).get("id")
    host.dispatch("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
    time.sleep(1.2)
    host.dispatch("hl.dsp.cursor.move({ x = 10, y = 10 })")

    temp = Path(tempfile.mkdtemp(prefix="awake-grid-"))
    start_file = temp / "start"
    ready_dir = temp / "ready"
    ready_dir.mkdir()

    processes = []
    try:
        for spec in specs:
            processes.append(
                launch_pane(*spec, start_file=start_file, ready_dir=ready_dir)
            )
        processes.append(
            launch_char(start_file, ready_dir, scene_x + 1280, scene_y)
        )
        wait_ready(ready_dir, processes)
        print("all panes and character ready")
        if no_record:
            start_at = time.time() + 0.8
            start_file.write_text("%.6f\n" % start_at)
            print("start_at %.6f" % start_at)
            wait_until(start_at + DURATION + 0.3)
            print("no-record run finished")
        else:
            record(start_file, scene_x - monitor_x, scene_y - monitor_y)
    finally:
        host.close_prefix("elyms-awake-")
        for spec in specs:
            host.rule(spec[1], False)
        host.rule(CHAR_CLASS, False)
        if previous_ws is not None:
            host.dispatch("hl.dsp.focus({ workspace = %d })" % previous_ws)
        print("cleaned up")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        host.close_prefix("elyms-awake-")
        raise SystemExit(130)
