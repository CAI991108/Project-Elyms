#!/usr/bin/env python3
"""Shot 1 segment 1: 0.00-4.94 s, the 01-char-seg1 phone-dial window.

The old 1080p take rendered a keyed character bundle in a foot window.  The
2026-11-21 version replaces that pane with the final A / U3 phone animation
(640x1080, 148 frames): a silent mpv window at 65% opacity, rounded by
Hyprland, with the wallpaper showing through as glass.  The rest of the scene
is the same awake cockpit (p1/p2/p3/status), re-laid out by ``profile.py``:

* 1080p profile: 2000x1126 scene -> 1920x1080, old geometry.
* 1440p profile: 1.25x scene -> 2560x1440, term 15 / char 7.5, 1:1 crop from a
  2560x1600 eDP-2 capture.

A one-row marker window sits above the scene (outside the 1440p crop).  It
flashes white at the shared start epoch, so ffmpeg can trim the raw take to the
marker frame without relying on the character pane.

Usage:
    SHOT1_PROFILE=1440p SEG1_TAG=v0.0.2 ./seg1.py
    SHOT1_PROFILE=1440p AWAKE_NO_RECORD=1 ./seg1.py
"""

import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import run as host
import profile as prof
from paths import WORK

HERE = Path(__file__).resolve().parent
P = prof.get_profile()
VARIANT = os.environ.get("SEG1_VARIANT", "b")
TUI = HERE / ("seg1-tui-wide.py" if VARIANT == "b" else "seg1-tui-prism.py")
OUT = WORK / "renders"
TAKES = WORK / "takes"
LOGS = WORK / "logs"
DRY = WORK / "dry"
CACHE = WORK / "cache"
THUMBS = CACHE / "seg1-thumbs.bin"
THUMBS_MAKER = HERE / "seg1-make-thumbs.py"

WORKSPACE = 9
FONT_TERM = P.term_font
FONT_CHAR = P.char_font
SCENE_W, SCENE_H = P.scene_w, P.scene_h
OUT_W, OUT_H = P.out_w, P.out_h
DURATION = 4.94
FPS = 30
MONITOR = P.monitor

PHONE_CLASS = "elyms-phone"
SYNC_CLASS = "elyms-sync"
PANE_ALPHA = "0.65"
STATUS_ALPHA = "0.70"
TAG = os.environ.get("SEG1_TAG", "wide")
STILLS = (0.5, 2.0, 3.0, 4.5, 4.9)

PHONE_W, PHONE_H = P.size(640, 1080)
PHONE = WORK / ("phone-dial/u3/renders/phone-A-u3-%dx%d-30fps-silent.mp4"
                % (PHONE_W, PHONE_H))
PHONE_LEAD = float(os.environ.get("SEG1_PHONE_LEAD", "0.0"))

MARKER_X = 0
MARKER_Y = P.crop[1] + P.scene_h + 40
MARKER_COLS = 10
MARKER_ROWS = 1
MARKER_W = MARKER_COLS * P.term_cell[0]
MARKER_H = MARKER_ROWS * P.term_cell[1]

READY = ("p1", "p2", "p3", "status", "char", "sync") if VARIANT == "b" else (
    "p1", "p2", "p3", "p4", "status", "char", "sync"
)

MARKER_SCRIPT = r'''
import sys, time
path = sys.argv[1]
while True:
    try:
        epoch = float(open(path).read().strip())
        if epoch > 0:
            break
    except (OSError, ValueError):
        pass
    time.sleep(0.005)
while time.time() < epoch:
    time.sleep(0.001)
sys.stdout.write("\033[97m" + "\u2588" * 10 + "\033[0m")
sys.stdout.flush()
time.sleep(0.10)
sys.stdout.write("\033[30m" + "\u2588" * 10 + "\033[0m")
sys.stdout.flush()
time.sleep(8.0)
'''


def sh(args, **kwargs):
    return subprocess.run(args, **kwargs)


