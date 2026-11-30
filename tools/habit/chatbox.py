# -*- coding: utf-8 -*-
"""Chat-window scene compositor for the habit chain (160x90 cells, 320x180 px).

The window is drawn from primitives; the portrait pane takes a quantized
portrait PPM where pure magenta (255,0,255) marks transparency. Nothing here
reads the clock: the same inputs give the same bytes.
"""

INK = (22, 24, 42)
INK_SOFT = (62, 66, 98)
WHITE = (252, 252, 255)
SILVER = (231, 235, 247)
SKIN = (255, 226, 210)
COBALT = (45, 90, 255)
COBALT_DP = (0, 56, 140)
VIOLET = (150, 95, 215)
PINK = (255, 111, 165)
PINK_LT = (255, 196, 214)
GOLD = (255, 214, 120)

WIN_BG = (198, 199, 214)
WIN_LT = (236, 237, 245)
WIN_DK = (120, 122, 146)
WIN_DP = (76, 78, 100)
LIST_BG = (246, 246, 252)
PANE_A = (120, 204, 220)
PANE_B = (188, 166, 220)
PANE_C = (246, 241, 252)
MAGENTA = (255, 0, 255)

FONT = {
 'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 10001 11110 10001 10001 11110',
 'C': '01110 10001 10000 10000 10000 10001 01110', 'D': '11110 10001 10001 10001 10001 10001 11110',
 'E': '11111 10000 10000 11110 10000 10000 11111', 'F': '11111 10000 10000 11110 10000 10000 10000',
 'G': '01110 10001 10000 10111 10001 10001 01111', 'H': '10001 10001 10001 11111 10001 10001 10001',
 'I': '01110 00100 00100 00100 00100 00100 01110', 'J': '00111 00010 00010 00010 00010 10010 01100',
 'K': '10001 10010 10100 11000 10100 10010 10001', 'L': '10000 10000 10000 10000 10000 10000 11111',
 'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 11001 10101 10011 10001 10001 10001',
 'O': '01110 10001 10001 10001 10001 10001 01110', 'P': '11110 10001 10001 11110 10000 10000 10000',
 'Q': '01110 10001 10001 10001 10101 10010 01101', 'R': '11110 10001 10001 11110 10100 10010 10001',
 'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100',
 'U': '10001 10001 10001 10001 10001 10001 01110', 'V': '10001 10001 10001 10001 10001 01010 00100',
 'W': '10001 10001 10001 10101 10101 11011 10001', 'X': '10001 10001 01010 00100 01010 10001 10001',
 'Y': '10001 10001 01010 00100 00100 00100 00100', 'Z': '11111 00001 00010 00100 01000 10000 11111',
 '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
 '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11111 00010 00100 00010 00001 10001 01110',
 '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
 '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
 '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
 ' ': '00000 00000 00000 00000 00000 00000 00000', ':': '00000 00100 00100 00000 00100 00100 00000',
 '.': '00000 00000 00000 00000 00000 00110 00110', '?': '01110 10001 00001 00010 00100 00000 00100',
 '!': '00100 00100 00100 00100 00100 00000 00100', '-': '00000 00000 00000 11111 00000 00000 00000',
 '/': '00001 00001 00010 00100 01000 10000 10000', "'": '00100 00100 01000 00000 00000 00000 00000',
 '+': '00000 00100 00100 11111 00100 00100 00000', '=': '00000 00000 11111 00000 11111 00000 00000',
 ',': '00000 00000 00000 00000 00100 00100 01000', '(': '00010 00100 01000 01000 01000 00100 00010',
 ')': '01000 00100 00010 00010 00010 00100 01000', '#': '01010 01010 11111 01010 11111 01010 01010',
 '*': '00000 10101 01110 11111 01110 10101 00000',
}
FONT3 = {
 '0': '111 101 101 101 111', '1': '010 110 010 010 111', '2': '111 001 111 100 111',
 '3': '111 001 111 001 111', '4': '101 101 111 001 001', '5': '111 100 111 001 111',
 '6': '111 100 111 101 111', '7': '111 001 010 010 010', '8': '111 101 111 101 111',
 '9': '111 101 111 001 111', ':': '000 010 000 010 000', ' ': '000 000 000 000 000',
}

