#!/usr/bin/env python3
"""Shot 4 concept study v2 — the terminals *are* Elyms.

Elyms covers the desktop with terminal windows; each window renders one piece
of the same pose-01-talk frame (face, hair, sleeve, arm, tie).  When the pieces
land, the whole desktop is her, and the red diagnostic is gone: the colour came
back because she replaced it with herself.

The first window grows out of shot 3's warning; it is already the face tile.
The rest of the body flies in, snaps into place, and synchronises the mouth.

Run:
    work/shot2/.venv/bin/python tools/shot4/prototype_mosaic.py --stills
    ... --contact
    ... --gif
    ... --video
Outputs land in work/shot4/mosaic/.
"""

import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_stack as ps  # noqa: E402
from prototype_stack import (FACE_PREVIEW, PHRASE, ROOT, Spec, Stage,  # noqa: E402
                             clamp, draw_text, font, lerp, smooth,
                             text_width)

WORK = ROOT / "work/shot4/mosaic"
BUNDLE = ROOT / "assets/bundles/shot0-2026-11-13"
FRAMES = BUNDLE / "units/pose-01-talk/frames"
TOTAL_FRAMES = 180
SYNC_T = 9.2
POSTER_X = 480
POSTER_W = 960
SCALE = 6.0


def win(cx0, cy0, cx1, cy1):
    """Content rect -> window rect (the 26 px title bar sits above content)."""
    return (cx0, cy0 - 26, cx1, cy1)


def src_of(cx0, cy0, cx1, cy1):
    return ((cx0 - POSTER_X) / SCALE, cy0 / SCALE,
            (cx1 - POSTER_X) / SCALE, cy1 / SCALE)


def char_spec(name, content_rect, src, birth, snap, z, style, title, start,
              theme="mocha", alpha=1.0, motion="snap", flip=False):
    return Spec(name, birth, win(*content_rect), z, theme, "char", title,
                motion=motion, alpha=alpha, char_src=src, flip=flip,
                style=style, snap=snap, start=start)


