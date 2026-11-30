#!/usr/bin/env python3
"""Shot 1 character contact: pose-03-idle -> pose-04-idle.

Builds looping GIFs for the two assets and three transition variants (hard cut,
glitch, scanline wipe), a 5x4 keyframe contact sheet, and an HTML index. All
frames are the keyed preview composited on the scene's dark terminal background.
"""

import html
import math
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

from paths import ROOT, WORK

BUNDLE = ROOT / "work/shot0/keyed-preview-2026-11-13/units"
OUT = WORK / "contact-2026-11-16"
GIFS = OUT / "gifs"
KEY = (255, 0, 255)
BG = (16, 16, 24)
W, H = 160, 180
RNG = random.Random(20261116)


def read_ppm(path):
    data = path.read_bytes()
    if data[:2] != b"P6":
        raise SystemExit("not a P6 PPM: %s" % path)
    i = 2
    toks = []
    while len(toks) < 3:
        while data[i:i + 1].isspace():
            i += 1
        if data[i:i + 1] == b"#":
            while data[i:i + 1] != b"\n":
                i += 1
            continue
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        toks.append(int(data[i:j]))
        i = j
    i += 1
    w, h, maxval = toks
    if maxval != 255 or len(data) - i != w * h * 3:
        raise SystemExit("bad PPM: %s" % path)
    raw = data[i:]
    return w, h, [(raw[k], raw[k + 1], raw[k + 2]) for k in range(0, len(raw), 3)]


def write_ppm(path, pixels):
    header = ("P6\n%d %d\n255\n" % (W, H)).encode("ascii")
    body = bytearray(W * H * 3)
    for index, color in enumerate(pixels):
        body[index * 3:index * 3 + 3] = bytes(color)
    path.write_bytes(header + bytes(body))


def dark(path):
    w, h, pixels = read_ppm(path)
    if (w, h) != (W, H):
        raise SystemExit("unexpected size %dx%d in %s" % (w, h, path))
    return [BG if color == KEY else color for color in pixels]