def read_ppm(path):
    data = open(path, 'rb').read()
    if not data.startswith(b'P6'):
        raise ValueError('%s is not a P6 PPM' % path)
    i, vals = 2, []
    while len(vals) < 3:
        while data[i] in b' \t\r\n':
            i += 1
        if data[i:i + 1] == b'#':
            while data[i:i + 1] not in (b'\n', b'\r'):
                i += 1
            continue
        j = i
        while data[j] not in b' \t\r\n':
            j += 1
        vals.append(int(data[i:j]))
        i = j
    # exactly one whitespace byte separates maxval from the pixel data
    if data[i] in b' \t\r\n':
        i += 1
    w, h, maxval = vals
    if maxval != 255:
        raise ValueError('%s: maxval must be 255' % path)
    raw = data[i:i + w * h * 3]
    if len(raw) != w * h * 3:
        raise ValueError('%s: truncated pixel data' % path)
    return w, h, [tuple(raw[k:k + 3]) for k in range(0, len(raw), 3)]

def write_ppm(path, w, h, pixels):
    body = bytearray()
    for p in pixels:
        body.extend(p)
    with open(path, 'wb') as fh:
        fh.write(b'P6\n%d %d\n255\n' % (w, h) + bytes(body))

class Canvas(object):
    """Layout coords are 1x (320 wide); shapes are drawn as scale x scale blocks."""
    def __init__(self, w, h, scale=1, bg=INK):
        self.w, self.h = w, h
        self.s = scale
        self.buf = [bg] * (w * h)
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = c
    def raw(self, x, y):
        return self.buf[y * self.w + x] if 0 <= x < self.w and 0 <= y < self.h else INK
    def p(self, x, y, c):
        s = self.s
        for dy in range(s):
            for dx in range(s):
                self.px(x * s + dx, y * s + dy, c)
    def g(self, x, y):
        return self.raw(x * self.s, y * self.s)
    def hl(self, y, x0, x1, c):
        for x in range(max(0, x0), min(self.w - 1, x1) + 1):
            self.p(x, y, c)
    def vl(self, x, y0, y1, c):
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            self.p(x, y, c)
    def rc(self, x, y, w, h, c, fill=True):
        if fill:
            for yy in range(y, y + h):
                self.hl(yy, x, x + w - 1, c)
        else:
            self.hl(y, x, x + w - 1, c); self.hl(y + h - 1, x, x + w - 1, c)
            self.vl(x, y, y + h - 1, c); self.vl(x + w - 1, y, y + h - 1, c)
    def tx(self, x, y, s, c, sp=1):
        cx = x
        for ch in s.upper():
            for ry, row in enumerate(FONT.get(ch, FONT[' ']).split(' ')):
                for rx, bit in enumerate(row):
                    if bit == '1':
                        self.p(cx + rx, y + ry, c)
            cx += 5 + sp
    def tx3(self, x, y, s, c):
        cx = x
        for ch in s:
            for ry, row in enumerate(FONT3.get(ch, FONT3[' ']).split(' ')):
                for rx, bit in enumerate(row):
                    if bit == '1':
                        self.p(cx + rx, y + ry, c)
            cx += 4
    def vg(self, x, y, w, h, a, b, d):
        for yy in range(h):
            t = yy / max(1, h - 1)
            if t < 0.5:
                u, p, q = t * 2, a, b
            else:
                u, p, q = (t - 0.5) * 2, b, d
            self.hl(y + yy, x, x + w - 1,
                    tuple(int(p[i] + (q[i] - p[i]) * u) for i in range(3)))

def _bevel(c, x, y, w, h):
    c.hl(y, x, x + w - 1, WIN_LT); c.vl(x, y, y + h - 1, WIN_LT)
    c.hl(y + h - 1, x, x + w - 1, WIN_DP); c.vl(x + w - 1, y, y + h - 1, WIN_DP)