def build_mosaic_specs():
    specs = []
    # ---------------------------------------------------------- hero face
    specs.append(char_spec(
        "face", (720, 160, 1200, 660), (40.0, 26.0, 120.0, 110.0),
        0.98, 9.2, 100, "clean", "RENDER // elyms.face", (),
        alpha=1.0, motion="face"))

    # ------------------------------------------------------- centre body
    body = [
        ("hair-a1", (480, 0, 780, 160), 40, 4.15, 4.80, "clean",
         "RENDER // hair.a1", (-900, -350, 7, 0.55)),
        ("hair-a2", (780, 0, 1140, 160), 41, 4.75, 5.40, "clean",
         "RENDER // hair.a2", (100, -800, -3, 0.45)),
        ("hair-a3", (1140, 0, 1440, 160), 42, 5.75, 6.40, "pixel",
         "RENDER // hair.a3", (850, -400, 9, 0.60)),
        ("hair-l1", (480, 160, 720, 410), 50, 4.95, 5.60, "tint",
         "RENDER // hair.l1", (-1000, -80, -12, 0.75)),
        ("hair-l2", (480, 410, 720, 660), 51, 5.95, 6.60, "crt",
         "RENDER // hair.l2", (-900, 260, 11, 0.80)),
        ("hair-r1", (1200, 160, 1440, 410), 52, 5.15, 5.80, "clean",
         "RENDER // hair.r1", (1000, -120, 12, 0.75)),
        ("hair-r2", (1200, 410, 1440, 660), 53, 6.15, 6.80, "pixel",
         "RENDER // hair.r2", (900, 300, -10, 0.80)),
        ("chest-l", (480, 660, 780, 840), 60, 3.95, 4.60, "crt",
         "RENDER // collar.l", (600, -650, 9, 0.65)),
        ("chest-c", (780, 660, 1140, 840), 61, 5.35, 6.00, "clean",
         "RENDER // tie", (0, 750, 5, 0.55)),
        ("chest-r", (1140, 660, 1440, 840), 62, 4.55, 5.20, "tint",
         "RENDER // collar.r", (700, 620, -8, 0.70)),
        ("arm-l", (480, 840, 780, 1080), 70, 3.72, 4.40, "ascii",
         "RENDER // sleeve.L", (-950, 320, -14, 0.70)),
        ("arm-c", (780, 840, 1140, 1080), 71, 5.55, 6.20, "clean",
         "RENDER // sleeve.C", (200, 820, -6, 0.60)),
        ("arm-r", (1140, 840, 1440, 1080), 72, 4.35, 5.00, "crt",
         "RENDER // sleeve.R", (980, 260, 12, 0.70)),
    ]
    for (name, rect, z, birth, snap, style, title, start) in body:
        specs.append(char_spec(name, rect, src_of(*rect), birth, snap, z,
                               style, title, start))

    # ------------------------------------------------------- side bands
    # The centre keeps the full 160 px pose.  Each 480 px side band mirrors
    # the outer 40 px of the same frame at 2x, so the whole 1920 px is one
    # continuous picture of her, with only terminal seams.
    left_cols = [((20, 40), 0), ((0, 20), 240)]
    right_cols = [((140, 160), 1440), ((120, 140), 1680)]
    side_specs = []
    for (sx0, sx1), x0 in left_cols:
        for row in range(3):
            sy0, sy1 = row * 60, (row + 1) * 60
            cy0 = row * 360
            side_specs.append((
                (x0, cy0, x0 + 240, cy0 + 360),
                (sx0, sy0, sx1, sy1),
                "L%d%d" % (row + 1, 1 if x0 == 0 else 2)))
    for (sx0, sx1), x0 in right_cols:
        for row in range(3):
            sy0, sy1 = row * 60, (row + 1) * 60
            cy0 = row * 360
            side_specs.append((
                (x0, cy0, x0 + 240, cy0 + 360),
                (sx0, sy0, sx1, sy1),
                "R%d%d" % (row + 1, 1 if x0 == 1440 else 2)))

    side_styles = ["clean", "crt", "pixel", "tint", "clean", "ascii",
                   "pixel", "clean", "tint", "crt", "clean", "pixel"]
    side_titles = [
        "RENDER // mirror.L1", "RENDER // mirror.L2",
        "RENDER // mirror.L3", "你不许看她！",
        "RENDER // mirror.L5", "RENDER // mirror.L6",
        "RENDER // mirror.R1", "RENDER // mirror.R2",
        "RENDER // mirror.R3", "RENDER // mirror.R4",
        "RENDER // mirror.R5", "你不许看她！",
    ]
    for i, ((rect, src, tag), style, title) in enumerate(
            zip(side_specs, side_styles, side_titles)):
        off = 700 if rect[0] < 480 else -700
        specs.append(char_spec(
            "side-" + tag, rect, src, 6.0 + i * 0.22,
            6.55 + i * 0.22, 8 + i % 4, style, title,
            (off, (-260 if i % 2 else 260), (10 if off < 0 else -10),
             0.75), theme="mocha", alpha=0.96, flip=True))

    # ------------------------------------------- the terminal that denies
    specs.append(Spec(
        "deny", 7.20, win(1440, 660, 1860, 980), 115, "red", "dialog",
        "ACCESS DENIED // 你不许看她！", motion="snap", alpha=0.97,
        snap=8.70, start=(-690, -96, 0.0, 0.92)))
    # ---------------------------------------------------------- seg 3 text
    specs.append(Spec(
        "shout", 11.40, win(40, 780, 460, 1040), 160, "red", "big",
        "你不许看她！", motion="snap", alpha=0.96, snap=11.90,
        start=(0, 320, 0.0, 0.72)))
    specs.append(Spec(
        "watch", 12.60, win(1500, 40, 1880, 280), 161, "amber", "count",
        "elyms.exe", motion="snap", alpha=0.96, snap=13.10,
        start=(420, -220, -8.0, 0.70)))
    # edge echoes: large Catppuccin terminals, matching the final B's scale
    # hierarchy (4 big corner windows + 4 medium edge windows).
    echoes = [
        ("echo-tl", 3.80, (-180, -160, 640, 300), "log", "elyms.exe"),
        ("echo-tr", 5.40, (1340, -170, 2100, 320), "log", "gaze.log"),
        ("echo-bl", 7.40, (-160, 720, 620, 1200), "prompt",
         "你不许看她！"),
        ("echo-br", 8.20, (1320, 720, 2080, 1200), "prompt",
         "RENDER STOPPED"),
        ("echo-tc", 4.20, (700, -160, 1100, 80), "prompt", "你不许看她！"),
        ("echo-lm", 4.60, (-320, 330, 120, 700), "ps", "ps aux"),
        ("echo-rm", 5.00, (1840, 330, 2260, 700), "log", "deny.log"),
        ("echo-bc", 6.80, (740, 1040, 1200, 1320), "count", "wc -l"),
    ]
    for (name, birth, rect, kind, title) in echoes:
        specs.append(Spec(name, birth, rect, 130, "mocha", kind, title,
                          motion="pop", alpha=0.94))

    return specs


