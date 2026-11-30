#!/usr/bin/env python3
"""Shot 4 seg1 — three ways to make the mosaic feel panicked.

Story:

    red warning -> cursor dismisses -> the first terminal is already her face
    -> she rushes terminals / body parts over the desktop, many landing wrong
    -> glitch repairs the parts and their placement -> everything syncs
    -> the finished pose holds and talks.

cover / patch sync at 3.45 s and end at 4.70 s.  overload (the selected cut)
holds the readable wrong-placement longer and syncs at 4.20 s, ending at
5.20 s: 4.20-5.20 is the clean tail with the single SYNC 100% block.

The pink-haired girl in the wallpaper sits centre-right-high (her face is
roughly 930–1180 x 190–470).  In all three variants the first face terminal
lands on her face immediately; the variants differ in how the rest arrives.

Variants
--------
cover     first strike covers the rival, then the body flies in from the edges.
          ~1/3 spawns as a small pile in the middle.  Wrong parts are clean
          enough to read.  Moderate rotation.
overload  the click releases a burst, not a terminal.  More windows, tighter
          bursts, bigger rotations/scales, late windows even slam over her own
          face before snapping away.  The six cover windows hold on the rival
          until 3.42 s, then the rest repairs by 4.05 s and syncs at 4.20 s.
patch     every tile first lands *off its slot* showing the wrong part; from
          2.3 s on, the placements are repaired one by one into the grid.
          This is the most literal "she didn't plan the layout" version.

Run:
    work/shot2/.venv/bin/python tools/shot4/prototype_seg1.py --variant cover --stills --contact
    ... --variant cover --gif
    ... --variant cover --video
    ... --all --stills --contact --gif          # all three variants
Outputs land in work/shot4/seg1/<variant>/.
"""

import argparse
import math
import random
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_mosaic as pm  # noqa: E402
from prototype_stack import (DESIGN_H, DESIGN_W, RED_TAIL, ROOT, Stage,  # noqa: E402
                             Term, WALLPAPER, Spec, clamp, ease_out,
                             ease_out_back, font, lerp, lerp_rect, smooth)

WORK_ROOT = ROOT / "work/shot4/seg1"
DURATION = 4.70          # cover / patch: 3.45 sync + 1.25 clean tail
SYNC_T = 3.45
# overload: 4.20 sync + 1.00 clean tail; wrong-placement reads until ~3.4
OVERLOAD_SYNC = 4.20
OVERLOAD_DURATION = 5.20
FPS = 24
VARIANTS = ("cover", "overload", "patch")


def sync_for(variant):
    return OVERLOAD_SYNC if variant == "overload" else SYNC_T


def duration_for(variant):
    return OVERLOAD_DURATION if variant == "overload" else DURATION


WARN_RECT = (220, 455, 1700, 585)

# The rival's face and body on the 1920x1080 wallpaper.  The first face tile
# lands a little larger than her face so no hair or glasses peek out above it.
COVER_FACE = (850, 70, 1330, 545)
COVER_BODY = {
    "hair-l1": (500, 170, 950, 610),
    "hair-r1": (1120, 70, 1560, 510),
    "chest-c": (740, 370, 1250, 700),
    "arm-r": (940, 540, 1500, 930),
    "chest-l": (680, 390, 1100, 720),
    "hair-r2": (1130, 330, 1530, 730),
    "hair-l2": (560, 480, 980, 860),
}
COVER_NAMES = {
    "cover": ["hair-l1", "hair-r1", "chest-c", "arm-r"],
    "overload": ["hair-l1", "hair-r1", "chest-c", "arm-r", "chest-l",
                 "hair-r2"],
    "patch": ["hair-l1", "hair-r1", "chest-c", "arm-r", "hair-l2"],
}
LATE_NAMES = {
    "cover": [],
    "overload": ["hair-a1", "hair-a3"],
    "patch": ["hair-a1", "hair-a3"],
}
# late windows land over her own face, then snap up to the top edge.
LATE_RECT = {
    "hair-a1": (900, 150, 1260, 400),
    "hair-a3": (930, 210, 1290, 455),
}

