#!/usr/bin/env python3
"""Design-space drawing on a higher-resolution frame.

The shot-4 UI is authored in 1080p screen px.  For the 2560x1440 master the
rects are multiplied by 4/3 but the *type* has to be rendered at 2K, not
upscaled from 1080p (2K-BUILD §5.2).  ``ScaledDraw`` keeps every call site in
design px while the underlying ``ImageDraw`` works on the device image:

    d = ScaledDraw(img_2k, 4 / 3)
    d.rectangle((12, 12, 552, 612))           # -> device (16,16,736,816)
    d.text((x, y), "nvim", font=mono(12))     # -> 16 px glyphs

Those numbers match the 2K tables in ``docs/film/shots/shot-04/2K-BUILD-2026-11-21.md``
(nvim 12 -> 16, lazygit 11 -> 15, pipeline 16 -> 21, picker label 38 -> 51,
radius 12 -> 16, blur 140 -> 187, scanline 4 -> 5).

Text lengths are returned in design px again, so layout code that advances
``x`` by ``textlength(...)`` keeps working unchanged.
"""

from PIL import Image, ImageDraw, ImageFont


def _device_len(value, k):
    return max(1, int(round(value * k)))


class ScaledDraw:
    def __init__(self, im, k=1.0):
        self.im = im
        self.k = float(k)
        self._d = ImageDraw.Draw(im)
        self._fonts = {}

    # ------------------------------------------------------------ geometry
    def _p(self, xy):
        k = self.k
        if k == 1.0:
            return xy
        if len(xy) > 0 and isinstance(xy[0], (tuple, list)):
            return [(x * k, y * k) for x, y in xy]
        return tuple(value * k for value in xy)

    def _w(self, width):
        if self.k == 1.0:
            return width
        return _device_len(width, self.k)

    # --------------------------------------------------------------- fonts
    def _font(self, font):
        if font is None or self.k == 1.0:
            return font
        path = getattr(font, "path", None)
        size = getattr(font, "size", None)
        if path is None or size is None:
            return font
        index = getattr(font, "index", 0)
        key = (path, size, index)
        scaled = self._fonts.get(key)
        if scaled is None:
            scaled = ImageFont.truetype(
                path, _device_len(size, self.k), index=index)
            self._fonts[key] = scaled
        return scaled

    # ------------------------------------------------------------- shapes
    def rectangle(self, xy, fill=None, outline=None, width=1):
        return self._d.rectangle(self._p(xy), fill=fill, outline=outline,
                                 width=self._w(width))

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None,
                          width=1):
        return self._d.rounded_rectangle(
            self._p(xy), radius=_device_len(max(radius, 0.1), self.k),
            fill=fill, outline=outline, width=self._w(width))

    def line(self, xy, fill=None, width=1, joint=None):
        return self._d.line(self._p(xy), fill=fill, width=self._w(width),
                            joint=joint)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        return self._d.ellipse(self._p(xy), fill=fill, outline=outline,
                               width=self._w(width))

    def polygon(self, xy, fill=None, outline=None, width=1):
        return self._d.polygon(self._p(xy), fill=fill, outline=outline,
                               width=self._w(width))

    def point(self, xy, fill=None):
        return self._d.point(self._p(xy), fill=fill)

    # --------------------------------------------------------------- text
    def text(self, xy, text, font=None, **kw):
        if "stroke_width" in kw:
            kw["stroke_width"] = self._w(kw["stroke_width"])
        return self._d.text(self._p(xy), text, font=self._font(font), **kw)

    def textlength(self, text, font=None, **kw):
        return self._d.textlength(
            text, font=self._font(font), **kw) / self.k

    def textbbox(self, xy, text, font=None, **kw):
        box = self._d.textbbox(self._p(xy), text, font=self._font(font), **kw)
        return tuple(value / self.k for value in box)

    # ----------------------------------------------------------- compositing
    def alpha_composite(self, im, dest=(0, 0), source=(0, 0)):
        nw = _device_len(im.width, self.k)
        nh = _device_len(im.height, self.k)
        scaled = im if (nw, nh) == im.size else im.resize(
            (nw, nh), Image.NEAREST)
        self.im.alpha_composite(
            scaled,
            (int(round(dest[0] * self.k)), int(round(dest[1] * self.k))),
            source)
