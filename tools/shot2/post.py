#!/usr/bin/env python3
"""Extract key stills, a labelled contact sheet and posters from the master."""

import subprocess

from PIL import Image, ImageDraw, ImageFont

from profile import get_profile

P = get_profile()
MASTER = P.render("voice")
if not MASTER.exists():
    MASTER = P.render("silent")
TIMES = [0.0, 0.5, 1.0, 1.5, 1.8, 2.05, 2.5, 2.8, 3.4, 4.2, 5.3, 6.1, 6.8]
COLS, TH = 4, (480, 270)
PAD = 8


def grab(t):
    out = P.stills_dir / ("shot2-final-%05.2f.png" % t)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t,
        "-i", str(MASTER), "-frames:v", "1", str(out),
    ], check=True)
    return out


def main():
    P.stills_dir.mkdir(parents=True, exist_ok=True)
    paths = [grab(t) for t in TIMES]
    rows = (len(paths) + COLS - 1) // COLS
    tw, th = TH
    sheet = Image.new("RGB", (COLS * tw + PAD * (COLS + 1),
                              rows * th + PAD * (rows + 1)), (17, 17, 27))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(
        "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf", 18)
    for index, (t, path) in enumerate(zip(TIMES, paths)):
        x = PAD + (index % COLS) * (tw + PAD)
        y = PAD + (index // COLS) * (th + PAD)
        img = Image.open(path).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(img, (x, y))
        draw.rectangle((x, y, x + 86, y + 26), fill=(17, 17, 27))
        draw.text((x + 6, y + 3), "%05.2fs" % t, font=font,
                  fill=(205, 214, 244))
    contact = P.stills_dir / "shot2-contact-final.png"
    sheet.save(contact)
    for t, name in ((2.8, "poster-hello"), (4.2, "poster-greeting")):
        src = P.stills_dir / ("shot2-final-%05.2f.png" % t)
        out = P.render(name).with_suffix(".png")
        Image.open(src).save(out)
    print(contact)


if __name__ == "__main__":
    main()
