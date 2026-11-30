#!/usr/bin/env python3
"""Shot 4 seg 3 concept stills — search the wallpaper logic, then switch.

Three frames:
  search : her terminals look up ~/.config/omarchy and compose elyms.png
  picker : the Omarchy theme carousel (SUPER+CTRL+SHIFT+SPACE), elyms selected
  happy  : the desktop is her wallpaper; a small happy Elyms confirms it

This is a storyboard mock, not the final seg-3 renderer.  The Elyms wallpaper
here is a placeholder built from pose-01-talk; the initiator has the real one.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import prototype_stack as ps  # noqa: E402
from prototype_stack import ROOT, font, draw_text, text_width  # noqa: E402

WORK = ROOT / "work/shot4/wallpaper"
BUNDLE = ROOT / "assets/bundles/shot0-2026-11-13"
POSE = BUNDLE / "units/pose-01-talk/frames"
HAPPY = BUNDLE / "units/pose-05-boil/frames"
WALL = 1920, 1080

THEME_PREVIEWS = [
    ("catppuccin", "/usr/share/omarchy/themes/catppuccin/preview.png"),
    ("gruvbox", "/usr/share/omarchy/themes/gruvbox/preview.png"),
    ("nanally", str(Path.home() / ".config/omarchy/themes/nanally/preview.jpeg")),
    ("elyms", None),
    ("stellarblade", str(Path.home() / ".config/omarchy/themes/stellarblade/preview.jpg")),
    ("nord", "/usr/share/omarchy/themes/nord/preview.png"),
    ("kanagawa", "/usr/share/omarchy/themes/kanagawa/preview.png"),
]

MOCHA = ps.THEMES["mocha"]
RED = ps.THEMES["red"]


def pose_frame(index=45):
    return Image.open(POSE / ("%04d.ppm" % index)).convert("RGB")


def happy_frame(index=1):
    return Image.open(HAPPY / ("%04d.ppm" % index)).convert("RGB")


NANALLY_FALLBACK = ROOT / "work/shot3/assets/wallpaper-nanally.jpeg"


def load_preview(name, path):
    if name == "elyms":
        return clean_wallpaper()
    candidates = [path, str(NANALLY_FALLBACK)]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Image.open(candidate)
    img = Image.new("RGB", (480, 270), (40, 36, 70))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 180, 480, 270), fill=(60, 52, 100))
    d.text((20, 120), name, font=font(24, True), fill=(230, 220, 245))
    return img


def clean_wallpaper(index=45):
    """1920x1080 Elyms wallpaper: centre full pose, sides mirrored 2x."""
    W, H = WALL
    frame = pose_frame(index)
    center = frame.resize((960, 1080), Image.NEAREST)
    out = Image.new("RGB", (W, H), (8, 8, 12))
    left = frame.crop((0, 0, 40, 180)).resize((480, 1080), Image.NEAREST)
    out.paste(ImageOps.mirror(left), (0, 0))
    out.paste(center, (480, 0))
    right = frame.crop((120, 0, 160, 180)).resize((480, 1080), Image.NEAREST)
    out.paste(ImageOps.mirror(right), (1440, 0))
    out = out.convert("RGBA")

    # bottom fade + wordmark
    grad = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(260):
        a = int(190 * (y / 259) ** 1.4)
        gd.line((0, y, W, y), fill=(6, 6, 10, a))
    out.alpha_composite(grad, (0, H - 260))
    d = ImageDraw.Draw(out)
    draw_text(d, (48, H - 54), "ELYMS", 42, (245, 240, 250), True)
    draw_text(d, (48, H - 82), "一个只看着你的桌面", 17,
              (202, 190, 225))
    draw_text(d, (W - 330, H - 54), "你不许看她！", 24, (255, 122, 150), True)
    # faint scanline / vignette so it still belongs to the film
    arr = out.convert("RGB")
    d = ImageDraw.Draw(arr)
    for y in range(0, H, 4):
        d.line((0, y, W, y), fill=(0, 0, 0), width=1)
    arr = Image.blend(arr, out.convert("RGB"), 0.82)
    return arr


def window(base, rect, title, lines, theme=MOCHA, alpha=246, size=16):
    """Small terminal window for the storyboard mocks."""
    x0, y0, x1, y1 = [int(v) for v in rect]
    w, h = x1 - x0, y1 - y0
    title_h = 30
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10,
                        fill=theme["bg"] + (alpha,),
                        outline=theme["border"] + (255,), width=1)
    d.rounded_rectangle((0, 0, w - 1, title_h * 2), radius=10,
                        fill=theme["title"] + (250,))
    d.rectangle((0, title_h, w - 1, title_h * 2),
                fill=theme["title"] + (250,))
    for i, color in enumerate((theme["warn"], theme["gold"], theme["ok"])):
        cx = 14 + i * 13
        d.ellipse((cx - 3, 12, cx + 3, 18), fill=color + (235,))
    draw_text(d, (56, 21), title, 13, theme["dim"], True)

    y = title_h + size + 12
    for line in lines:
        if isinstance(line, tuple):
            text, color = line
        else:
            text, color = line, theme["fg"]
        if y > h - 8:
            break
        draw_text(d, (14, y), text, size, color)
        y += int(size * 1.55)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10,
                        outline=theme["border"] + (255,), width=1)
    sh = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((20, 24, 20 + w, 24 + h), radius=12,
                         fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    base.alpha_composite(sh, (x0 - 20, y0 - 20))
    base.alpha_composite(layer, (x0, y0))


def search_still():
    base = clean_wallpaper().convert("RGBA")
    base = ImageEnhance.Brightness(base).enhance(0.58)
    # a faint mosaic of her own render sits under the search
    window(base, (80, 100, 760, 430), "elyms@nanally: ~/themes",
           [("$ grep -R wallpaper ~/.config/omarchy | head", MOCHA["fg"]),
            ("omarchy/theme-set:  background_link", MOCHA["dim"]),
            ("omarchy/image-picker:  source=themes", MOCHA["dim"]),
            ("$ ls ~/.config/omarchy/themes", MOCHA["fg"]),
            ("nanally/   stellarblade/   elyms/", MOCHA["accent"]),
            ("$ cat elyms/colors.toml", MOCHA["fg"]),
            ("accent = \"#cba6f7\"", MOCHA["ok"]),
            ("background = \"#11111b\"", MOCHA["ok"])],
           theme=MOCHA)
    window(base, (1160, 520, 1840, 900), "wallpaper compose",
           [("$ magick compose.py --pose pose-01-talk", MOCHA["fg"]),
            ("tiles:  face ....... ok", MOCHA["dim"]),
            ("tiles:  sleeve.L ... ok", MOCHA["dim"]),
            ("tiles:  sleeve.R ... ok", MOCHA["dim"]),
            ("writing elyms.png   100%", MOCHA["warn"]),
            ("$ omarchy-theme-set elyms", MOCHA["accent"]),
            ("theme staged: elyms", MOCHA["ok"])],
           theme=RED, alpha=238)
    window(base, (600, 760, 1280, 1010), "render // wallpaper.log",
           [("[50.84] elyms: desktop is mine", MOCHA["fg"]),
            ("[50.90] search: wallpaper.replace", MOCHA["dim"]),
            ("[51.02] compose: pose-01-talk / 160x180", MOCHA["dim"]),
            ("[51.20] output: elyms.png / 1920x1080", MOCHA["ok"])],
           theme=MOCHA, alpha=235)
    window(base, (1470, 70, 1880, 330), "themes",
           [("$ ls ~/.config/omarchy/themes", MOCHA["fg"]),
            ("catppuccin/", MOCHA["dim"]),
            ("nanally/", MOCHA["dim"]),
            ("stellarblade/", MOCHA["dim"]),
            ("elyms/  ←", MOCHA["accent"]),
            ("$ ls elyms/backgrounds", MOCHA["fg"]),
            ("elyms.png", MOCHA["ok"])],
           theme=MOCHA, alpha=240)
    window(base, (50, 862, 430, 1040), "compose",
           [("$ magick compose.py", MOCHA["fg"]),
            ("tiles 14/14", MOCHA["ok"]),
            ("1920x1080  ok", MOCHA["accent"])],
           theme=RED, alpha=235, size=14)
    window(base, (1680, 610, 1930, 820), "elyms.png",
           [("preview", MOCHA["dim"]),
            ("1920x1080", MOCHA["fg"]),
            ("ready.", MOCHA["ok"])],
           theme=MOCHA, alpha=230, size=14)
    window(base, (-120, 400, 330, 900), "gaze.log",
           [("[51.02] WARN gaze", MOCHA["warn"]),
            ("unauthorized target: nanally", MOCHA["fg"]),
            ("[51.03] INFO countermeasure", MOCHA["ok"]),
            ("spawn terminal x 24", MOCHA["dim"])],
           theme=MOCHA, alpha=238, size=14)
    window(base, (900, -40, 1420, 180), "render --all",
           [("$ elyms render --all", MOCHA["fg"]),
            ("tiles 26/26  pose-01-talk", MOCHA["ok"]),
            ("sync 9.231", MOCHA["accent"])],
           theme=RED, alpha=235, size=14)
    window(base, (1360, 1020, 1920, 1260), "wallpaper.log",
           [("[51.20] output elyms.png", MOCHA["ok"]),
            ("[51.21] theme staged: elyms", MOCHA["accent"]),
            ("[51.22] waiting for SUPER+CTRL+SHIFT+SPACE", MOCHA["dim"])],
           theme=MOCHA, alpha=235, size=14)
    out = WORK / "seg3-search.png"
    base.convert("RGB").save(out)
    print(out)


def skew_slice(image, w, h, skew=28):
    img = ImageOps.fit(image.convert("RGB"), (w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w + abs(skew), h), (0, 0, 0, 0))
    for y in range(h):
        shift = int(skew * (1.0 - y / max(1, h - 1)))
        out.paste(img.crop((0, y, w, y + 1)), (shift, y))
    return out


def picker_still():
    W, H = WALL
    bg = clean_wallpaper().filter(ImageFilter.GaussianBlur(7))
    bg = ImageEnhance.Brightness(bg).enhance(0.52).convert("RGBA")
    veil = Image.new("RGBA", (W, H), (7, 7, 12, 120))
    bg.alpha_composite(veil)

    # carousel geometry (close to Omarchy image-picker)
    slice_w, slice_h, spacing, skew = 108, 432, 78, 28
    n = len(THEME_PREVIEWS)
    total = (n - 1) * spacing + slice_w + skew
    start_x = (W - total) // 2
    top = (H - slice_h) // 2 - 8
    selected = 3  # elyms

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # drop shadow behind the deck
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((start_x - 30, top + 40, start_x + total + 30,
                          top + slice_h + 55), radius=22,
                         fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    layer.alpha_composite(sh)

    for i, (name, path) in enumerate(THEME_PREVIEWS):
        src = load_preview(name, path)
        sl = skew_slice(src, slice_w, slice_h, skew)
        x = start_x + i * spacing
        if i < selected:
            x -= (selected - i) * 4
        elif i > selected:
            x += (i - selected) * 4
        a = 255 if i == selected else 210
        if a < 255:
            sl.putalpha(sl.getchannel("A").point(lambda v: int(v * a / 255)))
        layer.alpha_composite(sl, (x, top))
        if i == selected:
            d = ImageDraw.Draw(layer)
            d.rectangle((x - 2, top - 2, x + slice_w + skew + 2,
                         top + slice_h + 2),
                        outline=(245, 238, 250, 240), width=2)

    bg.alpha_composite(layer)
    d = ImageDraw.Draw(bg)
    # labels + key hint
    label = "elyms"
    tw = text_width(label, 26, True)
    draw_text(d, ((W - tw) / 2, top + slice_h + 44), label, 26,
              (245, 240, 250), True)
    sub = "THEME  ·  elyms  ·  wallpaper"
    sw = text_width(sub, 13, True)
    draw_text(d, ((W - sw) / 2, top + slice_h + 78), sub, 13, (160, 160, 185),
              True)
    hint = "SUPER + CTRL + SHIFT + SPACE"
    hw = text_width(hint, 13, True)
    d.rounded_rectangle(((W - hw) / 2 - 16, top + slice_h + 112,
                         (W + hw) / 2 + 16, top + slice_h + 142),
                        radius=15, fill=(25, 25, 34, 230),
                        outline=(80, 80, 100, 220))
    draw_text(d, ((W - hw) / 2, top + slice_h + 133), hint, 13,
              (230, 220, 245), True)
    draw_text(d, (44, 40), "OMARCHY // themes", 14, (160, 160, 185), True)
    draw_text(d, (W - 250, 40), "←  →    ⏎    esc", 14, (160, 160, 185), True)
    out = WORK / "seg3-picker.png"
    bg.convert("RGB").save(out)
    print(out)


def happy_still():
    W, H = WALL
    base = clean_wallpaper(60).convert("RGBA")
    # small happy Elyms card bottom-right
    img = happy_frame(1)
    card_w, card_h = 340, 408
    card = img.resize((card_w, card_h), Image.NEAREST).convert("RGBA")
    x0, y0 = W - card_w - 64, H - card_h - 96
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((x0 - 10, y0 - 10, x0 + card_w + 10,
                          y0 + card_h + 10), radius=18,
                         fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(sh)
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, card_w - 1, card_h - 1),
                                           radius=14, fill=255)
    card.putalpha(mask)
    base.alpha_composite(card, (x0, y0))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=14,
                        outline=(38, 38, 52, 255), width=2)
    label = "ELYMS  ·  happy"
    lw = text_width(label, 15, True)
    d.rounded_rectangle((x0, y0 - 36, x0 + lw + 24, y0 - 8), radius=14,
                        fill=(24, 24, 34, 235),
                        outline=(70, 70, 92, 255), width=1)
    draw_text(d, (x0 + 12, y0 - 16), label, 15, (245, 240, 250), True)

    # toast
    tx0, ty0, tx1, ty1 = 70, 74, 640, 190
    d.rounded_rectangle((tx0, ty0, tx1, ty1), radius=12,
                        fill=(24, 24, 34, 236),
                        outline=(70, 70, 92, 255), width=1)
    draw_text(d, (tx0 + 18, ty0 + 32), "✓ theme set: elyms", 20,
              (166, 227, 161), True)
    draw_text(d, (tx0 + 18, ty0 + 64), "wallpaper  →  elyms.png  ·  1920×1080",
              14, (166, 173, 200))
    draw_text(d, (tx0 + 18, ty0 + 90), "SUPER + CTRL + SHIFT + SPACE", 13,
              (180, 180, 205))
    out = WORK / "seg3-happy.png"
    base.convert("RGB").save(out)
    print(out)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    search_still()
    picker_still()
    happy_still()


if __name__ == "__main__":
    main()
