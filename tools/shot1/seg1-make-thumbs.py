#!/usr/bin/env python3
"""Build small RGB thumbnails for the Prism TUI variants.

Reads the 148 awake-loading frames used by segment 1 and writes:
  - 32x36 thumbnail per frame (framebuffer preview, half-block = 32x18 cells)
  - 12x12 thumbnail per frame (contact wall)
"""

import struct
from pathlib import Path

from paths import WORK

HERE = Path(__file__).resolve().parent
SRC = WORK / "bundles/shot1-char-v1/units/awake-loading/frames"
CACHE = WORK / "cache"
OUT = CACHE / "seg1-thumbs.bin"
FRAMES = 148
FW, FH = 32, 36
TW, TH = 12, 12
MAGIC = b"S1TH"


def read_ppm(path):
    data = path.read_bytes()
    head, body = data.split(b"\n255\n", 1)
    magic, size = head.split(b"\n", 1)
    width, height = map(int, size.split())
    assert magic == b"P6" and width == 160 and height == 180
    return body


def sample(body, sx, sy):
    i = (sy * 160 + sx) * 3
    return body[i], body[i + 1], body[i + 2]


def average(body, x0, y0, x1, y1):
    r = g = b = n = 0
    for sy in range(y0, y1):
        row = sy * 160
        for sx in range(x0, x1):
            i = (row + sx) * 3
            r += body[i]
            g += body[i + 1]
            b += body[i + 2]
            n += 1
    return bytes((r // n, g // n, b // n))


def framebuffer_thumb(body):
    out = bytearray()
    for ty in range(FH):
        y0 = ty * 5
        for tx in range(FW):
            out += average(body, tx * 5, y0, tx * 5 + 5, y0 + 5)
    return bytes(out)


def contact_thumb(body):
    out = bytearray()
    for ty in range(TH):
        sy = min(179, int((ty + 0.5) * 180 / TH))
        for tx in range(TW):
            sx = min(159, int((tx + 0.5) * 160 / TW))
            out += bytes(sample(body, sx, sy))
    return bytes(out)


def main():
    CACHE.mkdir(exist_ok=True)
    frames = [read_ppm(SRC / ("%04d.ppm" % (i + 1))) for i in range(FRAMES)]
    with OUT.open("wb") as fh:
        fh.write(struct.pack("<4sBHHHHH", MAGIC, 1, FRAMES, FW, FH, TW, TH))
        for body in frames:
            fh.write(framebuffer_thumb(body))
            fh.write(contact_thumb(body))
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
