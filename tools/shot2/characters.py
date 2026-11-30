"""Character card frames for shot2.

Frames come from the shot0 contract bundle (160x180 PPM, pose-04-talk and
pose-06-talk).  The per-frame glitch is applied at output resolution, so the
card keeps the shot1 terminal texture without depending on the old live foot
window.
"""

import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import palette as P
from paths import SHOT1_LAST

BUNDLE = None  # set by scene before use
FRAME_CACHE = {}
SCALE = 1.0
POSE_NAMES = {4: "pose-04-talk", 6: "pose-06-talk", 40: "pose-04-idle"}
POSE_IDS = {name: key for key, name in POSE_NAMES.items()}


def set_bundle(path):
    global BUNDLE
    BUNDLE = path


def set_scale(scale):
    global SCALE
    SCALE = scale


def source_frame(pose, index):
    key = (pose, index)
    if key not in FRAME_CACHE:
        name = POSE_NAMES[pose] if isinstance(pose, int) else pose
        path = BUNDLE / ("units/%s/frames/%04d.ppm" % (name, index % 180 + 1))
        FRAME_CACHE[key] = Image.open(path).convert("RGB")
    return FRAME_CACHE[key]



def _round_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def _rgb_shift(arr, dx):
    if dx == 0:
        return arr
    out = arr.copy()
    out[:, :, 0] = np.roll(arr[:, :, 0], dx, axis=1)
    out[:, :, 2] = np.roll(arr[:, :, 2], -dx, axis=1)
    return out


def apply_fx(image, t, pose, index, glitch, previous=None, scan_phase=0.0):
    """Bake the persistent terminal texture and a glitch burst into a frame."""
    arr = np.asarray(image.convert("RGB"), dtype=np.float32)
    h, w = arr.shape[:2]
    s = SCALE

    # persistent scanline + moire, matching shot1's card texture
    step = max(2, int(round(5 * s)))
    arr[::step] *= 0.948
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    moire = 1.0 + 0.028 * np.sin(yy * (0.065 / s) + xx * (0.011 / s) + t * 0.9)
    arr *= moire[:, :, None]

    pose_id = pose if isinstance(pose, int) else POSE_IDS.get(pose, 4)
    rng = random.Random(7000 + int(t * 30) + pose_id * 131)
    # a couple of one-pixel stale rows, never fully clean
    for _ in range(2):
        y = rng.randrange(h)
        arr[y] = np.roll(arr[y], rng.choice((-1, 1)), axis=0)

    if glitch > 0.01:
        # row tears
        for _ in range(int(3 + glitch * 7)):
            y = rng.randrange(h)
            rows = rng.randrange(1, max(2, int((2 + glitch * 12) * s)))
            arr[y:y + rows] = np.roll(
                arr[y:y + rows],
                rng.randrange(
                    -max(1, int((3 + glitch * 14) * s)),
                    max(2, int((3 + glitch * 14) * s))),
                axis=1)
        # displaced blocks, some from the previous frame
        if previous is not None and previous.shape == arr.shape:
            for _ in range(int(2 + glitch * 6)):
                bw = rng.choice(tuple(max(2, int(round(v * s)))
                                      for v in (6, 12, 18, 28)))
                bh = rng.choice(tuple(max(2, int(round(v * s)))
                                      for v in (6, 12, 18, 28)))
                sx, sy = rng.randrange(w - bw), rng.randrange(h - bh)
                tx = max(0, min(w - bw, sx + rng.randrange(
                    -int(30 * s), int(30 * s) + 1)))
                ty = max(0, min(h - bh, sy + rng.randrange(
                    -int(20 * s), int(20 * s) + 1)))
                arr[ty:ty + bh, tx:tx + bw] = previous[sy:sy + bh, sx:sx + bw]
        # chromatic fringe
        arr = _rgb_shift(arr, int(round((1 + glitch * 3) * s)))
        # flash
        if glitch > 0.72:
            arr = arr * 0.7 + np.array([245, 224, 220], dtype=np.float32) * 0.3

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


class CharRenderer:
    def __init__(self, width, height, exact_rect, shot1_last=SHOT1_LAST):
        self.width = width
        self.height = height
        self.previous = None
        self.exact = Image.open(shot1_last).convert("RGB").crop(exact_rect)

    def frame(self, t, pose, index, glitch, exact_blend=0.0):
        if exact_blend > 0.001:
            exact = self.exact.resize((self.width, self.height), Image.LANCZOS)
        raw = source_frame(pose, index)
        base = raw.resize((self.width, self.height), Image.NEAREST)
        img = apply_fx(base, t, pose, index, glitch, self.previous)
        self.previous = np.asarray(img, dtype=np.float32)
        if exact_blend > 0.001:
            img = Image.blend(img, exact, exact_blend)
        return img


def draw_card(canvas, image, rect, radius=18, border=P.SURFACE1,
              border_alpha=190, glow=0.0, glow_color=P.MAUVE, seed=0):
    """Composite the card with rounded corners, a hairline and optional glow."""
    s = getattr(canvas, "scale", 1.0)
    x0, y0, x1, y1 = [int(round(v * s)) for v in rect]
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return
    radius = max(1, int(round(radius * s)))
    img = image.resize((w, h), Image.NEAREST)

    if glow > 0.01:
        halo = Image.new("RGBA", (canvas.w, canvas.h), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.rounded_rectangle((x0, y0, x1, y1), radius=radius,
                             outline=P.rgba(glow_color, int(130 * glow)),
                             width=max(1, int(round((2 + 4 * glow) * s))))
        halo = halo.filter(ImageFilter.GaussianBlur(
            max(1, int(round((10 + 8 * glow) * s)))))
        canvas.img.alpha_composite(halo)

    mask = _round_mask((w, h), radius)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(img, (0, 0))
    layer.putalpha(mask)
    canvas.img.alpha_composite(layer, (x0, y0))

    if border:
        canvas.draw.rounded_rectangle((x0, y0, x1, y1), radius=radius,
                                      outline=P.rgba(border, border_alpha),
                                      width=max(1, int(round(s))))
    # a dark glass rim just inside the card, like the live foot pane
    rim = max(1, int(round(2 * s)))
    canvas.draw.rounded_rectangle(
        (x0 + rim, y0 + rim, x1 - rim, y1 - rim),
        radius=max(2, radius - rim), outline=(17, 17, 27, 110), width=rim)