WRONG_SRC = {
    "full": (0.0, 0.0, 160.0, 180.0),
    "face": (40.0, 24.0, 120.0, 112.0),
    "hair": (0.0, 0.0, 100.0, 42.0),
    "chest": (45.0, 80.0, 120.0, 150.0),
    "arm": (0.0, 105.0, 55.0, 180.0),
}

EASES = {"out": ease_out, "back": ease_out_back, "smooth": smooth}


# ---------------------------------------------------------------- keyframes


def K(t, rect, sc=1.0, rot=0.0, ease="smooth", alpha=1.0):
    """One placement key: (time, window rect, scale, rotation, ease, alpha)."""
    return (float(t), tuple(rect), float(sc), float(rot), ease, float(alpha))


def tl(birth, spawn, land_t, land, spawn_sc=1.0, spawn_rot=0.0,
       land_sc=1.0, land_rot=0.0, final=None, resolve=None, ease="back",
       hold=0.0):
    """Spawn -> (hold) -> land -> (optional) repair to the final grid slot."""
    keys = [K(birth, spawn, spawn_sc, spawn_rot, "smooth")]
    if hold > 0.0:
        keys.append(K(birth + hold, spawn, spawn_sc, spawn_rot, ease))
    else:
        keys[0] = K(birth, spawn, spawn_sc, spawn_rot, ease)
    keys.append(K(land_t, land, land_sc, land_rot, "smooth"))
    if final is not None:
        keys.append(K(resolve, land, land_sc, land_rot, "smooth"))
        keys.append(K(resolve + 0.13, final, 1.0, 0.0, "smooth"))
    return tuple(keys)


def pose_at(spec, t):
    """(rect, scale) at t, using the same interpolation as the renderer."""
    keys = getattr(spec, "keyrects", ())
    if not keys:
        return spec.rect, 1.0
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    if t >= keys[-1][0]:
        return keys[-1][1], keys[-1][2]
    for i in range(len(keys) - 1):
        t0, r0, s0, _, ez, _ = keys[i]
        t1, r1, s1, _, _, _ = keys[i + 1]
        if t0 <= t <= t1:
            p = 1.0 if t1 <= t0 else (t - t0) / (t1 - t0)
            e = EASES.get(ez, smooth)(clamp(p))
            rect = lerp_rect(r0, r1, e)
            return rect, lerp(s0, s1, e)
    return keys[-1][1], keys[-1][2]


def face_keys(face, variant):
    hold = {"cover": 2.30, "overload": 1.95, "patch": 2.05}[variant]
    return (
        K(0.96, WARN_RECT, 1.0, 0.0, "back"),
        K(1.00, COVER_FACE, 1.06, -1.5, "smooth"),
        K(1.10, COVER_FACE, 1.0, 0.0, "smooth"),
        K(hold, COVER_FACE, 1.0, 0.0, "smooth"),
        K(hold + 0.26, face.rect, 1.0, 0.0, "smooth"),
    )


def spawn_pile(spec, rng, center=(1000, 780)):
    cx = center[0] + rng.uniform(-125, 125)
    cy = center[1] + rng.uniform(-65, 65)
    sc = rng.uniform(0.45, 0.68)
    x0, y0, x1, y1 = spec.rect
    dx, dy = cx - (x0 + x1) / 2, cy - (y0 + y1) / 2
    return (x0 + dx, y0 + dy, x1 + dx, y1 + dy), sc, rng.uniform(-30, 30)


def spawn_off(spec, rng, force_side=None):
    x0, y0, x1, y1 = spec.rect
    w, h = x1 - x0, y1 - y0
    side = force_side or rng.choice(("l", "r", "t", "b"))
    pad = rng.uniform(120, 620)
    if side == "l":
        dx, dy = -(w + pad), rng.uniform(-260, 260)
    elif side == "r":
        dx, dy = (w + pad), rng.uniform(-260, 260)
    elif side == "t":
        dx, dy = rng.uniform(-360, 360), -(h + pad)
    else:
        dx, dy = rng.uniform(-360, 360), (h + pad)
    return (x0 + dx, y0 + dy, x1 + dx, y1 + dy), rng.uniform(0.55, 1.45), \
        rng.uniform(-30, 30)


