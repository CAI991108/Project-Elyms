#!/usr/bin/env python3
"""Shot 1 seg2 v3: mixed A+B FX, glass terminals, 2-column -> 3-column tiling.

Segment clock t=0 is the 4.94 s drum hit.

- Character: one glass foot window, pose-04-talk from the seg1 tail, big
  (but softened) scanline+block glitch during the move switching it to
  pose-06-talk, then a top-down linescan + block materialisation that turns
  the transparent background into the opaque original card at 7.40 s.
- Terminals: all glass (alpha 0.65, blur). fastfetch + btop open full-width
  h-split while the Omarchy menu is searched; at 2.60 s the menu closes and a
  full-height aether TUI column is inserted between them and the character.
  fetch/top shrink to the left column (80 cols) with a 60 Hz resize animation,
  like a tiling WM inserting a column.
- The aether pane (80x45) is a fake runtime/code render TUI; no Aether GUI is
  launched and Enter is never sent in the menu.

Usage:
    ./seg2.py                    # record
    AWAKE_NO_RECORD=1 ./seg2.py  # dry run
    ./seg2.py --post             # re-cut last take
"""

import json
import os
import signal
import subprocess
import threading
import sys
import tempfile
import time
from pathlib import Path

import run as host
import profile as prof
from paths import WORK, engine

P = prof.get_profile()

HERE = Path(__file__).resolve().parent
ENGINE = engine()
BUNDLE = WORK / "bundles/seg2-fx-base"
AXIS = HERE / "seg2-axis.json"
OLD_TUI = HERE / "seg2-old-tui.py"
AETHER_TUI = HERE / "seg2-aether-tui.py"
AUDIO_TUI = HERE / "seg2-audio-tui.py"
RENDER_TUI = HERE / "seg2-render-tui.py"
VOICE_TUI = HERE / "seg2-voice-tui.py"
FETCH_CFG = HERE / "seg2-fastfetch80.jsonc"
BTOP_CONF = HERE / "seg2-btop.conf"
OUT = WORK / "renders"
TAKES = WORK / "takes"
LOGS = WORK / "logs"
DRY = WORK / "dry"
DURATION = 14.51                 # choreography clock (the 4.94 s cut)
OUT_DURATION = 436 / 30          # picture master: 436 frames
FPS = 30
SCREEN_LAG = 0.09
MONITOR = P.monitor
WORKSPACE = 9
TAG = os.environ.get("SEG2_TAG", "aether-tiling")
ENTER = os.environ.get("SEG2_ENTER", "a")

FONT_TERM = P.term_font
FONT_CHAR = P.char_font
SCENE_W, SCENE_H = P.scene_w, P.scene_h
OUT_W, OUT_H = P.out_w, P.out_h
CROP_X = 0                      # set from the monitor in main()
CROP_Y = 0
SCENE_X = 0                     # scene origin on the monitor, set in main()
SCENE_Y = 0
PANE_ALPHA = "0.65"
TERM_ALPHA = "0.72"
TERM_BG = "11111B"

CHAR_LEFT = P.geom(20, 12)
CHAR_RIGHT = P.geom(1338, 12)
OLD = {
    "p1": (*P.geom(682, 12), 162, 22),
    "p2": (*P.geom(682, 552), 80, 22),
    "p3": (*P.geom(1338, 552), 80, 22),
    "status": (*P.geom(682, 1092), 162, 1),
}
# early: fetch/top full width; after insert: fetch/top 80 cols + middle aether
FETCH = (*P.geom(20, 12), 162, 20)
TOP = (*P.geom(20, 504), 162, 24)
AETHER = (*P.geom(676, 12), 80, 45)
AUDIO = (*P.geom(1338, 12), 80, 22)
RENDER = (*P.geom(1338, 552), 80, 22)
VOICE = (*P.geom(676, 12), 80, 45)
FETCH_FINAL_W = P.size(640, 0)[0]
TOP_FINAL_W = P.size(640, 0)[0]
FETCH_H = P.size(0, 480)[1]
TOP_H = P.size(0, 576)[1]

T_P3 = 0.150
T_P2 = 0.180
T_P1 = 0.210
T_CHAR = 0.300
CHAR_DUR = 0.350
T_OPEN = 0.670
T_TYPE = 1.150
T_INSERT = 2.600
INSERT_DUR = 0.220
T_REWRITE = 7.400
T_CHAR_BACK = 7.900
T_OLD_EXIT = 7.950
T_VOICE = 8.350
T_AUDIO = 8.450
T_RENDER = 8.550

