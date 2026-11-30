#!/usr/bin/env python3
"""Shot 1 recording profiles: 1080p (historical) and 1440p (2K, current).

The 1440p profile is a **uniform 1.25x** of the 1080p scene: term cells 8x24 ->
10x30, char cells 4x12 -> 5x15, so every window size is exactly 1.25x and the
TUI column counts do not change.  The scaled content (2448x1380) is centred in
the 2560x1440 canvas by adding (31.25, 15) to the scaled scene coordinates.

The monitor is put at scale 1.0 for the take (so 1 logical px = 1 physical px),
then restored.  On eDP-2 2560x1600 the scene sits at (0,80) and the recorder
captures the full monitor; ffmpeg crops 2560x1440 at (0,80), 1:1.

Usage:
    from profile import get_profile, scene_geometry, recording_scale
    P = get_profile()                 # SHOT1_PROFILE, default 1440p
    with recording_scale(P):
        ...
"""

from __future__ import annotations

import fcntl
import json
import os
import subprocess
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

TERM_FONT = "JetBrainsMono Nerd Font:size=%s"
CHAR_FONT = "JetBrainsMono Nerd Font:size=%s"
DEFAULT_PROFILE = "1440p"


@dataclass(frozen=True)
class Profile:
    name: str
    ui: float
    scene_w: int
    scene_h: int
    out_w: int
    out_h: int
    term_pt: float
    char_pt: float
    term_cell: tuple[int, int]
    char_cell: tuple[int, int]
    monitor: str
    fixed_scene: tuple[int, int] | None
    crop: tuple[int, int] | None
    offset: tuple[float, float]
    label: str
    frames: int
    duration: float

    @property
    def term_font(self) -> str:
        return TERM_FONT % self.term_pt

    @property
    def char_font(self) -> str:
        return CHAR_FONT % self.char_pt

    @property
    def rounding(self) -> int:
        return max(1, round(18 * self.ui))

    @property
    def status_rounding(self) -> int:
        return max(1, round(10 * self.ui))

    def size(self, w: float, h: float) -> tuple[int, int]:
        return round(w * self.ui), round(h * self.ui)

    def geom(self, x: float, y: float) -> tuple[int, int]:
        return round(x * self.ui + self.offset[0]), round(y * self.ui + self.offset[1])


PROFILES = {
    "1080p": Profile(
        name="1080p", ui=1.0,
        scene_w=2000, scene_h=1126, out_w=1920, out_h=1080,
        term_pt=12, char_pt=5.5,
        term_cell=(8, 24), char_cell=(4, 12),
        monitor="DP-1", fixed_scene=None, crop=None, offset=(0.0, 0.0),
        label="1080p", frames=583, duration=19.45,
    ),
    "1440p": Profile(
        name="1440p", ui=1.25,
        scene_w=2560, scene_h=1440, out_w=2560, out_h=1440,
        term_pt=15, char_pt=7.5,
        term_cell=(10, 30), char_cell=(5, 15),
        monitor="eDP-2", fixed_scene=(0, 0), crop=(0, 0), offset=(31.25, 18.0),
        label="1440p", frames=584, duration=584 / 30,
    ),
}


def get_profile(name: str | None = None) -> Profile:
    key = name or os.environ.get("SHOT1_PROFILE") or DEFAULT_PROFILE
    if key not in PROFILES:
        raise SystemExit("unknown SHOT1_PROFILE %r (choices: %s)"
                         % (key, ", ".join(PROFILES)))
    return PROFILES[key]


def sh(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True)


def monitors() -> list[dict]:
    result = sh(["hyprctl", "monitors", "-j"])
    if result.returncode != 0:
        raise RuntimeError("hyprctl monitors failed: " + result.stderr.strip())
    return json.loads(result.stdout)


def pick_monitor(p: Profile) -> dict:
    want = os.environ.get("SHOT1_MONITOR") or p.monitor
    found = monitors()
    for monitor in found:
        if monitor.get("name") == want and not monitor.get("disabled"):
            return monitor
    for monitor in found:
        if not monitor.get("disabled") and monitor.get("width", 0) > 0:
            if want:
                print("monitor %s not found, using %s" % (want, monitor.get("name")))
            return monitor
    raise RuntimeError("no active monitor found")


