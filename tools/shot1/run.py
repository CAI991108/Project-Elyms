#!/usr/bin/env python3
"""Shot 1 v0: multi-window, shared-timeline take.

Each character window runs `shot_play` on its own track of one timeline.
Players load first, write a ready file, then wait for the host to publish one
shared start epoch. The host records DP-1 at 30 fps and trims the pre-roll.

Usage:
    ./run.py              # full take + recording
    SHOT1_NO_RECORD=1 ./run.py   # launch and play, no recorder
"""

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from paths import ROOT, WORK, engine

HERE = Path(__file__).resolve().parent
ENGINE = engine()
BUNDLE = Path(os.environ.get(
    "SHOT1_BUNDLE", str(ROOT / "assets/bundles/shot0-2026-11-13")
))
ALPHA = os.environ.get("SHOT1_ALPHA") == "1"
SCENE = HERE / "legacy/scene.json"
AXIS = HERE / "legacy/axis.json"
OUT_DIR = WORK / "renders"
WORKSPACE = 9
FONT_CHAR = "JetBrainsMono Nerd Font:size=4.5"
FONT_TERM = "JetBrainsMono Nerd Font:size=12"
MONITOR = "DP-1"
SCREEN_W = 3440
SCREEN_H = 1440


def sh(args):
    return subprocess.run(args, capture_output=True, text=True)


def clients():
    result = sh(["hyprctl", "clients", "-j"])
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)


def dispatch(lua):
    result = sh(["hyprctl", "dispatch", lua])
    if result.returncode != 0:
        print("dispatch warning:", result.stderr.strip())
    return result


