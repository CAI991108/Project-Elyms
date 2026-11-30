#!/usr/bin/env python3
"""Shot 2 render profiles: 1080p (v0.0.1) and 1440p (v0.0.2, current).

The 1440p profile is a **4/3 uniform re-render** of the 1920x1080 design:
1920x1080 * 4/3 = 2560x1440.  Text and every panel are drawn at 2K
coordinates; nothing is upscaled from a 1080p frame.

The opening frame is a pixel copy of shot1 v0.0.2's last frame (2560x1440,
with the 33 px 1.25x bar).  The character card is anchored to that tail:
800x1350 at (56,33) in output px = 600x1012.5 at (42,24.75) in design
coords.  The rest of the scene uses the 4/3 design grid.

Usage:
    from profile import get_profile
    P = get_profile()          # SHOT2_PROFILE, default 1440p
    P.scale, P.out_w, P.out_h, P.render("silent") ...
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from paths import ROOT, SHOT1_LAST, SHOT1_LAST_2K, WORK

DEFAULT_PROFILE = "1440p"
FRAMES = 208
DURATION = 6.933333


@dataclass(frozen=True)
class Profile:
    name: str
    scale: float
    out_w: int
    out_h: int
    frames: int
    duration: float
    tag: str
    suffix: str
    render_prefix: str
    assets_dir: Path
    stills_dir: Path
    char_out: tuple[int, int]
    char_exact: tuple[int, int, int, int]
    char_start: tuple[float, float, float, float]
    old_panes: tuple[tuple[int, int, int, int], ...]
    shot1_last: Path

    def render(self, role: str) -> Path:
        return WORK / "renders" / ("%s-%s.mp4" % (self.render_prefix, role))

    def still(self, name: str) -> Path:
        return self.stills_dir / name

    @property
    def poster_prefix(self) -> str:
        return "shot2-%s" % ("poster" if self.name == "1440p" else "poster-1080p")


PROFILES = {
    "1080p": Profile(
        name="1080p",
        scale=1.0,
        out_w=1920,
        out_h=1080,
        frames=FRAMES,
        duration=DURATION,
        tag="shot2-v0.0.1",
        suffix="1080p",
        render_prefix="shot2-first-contact-1080p",
        assets_dir=ROOT / "assets/shot2",
        stills_dir=WORK / "stills",
        char_out=(614, 1037),
        char_exact=(19, 11, 633, 1048),
        char_start=(19, 11, 633, 1048),
        old_panes=(
            (649, 11, 1263, 1049),
            (1284, 11, 1899, 541),
            (1284, 551, 1899, 1049),
            (649, 1053, 1899, 1071),
        ),
        shot1_last=SHOT1_LAST,
    ),
    "1440p": Profile(
        name="1440p",
        scale=4.0 / 3.0,
        out_w=2560,
        out_h=1440,
        frames=FRAMES,
        duration=DURATION,
        tag="shot2-v0.0.2",
        suffix="1440p",
        render_prefix="shot2-first-contact-1440p",
        assets_dir=ROOT / "assets/shot2/v0.0.2-1440p",
        stills_dir=WORK / "stills-2k",
        # shot1 v0.0.2 seg2 char window: 800x1350 at (56,33).
        char_out=(800, 1350),
        char_exact=(56, 33, 856, 1383),
        char_start=(42, 25, 642, 1037),
        # shot1 v0.0.2 panes, divided by 4/3 into shot2 design coords.
        old_panes=(
            (663, 25, 1878, 520),
            (663, 531, 1263, 1026),
            (1278, 531, 1878, 1026),
            (663, 1037, 1878, 1060),
        ),
        shot1_last=SHOT1_LAST_2K,
    ),
}


def get_profile(name: str | None = None) -> Profile:
    key = name or os.environ.get("SHOT2_PROFILE") or DEFAULT_PROFILE
    if key not in PROFILES:
        raise SystemExit("unknown SHOT2_PROFILE %r (choices: %s)"
                         % (key, ", ".join(PROFILES)))
    return PROFILES[key]
