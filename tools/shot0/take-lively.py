#!/usr/bin/env python3
"""Record the opaque shot0 scene with 8 character windows + term A/B.

The windows are placed in the left/top area so the bottom-right ELYMS wallpaper
stays visible. The two term windows drift a little; character windows shuffle
through the left stack. Moves are programmatic smooth steps, not mouse drags.
"""
import json
import random
import signal
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ENGINE = ROOT.parent / "ElymsPrism/target/release/examples/ansi_play"
BUNDLES = ROOT / "work/shot0/opaque-reals-chunks-2026-11-13"
TERM_A = HERE / "term-a.sh"
TERM_B = HERE / "term-b.sh"
OUT = ROOT / "work/shot0/renders/shot0-lively-raw-2026-11-13.mp4"
FONT_CHAR = "JetBrainsMono Nerd Font:size=4.5"
FONT_TERM = "JetBrainsMono Nerd Font:size=12"
WORKSPACE = 9
DURATION = 26.0


def sh(args):
    return subprocess.run(args, capture_output=True, text=True)


def clients():
    p = sh(["hyprctl", "clients", "-j"])
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    return json.loads(p.stdout)


def dispatch(lua):
    p = sh(["hyprctl", "dispatch", lua])
    if p.returncode != 0:
        print("dispatch warning:", p.stderr.strip())
    return p