def wait_window(cls, timeout=20.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for client in clients():
            if client.get("class") == cls:
                return client["address"]
        time.sleep(0.05)
    raise RuntimeError("window did not appear: " + cls)


def close_prefix(prefix):
    for client in clients():
        if (client.get("class") or "").startswith(prefix):
            dispatch('hl.dsp.window.close({ window = "address:%s" })' % client["address"])


def rule(cls, enabled=True):
    if enabled:
        lua = (
            'hl.window_rule({ name = "shot1-%s", match = { class = "%s" }, '
            "float = true }) and hl.dsp.no_op()" % (cls, cls)
        )
    else:
        lua = (
            'hl.window_rule({ name = "shot1-%s", enabled = false }) '
            "and hl.dsp.no_op()" % cls
        )
    dispatch(lua)


def move(address, x, y):
    dispatch(
        'hl.dsp.window.move({ window = "address:%s", x = %d, y = %d })'
        % (address, int(x), int(y))
    )


def resize(address, width, height):
    dispatch(
        'hl.dsp.window.resize({ window = "address:%s", x = %d, y = %d })'
        % (address, int(width), int(height))
    )


def focus(address):
    dispatch('hl.dsp.focus({ window = "address:%s" })' % address)


def bring_to_top():
    dispatch("hl.dsp.window.bring_to_top()")


def animate(spec, tx, ty):
    address = spec["addr"]
    sx, sy = spec["x"], spec["y"]
    steps = 14
    delay = 0.025
    focus(address)
    bring_to_top()
    for index in range(1, steps + 1):
        fraction = index / steps
        eased = fraction * fraction * (3.0 - 2.0 * fraction)
        x = round(sx + (tx - sx) * eased)
        y = round(sy + (ty - sy) * eased)
        x = max(0, min(x, SCREEN_W - spec["pixel_width"]))
        y = max(26, min(y, SCREEN_H - spec["pixel_height"]))
        move(address, x, y)
        time.sleep(delay)
    tx = max(0, min(tx, SCREEN_W - spec["pixel_width"]))
    ty = max(26, min(ty, SCREEN_H - spec["pixel_height"]))
    move(address, tx, ty)
    spec["x"], spec["y"] = tx, ty


def wait_until(epoch):
    while True:
        remaining = epoch - time.time()
        if remaining <= 0:
            return
        time.sleep(min(remaining, 0.01))


def build_axis(scene):
    fps = scene["fps"]
    ticks = round(scene["duration"] * fps)
    tracks = []
    for spec in scene["cast"]:
        cursor = 0
        segments = []
        for segment in spec["segments"]:
            t0 = round(segment["from"] * fps)
            t1 = round(segment["to"] * fps)
            if t0 != cursor:
                raise RuntimeError(
                    "%s: segment starts at %d, expected %d" % (spec["track"], t0, cursor)
                )
            if t1 <= t0:
                raise RuntimeError("%s: empty segment" % spec["track"])
            segments.append(
                {
                    "unit": segment["unit"],
                    "start": segment["start"],
                    "end": segment["end"],
                    "t0": t0,
                    "t1": t1,
                    "fill": segment["fill"],
                }
            )
            cursor = t1
        if cursor != ticks:
            raise RuntimeError(
                "%s: track ends at %d, timeline has %d ticks"
                % (spec["track"], cursor, ticks)
            )
        tracks.append({"name": spec["track"], "segments": segments})

    axis = {"version": 1, "fps": fps, "ticks": ticks, "tracks": tracks}
    AXIS.write_text(json.dumps(axis, indent=2) + "\n")
    return ticks


def alpha_options():
    if not ALPHA:
        return ["-o", "colors-dark.alpha=1.0", "-o", "colors-dark.blur=no"]
    return [
        "-o",
        "colors-dark.alpha=0.65",
        "-o",
        "colors-dark.blur=yes",
        "-o",
        "colors-dark.alpha-mode=matching",
        "-o",
        "colors-light.alpha-mode=matching",
    ]


def launch_char(spec, start_file, ready_dir):
    cls = spec["class"]
    command = [
        str(ENGINE),
        "--bundle",
        str(BUNDLE),
        "--timeline",
        str(AXIS),
        "--track",
        spec["track"],
        "--wait-for",
        str(start_file),
        "--ready",
        str(ready_dir / spec["track"]),
        "--hold-ms",
        "1200",
    ]
    log_path = OUT_DIR / (spec["track"] + ".log")
    log = open(log_path, "ab")
    process = subprocess.Popen(
        [
            "foot",
            "-c",
            "/dev/null",
            "-a",
            cls,
            "-T",
            spec["title"],
            "-f",
            FONT_CHAR,
            "-W",
            "%dx%d" % (spec["cols"], spec["rows"]),
            "-o",
            "colors-dark.background=1E1E2E",
            "-o",
            "colors-dark.foreground=FFFFFF",
            *alpha_options(),
            "-e",
            *command,
        ],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    log.close()
    spec["addr"] = wait_window(cls)
    spec["proc"] = process
    move(spec["addr"], spec["x"], spec["y"])
    print("opened %s at %d,%d" % (spec["track"], spec["x"], spec["y"]))


def launch_term(spec):
    process = subprocess.Popen(
        [
            "foot",
            "-c",
            "/dev/null",
            "-a",
            spec["class"],
            "-T",
            spec["title"],
            "-f",
            FONT_TERM,
            "-W",
            "%dx%d" % (spec["cols"], spec["rows"]),
            "-o",
            "colors-dark.background=1E1E2E",
            "-o",
            "colors-dark.foreground=FFFFFF",
            "-o",
            "colors-dark.alpha=1.0",
            "-o",
            "colors-dark.blur=no",
            "-e",
            str(HERE / "legacy" / spec["script"]),
        ],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    spec["addr"] = wait_window(spec["class"])
    spec["proc"] = process
    move(spec["addr"], spec["x"], spec["y"])
    print("opened %s at %d,%d" % (spec["class"], spec["x"], spec["y"]))


def wait_ready(scene, ready_dir, timeout=120.0):
    deadline = time.monotonic() + timeout
    while True:
        missing = [
            spec["track"]
            for spec in scene["cast"]
            if not (ready_dir / spec["track"]).exists()
        ]
        if not missing:
            return
        failed = [
            spec["track"]
            for spec in scene["cast"]
            if spec["proc"].poll() is not None
        ]
        if failed:
            raise RuntimeError("player exited before ready: " + ", ".join(failed))
        if time.monotonic() > deadline:
            raise RuntimeError("players not ready: " + ", ".join(missing))
        time.sleep(0.1)


def record_and_cues(scene, ticks, start_file):
    out_dir = OUT_DIR
    out_dir.mkdir(exist_ok=True)
    raw = Path(os.environ.get("SHOT1_OUT", str(out_dir / "shot1-v0-raw.mp4")))
    no_record = os.environ.get("SHOT1_NO_RECORD") == "1"

    recorder = None
    record_t0 = time.time()
    if not no_record:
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

    by_track = {spec["track"]: spec for spec in scene["cast"]}
    for cue in sorted(scene["cues"], key=lambda item: item["t"]):
        wait_until(start_at + cue["t"])
        spec = by_track[cue["track"]]
        animate(spec, cue["x"], cue["y"])
        print("cue %.2f %s -> %d,%d" % (cue["t"], cue["track"], cue["x"], cue["y"]))

    wait_until(start_at + ticks / scene["fps"] + 0.8)

    if recorder is not None:
        recorder.send_signal(signal.SIGINT)
        try:
            recorder.wait(timeout=15)
        except subprocess.TimeoutExpired:
            recorder.kill()
        print("raw", raw)

        pre_roll = start_at - record_t0
        duration = ticks / scene["fps"]
        trimmed = raw.with_name(raw.stem.replace("-raw", "") + "-trim.mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                "%.3f" % pre_roll,
                "-t",
                "%.3f" % duration,
                "-i",
                str(raw),
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-preset",
                "veryfast",
                "-an",
                str(trimmed),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        preview = raw.with_name(raw.stem.replace("-raw", "") + "-1280.mp4")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(trimmed),
                "-vf",
                "scale=1280:-2",
                "-c:v",
                "libx264",
                "-crf",
                "20",
                "-preset",
                "veryfast",
                "-an",
                str(preview),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for seconds in (0.5, 5.0, 10.0, 15.0, 19.0):
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    "%.2f" % seconds,
                    "-i",
                    str(trimmed),
                    "-frames:v",
                    "1",
                    str(out_dir / ("%s-still-%04.1f.png" % (raw.stem.replace("-raw", ""), seconds))),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        print("trimmed", trimmed)
        print("preview", preview)
    else:
        print("no-record run finished")


def main():
    scene = json.loads(SCENE.read_text())
    ticks = build_axis(scene)
    OUT_DIR.mkdir(exist_ok=True)

    close_prefix("elyms-shot1-")
    for spec in scene["cast"] + scene["terminals"]:
        rule(spec["class"], False)
    for spec in scene["cast"] + scene["terminals"]:
        rule(spec["class"], True)

    previous_ws = None
    result = sh(["hyprctl", "activeworkspace", "-j"])
    if result.returncode == 0:
        previous_ws = json.loads(result.stdout).get("id")
    dispatch("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
    time.sleep(1.2)
    dispatch("hl.dsp.cursor.move({ x = 10, y = 10 })")

    temp = Path(tempfile.mkdtemp(prefix="shot1-"))
    start_file = temp / "start"
    ready_dir = temp / "ready"
    ready_dir.mkdir()

    try:
        for spec in scene["terminals"]:
            launch_term(spec)
        for spec in scene["cast"]:
            launch_char(spec, start_file, ready_dir)
        wait_ready(scene, ready_dir)
        print("all players ready; %d ticks" % ticks)
        record_and_cues(scene, ticks, start_file)
    finally:
        close_prefix("elyms-shot1-")
        for spec in scene["cast"] + scene["terminals"]:
            rule(spec["class"], False)
        if previous_ws is not None:
            dispatch("hl.dsp.focus({ workspace = %d })" % previous_ws)
        print("cleaned up")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        close_prefix("elyms-shot1-")
        raise SystemExit(130)