def spawn_cover(spec, rng, i):
    """Small bar near the warning that erupts outward onto the rival."""
    cx = 940 + rng.uniform(-140, 140) + i * 12
    cy = 535 + rng.uniform(-35, 35)
    w = rng.uniform(200, 340)
    h = rng.uniform(110, 190)
    x0, y0 = cx - w / 2, cy - h / 2
    return (x0, y0, x0 + w, y0 + h), 1.0, rng.uniform(-6, 6)


def burst_births(n, lo, hi, clusters, rng, sigma):
    times = []
    for i in range(n):
        c = clusters[i % len(clusters)]
        times.append(clamp(rng.gauss(c, sigma), lo, hi))
    return sorted(times)


def wrong_kind(name, rng):
    if name.startswith("hair"):
        return rng.choice(("arm", "arm", "chest", "face"))
    if name.startswith("arm"):
        return rng.choice(("face", "face", "chest", "full"))
    if name.startswith("chest"):
        return rng.choice(("hair", "hair", "arm", "face"))
    return rng.choice(("face", "face", "arm", "full"))


# ------------------------------------------------------------------ specs


def build_specs(variant):
    specs = [s for s in pm.build_mosaic_specs() if s.name not in
             ("shout", "watch")]
    by = {s.name: s for s in specs}
    sync = sync_for(variant)
    rng = random.Random({"cover": 20261121, "overload": 20261122,
                         "patch": 20261123}[variant])

    for s in specs:
        s.wrong_src = None
        s.wrong_style = "glitch"
        s.resolve = 0.0
        s.keyrects = ()
        s.pose_lock_t = 0.0

    face = by["face"]
    face.birth = 0.96
    face.snap = sync
    face.alpha = 1.0
    face.z = 100
    face.wrong_src = None
    face.pose_lock_t = sync
    face.keyrects = face_keys(face, variant)

    # ---------------------------------------------------- first strike
    for i, name in enumerate(COVER_NAMES[variant]):
        s = by[name]
        if variant == "overload":
            b = 0.96 + i * 0.04
            land = 1.00 + i * 0.04
            hold = 3.42 + i * 0.02       # hold the wrong parts for the audience
        else:
            b = {"cover": 0.98, "patch": 0.98}[variant] + i * 0.04
            land = {"cover": 1.04, "patch": 1.03}[variant] + i * 0.04
            hold = {"cover": 2.32, "patch": 2.05}[variant] + i * 0.05
        spawn, sc, rot = spawn_cover(s, rng, i)
        s.birth = round(b, 3)
        s.snap = round(land, 3)
        s.resolve = round(hold, 3)
        s.pose_lock_t = round(hold, 3)
        s.z = 99
        s.keyrects = tl(b, spawn, land, COVER_BODY[name], sc, rot,
                        final=s.rect, resolve=hold)

    # ------------------------------------- windows that slam over her face
    for i, name in enumerate(LATE_NAMES[variant]):
        s = by[name]
        land = {"overload": (3.00, 3.20), "patch": (2.55, 2.72)}[variant][i]
        res = {"overload": (3.80, 3.95), "patch": (3.15, 3.28)}[variant][i]
        spawn, sc, rot = spawn_off(s, rng, "t")
        s.birth = round(land - 0.18, 3)
        s.snap = round(land, 3)
        s.resolve = round(res, 3)
        s.pose_lock_t = round(res, 3)
        s.z = 101
        s.keyrects = tl(s.birth, spawn, land, LATE_RECT[name], sc, rot,
                        final=s.rect, resolve=res)

    # ----------------------------------------------------- the rest
    used = set(COVER_NAMES[variant]) | set(LATE_NAMES[variant]) | {"face"}
    rest = [s for s in specs if s.kind == "char" and s.name not in used]
    rng.shuffle(rest)
    cfg = {
        "cover": dict(lo=1.25, hi=2.85, clusters=(1.35, 1.95, 2.45, 2.72),
                      sigma=0.07, flight=(0.28, 0.55), misplace=False,
                      pile_count=7),
        "overload": dict(lo=1.05, hi=2.90,
                         clusters=(1.15, 1.50, 1.90, 2.35, 2.75),
                         sigma=0.05, flight=(0.16, 0.32), misplace=False,
                         pile_count=7),
        "patch": dict(lo=1.10, hi=2.55, clusters=(1.20, 1.65, 2.10, 2.42),
                      sigma=0.06, flight=(0.22, 0.42), misplace=True,
                      pile_count=9),
    }[variant]
    births = burst_births(len(rest), cfg["lo"], cfg["hi"], cfg["clusters"],
                          rng, cfg["sigma"])
    for i, (s, b) in enumerate(zip(rest, births)):
        pile = i < cfg["pile_count"]
        if pile:
            spawn, sc, rot = spawn_pile(s, rng)
            hold = 0.16 + rng.uniform(0.0, 0.05) if i < 4 else \
                rng.uniform(0.10, 0.16)
            s.z = 102
        else:
            spawn, sc, rot = spawn_off(s, rng)
            hold = 0.0
            s.z = s.z + rng.randint(-18, 18) if variant == "overload" else \
                s.z + rng.randint(-8, 8)
        flight = rng.uniform(*cfg["flight"])
        land_t = min(3.30, b + hold + flight)
        s.birth = round(b, 3)
        s.snap = round(land_t, 3)
        if cfg["misplace"]:
            dx, dy = rng.uniform(-170, 170), rng.uniform(-140, 140)
            land = (s.rect[0] + dx, s.rect[1] + dy,
                    s.rect[2] + dx, s.rect[3] + dy)
            res = min(3.30, max(land_t + 0.22, rng.uniform(2.45, 3.30)))
            s.resolve = round(res, 3)
            s.pose_lock_t = round(res, 3)
            s.keyrects = tl(s.birth, spawn, land_t, land, sc, rot,
                            land_sc=rng.uniform(0.93, 1.07),
                            land_rot=rng.uniform(-9, 9),
                            final=s.rect, resolve=res, hold=hold)
        else:
            if variant == "overload":
                res = min(4.08, max(land_t + 0.10, rng.uniform(3.10, 4.05)))
            else:
                res = min(3.36, max(land_t + 0.10, rng.uniform(2.90, 3.34)))
            s.resolve = round(res, 3)
            s.pose_lock_t = round(res, 3)
            s.keyrects = tl(s.birth, spawn, land_t, s.rect, sc, rot,
                            hold=hold)

    # ------------------------------------------------------- wrong parts
    for s in specs:
        if s.kind != "char" or s.name == "face":
            continue
        if s.name in COVER_NAMES[variant]:
            kind = {"hair-l1": "full", "hair-r1": "chest",
                    "chest-c": "hair", "arm-r": "face",
                    "chest-l": "arm", "hair-r2": "full",
                    "hair-l2": "face"}[s.name]
        elif variant == "cover":
            if rng.random() < 0.55:
                kind = wrong_kind(s.name, rng)
            else:
                continue
        elif variant == "overload":
            if rng.random() < 0.80:
                kind = wrong_kind(s.name, rng)
            else:
                continue
        else:
            kind = wrong_kind(s.name, rng)
        s.wrong_src = WRONG_SRC[kind]
        s.wrong_style = "glitch"

    # ---------------------------------------------------------- chrome
    deny = by["deny"]
    deny.birth = 1.68
    deny.snap = 1.82
    deny.z = 115
    deny_out = (3.90, 4.05) if variant == "overload" else (3.02, 3.16)
    deny.keyrects = (
        K(1.68, deny.rect, 0.88, 0.0, "back"),
        K(1.82, deny.rect, 1.0, 0.0, "smooth"),
        K(deny_out[0], deny.rect, 1.0, 0.0, "smooth"),
        K(deny_out[1], deny.rect, 1.0, 0.0, "smooth", alpha=0.0),
    )

    echo_birth = {"cover": (1.55, 2.55), "overload": (1.10, 2.70),
                  "patch": (1.55, 2.45)}[variant]
    echo_out = (4.02, 4.18) if variant == "overload" else (3.30, 3.46)
    for s in specs:
        if not s.name.startswith("echo"):
            continue
        s.birth = round(rng.uniform(*echo_birth), 3)
        s.z = 130
        s.keyrects = (
            K(s.birth, s.rect, 0.93, 0.0, "out"),
            K(s.birth + 0.16, s.rect, 1.0, 0.0, "smooth"),
            K(echo_out[0], s.rect, 1.0, 0.0, "smooth"),
            K(echo_out[1], s.rect, 1.0, 0.0, "smooth", alpha=0.0),
        )

    specs.append(Spec(
        "sync", sync + 0.02, (640, 36, 1280, 212), 180, "mocha", "log",
        "RENDER // SYNC 100%", motion="pop", alpha=0.97))
    return specs