def panes(scene_x, scene_y):
    if VARIANT == "b":
        # Same anchors as the 1080p decision (20/12, 682/12, 682/552,
        # 1338/552, 682/1092); profile.geom() applies the 1.25x + offset.
        return [
            ("p1", "elyms-awake-p1", "ELYMS // PRISM", 162, 22,
             scene_x + P.geom(682, 12)[0], scene_y + P.geom(682, 12)[1]),
            ("p2", "elyms-awake-p2", "ELYMS // SELF-CHECK", 80, 22,
             scene_x + P.geom(682, 552)[0], scene_y + P.geom(682, 552)[1]),
            ("p3", "elyms-awake-p3", "ELYMS // WEIGHTS", 80, 22,
             scene_x + P.geom(1338, 552)[0], scene_y + P.geom(1338, 552)[1]),
            ("status", "elyms-awake-status", "ELYMS // STATUS", 162, 1,
             scene_x + P.geom(682, 1092)[0], scene_y + P.geom(682, 1092)[1]),
        ]
    return [
        ("p1", "elyms-awake-p1", "ELYMS // BOOT", 80, 22,
         scene_x + P.geom(20, 12)[0], scene_y + P.geom(20, 12)[1]),
        ("p2", "elyms-awake-p2", "ELYMS // DIAL", 80, 22,
         scene_x + P.geom(660, 12)[0], scene_y + P.geom(660, 12)[1]),
        ("p3", "elyms-awake-p3", "ELYMS // WEIGHTS", 80, 22,
         scene_x + P.geom(20, 552)[0], scene_y + P.geom(20, 552)[1]),
        ("p4", "elyms-awake-p4", "ELYMS // RUNTIME", 80, 22,
         scene_x + P.geom(660, 552)[0], scene_y + P.geom(660, 552)[1]),
        ("status", "elyms-awake-status", "ELYMS // STATUS", 160, 1,
         scene_x + P.geom(20, 1092)[0], scene_y + P.geom(20, 1092)[1]),
    ]


def window_rule(cls, extra="", enabled=True):
    name = "seg1-" + cls
    if enabled:
        fields = "float = true"
        if extra:
            fields += ", " + extra
        lua = (
            'hl.window_rule({ name = "%s", match = { class = "%s" }, %s }) '
            "and hl.dsp.no_op()" % (name, cls, fields)
        )
    else:
        lua = 'hl.window_rule({ name = "%s", enabled = false }) and hl.dsp.no_op()' % name
    host.dispatch(lua)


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
        "colors-dark.foreground=CDD6F4",
        "-o",
        "colors-dark.regular0=45475A",
        "-o",
        "colors-dark.regular1=F38BA8",
        "-o",
        "colors-dark.regular2=A6E3A1",
        "-o",
        "colors-dark.regular3=F9E2AF",
        "-o",
        "colors-dark.regular4=89B4FA",
        "-o",
        "colors-dark.regular5=F5C2E7",
        "-o",
        "colors-dark.regular6=94E2D5",
        "-o",
        "colors-dark.regular7=BAC2DE",
        "-o",
        "colors-dark.bright0=585B70",
        "-o",
        "colors-dark.bright1=F38BA8",
        "-o",
        "colors-dark.bright2=A6E3A1",
        "-o",
        "colors-dark.bright3=F9E2AF",
        "-o",
        "colors-dark.bright4=89B4FA",
        "-o",
        "colors-dark.bright5=F5C2E7",
        "-o",
        "colors-dark.bright6=94E2D5",
        "-o",
        "colors-dark.bright7=A6ADC8",
    ]


