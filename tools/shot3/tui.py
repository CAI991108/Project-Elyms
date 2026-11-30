"""Small Pillow TUI kit: Catppuccin cells, panels, chat widgets.

The renderer deliberately draws at pixel coordinates rather than emulating a
terminal.  Text still comes from JetBrainsMono Nerd Font, so the result keeps
the shot1 terminal voice while allowing chat UI chrome that a real 80-column
TUI could not lay out.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import palette as P

FONT_DIR = "/usr/share/fonts/TTF"
FONT_REG = FONT_DIR + "/JetBrainsMonoNerdFont-Regular.ttf"
FONT_BOLD = FONT_DIR + "/JetBrainsMonoNerdFont-Bold.ttf"
FONT_CJK = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"

_FONTS = {}
UI_SCALE = 1.15


def font(size, bold=False, cjk=False):
    key = (size, bold, cjk)
    if key not in _FONTS:
        if cjk:
            _FONTS[key] = ImageFont.truetype(FONT_CJK, size, index=2)
        else:
            _FONTS[key] = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    return _FONTS[key]


def clamp(value, lo=0.0, hi=1.0):
    return lo if value < lo else hi if value > hi else value


def smooth(value):
    value = clamp(value)
    return value * value * (3.0 - 2.0 * value)


def span(t, start, end):
    if end <= start:
        return 1.0 if t >= end else 0.0
    return smooth((t - start) / (end - start))


def ease_out(value):
    value = clamp(value)
    return 1.0 - (1.0 - value) ** 3


def ease_in_out(value):
    value = clamp(value)
    return 0.5 - 0.5 * math.cos(math.pi * value)


def lerp(a, b, amount):
    return a + (b - a) * amount


def lerp_rect(a, b, amount):
    return tuple(int(round(lerp(a[i], b[i], amount))) for i in range(4))


def rect_wh(rect):
    return rect[2] - rect[0], rect[3] - rect[1]


def inset(rect, dx, dy=None):
    dy = dx if dy is None else dy
    return (rect[0] + dx, rect[1] + dy, rect[2] - dx, rect[3] - dy)


def scaled(size, scale=1.0):
    return max(8, int(round(size * UI_SCALE * scale)))


class Canvas:
    def __init__(self, width=1920, height=1080, background=(0, 0, 0, 255),
                 scale=1.0):
        self.w = width
        self.h = height
        self.scale = scale
        self.img = Image.new("RGBA", (width, height), background)
        self.draw = ImageDraw.Draw(self.img)

    # ------------------------------------------------------------- geometry
    def sx(self, value):
        return int(round(value * self.scale))

    def sy(self, value):
        return int(round(value * self.scale))

    def srect(self, rect):
        return tuple(int(round(v * self.scale)) for v in rect)

    def sxy(self, xy):
        return (int(round(xy[0] * self.scale)),
                int(round(xy[1] * self.scale)))

    # ------------------------------------------------------------------ text
    def text(self, xy, value, color=P.TEXT, size=15, bold=False, cjk=False,
             alpha=255, spacing=0, anchor="la", stroke=0):
        if not value:
            return 0
        ft = font(scaled(size, self.scale), bold, cjk)
        fill = P.rgba(color) if isinstance(color, str) else color
        fill = fill[:3] + (int(alpha),)
        sxy = self.sxy(xy)
        spacing_px = spacing * self.scale
        stroke_px = int(round(stroke * self.scale))
        if alpha < 255:
            layer = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            self._draw_text(ld, sxy, value, fill, ft, spacing_px, anchor,
                            stroke_px)
            self.img.alpha_composite(layer)
        else:
            self._draw_text(self.draw, sxy, value, fill, ft, spacing_px,
                            anchor, stroke_px)
        return ft.getlength(value) / self.scale + spacing * max(
            0, len(value) - 1)

    def _draw_text(self, draw, xy, value, fill, ft, spacing, anchor, stroke):
        if not spacing:
            draw.text(xy, value, font=ft, fill=fill, anchor=anchor,
                      stroke_width=stroke, stroke_fill=fill)
            return
        x, y = xy
        for index, ch in enumerate(value):
            draw.text((x, y), ch, font=ft, fill=fill, anchor=anchor,
                      stroke_width=stroke, stroke_fill=fill)
            x += ft.getlength(ch) + spacing

    def text_width(self, value, size=15, bold=False, cjk=False, spacing=0):
        ft = font(scaled(size, self.scale), bold, cjk)
        if not spacing:
            return ft.getlength(value) / self.scale
        total = sum(ft.getlength(ch) + spacing * self.scale for ch in value)
        return (total - spacing * self.scale) / self.scale

    def text_height(self, size=15, cjk=False):
        return font(scaled(size, self.scale), False, cjk).getbbox("Ag")[3] / self.scale

    def wrap(self, value, max_width, size=15, cjk=False):
        ft = font(scaled(size, self.scale), False, cjk)
        limit = max_width * self.scale
        lines, current = [], ""
        for ch in value:
            if ch == "\n":
                lines.append(current)
                current = ""
                continue
            if ft.getlength(current + ch) > limit and current:
                lines.append(current)
                current = ch
            else:
                current += ch
        if current:
            lines.append(current)
        return lines

    # ----------------------------------------------------------------- panels
    def panel(self, rect, color=P.BASE, alpha=235, radius=12, border=None,
              border_alpha=255, border_width=1, top=None, bottom=None,
              shadow=0):
        x0, y0, x1, y1 = self.srect(rect)
        radius = max(0, self.sx(radius))
        if x1 <= x0 or y1 <= y0:
            return
        if shadow:
            sh = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            off = self.sx(5)
            sd.rounded_rectangle((x0, y0 + off, x1, y1 + off), radius=radius,
                                 fill=(0, 0, 0, int(shadow)))
            sh = sh.filter(ImageFilter.GaussianBlur(max(1, self.sx(14))))
            self.img.alpha_composite(sh)

        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        mask = Image.new("L", layer.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            (0, 0, layer.width - 1, layer.height - 1), radius=radius, fill=255)
        if top or bottom:
            c0 = P.rgba(top or color, alpha)
            c1 = P.rgba(bottom or top or color, alpha)
            for yy in range(layer.height):
                amount = yy / max(1, layer.height - 1)
                c = tuple(int(c0[i] + (c1[i] - c0[i]) * amount) for i in range(3))
                ld.line((0, yy, layer.width, yy), fill=c + (255,))
        else:
            ld.rectangle((0, 0, layer.width, layer.height), fill=P.rgba(color, alpha))
        layer.putalpha(mask.point(lambda v: int(v * alpha / 255)))
        self.img.alpha_composite(layer, (x0, y0))

        if border:
            bl = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            bd = ImageDraw.Draw(bl)
            bd.rounded_rectangle((x0, y0, x1, y1), radius=radius,
                                 outline=P.rgba(border, border_alpha),
                                 width=max(1, self.sx(border_width)))
            self.img.alpha_composite(bl)

    def line(self, xy, color=P.SURFACE1, alpha=255, width=1):
        layer = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        if (len(xy) == 4
                and all(isinstance(v, (int, float)) for v in xy)):
            points = [self.sx(xy[0]), self.sy(xy[1]),
                      self.sx(xy[2]), self.sy(xy[3])]
        else:
            points = [self.sxy(point) for point in xy]
        ImageDraw.Draw(layer).line(points, fill=P.rgba(color, alpha),
                                   width=max(1, self.sx(width)))
        self.img.alpha_composite(layer)

    def hline(self, x0, x1, y, color=P.SURFACE1, alpha=255, width=1):
        self.line((x0, y, x1, y), color, alpha, width)

    def vline(self, x, y0, y1, color=P.SURFACE1, alpha=255, width=1):
        self.line((x, y0, x, y1), color, alpha, width)

    def dashed_rect(self, rect, color=P.MAUVE, alpha=220, dash=8, gap=6,
                    width=1):
        x0, y0, x1, y1 = self.srect(rect)
        dash, gap = self.sx(dash), self.sx(gap)
        width = max(1, self.sx(width))
        layer = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        fill = P.rgba(color, alpha)
        for x in range(x0, x1, dash + gap):
            ld.line((x, y0, min(x + dash, x1), y0), fill=fill, width=width)
            ld.line((x, y1, min(x + dash, x1), y1), fill=fill, width=width)
        for y in range(y0, y1, dash + gap):
            ld.line((x0, y, x0, min(y + dash, y1)), fill=fill, width=width)
            ld.line((x1, y, x1, min(y + dash, y1)), fill=fill, width=width)
        self.img.alpha_composite(layer)

    def circle(self, center, radius, color, alpha=255, outline=None, width=1):
        layer = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        x, y = self.sxy(center)
        radius = self.sx(radius)
        ld.ellipse((x - radius, y - radius, x + radius, y + radius),
                   fill=P.rgba(color, alpha) if color else None,
                   outline=P.rgba(outline, alpha) if outline else None,
                   width=max(1, self.sx(width)))
        self.img.alpha_composite(layer)

    def pill(self, rect, label, color=P.SURFACE0, text_color=P.TEXT, alpha=230,
             size=10, bold=False, outline=None):
        self.panel(rect, color, alpha, radius=(rect[3] - rect[1]) // 2,
                   border=outline)
        cx = (rect[0] + rect[2]) // 2
        tw = self.text_width(label, size, bold)
        ts = scaled(size, self.scale) / self.scale
        self.text((cx - tw / 2, (rect[1] + rect[3]) / 2 - ts * 0.62),
                  label, text_color, size, bold)

    def progress(self, rect, fraction, fill=P.MAUVE, track=P.SURFACE0,
                 alpha=230):
        fraction = clamp(fraction)
        x0, y0, x1, y1 = rect
        self.panel(rect, track, alpha, radius=(y1 - y0) // 2)
        if fraction > 0:
            width = max((y1 - y0) // 2, int((x1 - x0) * fraction))
            self.panel((x0, y0, x0 + width, y1), fill, alpha,
                       radius=(y1 - y0) // 2)

    def waveform(self, rect, values, color=P.TEAL, alpha=220, gap=2):
        x0, y0, x1, y1 = rect
        count = max(1, (x1 - x0) // gap)
        mid = (y0 + y1) / 2
        for i in range(count):
            v = values[i % len(values)] if values else 0.1
            h = max(1, int(v * (y1 - y0) / 2))
            x = x0 + i * gap
            self.line((x, mid - h, x, mid + h), color, alpha, 1)

    def avatar(self, rect, label, color=P.MAUVE, text_color=P.CRUST,
               radius=8, size=14, bold=True, alpha=240, ring=None):
        self.panel(rect, color, alpha, radius=radius, border=ring)
        cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        tw = self.text_width(label, size, bold)
        ts = scaled(size, self.scale) / self.scale
        self.text((cx - tw / 2, cy - ts * 0.72), label, text_color, size, bold)

    def badge(self, rect, label, color=P.PINK, text_color=P.CRUST, size=10):
        self.panel(rect, color, 235, radius=5)
        cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        tw = self.text_width(label, size, True)
        ts = scaled(size, self.scale) / self.scale
        self.text((cx - tw / 2, cy - ts * 0.7), label, text_color, size, True)

    def rounded_rect(self, rect, radius=12, outline=None, width=1, fill=None):
        srect = self.srect(rect)
        self.draw.rounded_rectangle(
            srect, radius=max(0, self.sx(radius)),
            outline=P.rgba(outline) if isinstance(outline, str) else outline,
            width=max(1, self.sx(width)),
            fill=P.rgba(fill) if isinstance(fill, str) else fill)

    def polygon(self, points, fill=None, outline=None, width=1):
        pts = [self.sxy(point) for point in points]
        self.draw.polygon(
            pts, fill=P.rgba(fill) if isinstance(fill, str) else fill,
            outline=P.rgba(outline) if isinstance(outline, str) else outline,
            width=max(1, self.sx(width)))

    # --------------------------------------------------------------- clipping
    def clipped(self, rect, draw_fn):
        layer = Canvas(self.w, self.h, (0, 0, 0, 0), scale=self.scale)
        draw_fn(layer)
        x0, y0, x1, y1 = self.srect(rect)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        crop = layer.img.crop((x0, y0, x1, y1))
        self.img.alpha_composite(crop, (x0, y0))

    def composite(self, other, alpha=1.0):
        if alpha >= 0.999:
            self.img.alpha_composite(other.img)
            return
        layer = other.img.copy()
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
        self.img.alpha_composite(layer)


def scanline_values(count, period=5, floor=0.948):
    return [floor if i % period == 0 else 1.0 for i in range(count)]


def seeded_random(seed):
    return random.Random(seed)