# ------------------------------------------------------------------ render


class Seg1Term(Term):
    def _draw_keys(self, base, t, keys):
        spec = self.spec
        if t < keys[0][0]:
            return
        i = len(keys) - 2
        for j in range(len(keys) - 1):
            if keys[j][0] <= t <= keys[j + 1][0]:
                i = j
                break
        t0, r0, s0, rot0, ez, a0 = keys[i]
        t1, r1, s1, rot1, _, a1 = keys[i + 1]
        p = 1.0 if t1 <= t0 else clamp((t - t0) / (t1 - t0))
        e = EASES.get(ez, smooth)(p)
        r = lerp_rect(r0, r1, e)
        sc = lerp(s0, s1, e)
        rot = lerp(rot0, rot1, e)
        alpha = lerp(a0, a1, e) * spec.alpha
        if alpha < 0.005:
            return
        rw = max(16, int((r[2] - r[0]) * self.s * sc))
        rh = max(12, int((r[3] - r[1]) * self.s * sc))
        img = self.image(t)
        core = img.crop((self.pad, self.pad, self.pad + self.w,
                         self.pad + self.h)).resize((rw, rh),
                                                    Image.BILINEAR)
        if abs(rot) > 0.05:
            core = core.rotate(-rot, resample=Image.BICUBIC, expand=True)
        fade = smooth((t - keys[0][0]) / 0.07)
        core = self._alpha(core, alpha * fade)
        cx = (r[0] + r[2]) / 2 * self.s
        cy = (r[1] + r[3]) / 2 * self.s
        base.alpha_composite(core, (int(cx - core.width / 2),
                                    int(cy - core.height / 2)))

    def draw(self, base, t):
        if t < self.spec.birth:
            return
        keys = getattr(self.spec, "keyrects", ())
        if keys:
            return self._draw_keys(base, t, keys)
        return super().draw(base, t)