FETCH_COLORS = (
    ("--color-keys", "#89B4FA"),
    ("--color-title", "#CBA6F7"),
    ("--color-output", "#CDD6F4"),
    ("--color-separator", "#585B70"),
    ("--logo-color-1", "#89B4FA"),
    ("--logo-color-2", "#74C7EC"),
    ("--logo-color-3", "#94E2D5"),
    ("--logo-color-4", "#CBA6F7"),
    ("--logo-color-5", "#F5C2E7"),
    ("--percent-color-green", "#A6E3A1"),
    ("--percent-color-yellow", "#F9E2AF"),
    ("--percent-color-red", "#F38BA8"),
)


def rule(cls, rounding=P.rounding, border=1, move=None):
    fields = "float = true, rounding = %d, border_size = %d" % (rounding, border)
    if move is not None:
        fields += ", move = { %d, %d }" % move
    host.dispatch(
        'hl.window_rule({ name = "seg2-%s", match = { class = "%s" }, %s }) '
        "and hl.dsp.no_op()" % (cls, cls, fields)
    )


def unrule(cls):
    host.dispatch(
        'hl.window_rule({ name = "seg2-%s", enabled = false }) and hl.dsp.no_op()'
        % cls
    )


def foot_common(cls, title, cols, rows, font):
    return [
        "foot", "-c", "/dev/null", "-a", cls, "-T", title, "-f", font,
        "-W", "%dx%d" % (cols, rows),
        "-o", "colors-dark.background=1E1E2E",
        "-o", "colors-dark.foreground=CDD6F4",
        "-o", "colors-dark.regular0=45475A",
        "-o", "colors-dark.regular1=F38BA8",
        "-o", "colors-dark.regular2=A6E3A1",
        "-o", "colors-dark.regular3=F9E2AF",
        "-o", "colors-dark.regular4=89B4FA",
        "-o", "colors-dark.regular5=F5C2E7",
        "-o", "colors-dark.regular6=94E2D5",
        "-o", "colors-dark.regular7=BAC2DE",
        "-o", "colors-dark.bright0=585B70",
        "-o", "colors-dark.bright1=F38BA8",
        "-o", "colors-dark.bright2=A6E3A1",
        "-o", "colors-dark.bright3=F9E2AF",
        "-o", "colors-dark.bright4=89B4FA",
        "-o", "colors-dark.bright5=F5C2E7",
        "-o", "colors-dark.bright6=94E2D5",
        "-o", "colors-dark.bright7=A6ADC8",
    ]


