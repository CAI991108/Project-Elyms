#!/usr/bin/env python3
"""Path resolution shared by the Shot 1 pipeline.

Code lives here (`tools/shot1/`, tracked); every artifact lives in
`work/shot1/` (git-ignored). Nothing below hardcodes a machine-specific
absolute path: the repo root is derived from this file, and the engine binary
is read from `$ELYMSPRISM_SHOT_PLAY` when set.

See tools/README.md §约定: scripts take arguments, do not hardcode paths, and
write products to `work/`.
"""

import os
from pathlib import Path

HERE = Path(__file__).resolve().parent  # tools/shot1
ROOT = HERE.parents[1]  # repo root
WORK = ROOT / "work" / "shot1"  # artifacts (bundles/, renders/, takes/, ...)
AUDIO = ROOT / "assets" / "audio"  # BGM 定稿 (tracked)


def engine() -> Path:
    """Path to ElymsPrism's `shot_play` example, the character renderer.

    Default assumes the two repos are siblings (`~/项目/ElymsPrism`). Override
    with `ELYMSPRISM_SHOT_PLAY=/path/to/shot_play` on any other layout.
    """
    override = os.environ.get("ELYMSPRISM_SHOT_PLAY")
    if override:
        return Path(override)
    return ROOT.parent / "ElymsPrism" / "target" / "release" / "examples" / "shot_play"