class Seg1Stage(pm.MosaicStage):
    def __init__(self, width=1920, variant="cover"):
        self.variant = variant
        self.char_frames = [
            Image.open(pm.FRAMES / ("%04d.ppm" % (i + 1))).convert("RGB")
            for i in range(pm.TOTAL_FRAMES)
        ]
        self.W = int(width)
        self.H = int(round(DESIGN_H * width / DESIGN_W))
        self.s = self.W / DESIGN_W
        # 2K: use the shared warning frame at t=5.2 (2560x1440) as the
        # red base instead of upscaling the 1080p shot3 still.
        red_path = RED_TAIL
        if self.W > DESIGN_W:
            # f028 (t = 6.133) is the last opening frame, 0.033 s before
            # the 0.967 click; using f000 (t = 5.2) would jump the warning
            # back by ~1 s.  Fall back to f000 if the handoff is incomplete.
            cand = ROOT / "work/shot3/handoff-2k/f028.png"
            if not cand.exists():
                cand = ROOT / "work/shot3/handoff-2k/f000.png"
            if cand.exists():
                red_path = cand
        self.bg_red = Image.open(red_path).convert("RGB").resize(
            (self.W, self.H), Image.LANCZOS)
        wp = Image.open(WALLPAPER).convert("RGB")
        wp = ImageOps.fit(wp, (self.W, self.H), Image.LANCZOS)
        wp = ImageEnhance.Brightness(wp).enhance(0.84)
        wp = ImageEnhance.Color(wp).enhance(1.04)
        self.bg_clean = wp
        self.face = wp.crop((int(790 * self.s), int(70 * self.s),
                             int(1420 * self.s), int(610 * self.s)))
        self.scan = self._scan_overlay()
        self.vignette = self._vignette()
        self.sync_t = sync_for(variant)
        self.duration = duration_for(variant)
        self.specs = build_specs(variant)
        self.terms = [Seg1Term(s, self) for s in self.specs]
        self.terms.sort(key=lambda term: (term.spec.z, term.spec.birth))

    def char_frame_index(self, spec, t):
        lock = getattr(spec, "pose_lock_t", 0.0) or spec.snap
        if t < lock:
            return (int(t * 30) + spec.frame_offset) % pm.TOTAL_FRAMES
        return int((t - self.sync_t) * 30) % pm.TOTAL_FRAMES

    def redp(self, t):
        # low-res union mask: overlapping cover windows must not double-count,
        # otherwise the red disappears before the audience can see it recede.
        gw, gh = 96, 54
        mask = np.zeros((gh, gw), dtype=bool)
        for spec in self.specs:
            if spec.kind != "char" or t < spec.birth:
                continue
            (x0, y0, x1, y1), sc = pose_at(spec, t)
            cx = (x0 + x1) / 2 * self.s
            cy = (y0 + y1) / 2 * self.s
            w = (x1 - x0) * self.s * sc
            h = (y1 - y0) * self.s * sc
            x0 = max(0.0, cx - w / 2)
            y0 = max(0.0, cy - h / 2)
            x1 = min(float(self.W), cx + w / 2)
            y1 = min(float(self.H), cy + h / 2)
            if x1 <= x0 or y1 <= y0:
                continue
            ix0 = int(x0 / self.W * gw)
            iy0 = int(y0 / self.H * gh)
            ix1 = max(ix0 + 1, int(np.ceil(x1 / self.W * gw)))
            iy1 = max(iy0 + 1, int(np.ceil(y1 / self.H * gh)))
            mask[iy0:iy1, ix0:ix1] = True
        coverage = float(mask.mean())
        click = smooth((t - 0.95) / 1.40) * 0.35
        # overload holds the cover cluster longer, so let the red recede more
        # slowly and finish exactly on the sync.
        gain = 1.02 if self.variant == "overload" else 1.25
        ramp = smooth((t - (self.sync_t - 0.45)) / 0.45)
        return smooth(max(coverage * gain, click, ramp))

    def _style(self, img, spec, t):
        if spec.style != "glitch":
            return super()._style(img, spec, t)
        arr = np.asarray(img.convert("RGB"), dtype=np.float32).copy()
        rng = random.Random(sum(map(ord, spec.name)) + int(t * 30))
        for _ in range(2):
            y = rng.randrange(max(1, arr.shape[0] - 10))
            h = rng.randint(3, 10)
            arr[y:y + h] = np.roll(arr[y:y + h], rng.randint(-10, 10),
                                   axis=1)
        arr[:, :, 0] = np.roll(arr[:, :, 0], 2, axis=1)
        arr[:, :, 2] = np.roll(arr[:, :, 2], -2, axis=1)
        arr *= np.array([1.02, 0.99, 1.04], dtype=np.float32)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert(
            "RGBA")

    def char_crop(self, spec, t, w, h):
        wrong = spec.wrong_src is not None and t < spec.resolve
        src = spec.wrong_src if wrong else spec.char_src
        x0 = int(round(src[0]))
        y0 = int(round(src[1]))
        x1 = max(x0 + 2, int(round(src[2])))
        y1 = max(y0 + 2, int(round(src[3])))
        crop = self.char_frames[self.char_frame_index(spec, t)].crop(
            (x0, y0, x1, y1))
        if spec.flip and not wrong:
            crop = ImageOps.mirror(crop)
        crop = crop.resize((w, h), Image.NEAREST)
        if wrong:
            return self._style(crop, replace(spec, style=spec.wrong_style,
                                             flip=False), t)
        # glitch burst when the part resolves, even for tiles that are already
        # in the right place.
        style_spec = spec
        if t >= self.sync_t:
            # once the picture locks, every tile is the same clean render.
            # The sync flash masks the style snap.
            style_spec = replace(spec, style="clean")
        img = self._style(crop, style_spec, t)
        age = t - spec.resolve
        if spec.wrong_src is not None and -0.03 <= age < 0.12:
            arr = np.asarray(img.convert("RGB")).copy()
            d = 3 if age < 0.05 else 2
            arr[:, :, 0] = np.roll(arr[:, :, 0], d, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -d, axis=1)
            grng = random.Random(sum(map(ord, spec.name)) + int(t * 30))
            for _ in range(2):
                y = grng.randrange(max(1, arr.shape[0]))
                arr[y:y + 3] = np.roll(arr[y:y + 3], 8, axis=1)
            img = Image.fromarray(arr).convert("RGBA")
        return img

    def frame(self, t):
        out = Stage.frame(self, t).convert("RGBA")
        W, H = self.W, self.H
        arr = np.asarray(out.convert("RGB")).copy()

        if 0.96 <= t < self.sync_t:
            prog = (t - 0.96) / (self.sync_t - 0.96)
            if self.variant == "overload":
                n, dxmax, rgb = 5 + int(8 * prog), 32, 4
            elif self.variant == "patch":
                if t < 2.35:
                    n, dxmax, rgb = 1 + int(2 * prog), 16, 2
                else:
                    n, dxmax, rgb = 3 + int(7 * (t - 2.35) / 1.1), 28, 3
            else:
                n, dxmax, rgb = 2 + int(4 * prog), 20, 2
            rng = random.Random(int(t * 60) + sum(map(ord, self.variant)))
            for _ in range(n):
                y = rng.randrange(H)
                bh = rng.randint(4, max(8, int(30 * self.s)))
                dx = rng.randint(-dxmax, dxmax)
                arr[y:y + bh] = np.roll(arr[y:y + bh], dx, axis=1)
            arr[:, :, 0] = np.roll(arr[:, :, 0], rgb, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -rgb, axis=1)

        if self.sync_t <= t < self.sync_t + {
                "cover": 0.12, "overload": 0.16, "patch": 0.12}[self.variant]:
            dur = {"cover": 0.12, "overload": 0.16, "patch": 0.12}[self.variant]
            amp = {"cover": 0.08, "overload": 0.15, "patch": 0.10}[self.variant]
            a = amp * (1 - (t - self.sync_t) / dur)
            arr = (arr.astype(np.float32) * (1 - a) +
                   np.array([255, 240, 248], np.float32) * a)
            # 2K sync flash: 6 px -> 8 px (2K-BUILD §4); stays 6 on 1080p.
            d = int(round(
                {"cover": 4, "overload": 6, "patch": 4}[self.variant] *
                self.s))
            arr[:, :, 0] = np.roll(arr[:, :, 0], d, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -d, axis=1)

        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        if self.W != 1920:
            out = out.resize((self.W, self.H), Image.LANCZOS)
        return out


