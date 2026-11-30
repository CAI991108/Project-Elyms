#!/usr/bin/env python3
"""Shot 5 real-base cut: real Omarchy scene + host cam, composited.

The base for 0-7.382 s is a real 1920x1080 region capture of workspace 9:
real Elyms1 wallpaper, real top bar, real foot stage TUI, real btop, real nvim.
The base for seg2 uses the full-bright Elyms1 canvas + a real 640x432 foot
host-cam capture (c02-pose-02-real talking loop).

Everything else (screenshot cards, theme/sign panes, clipboard fan, annotation,
bubbles, cursor, ASCII screensaver, photo wall, selfie) is the same offline
overlay as the v0.3 cut.

Run:
    work/shot2/.venv/bin/python tools/shot5/prototype_real.py --stills
    ... --contact
    ... --gif
    ... --master
"""
import argparse
import functools
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

import prototype_shot5 as base

ROOT = base.ROOT
WORK = base.WORK
REAL = ROOT / "work/shot5/archive/v1-real-base/real"
SCENE_DIR = REAL / "scene"
HOST_DIR = REAL / "host"
OUT = REAL
SCENE_DUR = 7.382


class RealRenderer(base.Renderer):
    def __init__(self):
        super().__init__()
        self.scene_files = sorted(SCENE_DIR.glob("*.jpg"))
        self.host_files = sorted(HOST_DIR.glob("*.jpg"))
        if not self.scene_files or not self.host_files:
            raise SystemExit("missing real frames under work/shot5/archive/v1-real-base/real")
        self.real_bar = self.scene_frame(0.0).crop((0, 0, base.W, 26)).convert("RGBA")

    @functools.lru_cache(maxsize=12)
    def _scene(self, idx):
        return Image.open(self.scene_files[idx]).convert("RGB")

    @functools.lru_cache(maxsize=12)
    def _host(self, idx):
        return Image.open(self.host_files[idx]).convert("RGB")

    def scene_frame(self, t):
        idx = min(len(self.scene_files) - 1, max(0, int(t * 30)))
        return self._scene(idx)

    def host_frame(self, t):
        idx = min(len(self.host_files) - 1, max(0, int((t - SCENE_DUR) * 30)))
        return self._host(idx)

    def bar_overlay(self, im, t):
        d = ImageDraw.Draw(im)
        if t < 7.382:
            label, status, sc = "stage://elyms", "● REC", base.RED
        elif t < 10.15:
            label, status, sc = "keeps://shot_003.png", "● KEPT", base.GREEN
        else:
            label, status, sc = "desktop://first-day", "● KEPT", base.GREEN
        lx = 330
        d.text((lx, 13), label, font=base.ps.font(12, True),
               fill=(190, 215, 255), anchor="lm")
        sx = lx + int(base.ps.text_width(label, 12, True)) + 14
        d.text((sx, 13), status, font=base.ps.font(11, True),
               fill=sc, anchor="lm")

    def finish(self, im, t):
        arr = base.np.asarray(im.convert("RGB"), base.np.float32)
        arr[::3] *= 0.965
        arr = arr * 0.98 + 2
        if t > 15.02:
            k = min(1.0, (t - 15.02) / 0.21)
            arr *= (1.0 - 0.85 * k)
        return Image.fromarray(base.np.clip(arr, 0, 255).astype(base.np.uint8), "RGB")

    def frame(self, t):
        if t < 0.30 and self.shot4_last is not None:
            im = self.bg.copy()
            self.opening(im, t)
            return self.finish(im, t)
        if t < SCENE_DUR:
            im = self.scene_frame(t).convert("RGBA")
            self.scene_stage(im, t, real=True)
            self.bar_overlay(im, t)
            return self.finish(im, t)
        im = self.bg.copy()
        im.alpha_composite(self.real_bar, (0, 0))
        host = self.host_frame(t)
        if t < 10.15:
            self.scene_keep(im, t, real_host=host)
        else:
            self.scene_desktop(im, t, real_host=host)
        self.bar_overlay(im, t)
        return self.finish(im, t)


STILL_TIMES = [0.05, 0.20, 0.32, 0.60, 1.20, 2.00, 2.40, 2.90,
               3.60, 4.00, 4.50, 5.20, 5.70, 5.90, 6.40, 7.00,
               7.60, 8.60, 9.50, 10.40, 11.70, 12.60, 13.70, 14.80]


def render_stills(r):
    dest = OUT / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    for t in STILL_TIMES:
        p = dest / ("shot5-real-%05.2f.png" % t)
        r.frame(t).save(p)
        print(p)


def render_contact():
    dest = OUT / "stills"
    paths = [dest / ("shot5-real-%05.2f.png" % t) for t in STILL_TIMES]
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    tw, th = 384, 216
    label = 22
    cols = 4
    rows = (len(paths) + cols - 1) // cols
    gap = 10
    sheet = Image.new("RGB", (cols * tw + gap * (cols + 1),
                              rows * (th + label) + gap * (rows + 1)),
                      (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    ft = base.ps.font(14, True)
    for i, (im, t) in enumerate(zip(thumbs, STILL_TIMES)):
        x = gap + (i % cols) * (tw + gap)
        y = gap + (i // cols) * (th + label + gap)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 4, y + th + 4), "%.2f  /  %.2f" % (t, 56.38 + t),
               font=ft, fill=(235, 225, 250))
    out = OUT / "shot5-real-contact.jpg"
    sheet.save(out, quality=92)
    print(out)


def render_gif(r, width=880, fps=15):
    tmp = OUT / "_gif"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    count = int(base.DURATION * fps)
    for i in range(count):
        im = r.frame(i / fps).resize((width, int(width * 9 / 16)), Image.LANCZOS)
        im.save(tmp / ("f%04d.png" % i))
    out = OUT / "shot5-real-preview.gif"
    subprocess.run(["ffmpeg", "-v", "warning", "-y", "-framerate", str(fps),
                    "-i", str(tmp / "f%04d.png"),
                    "-vf", "split[a][b];[a]palettegen=max_colors=200[p];"
                           "[b][p]paletteuse=dither=bayer:bayer_scale=3",
                    "-loop", "0", str(out)], check=True)
    for f in tmp.glob("*.png"):
        f.unlink()
    tmp.rmdir()
    print(out)


def render_master(r, fps=30):
    out = OUT / "shot5-real-v1-1080p-silent.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "warning", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(fps), "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
         "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(int(round(base.DURATION * fps))):
        proc.stdin.write(r.frame(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--master", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    r = RealRenderer()
    if args.stills:
        render_stills(r)
    if args.contact:
        render_contact()
    if args.gif:
        render_gif(r)
    if args.master:
        render_master(r)


if __name__ == "__main__":
    main()