def launch_pane(pane, cls, title, cols, rows, x, y, start_file, ready_dir):
    log_path = LOGS / ("seg1-%s.log" % pane)
    log = open(log_path, "ab")
    alpha = STATUS_ALPHA if pane == "status" else PANE_ALPHA
    process = subprocess.Popen(
        foot_common(cls, title, cols, rows, FONT_TERM)
        + [
            "-o",
            "colors-dark.alpha=" + alpha,
            "-o",
            "colors-dark.blur=yes",
            "-e",
            "python3",
            str(TUI),
            "--pane",
            pane,
            "--variant",
            VARIANT,
            "--thumbs",
            str(THUMBS),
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
    print("opened %s at %d,%d alpha %s" % (pane, x, y, alpha))
    return process


def mpv_send(path, payload, timeout=2.0):
    deadline = time.monotonic() + timeout
    while True:
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
                conn.settimeout(0.5)
                conn.connect(str(path))
                conn.sendall((json.dumps(payload) + "\n").encode())
                data = b""
                while not data.endswith(b"\n"):
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                return json.loads(data.decode())
        except (OSError, ValueError):
            if time.monotonic() > deadline:
                raise
            time.sleep(0.02)


def unpause_phone(epoch, socket_path):
    while True:
        remaining = epoch - time.time()
        if remaining <= 0:
            break
        time.sleep(min(remaining, 0.01))
    mpv_send(socket_path, {"command": ["set_property", "pause", False]})
    print("phone unpaused at %.6f" % time.time())


def launch_phone(start_file, ready_dir, x, y, socket_path):
    log_path = LOGS / "seg1-phone.log"
    log = open(log_path, "ab")
    command = [
        "mpv",
        "--no-config",
        "--no-border",
        "--no-osc",
        "--no-audio",
        "--keep-open=yes",
        "--keep-open-pause=yes",
        "--pause=yes",
        "--focus-on=never",
        "--really-quiet",
        "--wayland-app-id=" + PHONE_CLASS,
        "--title=ELYMS // PHONE",
        "--input-ipc-server=" + str(socket_path),
        str(PHONE),
    ]
    process = subprocess.Popen(
        command,
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    log.close()
    address = host.wait_window(PHONE_CLASS)
    host.resize(address, PHONE_W, PHONE_H)
    host.move(address, x, y)
    process.address = address
    process.socket = socket_path

    deadline = time.monotonic() + 10.0
    while True:
        try:
            reply = mpv_send(socket_path, {"command": ["get_property", "duration"]})
            if reply.get("data") and float(reply["data"]) > 0:
                break
        except (OSError, ValueError):
            pass
        if time.monotonic() > deadline:
            raise RuntimeError("mpv did not report a duration")
        time.sleep(0.05)
    (ready_dir / "char").write_text("ready\n")
    print("opened phone at %d,%d %dx%d alpha %s" % (x, y, PHONE_W, PHONE_H, PANE_ALPHA))
    return process


def launch_marker(start_file, ready_dir, monitor_x, monitor_y):
    log_path = LOGS / "seg1-sync.log"
    log = open(log_path, "ab")
    process = subprocess.Popen(
        foot_common(SYNC_CLASS, "ELYMS // SYNC", MARKER_COLS, MARKER_ROWS, FONT_TERM)
        + [
            "-o",
            "colors-dark.alpha=1.0",
            "-o",
            "colors-dark.blur=no",
            "-e",
            "python3",
            "-c",
            MARKER_SCRIPT,
            str(start_file),
        ],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    log.close()
    address = host.wait_window(SYNC_CLASS)
    host.move(address, monitor_x + MARKER_X, monitor_y + MARKER_Y)
    process.address = address
    client = next(item for item in host.clients() if item["address"] == address)
    (ready_dir / "sync").write_text("ready\n")
    print("opened sync marker at %d,%d %dx%d (actual %s %s)"
          % (monitor_x + MARKER_X, monitor_y + MARKER_Y, MARKER_W, MARKER_H,
             client["at"], client["size"]))
    return process


def wait_ready(ready_dir, processes, timeout=60.0):
    deadline = time.monotonic() + timeout
    while True:
        missing = [name for name in READY if not (ready_dir / name).exists()]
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


def snapshot(scene_x, scene_y, name, monitor=False):
    path = DRY / name
    if monitor:
        args = ["grim", "-o", MONITOR, str(path)]
    else:
        args = [
            "grim",
            "-g",
            "%d,%d %dx%d" % (scene_x, scene_y, SCENE_W, SCENE_H),
            str(path),
        ]
    result = sh(args, capture_output=True, text=True)
    if result.returncode != 0:
        print("snapshot failed: %s" % result.stderr.strip())
    else:
        print("snapshot", path)


def scale_snapshots(seconds_list):
    for seconds in seconds_list:
        scene_path = DRY / ("seg1-dry-scene-%04.1f.png" % seconds)
        final_path = DRY / ("seg1-dry-final-%04.1f.png" % seconds)
        result = sh(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(scene_path),
                "-vf",
                "scale=%d:%d:flags=lanczos" % (OUT_W, OUT_H),
                str(final_path),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print("snapshot", final_path)
        else:
            print("final snapshot failed: %s" % result.stderr.strip())


def first_frame_epoch(ts_path):
    rows = [row for row in ts_path.read_text().strip().splitlines() if row.strip()]
    fields = rows[-1].split()
    return int(fields[1]) / 1_000_000.0


def wait_first_frame(ts_path, recorder, timeout=8.0):
    deadline = time.monotonic() + timeout
    while True:
        if recorder.poll() is not None:
            raise RuntimeError("recorder exited before its first frame")
        if ts_path.exists():
            try:
                if len(ts_path.read_text().strip().splitlines()) >= 2:
                    return first_frame_epoch(ts_path)
            except (OSError, ValueError):
                pass
        if time.monotonic() > deadline:
            raise RuntimeError("recorder did not write %s" % ts_path)
        time.sleep(0.02)


def record(start_file, phone_socket, scene_x, scene_y, monitor_x, monitor_y):
    TAKES.mkdir(exist_ok=True)
    raw = TAKES / ("seg1-%s-%s-raw.mp4" % (TAG, P.label))
    ts_path = raw.with_name(raw.name + ".ts")
    for path in (raw, ts_path):
        if path.exists():
            path.unlink()
    recorder = subprocess.Popen(
        [
            "gpu-screen-recorder",
            "-w",
            MONITOR,
            "-c",
            "mp4",
            "-f",
            str(FPS),
            "-fm",
            "cfr",
            "-cursor",
            "no",
            "-q",
            "ultra",
            "-write-first-frame-ts",
            "yes",
            "-o",
            str(raw),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    start_at = None
    try:
        first_rt = wait_first_frame(ts_path, recorder)
        start_at = time.time() + 0.7
        start_file.write_text("%.6f\n" % start_at)
        if phone_socket:
            unpause_phone(start_at - PHONE_LEAD, phone_socket)
        print(
            "raw first frame %.6f, start_at %.6f, planned trim offset %.3fs"
            % (first_rt, start_at, start_at - first_rt)
        )
        wait_until(start_at + DURATION + 0.55)
    finally:
        if start_at is not None:
            time.sleep(0.05)
        recorder.send_signal(signal.SIGINT)
        try:
            recorder.wait(timeout=20)
        except subprocess.TimeoutExpired:
            recorder.kill()
            recorder.wait(timeout=5)
    if start_at is None:
        raise RuntimeError("take did not start")
    offset = start_at - first_frame_epoch(ts_path)
    print("raw", raw)
    print("trim offset %.6fs" % offset)
    return raw, offset, scene_x - monitor_x, scene_y - monitor_y


def calibrate_marker(raw, approx_offset):
    """Find the sync marker's first white frame in the raw monitor capture.

    The marker is a one-row foot window at monitor-local (0,26), outside the
    1440p crop.  Its first white frame is video t=0; returning that timestamp
    makes the marker and every start-file window share one clock.
    """
    width, height = MARKER_W, MARKER_H
    result = sh(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(raw),
            "-vf",
            "crop=%d:%d:0:%d,fps=%d,scale=%d:%d,format=gray"
            % (width, height, MARKER_Y, FPS, 10, 3),
            "-f",
            "rawvideo",
            "-",
        ],
        capture_output=True,
    )
    if result.returncode != 0:
        print("marker calibration skipped:", result.stderr.decode("utf-8", "replace")[-300:])
        return approx_offset
    size = 30
    frames = [result.stdout[i:i + size] for i in range(0, len(result.stdout) - size + 1, size)]
    if not frames:
        return approx_offset
    base = min(max(int(round(approx_offset * FPS)), 0), len(frames) - 1)
    for index in range(base, len(frames)):
        mean = sum(frames[index]) / size
        if mean > 120:
            offset = index / FPS
            print("marker: first white frame %d (%.3fs), offset %+.3fs vs timestamp"
                  % (index, offset, offset - approx_offset))
            return offset
    print("marker: no white frame found, using timestamp offset")
    return approx_offset


def build_outputs(raw, offset, crop_x, crop_y):
    OUT.mkdir(exist_ok=True)
    silent = OUT / ("seg1-%s-%s-silent.mp4" % (TAG, P.label))
    preview = OUT / ("seg1-%s-%s-720p-preview.mp4" % (TAG, P.label))
    video_filter = "crop=%d:%d:%d:%d" % (SCENE_W, SCENE_H, crop_x, crop_y)
    if (OUT_W, OUT_H) != (SCENE_W, SCENE_H):
        video_filter += ",scale=%d:%d:flags=lanczos" % (OUT_W, OUT_H)
    video_filter += ",fps=%d" % FPS
    common = ["ffmpeg", "-y", "-v", "error"]
    sh(
        common
        + [
            "-ss",
            "%.6f" % offset,
            "-i",
            str(raw),
            "-t",
            "%.3f" % DURATION,
            "-vf",
            video_filter,
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
            "-an",
            "-movflags",
            "+faststart",
            str(silent),
        ],
        check=True,
    )
    sh(
        common
        + [
            "-i",
            str(silent),
            "-vf",
            "scale=1280:720:flags=lanczos",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-preset",
            "medium",
            "-pix_fmt",
            "yuv420p",
            "-an",
            "-movflags",
            "+faststart",
            str(preview),
        ],
        check=True,
    )
    for seconds in STILLS:
        sh(
            common
            + [
                "-ss",
                "%.2f" % seconds,
                "-i",
                str(silent),
                "-frames:v",
                "1",
                "-update",
                "1",
                str(OUT / ("seg1-%s-%s-still-%04.1f.png" % (TAG, P.label, seconds))),
            ],
            check=True,
        )
    print("silent", silent)
    print("preview", preview)


def probe(path):
    result = sh(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    print(path.name, json.dumps(json.loads(result.stdout), ensure_ascii=False))


def main():
    global MONITOR
    for directory in (OUT, TAKES, LOGS, DRY, CACHE):
        directory.mkdir(exist_ok=True)
    no_record = os.environ.get("AWAKE_NO_RECORD") == "1"
    if not THUMBS.exists():
        sh([sys.executable, str(THUMBS_MAKER)], check=True)
    if not PHONE.is_file():
        raise SystemExit("missing phone render: %s" % PHONE)

    temp = Path(tempfile.mkdtemp(prefix="seg1-2k-"))
    start_file = temp / "start"
    ready_dir = temp / "ready"
    ready_dir.mkdir()
    phone_socket = temp / "phone.sock"

    host.close_prefix("elyms-awake-")
    host.close_prefix("elyms-phone")
    host.close_prefix("elyms-sync")

    previous_ws = None
    result = sh(["hyprctl", "activeworkspace", "-j"], capture_output=True, text=True)
    if result.returncode == 0:
        previous_ws = json.loads(result.stdout).get("id")

    with prof.recording_scale(P) as previous_scale:
        monitor = prof.pick_monitor(P)
        MONITOR = monitor["name"]
        scene_x, scene_y, crop_x, crop_y = prof.scene_geometry(P, monitor)
        specs = panes(scene_x, scene_y)
        print("profile %s / tui %s / scale %.2f -> 1.0"
              % (P.name, TUI.name, previous_scale))
        print("monitor %s %dx%d, scene at %d,%d %dx%d, crop %d,%d"
              % (monitor["name"], monitor["width"], monitor["height"],
                 scene_x, scene_y, SCENE_W, SCENE_H, crop_x, crop_y))

        for spec in specs:
            extra = ("rounding = %d, border_size = 1" % P.status_rounding
                     if spec[0] == "status"
                     else "rounding = %d, border_size = 1" % P.rounding)
            window_rule(spec[1], extra, True)
        window_rule(
            PHONE_CLASS,
            'rounding = %d, border_size = 1, opacity = "0.65 0.65", no_focus = true'
            % P.rounding,
            True,
        )
        window_rule(
            SYNC_CLASS,
            "rounding = 0, border_size = 0, no_focus = true",
            True,
        )

        host.dispatch("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
        time.sleep(1.2)
        host.dispatch("hl.dsp.cursor.move({ x = 10, y = 10 })")

        processes = []
        take = None
        phone = None
        try:
            for spec in specs:
                processes.append(
                    launch_pane(*spec, start_file=start_file, ready_dir=ready_dir)
                )
            phone = launch_phone(
                start_file,
                ready_dir,
                scene_x + P.geom(20, 12)[0],
                scene_y + P.geom(20, 12)[1],
                phone_socket,
            )
            processes.append(phone)
            processes.append(
                launch_marker(start_file, ready_dir, monitor["x"], monitor["y"])
            )
            wait_ready(ready_dir, processes)
            print("all panes, phone and sync marker ready")
            host.dispatch("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
            time.sleep(0.4)

            if no_record:
                start_at = time.time() + 0.8
                start_file.write_text("%.6f\n" % start_at)
                unpause_phone(start_at - PHONE_LEAD, phone_socket)
                print("start_at %.6f (no record)" % start_at)
                seconds_list = (0.1, 2.2, 3.0, 3.9, 4.9)
                for seconds in seconds_list:
                    wait_until(start_at + seconds)
                    snapshot(scene_x, scene_y, "seg1-dry-scene-%04.1f.png" % seconds)
                wait_until(start_at + DURATION + 0.3)
                print("no-record run finished")
            else:
                take = record(
                    start_file, phone_socket, scene_x, scene_y,
                    monitor["x"], monitor["y"],
                )
        finally:
            host.close_prefix("elyms-awake-")
            host.close_prefix("elyms-phone")
            host.close_prefix("elyms-sync")
            for spec in specs:
                window_rule(spec[1], enabled=False)
            window_rule(PHONE_CLASS, enabled=False)
            window_rule(SYNC_CLASS, enabled=False)
            if previous_ws is not None:
                host.dispatch("hl.dsp.focus({ workspace = %d })" % previous_ws)
            print("cleaned up")

    if take is None:
        if no_record:
            scale_snapshots((0.1, 2.2, 3.0, 3.9, 4.9))
        return
    raw, offset, crop_x, crop_y = take
    offset = calibrate_marker(raw, offset)
    build_outputs(raw, offset, crop_x, crop_y)
    for name in (
        "seg1-%s-%s-silent.mp4" % (TAG, P.label),
        "seg1-%s-%s-720p-preview.mp4" % (TAG, P.label),
    ):
        probe(OUT / name)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        host.close_prefix("elyms-awake-")
        host.close_prefix("elyms-phone")
        host.close_prefix("elyms-sync")
        raise SystemExit(130)