# ---------------------------------------------------------------- outputs


STILL_TIMES = [0.00, 0.92, 1.04, 1.18, 1.40, 1.70, 2.05, 2.35, 2.65,
               2.95, 3.20, 3.40, 3.46, 3.80, 4.60]
STILL_TIMES_LONG = [0.00, 0.92, 1.04, 1.18, 1.40, 1.70, 2.05, 2.40, 2.65,
                    2.95, 3.20, 3.46, 3.75, 4.05, 4.25, 4.60, 5.10]
COMPARE_TIMES = [1.04, 1.18, 1.40, 2.05, 2.65, 3.20, 3.46]


def still_times_for(variant):
    return STILL_TIMES_LONG if variant == "overload" else STILL_TIMES
COMPARE_VARIANTS = list(VARIANTS)


def out_dir(variant):
    d = WORK_ROOT / variant
    d.mkdir(parents=True, exist_ok=True)
    return d


def render_stills(stage, variant):
    dest = out_dir(variant) / "stills"
    dest.mkdir(exist_ok=True)
    for t in still_times_for(variant):
        p = dest / ("seg1-%s-%05.2f.png" % (variant, t))
        stage.frame(t).save(p)
        print(p)


def render_contact(variant):
    dest = out_dir(variant) / "stills"
    times = still_times_for(variant)
    paths = [dest / ("seg1-%s-%05.2f.png" % (variant, t))
             for t in times]
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = 352, 198
    label = 24
    cols = 6 if len(paths) > 15 else 5
    rows = (len(paths) + cols - 1) // cols
    gap = 10
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (18, 16, 32))
    d = ImageDraw.Draw(sheet)
    ft = font(14)
    for i, (im, t) in enumerate(zip(thumbs, times)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 3, y + th + 4), "t = %05.2f s" % t, font=ft,
               fill=(230, 220, 245))
    out = out_dir(variant) / "contact-sheet.jpg"
    sheet.save(out, quality=90)
    print(out)