def open_foot(cls, title, cols, rows, font, alpha, blur, command, extra=None):
    options = [
        "-o", "colors-dark.alpha=" + alpha,
        "-o", "colors-dark.blur=" + ("yes" if blur else "no"),
    ]
    if extra:
        options += extra
    log = open(LOGS / ("seg2-%s.log" % cls), "ab")
    process = subprocess.Popen(
        foot_common(cls, title, cols, rows, font) + options + ["-e", *command],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    log.close()
    return process


def launch_old_pane(name, start_file, ready_dir):
    x, y, cols, rows = OLD[name]
    cls = "seg2-old-" + name
    rule(cls, rounding=P.status_rounding if name == "status" else P.rounding, border=1,
         move=(SCENE_X + x, SCENE_Y + y))
    alpha = "0.70" if name == "status" else PANE_ALPHA
    process = open_foot(
        cls, "ELYMS // " + name.upper(), cols, rows, FONT_TERM, alpha, True,
        ["python3", str(OLD_TUI), "--pane", name,
         "--start-file", str(start_file), "--ready", str(ready_dir / cls),
         "--base", "4.88", "--hold", "2.6"],
    )
    address = host.wait_window(cls)
    print("old %-6s at %d,%d" % (name, x, y))
    return process, address


def launch_char(start_file, ready_dir):
    cls = "seg2-char"
    x, y = CHAR_LEFT
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    process = open_foot(
        cls, "ELYMS // CHAR", 160, 90, FONT_CHAR, PANE_ALPHA, True,
        [str(ENGINE), "--bundle", str(BUNDLE), "--timeline", str(AXIS),
         "--track", "char", "--wait-for", str(start_file),
         "--ready", str(ready_dir / cls), "--hold-ms", "1400"],
        extra=["-o", "colors-dark.alpha-mode=default"],
    )
    address = host.wait_window(cls)
    print("char at %d,%d bundle %s" % (x, y, BUNDLE.name))
    return process, address


def fetch_command():
    flags = " ".join('%s "%s"' % (flag, value) for flag, value in FETCH_COLORS)
    return ["sh", "-c",
            'env -u NO_COLOR fastfetch --pipe false -l Omarchy --logo-padding 0 --logo-padding-right 1 --config "%s" %s; sleep 600'
            % (FETCH_CFG, flags)]


def launch_fetch():
    x, y, cols, rows = FETCH
    cls = "seg2-fetch"
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    return open_foot(
        cls, "ELYMS // FASTFETCH", cols, rows, FONT_TERM, TERM_ALPHA, True,
        fetch_command(), extra=["-o", "colors-dark.background=" + TERM_BG],
    )


def launch_top():
    x, y, cols, rows = TOP
    cls = "seg2-top"
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    return open_foot(
        cls, "ELYMS // TOP", cols, rows, FONT_TERM, TERM_ALPHA, True,
        ["btop", "--config", str(BTOP_CONF), "--themes-dir", str(HERE)],
        extra=["-o", "colors-dark.background=" + TERM_BG],
    )


def launch_aether(start_at):
    x, y, cols, rows = AETHER
    cls = "seg2-aether"
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    process = open_foot(
        cls, "ELYMS // AETHER", cols, rows, FONT_TERM, TERM_ALPHA, True,
        ["python3", str(AETHER_TUI), "--start-at", "%.6f" % start_at],
        extra=["-o", "colors-dark.background=" + TERM_BG],
    )
    try:
        address = host.wait_window(cls, timeout=3.0)
        client = [item for item in host.clients() if item["address"] == address][0]
        print("aether at %s size %s" % (client["at"], client["size"]))
    except RuntimeError as error:
        print("aether window missing: %s" % error)
    return process


def launch_audio(start_at, cols=80, rows=22):
    x, y = AUDIO[0], AUDIO[1]
    cls = "seg2-audio"
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    return open_foot(
        cls, "ELYMS // AUDIO", cols, rows, FONT_TERM, TERM_ALPHA, True,
        ["python3", str(AUDIO_TUI), "--start-at", "%.6f" % start_at],
        extra=["-o", "colors-dark.background=" + TERM_BG],
    )


def launch_render(start_at):
    x, y, cols, rows = RENDER
    cls = "seg2-render"
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    return open_foot(
        cls, "ELYMS // RENDER", cols, rows, FONT_TERM, TERM_ALPHA, True,
        ["python3", str(RENDER_TUI), "--start-at", "%.6f" % start_at],
        extra=["-o", "colors-dark.background=" + TERM_BG],
    )


def launch_voice(start_at, cols=80, rows=45, x=None, y=None):
    if x is None:
        x = VOICE[0]
    if y is None:
        y = VOICE[1]
    cls = "seg2-voice"
    rule(cls, rounding=P.rounding, border=1, move=(SCENE_X + x, SCENE_Y + y))
    return open_foot(
        cls, "ELYMS // VOICE", cols, rows, FONT_TERM, TERM_ALPHA, True,
        ["python3", str(VOICE_TUI), "--start-at", "%.6f" % start_at],
        extra=["-o", "colors-dark.background=" + TERM_BG],
    )


def send_batch(moves, resizes):
    commands = []
    for address, width, height, gx, gy in resizes:
        commands.append(
            'dispatch hl.dsp.window.resize({ window = "address:%s", x = %d, y = %d })'
            % (address, width, height)
        )
    for address, width, height, gx, gy in resizes:
        commands.append(
            'dispatch hl.dsp.window.move({ window = "address:%s", x = %d, y = %d })'
            % (address, gx, gy)
        )
    for address, x, y in moves:
        commands.append(
            'dispatch hl.dsp.window.move({ window = "address:%s", x = %d, y = %d })'
            % (address, x, y)
        )
    host.sh(["hyprctl", "--batch", ";".join(commands)])


class Slide:
    def __init__(self, address, start, end, t0, t1):
        self.address = address
        self.start = start
        self.end = end
        self.t0 = t0
        self.t1 = t1
        self.last = start

    def at(self, t):
        if t <= self.t0:
            return self.start
        if t >= self.t1:
            return self.end
        u = (t - self.t0) / (self.t1 - self.t0)
        e = u * u * (3.0 - 2.0 * u)
        return (
            int(round(self.start[0] + (self.end[0] - self.start[0]) * e)),
            int(round(self.start[1] + (self.end[1] - self.start[1]) * e)),
        )


class Resize:
    def __init__(self, address, start_w, end_w, height, left, top, t0, t1):
        self.address = address
        self.start_w = start_w
        self.end_w = end_w
        self.height = height
        self.left = left
        self.top = top
        self.t0 = t0
        self.t1 = t1
        self.last = start_w

    def at(self, t):
        if t <= self.t0:
            return self.start_w
        if t >= self.t1:
            return self.end_w
        u = (t - self.t0) / (self.t1 - self.t0)
        e = u * u * (3.0 - 2.0 * u)
        return int(round(self.start_w + (self.end_w - self.start_w) * e))


def wait_until(epoch):
    while True:
        remaining = epoch - time.time()
        if remaining <= 0:
            return
        time.sleep(min(remaining, 0.005))


def open_menu():
    subprocess.Popen(["omarchy-menu", "toggle", "root"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("menu open")


def type_aether():
    subprocess.run(["fcitx5-remote", "-c"], capture_output=True)
    time.sleep(0.18)
    subprocess.run(["fcitx5-remote", "-c"], capture_output=True)
    time.sleep(0.05)
    result = subprocess.run(["wtype", "-d", "110", "aether"],
                            capture_output=True, text=True)
    print("typed aether rc %d" % result.returncode)


def close_menu():
    subprocess.run(["omarchy-menu", "close"], capture_output=True)
    print("menu close")


def capture_scene(scene_x, scene_y, index, t):
    path = DRY / ("seg2-%s-dry-%02d.png" % (TAG, index))
    result = subprocess.run(
        ["grim", "-g", "%d,%d %dx%d" % (scene_x, scene_y, SCENE_W, SCENE_H), str(path)],
        capture_output=True, text=True,
    )
    print("dry t=%.2f -> %s%s" % (t, path.name, "" if result.returncode == 0 else " FAILED"))


def choreography(start_at, addrs, scene_x, scene_y, dry=False):
    anims = []
    resizes = []
    pending = {}
    next_batch = 0.0
    shots = [0.10, 0.50, 1.60, 2.70, 3.20, 4.50, 7.10, 7.50,
             7.88, 8.02, 8.16, 8.30, 8.38, 8.48, 8.60, 9.50,
             10.50, 11.00, 12.00, 13.90] if dry else []
    if shots:
        def capture_worker():
            for index, seconds in enumerate(shots):
                wait_until(start_at + seconds)
                capture_scene(scene_x, scene_y, index, seconds)
        threading.Thread(target=capture_worker, daemon=True).start()

    def start_slide(name, t, end, duration):
        x, y = OLD[name][0], OLD[name][1]
        anims.append(Slide(addrs[name], (x, y), end, t, t + duration))

    def start_old_exit(t):
        for cls, (x, y) in (("seg2-fetch", (FETCH[0], FETCH[1])),
                            ("seg2-top", (TOP[0], TOP[1])),
                            ("seg2-aether", (AETHER[0], AETHER[1]))):
            address = host.wait_window(cls, timeout=3.0)
            anims.append(Slide(address, (x, y), (P.geom(-700, 0)[0], y), t, t + 0.30))
        print("voice: old terminals slide out behind the character")

    pass

    def insert(t):
        close_menu()
        fetch_addr = host.wait_window("seg2-fetch", timeout=3.0)
        top_addr = host.wait_window("seg2-top", timeout=3.0)
        resizes.append(Resize(fetch_addr, FETCH[2] * P.term_cell[0], FETCH_FINAL_W, FETCH_H,
                              scene_x + FETCH[0], scene_y + FETCH[1], t, t + INSERT_DUR))
        resizes.append(Resize(top_addr, TOP[2] * P.term_cell[0], TOP_FINAL_W, TOP_H,
                              scene_x + TOP[0], scene_y + TOP[1], t, t + INSERT_DUR))
        print("shrink fetch/top for the aether column")

    actions = [
        (T_P3, lambda t: start_slide("p3", t, P.geom(2100, 552), 0.22)),
        (T_P2, lambda t: start_slide("p2", t, P.geom(2100, 552), 0.22)),
        (T_P1, lambda t: start_slide("p1", t, P.geom(2100, 12), 0.24)),
        (T_P1, lambda t: start_slide("status", t, P.geom(2100, 1092), 0.24)),
        (T_CHAR, lambda t: anims.append(
            Slide(addrs["char"], CHAR_LEFT, CHAR_RIGHT, t, t + CHAR_DUR))),
        (T_OPEN, lambda t: launch_fetch()),
        (T_OPEN, lambda t: launch_top()),
        (T_OPEN, lambda t: open_menu()),
        (T_TYPE, lambda t: type_aether()),
        (T_INSERT, lambda t: insert(t)),
        (T_INSERT + INSERT_DUR, lambda t: launch_aether(start_at)),
        (7.880, lambda t: host.sh(["hyprctl", "dispatch", "focuswindow",
                                   "address:" + addrs["char"]])),
        (T_CHAR_BACK, lambda t: anims.append(
            Slide(addrs["char"], CHAR_RIGHT, CHAR_LEFT, t, t + 0.40))),
        (T_OLD_EXIT, lambda t: start_old_exit(t)),
        (T_VOICE, lambda t: launch_voice(start_at)),
        (T_AUDIO, lambda t: launch_audio(start_at)),
        (T_RENDER, lambda t: launch_render(start_at)),
    ]

    end = start_at + DURATION + 0.55
    while True:
        now = time.time()
        t = now - start_at
        if t > DURATION + 0.5:
            break
        while actions and t >= actions[0][0]:
            scheduled, action = actions.pop(0)
            late = t - scheduled
            if late > 0.08:
                print("WARNING action %.3f fired %.3fs late" % (scheduled, late))
                if not dry and scheduled <= T_P3 + 1e-6:
                    raise RuntimeError("choreography started %.3fs late; retake" % late)
            action(t)
        for anim in anims:
            position = anim.at(t)
            if position != anim.last:
                anim.last = position
                pending[anim.address] = (scene_x + position[0], scene_y + position[1])
        resize_items = []
        for anim in resizes:
            width = anim.at(t)
            if width != anim.last:
                anim.last = width
                resize_items.append((anim.address, width, anim.height,
                                     anim.left, anim.top))
        if (pending or resize_items) and now >= next_batch:
            send_batch([(address, position[0], position[1])
                        for address, position in pending.items()], resize_items)
            pending.clear()
            next_batch = now + 1.0 / 60.0
        time.sleep(0.004)
    print("choreography finished at t=%.2f" % (time.time() - start_at))


def wait_first_frame(ts_path, recorder, timeout=10.0):
    deadline = time.monotonic() + timeout
    while True:
        if recorder.poll() is not None:
            raise RuntimeError("recorder exited before its first frame")
        if ts_path.exists():
            rows = [row for row in ts_path.read_text().strip().splitlines() if row.strip()]
            if len(rows) >= 2:
                return int(rows[-1].split()[1]) / 1_000_000.0
        if time.monotonic() > deadline:
            raise RuntimeError("recorder did not write %s" % ts_path)
        time.sleep(0.02)


def record(start_at_holder, addrs, scene_x, scene_y, start_file):
    raw = TAKES / ("seg2-%s-%s-raw.mp4" % (TAG, P.label))
    ts_path = raw.with_name(raw.name + ".ts")
    for path in (raw, ts_path):
        if path.exists():
            path.unlink()
    recorder = subprocess.Popen(
        ["gpu-screen-recorder", "-w", MONITOR, "-c", "mp4", "-f", str(FPS),
         "-fm", "cfr", "-cursor", "no", "-q", "ultra",
         "-write-first-frame-ts", "yes", "-o", str(raw)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        first_rt = wait_first_frame(ts_path, recorder)
        start_at = time.time() + 1.2
        start_at_holder["start_at"] = start_at
        start_file.write_text("%.6f\n" % start_at)
        print("first frame %.6f  start_at %.6f  pre-roll %.3f"
              % (first_rt, start_at, start_at - first_rt))
        choreography(start_at, addrs, scene_x, scene_y, dry=False)
    finally:
        time.sleep(0.05)
        recorder.send_signal(signal.SIGINT)
        try:
            recorder.wait(timeout=20)
        except subprocess.TimeoutExpired:
            recorder.kill()
            recorder.wait(timeout=5)
    pre_roll = start_at_holder["start_at"] - first_rt
    meta = {
        "raw": str(raw), "first_frame": first_rt,
        "start_at": start_at_holder["start_at"], "pre_roll": pre_roll,
        "screen_lag": SCREEN_LAG, "duration": DURATION,
        "out_duration": OUT_DURATION, "tag": TAG, "profile": P.name,
        "crop_x": CROP_X, "crop_y": CROP_Y,
    }
    (TAKES / ("seg2-%s-%s-take.json" % (TAG, P.label))).write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return raw, pre_roll


def run_ffmpeg(args, label):
    result = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args,
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("%s failed:\n%s" % (label, result.stderr.strip()))


def probe(path):
    result = host.sh(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames",
         "-of", "json", str(path)]
    )
    print(path.name, json.dumps(json.loads(result.stdout), ensure_ascii=False))


def post(raw, pre_roll):
    OUT.mkdir(exist_ok=True)
    seek = max(0.0, pre_roll + SCREEN_LAG)
    print("trim at %.3f (pre-roll %.3f + lag %.2f)" % (seek, pre_roll, SCREEN_LAG))
    silent = OUT / ("seg2-%s-%s-silent.mp4" % (TAG, P.label))
    preview = OUT / ("seg2-%s-%s-720p-preview.mp4" % (TAG, P.label))
    first = OUT / ("seg2-%s-%s-first.png" % (TAG, P.label))
    video_filter = "setpts=PTS-STARTPTS,crop=%d:%d:%d:%d" % (
        SCENE_W, SCENE_H, CROP_X, CROP_Y)
    if (OUT_W, OUT_H) != (SCENE_W, SCENE_H):
        video_filter += ",scale=%d:%d:flags=lanczos" % (OUT_W, OUT_H)
    video_filter += ",fps=%d" % FPS
    run_ffmpeg(
        ["-ss", "%.3f" % seek, "-t", "%.4f" % OUT_DURATION, "-i", str(raw),
         "-vf", video_filter,
         "-c:v", "libx264", "-crf", "16", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart", str(silent)],
        "silent master")
    run_ffmpeg(
        ["-i", str(silent), "-vf", "scale=1280:720:flags=lanczos",
         "-c:v", "libx264", "-crf", "20", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart",
         str(preview)], "preview")
    run_ffmpeg(["-ss", "0", "-i", str(silent), "-frames:v", "1", "-update", "1",
                str(first)], "first still")
    for seconds in (0.1, 3.0, 7.5, 12.0, 14.0):
        run_ffmpeg(
            ["-ss", "%.3f" % seconds, "-i", str(silent),
             "-frames:v", "1", "-update", "1",
             str(OUT / ("seg2-%s-%s-still-%04.1f.png" % (TAG, P.label, seconds)))],
            "still %.1f" % seconds)
    beats = (0.10, 0.50, 1.60, 2.75, 4.50, 7.10, 7.50,
             8.10, 8.40, 9.50, 12.00, 13.90)
    beat_dir = Path(tempfile.mkdtemp(prefix="seg2-v3-beats-"))
    for index, seconds in enumerate(beats):
        run_ffmpeg(
            ["-ss", "%.2f" % seconds, "-i", str(silent), "-frames:v", "1",
             "-update", "1", str(beat_dir / ("beat-%02d.png" % index))],
            "beat %.1f" % seconds)
    contact = OUT / ("seg2-%s-%s-contact.png" % (TAG, P.label))
    montage = ["montage", "-background", "#1E1E2E", "-fill", "#e8ecf5",
               "-font", "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf",
               "-pointsize", "20"]
    for index, seconds in enumerate(beats):
        montage += ["-label", "seg %.2fs" % seconds,
                    str(beat_dir / ("beat-%02d.png" % index))]
    montage += ["-tile", "4x3", "-geometry", "640x360+4+4", str(contact)]
    result = subprocess.run(montage, capture_output=True, text=True)
    print("contact", contact if result.returncode == 0 else result.stderr.strip()[-200:])
    probe(silent)
    probe(preview)
    print("silent", silent)
    print("preview", preview)


def main():
    global MONITOR, SCENE_X, SCENE_Y, CROP_X, CROP_Y
    for directory in (OUT, TAKES, LOGS, DRY):
        directory.mkdir(exist_ok=True)
    if "--post" in sys.argv[1:]:
        meta = json.loads((TAKES / ("seg2-%s-%s-take.json" % (TAG, P.label))).read_text())
        CROP_X, CROP_Y = meta.get("crop_x", 0), meta.get("crop_y", 0)
        post(Path(meta["raw"]), meta["pre_roll"])
        return
    no_record = os.environ.get("AWAKE_NO_RECORD") == "1"
    print("bundle %s / profile %s" % (BUNDLE.name, P.name))

    subprocess.run(["omarchy-menu", "close"], capture_output=True)
    host.close_prefix("seg2-")
    classes = ("seg2-old-p1", "seg2-old-p2", "seg2-old-p3", "seg2-old-status",
               "seg2-char", "seg2-fetch", "seg2-top", "seg2-aether",
               "seg2-audio", "seg2-render", "seg2-voice")
    for cls in classes:
        unrule(cls)

    previous_ws = None
    result = host.sh(["hyprctl", "activeworkspace", "-j"])
    if result.returncode == 0:
        previous_ws = json.loads(result.stdout).get("id")

    raw = None
    pre_roll = None
    with prof.recording_scale(P) as previous_scale:
        monitor = prof.pick_monitor(P)
        MONITOR = monitor["name"]
        scene_x, scene_y, CROP_X, CROP_Y = prof.scene_geometry(P, monitor)
        SCENE_X, SCENE_Y = scene_x, scene_y
        print("scale %.2f -> 1.0; monitor %s %dx%d; scene %dx%d at %d,%d; crop %d,%d"
              % (previous_scale, monitor["name"], monitor["width"],
                 monitor["height"], SCENE_W, SCENE_H, scene_x, scene_y,
                 CROP_X, CROP_Y))

        host.dispatch("hl.dsp.focus({ workspace = %d })" % WORKSPACE)
        time.sleep(1.2)
        host.dispatch("hl.dsp.cursor.move({ x = 10, y = 10 })")

        temp = Path(tempfile.mkdtemp(prefix="seg2-v3-"))
        start_file = temp / "start"
        ready_dir = temp / "ready"
        ready_dir.mkdir()
        processes = []
        addrs = {}
        start_at_holder = {}
        try:
            for name in ("p1", "p2", "p3", "status"):
                process, address = launch_old_pane(name, start_file, ready_dir)
                processes.append(process)
                addrs[name] = address
            process, address = launch_char(start_file, ready_dir)
            processes.append(process)
            addrs["char"] = address

            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                missing = [name for name in ("seg2-old-p1", "seg2-old-p2", "seg2-old-p3",
                                             "seg2-old-status", "seg2-char")
                           if not (ready_dir / name).exists()]
                if not missing:
                    break
                failed = [p.pid for p in processes if p.poll() is not None]
                if failed:
                    raise RuntimeError("process exited before ready: %s" % failed)
                time.sleep(0.1)
            else:
                raise RuntimeError("not ready: %s" % ", ".join(missing))
            print("tail windows ready")

            if no_record:
                start_at = time.time() + 0.8
                start_at_holder["start_at"] = start_at
                start_file.write_text("%.6f\n" % start_at)
                print("dry start_at %.6f" % start_at)
                choreography(start_at, addrs, scene_x, scene_y, dry=True)
                wait = start_at + DURATION + 0.4 - time.time()
                if wait > 0:
                    time.sleep(wait)
            else:
                raw, pre_roll = record(start_at_holder, addrs, scene_x, scene_y, start_file)
        finally:
            subprocess.run(["omarchy-menu", "close"], capture_output=True)
            host.close_prefix("seg2-")
            for cls in classes:
                unrule(cls)
            subprocess.run(["fcitx5-remote", "-c"], capture_output=True)
            if previous_ws is not None:
                host.dispatch("hl.dsp.focus({ workspace = %d })" % previous_ws)
            print("cleaned up")

    if no_record:
        return
    post(raw, pre_roll)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        subprocess.run(["omarchy-menu", "close"], capture_output=True)
        host.close_prefix("seg2-")
        raise SystemExit(130)