def _handset(c, x, y):
    """White telephone handset (L1-8), 9x7, on the title bar."""
    for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2),
                   (3, 3), (4, 3), (4, 4), (5, 4), (5, 5), (6, 5), (7, 5),
                   (8, 5), (7, 6), (8, 6)]:
        c.p(x + dx, y + dy, WHITE)

def _mini_head(c, x, y):
    """9x9 avatar: silver hair, skin face, violet eyes, pink clip."""
    c.rc(x, y, 9, 9, (210, 216, 236))
    c.hl(y, x, x + 8, WIN_DK); c.vl(x, y, y + 8, WIN_DK)
    c.rc(x + 2, y + 1, 5, 5, SILVER)
    c.rc(x + 3, y + 3, 3, 3, SKIN)
    c.p(x + 3, y + 4, VIOLET); c.p(x + 5, y + 4, VIOLET)
    c.p(x + 1, y + 7, WHITE); c.p(x + 7, y + 7, WHITE)

def draw_frame(portrait_path, messages, cursor, cols, rows, scale=1):
    """Return (w, h, pixels). Layout is 320 x (rows//scale*2), scaled by `scale`."""
    if cols != 320 * scale:
        raise ValueError('chatbox layout is 320 columns at scale %d, got %d'
                         % (scale, cols))
    if rows % scale:
        raise ValueError('rows must be a multiple of scale')
    layout_rows = rows // scale
    if layout_rows not in (90, 120):
        raise ValueError('chatbox needs 90 or 120 layout rows, got %d' % layout_rows)
    H = layout_rows * 2
    w, h, px = read_ppm(portrait_path)
    c = Canvas(320 * scale, H * scale, scale)
    # desktop backdrop
    c.vg(0, 0, 320, H, (52, 58, 112), (86, 96, 160), (34, 38, 72))
    # window body
    c.rc(2, 2, 316, H - 4, WIN_BG)
    c.hl(2, 2, 317, WIN_DP); c.vl(2, 2, H - 3, WIN_DP)
    c.hl(H - 3, 2, 317, (30, 32, 52)); c.vl(317, 2, H - 3, (30, 32, 52))
    _bevel(c, 3, 3, 314, H - 6)
    # title bar
    c.rc(4, 4, 312, 12, COBALT_DP)
    c.hl(4, 4, 315, (36, 92, 208)); c.hl(15, 4, 315, (0, 38, 104))
    _handset(c, 8, 6)
    c.tx(20, 6, 'ELYMS', WHITE)
    c.tx(56, 6, '//', (140, 182, 255))
    c.tx(68, 6, 'CHAT', WHITE)
    for i in range(3):
        bx = 279 + i * 12
        c.rc(bx, 5, 11, 10, WIN_BG)
        c.hl(bx, bx, bx + 10, WIN_LT); c.vl(bx, 5, 14, WIN_LT)
        c.hl(14, bx, bx + 10, WIN_DK); c.vl(bx + 10, 5, 14, WIN_DK)
        if i == 0:
            c.hl(11, bx + 3, bx + 7, INK)
        if i == 1:
            c.rc(bx + 3, 8, 5, 5, INK, fill=False)
    c.tx(303, 6, 'X', (206, 36, 48))
    # menu bar
    c.rc(4, 16, 312, 11, WIN_BG)
    c.tx(10, 18, 'FILE   EDIT   VIEW   HELP', INK)
    c.vl(9, 17, 26, WIN_LT)
    # client area: everything between the menu and the status bar
    status_y = H - 16
    client_h = status_y - 28
    client_bottom = 27 + client_h - 1
    c.rc(4, 27, 312, client_h, LIST_BG)
    c.hl(27, 4, 315, WIN_DP); c.vl(4, 27, client_bottom, WIN_DP)
    c.hl(client_bottom, 4, 315, WIN_LT); c.vl(315, 27, client_bottom, WIN_LT)
    # message list
    list_h = client_h - 16
    list_bottom = 30 + list_h - 1
    input_y = 27 + client_h - 11
    c.rc(7, 30, 111, list_h, WHITE)
    c.hl(30, 7, 117, WIN_DK); c.vl(7, 30, list_bottom, WIN_DK)
    c.hl(list_bottom, 7, 117, WIN_LT); c.vl(117, 30, list_bottom, WIN_LT)
    yy = 33
    for msg in messages:
        if yy + 17 > input_y - 3:
            break
        if msg.get('mine'):
            _mini_head(c, 11, yy)
        else:
            c.rc(11, yy, 9, 9, (208, 212, 226))
            c.hl(yy, 11, 19, WIN_DK); c.vl(11, yy, yy + 8, WIN_DK)
            c.rc(13, yy + 2, 5, 5, (150, 154, 176))
        c.tx3(24, yy + 1, msg.get('time', '19:45'), WIN_DP)
        c.tx(24, yy + 8, msg.get('text', '...'),
             (36, 40, 70) if msg.get('mine') else (92, 96, 124))
        yy += 19
    # scrollbar
    c.rc(113, 31, 6, list_h - 3, (216, 219, 234))
    c.vl(113, 31, list_bottom - 2, WIN_LT)
    c.rc(113, 31, 6, 6, WIN_BG); c.rc(113, list_bottom - 8, 6, 6, WIN_BG)
    c.rc(113, 40, 6, 14, WIN_LT)
    # input line
    c.rc(7, input_y, 111, 9, WHITE)
    c.hl(input_y, 7, 117, WIN_DK); c.vl(7, input_y, input_y + 8, WIN_DK)
    c.hl(input_y + 8, 7, 117, WIN_LT); c.vl(117, input_y, input_y + 8, WIN_LT)
    c.tx(10, input_y + 2, '>', INK_SOFT)
    if cursor:
        c.rc(16, input_y + 2, 1, 5, INK)
    # portrait pane
    pane_h = client_h - 5
    inner_h = pane_h - 2
    c.rc(118, 30, 197, pane_h, WIN_DP)
    c.vg(119, 31, 195, inner_h, PANE_A, PANE_B, PANE_C)
    x0, x1 = 119 * scale + 2, (119 + 195) * scale - 2
    y0, y1 = 31 * scale + 2, (31 + inner_h) * scale - 2
    for j in range(y0, y1, 3):
        for i in range(x0, x1, 2):
            base = c.raw(i, j)
            c.px(i, j, tuple(max(0, v - 12) for v in base))
    pane_w = 195 * scale
    pane_hh = inner_h * scale
    sx = 119 * scale + (pane_w - w) // 2
    sy = 31 * scale + (pane_hh - h)
    for y in range(h):
        for x in range(w):
            p = px[y * w + x]
            if p != MAGENTA:
                c.px(sx + x, sy + y, p)
    # status bar
    c.rc(4, status_y, 312, 11, WIN_BG)
    c.hl(status_y, 4, 315, WIN_LT)
    c.tx(10, status_y + 2, 'ELYMS ONLINE', WIN_DP)
    for i in range(4):
        bh = 2 + i * 2
        c.rc(236 + i * 4, status_y + 8 - bh, 3, bh,
             COBALT if i < 3 else (150, 156, 178))
    c.tx(266, status_y + 2, '19:45', WIN_DP)
    return c.w, c.h, c.buf


def draw_card(portrait_path, cols, rows):
    """Return (w, h, pixels): the portrait alone on the pane gradient, 1:1.

    This is the close-up card: same source crop and palette as the chat window's
    portrait pane, without the window chrome. cols x (rows*2) must equal the
    portrait's own pixel size.
    """
    w, h, px = read_ppm(portrait_path)
    if cols != w or rows * 2 != h:
        raise ValueError('portrait card wants %dx%d px, got grid %dx%d'
                         % (w, h, cols, rows))
    c = Canvas(w, h, 1)
    c.vg(0, 0, w, h, PANE_A, PANE_B, PANE_C)
    for j in range(2, h - 2, 3):
        for i in range(2, w - 2, 2):
            base = c.raw(i, j)
            c.px(i, j, tuple(max(0, v - 12) for v in base))
    for y in range(h):
        for x in range(w):
            p = px[y * w + x]
            if p != MAGENTA:
                c.px(x, y, p)
    return c.w, c.h, c.buf