def render_compare():
    tw, th = 330, 186
    gap = 8
    label = 90
    heads = ["t=%.2f" % t for t in COMPARE_TIMES]
    sheet = Image.new("RGB", (label + len(COMPARE_TIMES) * (tw + gap) + gap,
                              len(COMPARE_VARIANTS) * (th + 28 + gap) + gap),
                      (18, 16, 32))
    d = ImageDraw.Draw(sheet)
    ft = font(15)
    fb = font(17, bold=True)
    for c, h in enumerate(heads):
        d.text((label + gap + c * (tw + gap) + 4, 4), h, font=ft,
               fill=(230, 220, 245))
    for r, variant in enumerate(COMPARE_VARIANTS):
        y = gap + 18 + r * (th + 28 + gap)
        d.text((8, y + th // 2), variant, font=fb, fill=(205, 180, 255))
        for c, t in enumerate(COMPARE_TIMES):
            p = out_dir(variant) / "stills" / (
                "seg1-%s-%05.2f.png" % (variant, t))
            im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
            x = label + gap + c * (tw + gap)
            sheet.paste(im, (x, y))
    out = WORK_ROOT / "compare-seg1-variants.jpg"
    sheet.save(out, quality=90)
    print(out)


def render_gif(stage, variant, width=880, fps=15):
    tmp = out_dir(variant) / "_gif"
    tmp.mkdir(exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(duration_for(variant) * fps)
    for i in range(count):
        im = stage.frame(i / fps).resize((width, int(width * 9 / 16)),
                                         Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
    out = out_dir(variant) / ("seg1-%s.gif" % variant)
    subprocess.run(
        ["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
         "-i", str(tmp / "f%04d.png"),
         "-vf", "split[a][b];[a]palettegen=max_colors=160[p];"
                "[b][p]paletteuse=dither=bayer:bayer_scale=3",
         "-loop", "0", str(out)], check=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    tmp.rmdir()
    print(out)


def render_video(stage, variant, width=1280, fps=24):
    out = out_dir(variant) / ("seg1-%s-720p.mp4" % variant)
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "%dx%d" % (stage.W, stage.H),
         "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         str(out)], stdin=subprocess.PIPE)
    for i in range(int(duration_for(variant) * fps)):
        proc.stdin.write(stage.frame(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=VARIANTS, default="cover")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--video", action="store_true")
    ap.add_argument("--compare", action="store_true")
    args = ap.parse_args()
    todo = [v for v in VARIANTS] if args.all else [args.variant]
    for variant in todo:
        print("== %s ==" % variant, flush=True)
        stage = Seg1Stage(1920, variant)
        if args.stills:
            render_stills(stage, variant)
        if args.contact:
            render_contact(variant)
        if args.gif or args.video:
            small = Seg1Stage(1280, variant)
            if args.gif:
                render_gif(small, variant)
            if args.video:
                render_video(small, variant)
        del stage
    if args.compare:
        render_compare()


if __name__ == "__main__":
    main()
