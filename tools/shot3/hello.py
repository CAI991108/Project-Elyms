"""The 'hello hello' effect: pixelated, chromatic, terminal-native."""

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import palette as P
import tui

SCRAMBLE = "█▓▒░#%&@$?!*+=~^<>/\\|0123456789ABCDEFGHJKLMNPQRSTUVWXYZ"

GRADIENT = [P.RED, P.PINK, P.MAUVE, P.LAVENDER, P.BLUE,
            P.SAPPHIRE, P.SKY, P.TEAL, P.MAUVE, P.PINK, P.BLUE]


def _glyph(ch, size, color, pixel=4, white=False):
    # fixed cell so scramble and final text share one line width
    small = max(8, size // pixel)
    ft = tui.font(small, bold=True)
    cell = max(6, int(math.ceil(size * 0.60)) // pixel)
    height = small + 4
    img = Image.new("RGBA", (cell, height), (0, 0, 0, 0))
    if ch != " ":
        draw = ImageDraw.Draw(img)
        fill = (255, 255, 255, 255) if white else P.rgba(color)
        tw = ft.getlength(ch)
        draw.text(((cell - tw) / 2, 2), ch, font=ft, fill=fill, anchor="lt",
                  stroke_width=1, stroke_fill=fill)
    return img.resize((cell * pixel, height * pixel), Image.NEAREST)


def _line_image(text, size, colors, white=False, pixel=4, spacing=0):
    glyphs = [_glyph(ch, size, colors[i % len(colors)], pixel, white)
              for i, ch in enumerate(text)]
    width = sum(g.width for g in glyphs) + spacing * (len(glyphs) - 1)
    height = max(g.height for g in glyphs)
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    x = 0
    for g in glyphs:
        out.alpha_composite(g, (x, (height - g.height) // 2))
        x += g.width + spacing
    return out


def _gradient_mask(text_img, colors):
    w, h = text_img.size
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(grad)
    n = len(colors)
    for y in range(h):
        # vertical gradient, a little horizontal tilt
        idx = int((y / max(1, h - 1)) * (n - 1))
        c = P.rgb(colors[min(n - 1, idx)])
        draw.line((0, y, w, y), fill=c + (255,))
    out = grad.copy()
    out.putalpha(text_img.getchannel("A"))
    return out


def _slices(img, amount, frame, scale=1.0):
    if amount <= 0.01:
        return img
    w, h = img.size
    out = img.copy()
    rng = random.Random(4100 + frame * 17)
    for _ in range(int(2 + amount * 7)):
        y = rng.randrange(0, h)
        band = rng.randrange(3, max(4, int((8 + amount * 26) * scale)))
        dx = rng.randrange(
            -max(2, int(amount * 16 * scale)),
            max(3, int(amount * 16 * scale)))
        region = out.crop((0, y, w, min(h, y + band)))
        clear = Image.new("RGBA", region.size, (0, 0, 0, 0))
        out.paste(clear, (0, y))
        out.alpha_composite(region, (dx, y))
    return out


def _scanlines(img, floor=0.72, scale=1.0):
    arr = img.copy()
    px = arr.load()
    step = max(2, int(round(4 * scale)))
    for y in range(arr.height):
        if y % step == 0:
            for x in range(arr.width):
                r, g, b, a = px[x, y]
                if a:
                    px[x, y] = (int(r * floor), int(g * floor), int(b * floor), a)
    return arr


def _chromatic(img, dx):
    if dx <= 0:
        return img
    r, g, b, a = img.split()
    r = ImageChops.offset(r, -dx, 0)
    b = ImageChops.offset(b, dx, 0)
    return Image.merge("RGBA", (r, g, b, a))


def render_line(t, lock, glitch, frame, size=116, text="hello hello",
                pixel=4, scale=1.0):
    """Return the RGBA line.  lock is 0..1; glitch is 0..1."""
    chars = []
    colors = []
    flash = set()
    for index, target in enumerate(text):
        lock_at = 0.05 + (index / max(1, len(text) - 1)) * 0.80
        is_locked = lock >= lock_at
        if is_locked:
            ch = target
            colors.append(GRADIENT[index % len(GRADIENT)])
            if lock - lock_at < 0.06:
                flash.add(index)
        else:
            rng = random.Random(9100 + frame * 31 + index * 7)
            ch = rng.choice(SCRAMBLE) if target != " " else " "
            colors.append(GRADIENT[(index + frame) % len(GRADIENT)])
        chars.append(ch)
    line = _line_image("".join(chars), size, colors, pixel=pixel, spacing=0)
    if flash:
        white = _line_image("".join(chars), size, [P.ROSEWATER] * len(chars),
                            white=True, pixel=pixel, spacing=0)
        line = Image.blend(line, white, 0.55)
    colored = _gradient_mask(line, colors)
    # white-hot core so the neon word still reads as a foreground object
    core = _line_image("".join(chars), size, [P.ROSEWATER] * len(chars),
                      white=True, pixel=pixel, spacing=0)
    core.putalpha(core.getchannel("A").point(lambda v: int(v * 0.22)))
    colored.alpha_composite(core)

    pad = max(4, int(round(8 * scale)))
    composed = Image.new("RGBA", (line.width + pad * 2, line.height + pad * 2),
                         (0, 0, 0, 0))
    # dark drop shadow
    shadow = Image.new("RGBA", line.size, P.rgba(P.CRUST, 220))
    shadow.putalpha(colored.getchannel("A").point(lambda v: int(v * 0.75)))
    composed.alpha_composite(
        shadow, (pad + int(round(3 * scale)), pad + int(round(scale))))
    # neon halo
    glow = colored.filter(ImageFilter.GaussianBlur(
        max(1, int(round(13 * scale)))))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.45)))
    composed.alpha_composite(glow, (pad, pad))
    composed.alpha_composite(glow, (pad, pad))
    # chromatic fringe
    composed.alpha_composite(
        _chromatic(colored, int(round((2 + glitch * 4) * scale))),
        (pad, pad))
    composed = _slices(composed, glitch, frame, scale)
    composed = _scanlines(composed, 0.82, scale)
    return composed


def draw(canvas, center_x, top, t, lock, glitch, frame, size=104,
         alpha=1.0):
    s = getattr(canvas, "scale", 1.0)
    size_px = max(8, int(round(size * s)))
    pixel = max(2, int(round(4 * s)))
    line = render_line(t, lock, glitch, frame, size_px, pixel=pixel, scale=s)
    if alpha < 0.999:
        a = line.getchannel("A").point(lambda v: int(v * alpha))
        line.putalpha(a)
    x = int(round(center_x * s - line.width / 2))
    canvas.img.alpha_composite(line, (x, int(round(top * s))))
    return line
