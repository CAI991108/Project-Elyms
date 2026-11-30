#!/usr/bin/env python3
"""Shot0 lively scene v2: 8 characters + term A/B, global 4x2 layout.

Opening order: pose-01-talk, term A, term B, then the other seven characters,
one per second. Characters occupy a non-overlapping 4x2 grid; terms live on
the right. After the build-up, characters take turns sliding over the term
area and back, always raised above the terms, never over another character.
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
OUT = ROOT / "work/shot0/renders/shot0-lively2-raw-2026-11-13.mp4"
FONT_CHAR = "JetBrainsMono Nerd Font:size=3.2"
FONT_TERM = "JetBrainsMono Nerd Font:size=12"
WORKSPACE = 9
CHAR_W, CHAR_H = 320, 630
TERM_W, TERM_H = 1280, 624

SLOTS = [
    (20, 26), (340, 26), (660, 26), (980, 26),
    (20, 700), (340, 700), (660, 700), (980, 700),
]

terms = [
    {"cls": "elyms-l2-term-a", "title": "shot0 term A", "script": str(TERM_A),
     "cols": 160, "rows": 26, "x": 1320, "y": 26, "x0": 1320, "x1": 1400, "y0": 26, "y1": 130},
    {"cls": "elyms-l2-term-b", "title": "shot0 term B", "script": str(TERM_B),
     "cols": 160, "rows": 26, "x": 1320, "y": 700, "x0": 1320, "x1": 1400, "y0": 650, "y1": 760},
]

chars = [
    {"cls": "elyms-l2-char-1", "slug": "pose-01-talk", "cols": 160, "rows": 90, "slot": 0},
    {"cls": "elyms-l2-char-2", "slug": "pose-04-talk", "cols": 160, "rows": 90, "slot": 1},
    {"cls": "elyms-l2-char-3", "slug": "pose-06-talk", "cols": 160, "rows": 90, "slot": 2},
    {"cls": "elyms-l2-char-4", "slug": "c02-pose-02-real", "cols": 160, "rows": 69, "slot": 3},
    {"cls": "elyms-l2-char-5", "slug": "c02-pose-04-real", "cols": 160, "rows": 69, "slot": 4},
    {"cls": "elyms-l2-char-6", "slug": "c02-pose-05-real", "cols": 160, "rows": 69, "slot": 5},
    {"cls": "elyms-l2-char-7", "slug": "pose-01", "cols": 160, "rows": 90, "slot": 6},
    {"cls": "elyms-l2-char-8", "slug": "pose-05-boil", "cols": 160, "rows": 90, "slot": 7},
]
for c in chars:
    c["x"], c["y"] = SLOTS[c["slot"]]
    c["addr"] = None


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
        lua = ('hl.window_rule({ name = "shot0-l2-%s", match = { class = "%s" }, '
               'float = true }) and hl.dsp.no_op()' % (cls, cls))
    else:
        lua = ('hl.window_rule({ name = "shot0-l2-%s", enabled = false }) '
               'and hl.dsp.no_op()' % cls)
    dispatch(lua)


def move(addr, x, y):
    dispatch('hl.dsp.window.move({ window = "address:%s", x = %d, y = %d })'
             % (addr, int(x), int(y)))


def focus(addr):
    dispatch('hl.dsp.focus({ window = "address:%s" })' % addr)


def launch(spec, term):
    cls = spec["cls"]
    title = spec.get("title") or ("shot0 " + cls)
    args = [
        "foot", "-c", "/dev/null", "-a", cls, "-T", title,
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
    print("opened", cls, spec.get("slug", "term"), "at", spec["x"], spec["y"])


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
    rng = random.Random(20261113)
    close_prefix("elyms-l2-")
    for spec in terms + chars:
        rule(spec["cls"], enabled=False)
    for spec in terms + chars:
        rule(spec["cls"], enabled=True)

    previous_ws = None
    p = sh(["hyprctl", "activeworkspace", "-j"])
    if p.returncode == 0:
        previous_ws = json.loads(p.stdout).get("id")
    dispatch('hl.dsp.focus({ workspace = %d })' % WORKSPACE)
    time.sleep(1.2)
    dispatch('hl.dsp.cursor.move({ x = 10, y = 10 })')

    # The first character is already on screen when recording starts.
    launch(chars[0], term=False)
    time.sleep(6.0)

    if OUT.exists():
        OUT.unlink()
    rec = subprocess.Popen(
        ["gpu-screen-recorder", "-w", "DP-1", "-c", "mp4", "-f", "30",
         "-cursor", "no", "-o", str(OUT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    print("recording", OUT)

    # term A, term B, then the remaining seven characters, one per second.
    order = [terms[0], terms[1], chars[1], chars[2], chars[3],
             chars[4], chars[5], chars[6], chars[7]]
    for spec in order:
        launch(spec, term=(spec in terms))
        time.sleep(1.0)

    time.sleep(1.5)
    print("build-up complete; animating")

    # Term drift first, then four character spotlights over the term area.
    events = [
        (0.8, "term", 0),
        (3.2, "term", 1),
        (6.0, "char", None),
        (9.6, "char", None),
        (13.2, "char", None),
        (16.8, "char", None),
        (20.2, "term", 0),
    ]
    start = time.monotonic()
    used = []
    for at, kind, idx in events:
        delay = start + at - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        if kind == "term":
            spec = terms[idx]
            tx = rng.randint(spec["x0"], spec["x1"])
            ty = rng.randint(spec["y0"], spec["y1"])
            animate(spec, tx, ty)
            print("term drift", spec["cls"], "->", tx, ty)
        else:
            choices = [c for c in chars if c["cls"] not in used] or chars
            spec = rng.choice(choices)
            used.append(spec["cls"])
            if len(used) > 4:
                used.pop(0)
            sx, sy = SLOTS[spec["slot"]]
            tx = rng.randint(1700, 2150)
            ty = rng.randint(26, 500)
            animate(spec, tx, ty)
            time.sleep(1.0)
            animate(spec, sx, sy)
            print("spotlight", spec["cls"], "->", tx, ty)

    rec.send_signal(signal.SIGINT)
    try:
        rec.wait(timeout=10)
    except subprocess.TimeoutExpired:
        rec.kill()
    print("recording stopped")

    close_prefix("elyms-l2-")
    for spec in terms + chars:
        rule(spec["cls"], enabled=False)
    if previous_ws is not None:
        dispatch('hl.dsp.focus({ workspace = %d })' % previous_ws)
    print("done", OUT)


if __name__ == "__main__":
    main()
