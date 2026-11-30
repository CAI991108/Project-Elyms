#!/usr/bin/env python3
"""Shot0 random desktop scene: 8 character feet + term A/B.

Opening order: pose-01-talk, term A, term B, then the other seven characters,
one per second. Positions are jittered across the whole desktop; characters
may overlap each other, the terms, and the wallpaper. Character moves are
programmatic smooth steps and are raised above the terms.
"""
import json
import os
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
OUT = Path(os.environ.get(
    "SHOT0_OUT",
    str(ROOT / "work/shot0/renders/shot0-random-raw-2026-11-13.mp4")))
FONT_CHAR = "JetBrainsMono Nerd Font:size=4.5"
FONT_TERM = "JetBrainsMono Nerd Font:size=12"
WORKSPACE = 9
SAFE = 80

rng = random.Random(int(os.environ.get("SHOT0_SEED", "20261113")))

chars = [
    {"cls": "elyms-rand-char-1", "slug": "pose-01-talk", "cols": 160, "rows": 90},
    {"cls": "elyms-rand-char-2", "slug": "pose-04-talk", "cols": 160, "rows": 90},
    {"cls": "elyms-rand-char-3", "slug": "pose-06-talk", "cols": 160, "rows": 90},
    {"cls": "elyms-rand-char-4", "slug": "c02-pose-02-real", "cols": 160, "rows": 69},
    {"cls": "elyms-rand-char-5", "slug": "c02-pose-04-real", "cols": 160, "rows": 69},
    {"cls": "elyms-rand-char-6", "slug": "c02-pose-05-real", "cols": 160, "rows": 69},
    {"cls": "elyms-rand-char-7", "slug": "pose-01", "cols": 160, "rows": 90},
    {"cls": "elyms-rand-char-8", "slug": "pose-05-boil", "cols": 160, "rows": 90},
]

def random_pos(w, h):
    return (rng.randint(SAFE, 3440 - w - SAFE),
            rng.randint(SAFE, 1440 - h - SAFE))


# Spread the initial layout with farthest-point sampling over random candidates.
centers = []
for i, c in enumerate(chars):
    c["w"], c["h"] = 480, 810 if c["rows"] == 90 else 621
    if i == 0:
        # Keep the first character out of the static term strip on the right.
        x = rng.randint(SAFE, 900)
        y = rng.randint(SAFE, 500)
    else:
        best = None
        best_score = -1.0
        for _ in range(220):
            x, y = random_pos(c["w"], c["h"])
            cx, cy = x + c["w"] / 2, y + c["h"] / 2
            score = min((((cx - ex) ** 2 + (cy - ey) ** 2) ** 0.5)
                        for ex, ey in centers) if centers else 1e9
            if score > best_score:
                best_score = score
                best = (x, y)
        x, y = best
    c["x"], c["y"] = x, y
    centers.append((x + c["w"] / 2, y + c["h"] / 2))
    c["addr"] = None
    c["title"] = "shot0 " + c["cls"]

terms = [
    {"cls": "elyms-rand-term-a", "title": "shot0 term A", "script": str(TERM_A),
     "cols": 160, "rows": 26, "x": 1500 + rng.randint(-50, 50), "y": 60},
    {"cls": "elyms-rand-term-b", "title": "shot0 term B", "script": str(TERM_B),
     "cols": 160, "rows": 26, "x": 1500 + rng.randint(-50, 50), "y": 700},
]
for t in terms:
    t["w"], t["h"] = 1280, 624
    t["addr"] = None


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
        lua = ('hl.window_rule({ name = "shot0-rand-%s", match = { class = "%s" }, '
               'float = true }) and hl.dsp.no_op()' % (cls, cls))
    else:
        lua = ('hl.window_rule({ name = "shot0-rand-%s", enabled = false }) '
               'and hl.dsp.no_op()' % cls)
    dispatch(lua)


def move(addr, x, y):
    dispatch('hl.dsp.window.move({ window = "address:%s", x = %d, y = %d })'
             % (addr, int(x), int(y)))


def focus(addr):
    dispatch('hl.dsp.focus({ window = "address:%s" })' % addr)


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
    print("opened", cls, spec.get("slug", "term"), "at", spec["x"], spec["y"])


def animate(spec, tx, ty):
    addr = spec["addr"]
    sx, sy = spec["x"], spec["y"]
    steps = rng.randint(10, 18)
    delay = rng.uniform(0.02, 0.035)
    arc = rng.randint(-40, 40)
    focus(addr)
    dispatch("hl.dsp.window.bring_to_top()")
    for i in range(1, steps + 1):
        f = i / steps
        eased = f * f * (3.0 - 2.0 * f)
        x = round(sx + (tx - sx) * eased)
        y = round(sy + (ty - sy) * eased + arc * (4.0 * f * (1.0 - f)))
        x = max(0, min(x, 3440 - spec["w"]))
        y = max(26, min(y, 1440 - spec["h"]))
        move(addr, x, y)
        time.sleep(delay)
    tx = max(0, min(tx, 3440 - spec["w"]))
    ty = max(26, min(ty, 1440 - spec["h"]))
    move(addr, tx, ty)
    spec["x"], spec["y"] = tx, ty


def main():
    close_prefix("elyms-rand-")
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

    # First character is fully on screen before recording starts.
    launch(chars[0], term=False)
    time.sleep(10.0)

    if OUT.exists():
        OUT.unlink()
    rec = subprocess.Popen(
        ["gpu-screen-recorder", "-w", "DP-1", "-c", "mp4", "-f", "30",
         "-cursor", "no", "-o", str(OUT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    print("recording", OUT)

    # term A, term B, then the other seven characters, one per second.
    for spec in [terms[0], terms[1], chars[1], chars[2], chars[3],
                 chars[4], chars[5], chars[6], chars[7]]:
        launch(spec, term=(spec in terms))
        time.sleep(1.0)

    time.sleep(1.5)
    print("build-up complete; animating")

    # Terms stay put. Characters wander at irregular intervals; the one that
    # moves is focused and brought to the top, then stays where it lands.
    start = time.monotonic()
    end = start + 22.0
    next_move = start + rng.uniform(0.8, 1.8)
    last = None
    while time.monotonic() < end:
        now = time.monotonic()
        if now >= next_move:
            choices = [c for c in chars if c["cls"] != last] or chars
            spec = rng.choice(choices)
            last = spec["cls"]
            tx = rng.randint(SAFE, 3440 - spec["w"] - SAFE)
            ty = rng.randint(SAFE, 1440 - spec["h"] - SAFE)
            animate(spec, tx, ty)
            print("char move", spec["cls"], "->", tx, ty)
            next_move = time.monotonic() + rng.uniform(1.0, 3.0)
        time.sleep(0.02)

    rec.send_signal(signal.SIGINT)
    try:
        rec.wait(timeout=10)
    except subprocess.TimeoutExpired:
        rec.kill()
    print("recording stopped")

    close_prefix("elyms-rand-")
    for spec in terms + chars:
        rule(spec["cls"], enabled=False)
    if previous_ws is not None:
        dispatch('hl.dsp.focus({ workspace = %d })' % previous_ws)
    print("done", OUT)


if __name__ == "__main__":
    main()