def blend(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def glitch_frames(a, b, count=12):
    frames = []
    for index in range(count):
        t = (index + 1) / count
        base = a if t < 0.5 else b
        out = list(base)
        # Row-wise horizontal displacement.
        for y in range(H):
            if (y + index) % 4 and (y * 7 + index) % 5:
                continue
            source = a if (y + index) % 2 else b
            shift = int(math.sin(y * 0.23 + index * 1.7) * 14)
            row = source[y * W:(y + 1) * W]
            row = row[shift:] + row[:shift]
            out[y * W:(y + 1) * W] = row
        # Torn bands from the other frame.
        for _ in range(3):
            y0 = RNG.randrange(0, H - 8)
            height = RNG.randrange(4, 16)
            shift = RNG.randrange(-24, 25)
            source = b if t < 0.5 else a
            for y in range(y0, min(H, y0 + height)):
                row = source[y * W:(y + 1) * W]
                row = row[shift:] + row[:shift]
                out[y * W:(y + 1) * W] = row
        # RGB split.
        split = list(out)
        offset = int(math.sin(index * 1.3) * 5)
        for y in range(H):
            for x in range(W):
                index_out = y * W + x
                r = out[y * W + (x + offset) % W][0]
                g = out[index_out][1]
                bl = out[y * W + (x - offset) % W][2]
                split[index_out] = (r, g, bl)
        out = split
        # Scanline darkening and a couple of bright tears.
        for y in range(H):
            if (y + index * 5) % 11 < 2:
                row = out[y * W:(y + 1) * W]
                out[y * W:(y + 1) * W] = [blend(color, (0, 0, 0), 0.45) for color in row]
        for _ in range(2):
            y0 = RNG.randrange(0, H - 3)
            for y in range(y0, y0 + 2):
                for x in range(W):
                    out[y * W + x] = blend(out[y * W + x], (240, 250, 255), 0.55)
        if index == count - 1:
            out = list(b)
        frames.append(out)
    return frames


def scanline_frames(a, b, count=15):
    frames = []
    for index in range(count):
        y0 = int((index + 1) / count * H)
        out = []
        for y in range(H):
            if y < y0:
                out.extend(b[y * W:(y + 1) * W])
            else:
                out.extend(a[y * W:(y + 1) * W])
        for y in range(max(0, y0 - 2), min(H, y0 + 2)):
            for x in range(W):
                out[y * W + x] = blend(out[y * W + x], (200, 245, 255), 0.75)
        frames.append(out)
    frames[-1] = list(b)
    return frames



def glitch_scanline_frames(a, b, count=18):
    """Scanline wipe with glitch turbulence: target above the boundary, source
    below it, torn rows and RGB split on both sides, a bright glitch band."""
    frames = []
    for index in range(count):
        t = (index + 1) / count
        y0 = int(t * H) + RNG.randint(-7, 7)
        y0 = max(0, min(H - 1, y0))
        out = []
        for y in range(H):
            source = b if y < y0 else a
            row = source[y * W:(y + 1) * W]
            if (y + index) % 3 == 0 or abs(y - y0) < 10:
                shift = int(math.sin(y * 0.27 + index * 1.9) * (6 + 14 * t))
                row = row[shift:] + row[:shift]
            off = int(math.sin(y * 0.18 + index * 2.3) * (2 + 8 * t))
            row = [
                (row[(x + off) % W][0], row[x][1], row[(x - off) % W][2])
                for x in range(W)
            ]
            if (y + index * 3) % 9 < 2:
                row = [blend(color, (0, 0, 0), 0.45) for color in row]
            out.extend(row)
        for y in range(max(0, y0 - 5), min(H, y0 + 6)):
            shift = RNG.randrange(-20, 21)
            for x in range(W):
                source = b if t > 0.5 else a
                out[y * W + x] = blend(source[y * W + (x + shift) % W], (200, 245, 255), 0.7)
        for _ in range(6):
            bx = RNG.randrange(0, W - 16)
            by = RNG.randrange(0, H - 16)
            source = b if RNG.random() < t else a
            ox = RNG.randrange(-16, 17)
            oy = RNG.randrange(-4, 5)
            for yy in range(16):
                for xx in range(16):
                    sx = (bx + xx + ox) % W
                    sy = max(0, min(H - 1, by + yy + oy))
                    out[(by + yy) * W + bx + xx] = source[sy * W + sx]
        if index in (count // 2, count // 2 + 1):
            for y in range(max(0, y0 - 2), min(H, y0 + 3)):
                for x in range(W):
                    out[y * W + x] = blend(out[y * W + x], (255, 255, 255), 0.5)
        if index == count - 1:
            out = list(b)
        frames.append(out)
    return frames


def box_blur(frame, radius=1):
    out = [BG] * (W * H)
    for y in range(H):
        for x in range(W):
            r = g = b = n = 0
            for dy in range(-radius, radius + 1):
                yy = min(H - 1, max(0, y + dy))
                for dx in range(-radius, radius + 1):
                    xx = min(W - 1, max(0, x + dx))
                    color = frame[yy * W + xx]
                    r += color[0]
                    g += color[1]
                    b += color[2]
                    n += 1
            out[y * W + x] = (r // n, g // n, b // n)
    return out


def pixelate(frame, block=4):
    out = [BG] * (W * H)
    for by in range(0, H, block):
        for bx in range(0, W, block):
            r = g = b = n = 0
            for y in range(by, min(H, by + block)):
                for x in range(bx, min(W, bx + block)):
                    color = frame[y * W + x]
                    r += color[0]
                    g += color[1]
                    b += color[2]
                    n += 1
            color = (r // n, g // n, b // n)
            for y in range(by, min(H, by + block)):
                for x in range(bx, min(W, bx + block)):
                    out[y * W + x] = color
    return out


def loading_frame(frame, index):
    """A frame that never resolves: blur, 4x4 pixel blocks, row tears,
    RGB split, scanlines and sparse noise. It is the character still loading."""
    out = pixelate(box_blur(frame, 1), 4)

    shifted = [BG] * (W * H)
    for y in range(H):
        shift = int(math.sin(y * 0.13 + index * 1.7) * 4)
        if y % 7 == 0:
            shift += RNG.randrange(-5, 6)
        row = out[y * W:(y + 1) * W]
        shifted[y * W:(y + 1) * W] = row[shift:] + row[:shift]
    out = shifted

    split = [BG] * (W * H)
    off = 3 + int(2 * math.sin(index * 0.8))
    for y in range(H):
        for x in range(W):
            center = out[y * W + x]
            r = out[y * W + (x + off) % W][0]
            b = out[y * W + (x - off) % W][2]
            split[y * W + x] = (r, center[1], b)
    out = split

    for _ in range(3):
        y0 = RNG.randrange(0, H - 4)
        height = RNG.randrange(1, 5)
        shift = RNG.randrange(-12, 13)
        for y in range(y0, y0 + height):
            row = frame[y * W:(y + 1) * W]
            out[y * W:(y + 1) * W] = row[shift:] + row[:shift]

    for y in range(H):
        if (y + index * 3) % 11 < 2:
            out[y * W:(y + 1) * W] = [blend(color, (0, 0, 0), 0.45) for color in out[y * W:(y + 1) * W]]
        elif (y + index * 5) % 23 < 1:
            out[y * W:(y + 1) * W] = [blend(color, (220, 240, 255), 0.25) for color in out[y * W:(y + 1) * W]]

    for _ in range(18):
        index_out = RNG.randrange(0, W * H)
        out[index_out] = blend(out[index_out], (230, 245, 255), 0.5)
    return out

def write_sequence(directory, frames):
    directory.mkdir(parents=True, exist_ok=True)
    for index, pixels in enumerate(frames, 1):
        write_ppm(directory / ("%04d.ppm" % index), pixels)


def make_gif(frames_dir, gif):
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            "30",
            "-start_number",
            "1",
            "-i",
            str(frames_dir / "%04d.ppm"),
            "-filter_complex",
            "split[a][b];[a]palettegen=max_colors=64:stats_mode=full[p];"
            "[b][p]paletteuse=dither=none",
            "-loop",
            "0",
            str(gif),
        ],
        check=True,
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    GIFS.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix="char-contact-"))
    try:
        a = [dark(BUNDLE / "pose-03-idle/frames" / ("%04d.ppm" % (i + 1))) for i in range(90)]
        b = [dark(BUNDLE / "pose-04-idle/frames" / ("%04d.ppm" % (i + 1))) for i in range(90)]
        glitch = glitch_frames(a[-1], b[0])
        scanline = scanline_frames(a[-1], b[0])
        combined = glitch_scanline_frames(a[-1], b[0])
        loading = [loading_frame(a[i], i) for i in range(90)]
        loading_transition = glitch_scanline_frames(loading[-1], b[0])
        full = loading + loading_transition + b

        write_sequence(temp / "pose-03", a)
        write_sequence(temp / "pose-04", b)
        write_sequence(temp / "cut", a + b)
        write_sequence(temp / "glitch", a + glitch + b)
        write_sequence(temp / "scanline", a + scanline + b)
        write_sequence(temp / "combined", a + combined + b)
        write_sequence(temp / "loading", loading)
        write_sequence(temp / "full", full)

        make_gif(temp / "pose-03", GIFS / "pose-03-idle.gif")
        make_gif(temp / "pose-04", GIFS / "pose-04-idle.gif")
        make_gif(temp / "cut", GIFS / "cut.gif")
        make_gif(temp / "glitch", GIFS / "glitch.gif")
        make_gif(temp / "scanline", GIFS / "scanline.gif")
        make_gif(temp / "combined", GIFS / "glitch-scanline.gif")
        make_gif(temp / "loading", GIFS / "pose-03-loading.gif")
        make_gif(temp / "full", GIFS / "glitch-scanline-full.gif")

        # 5x4 keyframe contact sheet.
        sheet = temp / "sheet"
        sheet.mkdir()
        picks = [
            ("01-pose03-001", a[0]),
            ("02-pose03-045", a[44]),
            ("03-pose03-090", a[89]),
            ("04-pose04-001", b[0]),
            ("05-pose04-045", b[44]),
            ("06-cut-pose03-090", a[89]),
            ("07-cut-pose04-001", b[0]),
            ("08-glitch-001", glitch[0]),
            ("09-glitch-004", glitch[3]),
            ("10-glitch-007", glitch[6]),
            ("11-glitch-010", glitch[9]),
            ("12-glitch-012", glitch[11]),
            ("13-scan-003", scanline[2]),
            ("14-scan-006", scanline[5]),
            ("15-scan-009", scanline[8]),
            ("16-scan-012", scanline[11]),
            ("17-scan-015", scanline[14]),
            ("18-pose04-090", b[89]),
            ("19-blank", [BG] * (W * H)),
            ("20-blank", [BG] * (W * H)),
        ]
        for name, pixels in picks:
            write_ppm(sheet / (name + ".ppm"), pixels)
        subprocess.run(
            [
                "montage",
                "-label",
                "%f",
                "-tile",
                "5x4",
                "-geometry",
                "+6+6",
                "-background",
                "#11111a",
                "-fill",
                "white",
            ]
            + sorted(str(path) for path in sheet.iterdir())
            + [str(OUT / "contact-sheet.png")],
            check=True,
        )

        sheet2 = temp / "sheet2"
        sheet2.mkdir()
        picks2 = [(index + 1, combined[index]) for index in (0, 3, 6, 9, 12, 15)]
        for label, pixels in picks2:
            write_ppm(sheet2 / ("%02d-combined-%03d.ppm" % (label, label)), pixels)
        subprocess.run(
            [
                "montage",
                "-label",
                "%f",
                "-tile",
                "3x2",
                "-geometry",
                "+6+6",
                "-background",
                "#11111a",
                "-fill",
                "white",
            ]
            + sorted(str(path) for path in sheet2.iterdir())
            + [str(OUT / "contact-sheet-glitch-scanline.png")],
            check=True,
        )

        sheet3 = temp / "sheet3"
        sheet3.mkdir()
        picks3 = [
            ("01-loading-001", loading[0]),
            ("02-loading-030", loading[29]),
            ("03-loading-060", loading[59]),
            ("04-loading-090", loading[89]),
            ("05-transition-001", loading_transition[0]),
            ("06-transition-007", loading_transition[6]),
            ("07-transition-013", loading_transition[12]),
            ("08-transition-018", loading_transition[17]),
            ("09-clear-001", b[0]),
            ("10-clear-045", b[44]),
            ("11-clear-090", b[89]),
            ("12-blank", [BG] * (W * H)),
        ]
        for label, pixels in picks3:
            write_ppm(sheet3 / (label + ".ppm"), pixels)
        subprocess.run(
            [
                "montage",
                "-label",
                "%f",
                "-tile",
                "4x3",
                "-geometry",
                "+6+6",
                "-background",
                "#11111a",
                "-fill",
                "white",
            ]
            + sorted(str(path) for path in sheet3.iterdir())
            + [str(OUT / "contact-sheet-loading.png")],
            check=True,
        )
    finally:
        shutil.rmtree(temp, ignore_errors=True)

    cards = [
        ("pose-03-idle.gif", "pose-03-idle", "asset · 160×90 · 90f / 3.00s"),
        ("pose-04-idle.gif", "pose-04-idle", "asset · 160×90 · 90f / 3.00s"),
        ("cut.gif", "cut", "90f pose-03 → 90f pose-04; hard cut at 3.00s"),
        ("glitch.gif", "glitch", "90f → 12f / 0.40s glitch → 90f"),
        ("scanline.gif", "scanline", "90f → 15f / 0.50s wipe → 90f"),
        ("glitch-scanline.gif", "glitch + scanline", "90f → 18f / 0.60s combined → 90f"),
        ("pose-03-loading.gif", "pose-03 loading", "90f pose-03, every frame glitched/blurred"),
        ("glitch-scanline-full.gif", "loading → clear", "90f loading + 18f transition + 90f clear"),
    ]
    card_html = "\n".join(
        """    <figure><img src="gifs/{file}" width="160" height="180" alt="{title}">
      <figcaption><b>{title}</b><br>{note}</figcaption></figure>""".format(
            file=html.escape(file), title=html.escape(title), note=html.escape(note)
        )
        for file, title, note in cards
    )
    page = """<!doctype html>
<html lang="zh">
<meta charset="utf-8">
<title>Shot 1 character contact</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; background: #11111a; color: #e8ecf5;
         font: 14px/1.45 ui-monospace, SFMono-Regular, Menlo, monospace; }}
  header {{ padding: 24px 28px 8px; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  p {{ margin: 4px 0; color: #9aa0b5; }}
  .contact {{ display: block; max-width: 100%; margin: 12px 0; border: 1px solid #2c2c42; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
           gap: 18px; padding: 18px 28px 40px; }}
  figure {{ margin: 0; background: #171724; border: 1px solid #2c2c42;
            padding: 10px; border-radius: 6px; }}
  figure img {{ display: block; width: 160px; max-width: 100%; height: auto;
                image-rendering: pixelated; margin: 0 auto 8px; }}
  figcaption {{ color: #9aa0b5; font-size: 12px; }}
  figcaption b {{ color: #7ad7ff; font-weight: 600; }}
</style>
<header>
  <h1>Shot 1 character contact</h1>
  <p>pose-03-idle → pose-04-idle · keyed preview on the scene's dark background.</p>
  <p>资产：160×90 cell · 90 帧 / 3.00 s / 30 fps，两段都是 idle。</p>
  <img class="contact" src="contact-sheet-loading.png" alt="loading, transition, clear keyframes">
  <img class="contact" src="contact-sheet-glitch-scanline.png" alt="combined glitch + scanline keyframes">
  <img class="contact" src="contact-sheet.png" alt="contact sheet">
</header>
<div class="grid">
{cards}
</div>
</html>
""".format(cards=card_html)
    (OUT / "character-contact.html").write_text(page, encoding="utf-8")
    (OUT / "README.md").write_text(
        "# Shot 1 character contact\n\n"
        "- pose-03-idle: 160x90, 90f / 3.00s\n"
        "- pose-04-idle: 160x90, 90f / 3.00s\n"
        "- cut.gif: 90f + 90f, hard cut\n"
        "- glitch.gif: 90f + 12f (0.40s) + 90f\n"
        "- scanline.gif: 90f + 15f (0.50s) + 90f\n"
        "- glitch-scanline.gif: 90f + 18f (0.60s) + 90f, combined\n"
        "- pose-03-loading.gif: 90f, every pose-03 frame glitched/blurred\n"
        "- glitch-scanline-full.gif: 90f loading + 18f transition + 90f clear\n",
        encoding="utf-8",
    )
    print("wrote", OUT / "character-contact.html")


if __name__ == "__main__":
    main()