def scene_geometry(p: Profile, monitor: dict | None = None):
    """Return (scene_x, scene_y, crop_x, crop_y) in monitor-local pixels."""
    m = monitor or pick_monitor(p)
    if p.fixed_scene is not None:
        x = m["x"] + p.fixed_scene[0]
        y = m["y"] + p.fixed_scene[1]
        crop = p.crop or (p.fixed_scene[0], p.fixed_scene[1])
        return x, y, crop[0], crop[1]
    x = m["x"] + (m["width"] - p.scene_w) // 2
    y = m["y"] + (m["height"] - p.scene_h) // 2
    y += y % 2
    return x, y, x - m["x"], y - m["y"]


def _mode_string(monitor: dict) -> str:
    modes = monitor.get("availableModes") or []
    if not modes:
        return "preferred"
    # First mode is the preferred one; strip the "Hz" suffix Hyprland prints.
    return modes[0].removesuffix("Hz")


def ensure_scale(p: Profile, target: float) -> None:
    """Set the selected monitor to *target* scale; wait until it applied."""
    m = pick_monitor(p)
    if abs(float(m.get("scale", 1.0)) - target) < 1e-3:
        return
    mode = _mode_string(m)
    code = (
        'hl.monitor({ output = "%s", mode = "%s", position = "%dx%d", scale = %s })'
        % (m["name"], mode, m["x"], m["y"], target)
    )
    result = sh(["hyprctl", "eval", code])
    if result.returncode != 0:
        raise RuntimeError("could not set monitor scale: %s" % result.stderr.strip())
    deadline = time.monotonic() + 6.0
    while time.monotonic() < deadline:
        now = pick_monitor(p)
        if abs(float(now.get("scale", 1.0)) - target) < 1e-3:
            return
        time.sleep(0.05)
    raise RuntimeError("monitor scale did not become %s" % target)


def current_scale(p: Profile) -> float:
    return float(pick_monitor(p).get("scale", 1.0))


def _daemon_active() -> bool:
    result = sh(["systemctl", "--user", "is-active", "--quiet", "hyprmoncfgd"])
    return result.returncode == 0


def _stop_daemon() -> bool:
    """Stop Omarchy's monitor-profile daemon so it cannot undo scale 1.0."""
    if not _daemon_active():
        return False
    result = sh(["systemctl", "--user", "stop", "hyprmoncfgd"])
    if result.returncode != 0:
        raise RuntimeError("could not stop hyprmoncfgd: " + result.stderr.strip())
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline:
        if not _daemon_active():
            return True
        time.sleep(0.05)
    raise RuntimeError("hyprmoncfgd did not stop")


def _start_daemon() -> None:
    result = sh(["systemctl", "--user", "start", "hyprmoncfgd"])
    if result.returncode != 0:
        print("warning: could not restart hyprmoncfgd: " + result.stderr.strip())


@contextmanager
def recording_scale(p: Profile, target: float = 1.0):
    """Put the monitor at *target* for the take, restore the previous scale.

    Omarchy's hyprmoncfgd reconciles the monitor profile on a poll and would
    otherwise put the scale back to 1.6 mid-take.  It is stopped for the take
    and restarted afterwards, even on an exception.
    """
    stopped = _stop_daemon()
    lock_path = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "omarchy-monitor-clamshell.lock"
    lock_file = open(lock_path, "w")
    # omarchy-hyprland-monitor-watch re-applies the configured scale on the
    # monitor events that hl.monitor emits.  Its clamshell sync takes this
    # flock with -n, so holding it makes those syncs no-ops for the take.
    fcntl.flock(lock_file, fcntl.LOCK_EX)
    before = current_scale(p)
    try:
        ensure_scale(p, target)
        yield before
    finally:
        try:
            ensure_scale(p, before)
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)
            lock_file.close()
            if stopped:
                _start_daemon()
