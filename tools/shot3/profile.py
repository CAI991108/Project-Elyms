#!/usr/bin/env python3
"""Shot 3 render profiles: 1080p (v0.0.1) and 1440p (v0.0.2, current).

The 1440p profile is a **4/3 uniform re-render** of the 1920x1080 design:
1920x1080 * 4/3 = 2560x1440.  Text and every panel are drawn at 2K
coordinates; nothing is upscaled from a 1080p frame.

The opening frame is a pixel copy of shot2 v0.0.2's last frame
(2560x1440, no bar).  All shot3 design coordinates stay in the 1920x1080
grid; ``tui.Canvas(..., scale=S)`` maps them to output pixels.

Usage:
    from profile import get_profile
    P = get_profile()          # SHOT3_PROFILE, default 1440p
    P.scale, P.out_w, P.out_h, P.render("silent") ...
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from paths import SHOT2_LAST, SHOT2_LAST_2K, WORK

ROOT = WORK.parents[1]
DEFAULT_PROFILE = "1440p"
FRAMES = 457
DURATION = 15.233333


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
    base_dir: Path
    stills_dir: Path
    assets_dir: Path
    plate: Path

    def render(self, role: str) -> Path:
        return self.base_dir / ("%s-%s.mp4" % (self.render_prefix, role))

    def still(self, name: str) -> Path:
        return self.stills_dir / name

    @property
    def contact_src(self) -> Path:
        return self.stills_dir / ("shot3-contact%s.png" % (
            "" if self.name == "1440p" else "-1080p"))


PROFILES = {
    "1080p": Profile(
        name="1080p",
        scale=1.0,
        out_w=1920,
        out_h=1080,
        frames=FRAMES,
        duration=DURATION,
        tag="shot3-v0.0.1",
        suffix="1080p",
        render_prefix="shot3-v0.0.1-1080p",
        base_dir=WORK / "base/v0.0.1",
        stills_dir=WORK / "stills",
        assets_dir=ROOT / "assets/shot3",
        plate=SHOT2_LAST,
    ),
    "1440p": Profile(
        name="1440p",
        scale=4.0 / 3.0,
        out_w=2560,
        out_h=1440,
        frames=FRAMES,
        duration=DURATION,
        tag="shot3-v0.0.2",
        suffix="1440p",
        render_prefix="shot3-v0.0.2-1440p",
        base_dir=WORK / "base/v0.0.2",
        stills_dir=WORK / "stills-2k",
        assets_dir=ROOT / "assets/shot3/v0.0.2-1440p",
        plate=SHOT2_LAST_2K,
    ),
}


def get_profile(name: str | None = None) -> Profile:
    key = name or os.environ.get("SHOT3_PROFILE") or DEFAULT_PROFILE
    if key not in PROFILES:
        raise SystemExit("unknown SHOT3_PROFILE %r (choices: %s)"
                         % (key, ", ".join(PROFILES)))
    return PROFILES[key]