def wait_window(cls, timeout=6.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for c in clients():
            if c.get("class") == cls:
                return c["address"]
        time.sleep(0.05)
    raise RuntimeError("window did not appear: " + cls)


def close_prefix(prefix):
    for c in clients():
        if (c.get("class") or "").startswith(prefix):
            dispatch('hl.dsp.window.close({ window = "address:%s" })' % c["address"])


def rule(cls, enabled=True):
    if enabled:
        lua = ('hl.window_rule({ name = "shot0-live-%s", match = { class = "%s" }, '
               'float = true, no_focus = true }) and hl.dsp.no_op()' % (cls, cls))
    else:
        lua = ('hl.window_rule({ name = "shot0-live-%s", enabled = false }) '
               'and hl.dsp.no_op()' % cls)
    dispatch(lua)


def move(addr, x, y):
    dispatch('hl.dsp.window.move({ window = "address:%s", x = %d, y = %d })'
             % (addr, int(x), int(y)))


def focus(addr):
    dispatch('hl.dsp.focus({ window = "address:%s" })' % addr)


terms = [
    {"cls": "elyms-live-term-a", "title": "shot0 term A", "script": str(TERM_A),
     "cols": 160, "rows": 26, "x": 980, "y": 26, "x0": 980, "x1": 1050, "y0": 26, "y1": 150},
    {"cls": "elyms-live-term-b", "title": "shot0 term B", "script": str(TERM_B),
     "cols": 160, "rows": 26, "x": 980, "y": 700, "x0": 980, "x1": 1050, "y0": 650, "y1": 760},
]

chars = [
    {"cls": "elyms-live-char-1", "slug": "pose-01-talk", "cols": 160, "rows": 90, "x": 20, "y": 40},
    {"cls": "elyms-live-char-2", "slug": "pose-04-talk", "cols": 160, "rows": 90, "x": 480, "y": 60},
    {"cls": "elyms-live-char-3", "slug": "pose-06-talk", "cols": 160, "rows": 90, "x": 60, "y": 240},
    {"cls": "elyms-live-char-4", "slug": "c02-pose-02-real", "cols": 160, "rows": 69, "x": 460, "y": 280},
    {"cls": "elyms-live-char-5", "slug": "c02-pose-04-real", "cols": 160, "rows": 69, "x": 20, "y": 440},
    {"cls": "elyms-live-char-6", "slug": "c02-pose-05-real", "cols": 160, "rows": 69, "x": 480, "y": 480},
    {"cls": "elyms-live-char-7", "slug": "pose-01", "cols": 160, "rows": 90, "x": 80, "y": 580},
    {"cls": "elyms-live-char-8", "slug": "pose-05-boil", "cols": 160, "rows": 90, "x": 460, "y": 600},
]

for c in chars:
    c["x0"], c["x1"] = 20, 480
    c["y0"] = 26
    c["y1"] = 1440 - c["rows"] * 9 - 20
    c["height"] = c["rows"] * 9


def launch(spec, term):
    cls = spec["cls"]
    args = [
        "foot", "-c", "/dev/null", "-a", cls, "-T", spec["title"],
        "-f", FONT_TERM if term else FONT_CHAR,
        "-W", "%dx%d" % (spec["cols"], spec["rows"]),
        "-o", "colors-dark.background=1E1E2E",
        "-o", "colors-dark.foreground=FFFFFF",
        "-o", "colors-dark.alpha=1.0",
        "-o", "colors-dark.blur=no",
        "-e",
    ]
    if term:
        args += [spec["script"]]
    else:
        args += [str(ENGINE), str(BUNDLES / spec["slug"]), "0", "600"]
    subprocess.Popen(args, start_new_session=True, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL)
    addr = wait_window(cls)
    move(addr, spec["x"], spec["y"])
    spec["addr"] = addr
    print("placed", cls, spec.get("slug", "term"), "at", spec["x"], spec["y"])


def animate(spec, tx, ty, steps=10, delay=0.035):
    addr = spec["addr"]
    sx, sy = spec["x"], spec["y"]
    focus(addr)
    for i in range(1, steps + 1):
        x = round(sx + (tx - sx) * i / steps)
        y = round(sy + (ty - sy) * i / steps)
        move(addr, x, y)
        time.sleep(delay)
    spec["x"], spec["y"] = tx, ty


def main():
    close_prefix("elyms-live-")
    for spec in terms + chars:
        rule(spec["cls"], enabled=False)
    for spec in terms + chars:
        rule(spec["cls"], enabled=True)

    previous_ws = None
    p = sh(["hyprctl", "activeworkspace", "-j"])
    if p.returncode == 0:
        previous_ws = json.loads(p.stdout).get("id")
    dispatch('hl.dsp.focus({ workspace = %d })' % WORKSPACE)
    time.sleep(1.5)

    # Characters first, then terms (the early shot0 open order; terms on top).
    for spec in chars:
        spec["title"] = "shot0 " + spec["cls"]
        launch(spec, term=False)
        time.sleep(0.2)
    for spec in terms:
        launch(spec, term=True)
        time.sleep(0.2)

    time.sleep(2.0)
    dispatch('hl.dsp.cursor.move({ x = 10, y = 10 })')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        OUT.unlink()
    rec = subprocess.Popen(
        ["gpu-screen-recorder", "-w", "DP-1", "-c", "mp4", "-f", "30",
         "-cursor", "no", "-o", str(OUT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    print("recording", OUT)

    rng = random.Random(20261113)
    start = time.monotonic()
    next_event = start + 1.5
    term_toggle = 0
    while time.monotonic() - start < DURATION:
        now = time.monotonic()
        if now >= next_event:
            if now - start < 9.0:
                spec = terms[term_toggle % 2]
                term_toggle += 1
                tx = rng.randint(spec["x0"], spec["x1"])
                ty = rng.randint(spec["y0"], spec["y1"])
            else:
                spec = rng.choice(chars)
                tx = rng.randint(spec["x0"], spec["x1"])
                ty = rng.randint(spec["y0"], spec["y1"])
            print("move", spec["cls"], "->", tx, ty)
            animate(spec, tx, ty)
            next_event = time.monotonic() + rng.uniform(1.6, 2.8)
        time.sleep(0.02)

    rec.send_signal(signal.SIGINT)
    try:
        rec.wait(timeout=10)
    except subprocess.TimeoutExpired:
        rec.kill()
    print("recording stopped")

    close_prefix("elyms-live-")
    for spec in terms + chars:
        rule(spec["cls"], enabled=False)
    if previous_ws is not None:
        dispatch('hl.dsp.focus({ workspace = %d })' % previous_ws)
    print("done", OUT)


if __name__ == "__main__":
    main()