class MosaicStage(Stage):
    def __init__(self, width):
        self.char_frames = [
            Image.open(FRAMES / ("%04d.ppm" % (i + 1))).convert("RGB")
            for i in range(TOTAL_FRAMES)
        ]
        super().__init__(width, specs=build_mosaic_specs())

    def char_frame_index(self, spec, t):
        if t < spec.snap:
            idx = int(t * 30) + spec.frame_offset
        else:
            idx = int((t - SYNC_T) * 30)
        return idx % TOTAL_FRAMES

    def _style(self, img, spec, t):
        style = spec.style
        w, h = img.size
        if style == "pixel":
            k = 3
            img = img.resize((max(1, w // k), max(1, h // k)),
                             Image.BILINEAR)
            img = img.resize((w, h), Image.NEAREST)
        elif style == "crt":
            arr = np.asarray(img, dtype=np.float32)
            arr[::4] *= 0.88
            arr[:, :, 0] = np.roll(arr[:, :, 0], 2, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -2, axis=1)
            arr *= np.array([1.02, 0.98, 1.05], dtype=np.float32)
            img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        elif style == "tint":
            gray = ImageOps.grayscale(img)
            img = ImageOps.colorize(
                gray, black=(12, 12, 20), mid=(102, 96, 140),
                white=(232, 234, 246)).convert("RGB")
        elif style == "ascii":
            cell = max(3, int(6 * self.s))
            cols = max(1, w // cell)
            rows = max(1, h // cell)
            small = img.convert("L").resize((cols, rows), Image.LANCZOS)
            out = Image.new("RGBA", (w, h), (7, 8, 13, 255))
            d = ImageDraw.Draw(out)
            ft = font(max(4, int(cell * 0.95)))
            chars = " .:-=+*#%@"
            accent = (255, 92, 119)
            fg = (255, 214, 222)
            px = small.load()
            for y in range(rows):
                for x in range(cols):
                    v = px[x, y]
                    if v < 18:
                        continue
                    ch = chars[min(len(chars) - 1, v * len(chars) // 256)]
                    color = accent if v > 170 else (
                        (200, 120, 150) if v > 90 else (110, 70, 90))
                    d.text((x * cell, y * cell + cell), ch, font=ft,
                           fill=color + (255,), anchor="ls")
            img = out
        else:
            img = ImageEnhance.Sharpness(img).enhance(1.08)
        seed = sum(map(ord, spec.name))
        grade = 0.94 + 0.08 * ((seed % 7) / 6.0)
        img = ImageEnhance.Brightness(img).enhance(grade)
        return img.convert("RGBA")

    def char_crop(self, spec, t, w, h):
        frame = self.char_frames[self.char_frame_index(spec, t)]
        sx0, sy0, sx1, sy1 = spec.char_src
        x0 = int(round(sx0))
        y0 = int(round(sy0))
        x1 = max(x0 + 2, int(round(sx1)))
        y1 = max(y0 + 2, int(round(sy1)))
        crop = frame.crop((x0, y0, x1, y1))
        if spec.flip:
            crop = ImageOps.mirror(crop)
        crop = crop.resize((w, h), Image.NEAREST)
        return self._style(crop, spec, t)

    def redp(self, t):
        total = float(self.W * self.H)
        covered = 0.0
        for spec in self.specs:
            if spec.kind == "char" and t >= spec.snap:
                r = spec.rect
                covered += max(0, r[2] - r[0]) * max(0, r[3] - r[1])
        coverage = clamp(covered / total)
        timer = smooth((t - 1.0) / 9.0)
        return smooth(max(coverage, timer * 0.55,
                          smooth((t - 1.0) / 1.2) * 0.16))

    def frame(self, t):
        out = super().frame(t).convert("RGBA")
        W, H, sc = self.W, self.H, self.s
        zoom = 1.0
        if t >= 9.15:
            zoom = 1.0 + 0.012 * math.exp(-(t - 9.15) / 0.10)
        dx = dy = 0.0
        for o in (3.72, 4.4, 6.0, 6.8, 7.2, 8.7, 9.15):
            age = t - o
            if 0 <= age < 0.20:
                a = (1.0 - age / 0.20) ** 2
                dx += math.sin(age * 120 + o * 10) * 5.0 * sc * a
                dy += math.cos(age * 110 + o * 7) * 4.0 * sc * a
        if abs(zoom - 1.0) > 1e-4 or dx or dy:
            big = out.resize((int(W * zoom * 1.02), int(H * zoom * 1.02)),
                             Image.BILINEAR)
            x = (big.width - W) // 2 + int(dx)
            y = (big.height - H) // 2 + int(dy)
            out = big.crop((x, y, x + W, y + H))
        for o in (6.8, 9.15):
            age = t - o
            if 0 <= age < 0.10:
                d = max(1, int(3 * sc * (1 - age / 0.10)))
                arr = np.asarray(out).copy()
                arr[:, :, 0] = np.roll(arr[:, :, 0], d, axis=1)
                arr[:, :, 2] = np.roll(arr[:, :, 2], -d, axis=1)
                out = Image.fromarray(arr)
        if 9.15 <= t < 9.28:
            a = 0.07 * (1 - (t - 9.15) / 0.13)
            out = Image.blend(out, Image.new("RGBA", out.size,
                                             (255, 240, 248, 255)), a)
        return out.convert("RGB")

STILL_TIMES = [0.0, 1.20, 2.20, 3.60, 5.00, 6.40,
               7.80, 8.70, 9.50, 11.40, 12.80, 14.70]


def render_stills(width=1920):
    stage = MosaicStage(width)
    dest = WORK / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    for t in STILL_TIMES:
        path = dest / ("mosaic-%05.2f.png" % t)
        stage.frame(t).save(path)
        print(path)


def render_contact(width=440, gap=12, cols=4):
    dest = WORK / "stills"
    paths = [dest / ("mosaic-%05.2f.png" % t) for t in STILL_TIMES]
    if not all(p.exists() for p in paths):
        raise SystemExit("run --stills first")
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = width, int(width * 9 / 16)
    label = 26
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (15, 15, 22))
    d = ImageDraw.Draw(sheet)
    ft = font(15)
    for i, t in enumerate(STILL_TIMES):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(thumbs[i].resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 5), "t = %05.2f s" % t, font=ft,
               fill=(166, 173, 200))
    out = WORK / "contact-sheet.jpg"
    sheet.save(out, quality=90)
    print(out)


def render_gif(width=880, fps=12, colors=128):
    stage = MosaicStage(1280)
    tmp = WORK / "_gif_frames"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(14.77 * fps)
    for i in range(count):
        im = stage.frame(i / fps).resize((width, int(width * 9 / 16)),
                                         Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
        if i % 24 == 0:
            print("gif frame %d/%d" % (i, count), flush=True)
    out = WORK / "mosaic-preview.gif"
    cmd = ["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
           "-i", str(tmp / "f%04d.png"),
           "-vf", "split[a][b];[a]palettegen=max_colors=%d[p];"
                  "[b][p]paletteuse=dither=bayer:bayer_scale=3" % colors,
           "-loop", "0", str(out)]
    subprocess.run(cmd, check=True)
    print(out)


def render_video(width=1280, fps=24):
    stage = MosaicStage(width)
    out = WORK / "mosaic-preview-720p.mp4"
    cmd = ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "%dx%d" % (stage.W, stage.H),
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = int(14.77 * fps)
    for i in range(frames):
        proc.stdin.write(stage.frame(i / fps).tobytes())
        if i % 48 == 0:
            print("video frame %d/%d" % (i, frames), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--video", action="store_true")
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    if args.stills:
        render_stills()
    if args.contact:
        render_contact()
    if args.gif:
        render_gif()
    if args.video:
        render_video()


if __name__ == "__main__":
    main()
