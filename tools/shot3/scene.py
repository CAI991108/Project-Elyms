"""Shot 3 — the fake close and the name trap (v3, 2K).

15.23 s, 2560x1440 (4/3 re-render of the 1920x1080 design), 30 fps.  Starts on
the exact shot2 v0.0.2 tail.  The viewer's cursor reaches the close button in
one second, six clicks turn into six X messages, the sixth click tears the
screen while the character types her first line, and the laugh in between
carries a sticker.  BGM + SFX only.

All layout constants below stay in the 1920x1080 design grid; ``tui.Canvas``
scales them by ``S`` (4/3 for 1440p).  Direct PIL operations multiply by S
explicitly.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import characters
import hello
import palette as P
import tui
from paths import BUNDLE, WORK
from profile import get_profile

PF = get_profile()
S = PF.scale
W, H = PF.out_w, PF.out_h
FPS = 30
DURATION = 10.0
FRAMES = 300

# --- clock ---------------------------------------------------------------
CLOCK_START = 19 * 3600 + 46 * 60 + 3   # 19:46:03, shot2 v0.0.2 tail
Q_AT = 4.15
Q_LOCK = 0.90
LAUGH_AT = 5.30
STICKER_PLACE0 = 5.90
STICKER_AT = 6.05
STICKER_LOCK = 6.35
Y_TYPING0 = 7.20
Y_AT = 7.50
Y_LOCK = 0.80

CLICKS = [1.75, 2.10, 2.45, 3.10, 3.50, 3.90]
X_AT = [1.89, 2.24, 2.80, 3.22, 3.62, 3.96]
TYPE_WINDOWS = [(1.77, 1.89), (2.12, 2.24), (2.75, 2.82),
                (3.12, 3.24), (3.52, 3.64), (3.92, 3.98)]
SEND_WINDOWS = [(1.83, 1.95), (2.18, 2.30), (2.80, 2.86),
                (3.18, 3.30), (3.58, 3.70), (3.96, 4.02)]

T_POSE2 = 1.75
T_POSE3 = 2.80
T_POSE4Q = 3.95
T_POSE5 = 5.30

T_CLOSE0 = 2.45
T_CLOSE1 = 2.77
T_NOTIMPL = 2.72
T_TIP0 = 1.55
T_TIP1 = 4.40

# --- layout --------------------------------------------------------------
BOX = (8, 8, 1912, 1072)
RAIL = (8, 48, 76, 1072)
SIDEBAR = (76, 48, 340, 1072)
THREAD = (340, 48, 1252, 1072)
THREAD_VIEW = (340, 172, 1252, 900)
VIEW = (1272, 64, 1884, 1044)
CHAR_INSET = (1323, 120, 1833, 980)
CHAR_ZOOM = 1.03
CHAR_CENTER = (1578, 550)
CARD_W, CARD_H = 510, 860

# content coordinates for the scrollable thread
HELLO_Y = 180
GREET_Y = 584
NAME_Y = 736
X_HDR_Y = 840
X_Y0 = 888
X_STEP = 44
Q_HDR_Y = 1166
Q_BUBBLE_Y = 1206
ST_HDR_Y = 1306
ST_BUBBLE_Y = 1346
ST_IMG = 200
ST_BUBBLE = 216
Y_HDR_Y = 1582
Y_BUBBLE_Y = 1622

SCROLL_KEYS = [(0.00, 0.0), (1.84, 0.0), (1.96, 66), (2.28, 110),
               (2.84, 154), (3.26, 198), (3.66, 242), (3.98, 426),
               (5.90, 686), (7.24, 722), (7.54, 842)]

CURSOR_KEYS = [
    (0.35, (905, 948)), (0.55, (905, 948)), (1.55, (1816, 28)),
    (1.75, (1816, 28)), (2.10, (1818, 28)), (2.45, (1814, 28)),
    (3.10, (1818, 28)), (3.50, (1814, 28)), (3.90, (1816, 28)),
    (4.10, (1816, 28)), (4.40, (1782, 78)), (5.30, (1782, 78)),
    (6.20, (1762, 100)), (7.50, (1772, 100)), (10.00, (1770, 116)),
]

CJK16 = 16

_CLICK_AMP = [0.22, 0.24, 0.28, 0.38, 0.50, 0.66]
_RIPPLE_MAX = [28, 28, 34, 52, 64, 84]
_JOLT = [1.0, 1.0, 1.2, 2.0, 2.7, 4.2]


def pulse(t, start, end, amount=1.0):
    if t <= start or t >= end:
        return 0.0
    x = (t - start) / (end - start)
    return amount * math.sin(math.pi * x)


def blink(t, period=0.5):
    return (t % period) < period * 0.55


def clock_hms(t):
    """Status-bar clock, continuous from shot2's 19:46:03 tail."""
    total = CLOCK_START + int(t)
    return "%02d:%02d:%02d" % (total // 3600, (total // 60) % 60, total % 60)


def clock_hm(t):
    """Title / sidebar / message clock: shot3 is entirely 19:46."""
    return "19:46"


def scramble_text(target, t, start, end, seed=0):
    if t >= end:
        return target
    if t <= start:
        return "".join("█" if ch != " " else " " for ch in target)
    p = (t - start) / (end - start)
    out = []
    for index, ch in enumerate(target):
        lock_at = (index / max(1, len(target) - 1)) * 0.85
        if ch == " ":
            out.append(" ")
        elif p >= lock_at + 0.12:
            out.append(ch)
        else:
            rng = random.Random(seed * 10000 + int(t * 30) * 97 + index)
            if any("\u4e00" <= c <= "\u9fff" for c in target):
                out.append(rng.choice("镜面人你叫名字好呀这是第一次对话终端字符合成信号连接等待"))
            else:
                out.append(rng.choice("█▓▒░#%&@$?!*+=~^<>/\\|0123456789"))
    return "".join(out)


def char_locked(target, index, t, start, end):
    if t >= end:
        return True
    if t <= start:
        return False
    p = (t - start) / (end - start)
    lock_at = (index / max(1, len(target) - 1)) * 0.85
    return p >= lock_at + 0.12


def scroll_at(t):
    if t <= SCROLL_KEYS[0][0]:
        return SCROLL_KEYS[0][1]
    for i in range(len(SCROLL_KEYS) - 1):
        t0, v0 = SCROLL_KEYS[i]
        t1, v1 = SCROLL_KEYS[i + 1]
        if t0 <= t <= t1:
            k = tui.ease_in_out((t - t0) / (t1 - t0))
            return tui.lerp(v0, v1, k)
    return SCROLL_KEYS[-1][1]


def cursor_pos(t):
    if t <= CURSOR_KEYS[0][0]:
        return CURSOR_KEYS[0][1]
    if t >= CURSOR_KEYS[-1][0]:
        return CURSOR_KEYS[-1][1]
    for i in range(len(CURSOR_KEYS) - 1):
        t0, p0 = CURSOR_KEYS[i]
        t1, p1 = CURSOR_KEYS[i + 1]
        if t0 <= t <= t1:
            k = tui.ease_in_out((t - t0) / (t1 - t0))
            x = tui.lerp(p0[0], p1[0], k)
            y = tui.lerp(p0[1], p1[1], k)
            return (x, y)
    return CURSOR_KEYS[-1][1]


class Shot3:
    def __init__(self):
        characters.set_bundle(BUNDLE)
        characters.set_scale(S)
        self.char = characters.CharRenderer(
            max(2, int(round(614 * S))), max(2, int(round(1037 * S))))
        self.plate = Image.open(PF.plate).convert("RGB").resize(
            (W, H), Image.LANCZOS)

        # desktop behind the window: the same dusk blur shot2 used
        big = Image.open(PF.plate).convert("RGB").resize(
            (max(2, int(round(2074 * S))), max(2, int(round(1166 * S)))),
            Image.LANCZOS)
        big = big.filter(ImageFilter.GaussianBlur(max(1, int(round(15 * S)))))
        arr = np.asarray(big, dtype=np.float32) * 0.94
        gradient = np.zeros_like(arr)
        yy = np.linspace(0, 1, arr.shape[0])[:, None]
        gradient[:, :, 0] = 30 + 20 * (1 - yy)
        gradient[:, :, 1] = 28 + 12 * (1 - yy)
        gradient[:, :, 2] = 52 + 30 * (1 - yy)
        arr = arr * 0.90 + gradient * 0.10
        desktop = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
        dx, dy = int(round(77 * S)), int(round(43 * S))
        desktop = desktop.crop((dx, dy, dx + W, dy + H)).convert("RGBA")
        aurora = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(aurora)
        for rect, color, alpha in (
                ((-300, -250, 700, 650), P.MAUVE, 42),
                ((1200, 300, 2200, 1300), P.BLUE, 34),
                ((500, 700, 1400, 1500), P.PINK, 26)):
            ad.ellipse(tuple(int(round(v * S)) for v in rect),
                       fill=P.rgba(color, alpha))
        aurora = aurora.filter(ImageFilter.GaussianBlur(
            max(1, int(round(160 * S)))))
        desktop.alpha_composite(aurora)
        grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grid)
        step = max(8, int(round(48 * S)))
        for x in range(0, W, step):
            gd.line((x, 0, x, H), fill=P.rgba(P.OVERLAY0, 10))
        for y in range(0, H, step):
            gd.line((0, y, W, y), fill=P.rgba(P.OVERLAY0, 10))
        desktop.alpha_composite(grid)
        self.desktop = desktop.convert("RGB")

        # sticker assets: crop away the 5G bar + white border, keep the face
        src = Image.open(WORK / "assets/sticker-elyms.jpg").convert("RGB")
        src = src.crop((60, 70, 336, 346))
        st_px = max(2, int(round(ST_IMG * S)))
        self.sticker = src.resize((st_px, st_px), Image.LANCZOS)
        self.sticker_mask = Image.new("L", (st_px, st_px), 0)
        ImageDraw.Draw(self.sticker_mask).rounded_rectangle(
            (0, 0, st_px - 1, st_px - 1),
            radius=max(1, int(round(10 * S))), fill=255)
        self.omarchy = Image.open(
            WORK / "assets/omarchy-avatar.png").convert("RGBA")

        yy, xx = np.mgrid[0:H, 0:W]
        nx = (xx - W / 2) / (W / 2)
        ny = (yy - H / 2) / (H / 2)
        r = np.sqrt(nx * nx + ny * ny)
        self.vignette = np.clip(1.0 - 0.20 * np.clip(r - 0.35, 0, None) ** 1.4,
                                0.62, 1.0).astype(np.float32)
        self.scan = np.ones((H, 1, 1), dtype=np.float32)
        self.scan[::max(2, int(round(4 * S)))] = 0.965
        self.scan[::max(2, int(round(2 * S)))] = 0.99
        rng = np.random.default_rng(20261119)
        self.grain = rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)

    # ------------------------------------------------------------- geometry
    def card_zoom(self, t):
        return CHAR_ZOOM + 0.015 * tui.span(t, LAUGH_AT, LAUGH_AT + 0.35)

    def card_rect(self, t):
        zoom = self.card_zoom(t)
        w, h = CARD_W * zoom, CARD_H * zoom
        cx, cy = CHAR_CENTER
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    def pose(self, frame_index, t):
        if t < T_POSE2:
            return 4, 22 + (207 + frame_index - 96) % 180
        if t < T_POSE3:
            return 2, frame_index - int(T_POSE2 * FPS)
        if t < T_POSE4Q:
            return 3, 1
        if t < T_POSE5:
            return 4, frame_index - int(T_POSE4Q * FPS)
        if t < Y_AT:
            return 5, frame_index - int(T_POSE5 * FPS)
        return 6, frame_index - int(Y_AT * FPS)

    def closing(self, t):
        return T_CLOSE0 <= t < T_CLOSE1

    def close_amount(self, t):
        # P2-8: ease in and out, so 2.77 does not hard-cut back to colour.
        return (tui.span(t, T_CLOSE0, T_CLOSE0 + 0.05) *
                (1.0 - tui.span(t, T_CLOSE1, T_CLOSE1 + 0.08)))

    def jolt(self, t):
        amount = 0.0
        for i, c in enumerate(CLICKS):
            amount = max(amount, _JOLT[i] * pulse(t, c, c + 0.10, 1.0))
        if self.closing(t):
            amount = max(amount, 1.4)
        return amount

    def ripples(self, t):
        out = []
        for i, c in enumerate(CLICKS):
            age = t - c
            if 0 <= age < 0.32:
                out.append((i, age / 0.32, _RIPPLE_MAX[i]))
        return out

    def hover(self, t):
        return T_TIP0 <= t <= T_TIP1

    def cursor_scale(self, t):
        scale = 1.0
        if 1.55 <= t <= 4.30:
            scale = 1.12
        for i, c in enumerate(CLICKS):
            scale += _CLICK_AMP[i] * pulse(t, c, c + 0.18, 1.0)
        if t >= 4.30:
            scale = 0.88
        return scale

    def screen_fx(self, t):
        return pulse(t, 3.90, 4.62, 1.0)

    # ------------------------------------------------------------- drawing
    def draw_plate(self, c):
        c.img.paste(self.desktop.convert("RGBA"), (0, 0))

    def draw_title(self, c, t, closing):
        c.hline(BOX[0] + 12, BOX[2] - 12, 48, P.SURFACE1, 190)
        c.text((24, 18), "◆", P.MAUVE, 14)
        c.text((48, 18), "aether", P.OVERLAY2, 12)
        c.text((98, 18), "://", P.SURFACE2, 12)
        c.text((124, 18), "chat", P.TEXT, 12)
        c.text((164, 18), "/", P.SURFACE2, 12)
        c.text((174, 18), "#first-contact", P.MAUVE, 12)
        if closing:
            c.text((1518, 20), "●", P.OVERLAY1, 10)
            spin = "◐◓◑◒"[int(t * 12) % 4]
            c.text((1532, 18), spin + " closing…", P.YELLOW, 11, bold=True)
        else:
            c.text((1518, 20), "●", P.GREEN, 10)
            c.text((1532, 18), "LIVE", P.GREEN, 11, bold=True)
            c.text((1588, 18), "42 ms", P.TEAL, 11)
        c.text((1644, 18), clock_hm(t), P.OVERLAY1, 11)

    def draw_window_controls(self, c, t):
        near = self.hover(t)
        press = 0.0
        for c0 in CLICKS:
            press = max(press, pulse(t, c0, c0 + 0.08, 1.0))
        r = 5 + (1.5 if near else 0) - 1.0 * press
        if near:
            c.circle((1816, 28), 14, None, 55, outline=P.RED, width=2)
        for i, color in enumerate((P.RED, P.YELLOW, P.GREEN)):
            x = 1816 + i * 18
            c.circle((x, 28), r, color, 235)
            c.circle((x, 28), r, None, 90, outline=P.CRUST, width=1)
        if T_TIP0 <= t <= T_TIP1:
            a = tui.span(t, T_TIP0, T_TIP0 + 0.18) * (
                1.0 - tui.span(t, T_TIP1 - 0.15, T_TIP1))
            if a > 0.01:
                rect = (1672, 44, 1808, 68)
                c.panel(rect, P.CRUST, int(232 * a), radius=5,
                        border=P.SURFACE1, border_alpha=int(170 * a))
                c.text((1680, 50), "×", P.RED, 10, bold=True,
                       alpha=int(235 * a))
                label = "not implemented" if t >= T_NOTIMPL else "close"
                color = P.RED if t >= T_NOTIMPL else P.SUBTEXT1
                c.text((1694, 50), label, color, 9, alpha=int(235 * a))

    def draw_rail(self, c, t):
        c.vline(76, 48, 1072, P.SURFACE1, 150)
        items = [("E", P.MAUVE, True), ("#", P.BLUE, False),
                 ("◆", P.TEAL, False), ("~", P.PEACH, False),
                 ("+", P.SURFACE1, False)]
        for index, (glyph, color, selected) in enumerate(items):
            y = 66 + index * 56
            rect = (14, y, 58, y + 44)
            c.panel(rect, color if selected else P.SURFACE0,
                    235 if selected else 190, radius=10,
                    border=P.SURFACE2 if not selected else None)
            c.text((36 - c.text_width(glyph, 16, True) / 2, y + 11),
                   glyph, P.CRUST if selected else P.SUBTEXT1, 16, bold=True)
            if selected:
                c.panel((4, y + 10, 8, y + 34), P.MAUVE, 255, radius=2)
        c.panel((18, 1004, 64, 1050), P.SURFACE1, 200, radius=22)
        c.text((30, 1016), "you", P.SUBTEXT0, 10)
        c.hline(16, 68, 986, P.SURFACE1, 140)
        c.text((24, 968), "＋", P.OVERLAY1, 14)

    def draw_user_avatar(self, c, rect):
        x0, y0, x1, y1 = [int(v) for v in rect]
        w, h = x1 - x0, y1 - y0
        c.panel((x0, y0, x1, y1), P.SURFACE0, 235,
                radius=max(3, w // 6), border=P.SURFACE2, border_alpha=130)
        sx0, sy0 = c.sx(x0), c.sy(y0)
        sw, sh = c.sx(w), c.sy(h)
        icon = max(2, int(min(sw, sh) * 0.78))
        img = self.omarchy.resize((icon, icon), Image.LANCZOS)
        c.img.alpha_composite(img, (sx0 + (sw - icon) // 2,
                                    sy0 + (sh - icon) // 2))

    def draw_sidebar(self, c, t):
        c.panel(SIDEBAR, P.MANTLE, 110, radius=0, border=None)
        c.vline(340, 48, 1072, P.SURFACE1, 150)
        c.text((92, 62), "ELYMS PRISM", P.TEXT, 13, bold=True)
        c.text((246, 65), "v0.0.1", P.OVERLAY0, 10)
        c.text((316, 62), "▾", P.SUBTEXT0, 12)
        c.panel((92, 92, 324, 122), P.SURFACE0, 150, radius=6,
                border=P.SURFACE1, border_alpha=140)
        c.text((104, 99), "/", P.OVERLAY1, 12)
        c.text((122, 100), "search", P.OVERLAY0, 11)

        c.text((92, 144), "CHANNELS", P.OVERLAY0, 9, bold=True, spacing=1)
        c.text((300, 144), "+", P.OVERLAY1, 11)
        channels = [("first-contact", True, "0"), ("general", False, ""),
                    ("voice-lab", False, ""), ("renders", False, "")]
        for index, (name, selected, badge) in enumerate(channels):
            y = 162 + index * 26
            if selected:
                c.panel((84, y - 3, 332, y + 21), P.SURFACE0, 190, radius=5)
                c.panel((84, y - 3, 87, y + 21), P.MAUVE, 255, radius=1)
            c.text((100, y + 1), "#", P.MAUVE if selected else P.OVERLAY1, 12)
            c.text((116, y), name, P.TEXT if selected else P.SUBTEXT0, 12,
                   bold=selected)
            if badge:
                c.badge((300, y, 316, y + 17), badge, P.PINK, P.CRUST, 9)

        c.text((92, 284), "DIRECT MESSAGES", P.OVERLAY0, 9, bold=True,
               spacing=1)
        people = [("you", P.BLUE, P.GREEN, "online"),
                  ("aether", P.MAUVE, P.GREEN, "host"),
                  ("mika", P.TEAL, P.YELLOW, "idle")]
        for index, (name, color, dot, status) in enumerate(people):
            y = 306 + index * 28
            if name == "you":
                self.draw_user_avatar(c, (92, y, 110, y + 18))
            else:
                c.avatar((92, y, 110, y + 18), name[0].upper(), color,
                         P.CRUST, radius=5, size=9)
            c.text((118, y + 1), name, P.SUBTEXT1, 11)
            c.circle((294, y + 9), 3, dot, 230)
            c.text((300, y + 2), status, P.OVERLAY0, 8)

        c.text((92, 408), "FILES", P.OVERLAY0, 9, bold=True, spacing=1)
        files = [("hello.txt", P.BLUE), ("chatbox.ans", P.MAUVE),
                 ("first-contact.log", P.TEAL)]
        for index, (name, color) in enumerate(files):
            y = 430 + index * 22
            c.text((96, y), "▪", color, 10)
            c.text((112, y - 1), name, P.SUBTEXT0, 10)

        c.hline(84, 332, 986, P.SURFACE1, 130)
        c.text((92, 1000), "●", P.GREEN, 9)
        c.text((106, 998), "connected", P.GREEN, 10)
        c.text((92, 1020), "aether 4.32", P.OVERLAY0, 9)
        c.text((252, 1020), clock_hm(t), P.OVERLAY0, 9)

    def draw_view_background(self, c, t):
        c.panel(VIEW, P.MANTLE, 150, radius=14,
                border=P.SURFACE1, border_alpha=185,
                top=P.BASE, bottom=P.MANTLE)
        c.rounded_rect((VIEW[0] + 1, VIEW[1] + 1,
                        VIEW[2] - 1, VIEW[3] - 1),
                       radius=13, outline=(205, 214, 244, 24), width=1)

    def draw_view_chrome(self, c, t, state):
        gw = max(1, int(round((VIEW[2] - VIEW[0]) * S)))
        gh = max(1, int(round(118 * S)))
        grad = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for y in range(gh):
            a = int(225 * (y / max(1, gh - 1)) ** 1.15)
            gd.line((0, y, gw, y), fill=(11, 11, 19, a))
        c.img.alpha_composite(grad, (c.sx(VIEW[0]), c.sy(VIEW[3] - 118)))

        c.text((VIEW[0] + 16, VIEW[1] + 6), "ELYMS", P.MAUVE, 14, bold=True)
        c.text((VIEW[0] + 76, VIEW[1] + 8), "●", P.GREEN, 9)
        c.text((VIEW[0] + 88, VIEW[1] + 7), "ONLINE", P.GREEN, 9)
        c.text((VIEW[0] + 186, VIEW[1] + 8), "FOOT // 160×90", P.OVERLAY1, 9)
        c.pill((VIEW[2] - 114, VIEW[1] + 4, VIEW[2] - 14, VIEW[1] + 26),
               "● LIVE", P.CRUST, P.RED, 225, 9, bold=True,
               outline=P.SURFACE1)

        c.text((VIEW[0] + 16, 982), "ELYMS", P.TEXT, 22, bold=True)
        c.text((VIEW[0] + 16, 1014), "first contact", P.OVERLAY1, 10)
        c.text((VIEW[0] + 128, 1014),
               "● typing" if state.get("typing") else "● idle",
               P.PINK if state.get("typing") else P.OVERLAY1, 9)
        c.text((VIEW[0] + 16, 1030),
               "elyms-01 · 160×90 · 30 fps", P.OVERLAY0, 9)
        vals = state.get("wave", [0.2] * 30) if state.get("typing") else [0.05] * 30
        c.waveform((VIEW[0] + 178, 1000, VIEW[2] - 156, 1032),
                   vals, P.TEAL, 220, 3)
        for index, label in enumerate(("MIC", "CAM", "●")):
            rect = (VIEW[2] - 144 + index * 42, 996,
                    VIEW[2] - 108 + index * 42, 1032)
            c.panel(rect, P.SURFACE0, 210, radius=8, border=P.SURFACE1,
                    border_alpha=120)
            c.text((rect[0] + 8, rect[1] + 9), label, P.SUBTEXT0, 8, bold=True)

    def draw_status(self, c, t, state):
        c.hline(356, 1236, 1058, P.SURFACE1, 120)
        c.text((360, 1064), "CONNECTED", P.GREEN, 8, bold=True, spacing=1)
        c.text((438, 1064), "·", P.SURFACE1, 8)
        c.text((446, 1064), "42 ms", P.TEAL, 8)
        c.text((492, 1064), "·", P.SURFACE1, 8)
        c.text((500, 1064), "TLS 1.3", P.OVERLAY0, 8)
        c.text((1140, 1064), clock_hms(t), P.OVERLAY0, 8)
        c.text((1200, 1064), "aether 4.32", P.OVERLAY0, 8)

    # --------------------------------------------------------------- thread
    def draw_thread(self, c, t, state):
        c.text((364, 56), "# first-contact", P.TEXT, 20, bold=True)
        c.text((364, 90), "the first hello · 2 members · 1 online",
               P.OVERLAY1, 10)
        c.text((1138, 62), "/", P.SUBTEXT0, 14)
        c.text((1176, 62), "≡", P.SUBTEXT0, 13)
        c.text((1214, 62), "⋯", P.SUBTEXT0, 15)
        c.hline(340, 1252, 108, P.SURFACE1, 170)
        c.panel((360, 114, 1232, 138), P.SURFACE0, 80, radius=5)
        c.text((374, 118), "▪ pinned: first contact protocol v0.1",
               P.OVERLAY1, 9)
        c.text((360, 152), "— channel created by aether · 19:44:12 —",
               P.OVERLAY0, 9)
        c.hline(360, 1232, 172, P.SURFACE1, 70)

        scroll = (self.scroll_provider(t)
                  if hasattr(self, "scroll_provider") else scroll_at(t))
        c.clipped(THREAD_VIEW,
                  lambda layer: self.draw_messages(layer, t, state, scroll))
        self.draw_composer(c, t, state)
        c.panel((1238, 140, 1244, 880), P.SURFACE0, 90, radius=3)
        thumb_y = min(205 + scroll * 0.55, 675)
        c.panel((1238, thumb_y, 1244, thumb_y + 200), P.SURFACE2, 160,
                radius=3)

    def draw_messages(self, c, t, state, scroll):
        def y(content):
            return content - scroll

        if scroll < 385:
            self.draw_hello_message(c, t, state, y(HELLO_Y))
        self.draw_greeting(c, t, state, y(GREET_Y), y(NAME_Y))
        if t >= X_AT[0]:
            self.draw_x_group(c, t, y(X_HDR_Y), y(X_Y0))
        if t >= Q_AT:
            self.draw_question(c, t, y(Q_HDR_Y), y(Q_BUBBLE_Y))
        if t >= STICKER_PLACE0:
            self.draw_sticker(c, t, y(ST_HDR_Y), y(ST_BUBBLE_Y))
        if t >= Y_AT:
            self.draw_answer(c, t, y(Y_HDR_Y), y(Y_BUBBLE_Y))
        if Y_TYPING0 <= t < Y_AT:
            self.draw_typing(c, t, y(Y_HDR_Y), "ELYMS is typing", P.MAUVE)

    def draw_hello_message(self, c, t, state, y):
        c.avatar((364, y, 400, y + 36), "E", P.MAUVE, P.CRUST, radius=9,
                 size=15)
        c.text((412, y + 4), "ELYMS", P.MAUVE, 13, bold=True)
        c.badge((472, y + 4, 510, y + 21), "HOST", P.BLUE, P.CRUST, 8)
        c.text((522, y + 6), "19:45", P.OVERLAY0, 9)
        c.text((1128, y + 6), "first message", P.OVERLAY0, 9)
        bubble = (412, y + 36, 1190, y + 380)
        c.panel(bubble, P.BASE, 150, radius=10, border=P.SURFACE1,
                border_alpha=170)
        c.text((430, y + 50), "hello_hello.wav", P.SUBTEXT0, 10)
        c.text((430, y + 66), "terminal-native · 0.8 s", P.OVERLAY0, 9)
        c.text((1108, y + 50), "0x01", P.OVERLAY0, 9)
        hello.draw(c, 801, y + 108, t, 1.0, 0.05, int(t * 30), 104,
                   alpha=1.0)
        c.text((430, y + 252), "▶", P.GREEN, 11)
        c.text((450, y + 250), "replay", P.SUBTEXT0, 10)
        c.text((508, y + 250), "00:00.7 / 00:00.8", P.OVERLAY0, 9)
        vals = state.get("hello_wave", [0.2] * 40)
        c.waveform((620, y + 256, 1150, y + 294), vals, P.TEAL, 170, 3)
        c.text((430, y + 310), "transcript", P.OVERLAY0, 9)
        c.text((430, y + 326), "hello hello", P.PINK, 12, bold=True)
        c.text((1120, y + 310), "✓✓ read", P.TEAL, 9)
        c.pill((430, y + 344, 470, y + 364), "♥ 1", P.SURFACE0, P.PINK, 210, 9)
        c.pill((478, y + 344, 518, y + 364), "◆ 2", P.SURFACE0, P.LAVENDER,
               210, 9)
        c.text((1160, y + 348), "19:45", P.OVERLAY0, 8)

    def draw_greeting(self, c, t, state, y_greet, y_name):
        c.avatar((364, y_greet, 400, y_greet + 36), "E", P.MAUVE, P.CRUST,
                 radius=9, size=15)
        c.text((412, y_greet + 4), "ELYMS", P.MAUVE, 13, bold=True)
        c.text((472, y_greet + 6), "19:46", P.OVERLAY0, 9)
        bubble1 = (412, y_greet + 36, 1090, y_greet + 116)
        c.panel(bubble1, P.BASE, 160, radius=10, border=P.SURFACE1,
                border_alpha=170)
        c.text((432, y_greet + 60), "镜头对面的人，你好呀。", P.TEXT, 16,
               cjk=True)
        c.text((1032, y_greet + 60), "▸", P.TEAL, 12)
        c.text((1050, y_greet + 62), "00:03", P.TEAL, 9)
        c.text((412, y_greet + 128), "·", P.LAVENDER, 9)
        c.text((426, y_greet + 126), "seen", P.OVERLAY0, 9)

        bubble2 = (412, y_name, 1000, y_name + 76)
        c.panel(bubble2, P.BASE, 160, radius=10,
                border=P.SURFACE1, border_alpha=170)
        c.text((432, y_name + 24), "你叫什么名字？", P.TEXT, 16, cjk=True)
        c.text((926, y_name + 24), "✓✓", P.TEAL, 9)
        # B8: inside the greeting bubble, visible for the whole shot.
        c.pill((1010, y_greet + 80, 1076, y_greet + 104), "♥ first",
               P.SURFACE0, P.PINK, 210, 9)

    def draw_x_group(self, c, t, y_hdr, y0):
        self.draw_user_avatar(c, (1192, y_hdr, 1232, y_hdr + 40))
        head = "you"
        tw = c.text_width(head, 12, True)
        c.text((1180 - tw, y_hdr + 6), head, P.BLUE, 12, bold=True)
        c.text((1180 - tw - 44, y_hdr + 8), "19:46", P.OVERLAY0, 9)
        for i, at in enumerate(X_AT):
            if t < at:
                continue
            pop = tui.span(t, at, at + 0.10)
            yy = y0 + i * X_STEP + int(6 * (1 - pop))
            alpha = int(230 * (0.4 + 0.6 * pop))
            c.panel((1132, yy, 1176, yy + 38), P.SURFACE0, alpha, radius=10,
                    border=P.BLUE, border_alpha=int(110 * pop))
            c.text((1154 - c.text_width("X", 18, True) / 2, yy + 8), "X",
                   P.BLUE, 18, bold=True, alpha=int(240 * pop))

    def draw_question(self, c, t, y_hdr, y_bub):
        c.avatar((364, y_hdr, 400, y_hdr + 36), "E", P.MAUVE, P.CRUST,
                 radius=9, size=15)
        c.text((412, y_hdr + 4), "ELYMS", P.MAUVE, 13, bold=True)
        c.text((472, y_hdr + 6), "19:46", P.OVERLAY0, 9)
        c.panel((412, y_bub, 784, y_bub + 80), P.BASE, 160, radius=10,
                border=P.SURFACE1, border_alpha=170)
        target = "你是想说你叫 X 吗？"
        text = scramble_text(target, t, Q_AT, Q_AT + Q_LOCK, seed=2)
        c.text((432, y_bub + 24), text, P.TEXT, 16, cjk=True)
        if char_locked(target, 7, t, Q_AT, Q_AT + Q_LOCK):
            px = 432 + c.text_width(target[:7], 16, cjk=True)
            c.text((px, y_bub + 24), "X", P.BLUE, 16, bold=True, cjk=True)

    def draw_answer(self, c, t, y_hdr, y_bub):
        c.avatar((364, y_hdr, 400, y_hdr + 36), "E", P.MAUVE, P.CRUST,
                 radius=9, size=15)
        c.text((412, y_hdr + 4), "ELYMS", P.MAUVE, 13, bold=True)
        c.text((472, y_hdr + 6), "19:46", P.OVERLAY0, 9)
        c.panel((412, y_bub, 764, y_bub + 80), P.BASE, 160, radius=10,
                border=P.SURFACE1, border_alpha=170)
        target = "那你可以叫我 Y！"
        text = scramble_text(target, t, Y_AT, Y_AT + Y_LOCK, seed=3)
        c.text((432, y_bub + 24), text, P.TEXT, 16, cjk=True)
        if char_locked(target, 7, t, Y_AT, Y_AT + Y_LOCK):
            px = 432 + c.text_width(target[:7], 16, cjk=True)
            c.text((px, y_bub + 24), "Y", P.MAUVE, 16, bold=True, cjk=True)

    def draw_sticker(self, c, t, y_hdr, y_bub):
        head = tui.span(t, STICKER_PLACE0, STICKER_PLACE0 + 0.12)
        if head <= 0.01:
            return
        c.avatar((364, y_hdr, 400, y_hdr + 36), "E", P.MAUVE, P.CRUST,
                 radius=9, size=15)
        c.text((412, y_hdr + 4), "ELYMS", P.MAUVE, 13, bold=True)
        c.text((472, y_hdr + 6), "19:46", P.OVERLAY0, 9)
        c.panel((412, y_bub, 412 + ST_BUBBLE, y_bub + ST_BUBBLE),
                P.BASE, int(180 * head), radius=12,
                border=P.SURFACE1, border_alpha=int(180 * head))
        if t < STICKER_AT:
            a = tui.span(t, STICKER_PLACE0, STICKER_PLACE0 + 0.10)
            c.dashed_rect((420, y_bub + 8, 420 + ST_IMG, y_bub + 8 + ST_IMG),
                          P.SURFACE2, int(190 * a))
            c.text((500, y_bub + 80), "▣", P.OVERLAY1, 30,
                   alpha=int(190 * a))
            c.text((478, y_bub + 128), "sticker", P.OVERLAY1, 10,
                   alpha=int(190 * a))
            return
        p = tui.span(t, STICKER_AT, STICKER_LOCK)
        st_px = max(2, int(round(ST_IMG * S)))
        res = max(2, int(round((8 + (ST_IMG - 8) * (p ** 2.0)) * S)))
        img = self.sticker.resize((res, res), Image.BILINEAR).resize(
            (st_px, st_px), Image.NEAREST)
        layer = Image.new("RGBA", (st_px, st_px), (0, 0, 0, 0))
        layer.paste(img.convert("RGBA"), (0, 0))
        layer.putalpha(self.sticker_mask)
        c.img.alpha_composite(layer, (c.sx(420), c.sy(y_bub + 8)))
        sy = y_bub + 8 + ST_IMG * tui.clamp(p)
        c.line((420, sy, 420 + ST_IMG, sy),
               color=P.ROSEWATER, alpha=190, width=2)
        c.line((420, sy + 2, 420 + ST_IMG, sy + 2),
               color=P.PINK, alpha=90, width=1)
        if p < 0.45:
            c.circle((520, y_bub + 108), int(70 + 60 * p), None,
                     int(90 * (1 - p / 0.45)), outline=P.PINK, width=2)
        c.rounded_rect((412, y_bub, 412 + ST_BUBBLE,
                        y_bub + ST_BUBBLE), radius=12,
                       outline=P.rgba(P.SURFACE1, 180), width=1)

    def draw_typing(self, c, t, y, label, color):
        dots = "." * (1 + int(t * 3) % 3)
        c.text((412, y), label, P.OVERLAY1, 10)
        c.text((412 + c.text_width(label, 10), y), dots, color, 10, bold=True)

    def draw_composer(self, c, t, state):
        c.panel((356, 916, 1236, 1024), P.BASE, 190, radius=10,
                border=P.SURFACE1, border_alpha=180)
        typed = state.get("typed", "")
        c.text((374, 936), ">", P.MAUVE, 18, bold=True)
        if typed:
            c.text((400, 940), typed, P.TEXT, 15)
            x = 400 + c.text_width(typed, 15) + 2
        else:
            c.text((400, 940), "waiting for you…", P.MAUVE, 15)
            x = 394
        if blink(t, 0.6):
            c.panel((x, 938, x + 2, 960), P.MAUVE, 220, radius=1)
        c.hline(370, 1220, 982, P.SURFACE1, 90)
        c.text((374, 992), "@", P.SUBTEXT0, 12)
        c.text((402, 992), ":)", P.SUBTEXT0, 10)
        c.text((430, 992), "+", P.SUBTEXT0, 13)
        c.text((470, 994), "ENTER to send · SHIFT+ENTER newline",
               P.OVERLAY0, 8)
        flash = state.get("send_flash", 0.0)
        send_fill = P.PINK if flash > 0.3 else P.MAUVE
        c.panel((1140, 932, 1220, 976), send_fill, 240, radius=8)
        c.text((1156, 944), "SEND", P.CRUST, 12, bold=True)
        if flash > 0.3:
            c.panel((1136, 928, 1224, 980), P.ROSEWATER,
                    int(120 * flash), radius=10)

    # --------------------------------------------------------------- cursor
    def draw_cursor(self, c, t):
        if t < 0.35:
            return
        x, y = cursor_pos(t)
        scale = self.cursor_scale(t)
        alpha = tui.span(t, 0.35, 0.52)
        if alpha <= 0.01:
            return
        for k in (4, 3, 2, 1):
            gx, gy = cursor_pos(max(0.35, t - k * 0.033))
            ga = int(alpha * (16 + 8 * (4 - k)))
            self._arrow(c, gx, gy, scale * (0.96 - 0.01 * k),
                        P.ROSEWATER, ga)
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.polygon([(px * S, py * S) for px, py in
                    self._arrow_points(x + 5, y + 7, scale)],
                   fill=(0, 0, 0, 95))
        shadow = shadow.filter(ImageFilter.GaussianBlur(
            max(1, int(round(6 * S)))))
        c.img.alpha_composite(shadow)
        self._arrow(c, x, y, scale, P.ROSEWATER, int(250 * alpha),
                    outline=True)
        if self.hover(t):
            c.circle((1816, 28), 14, None, 60, outline=P.RED, width=2)
        for i, p, rmax in self.ripples(t):
            r = int(4 + rmax * p)
            a = int(210 * (1 - p))
            if i >= 3:
                c.circle((1816, 28), r, None, a, outline=P.RED, width=2)
                c.circle((1816, 28), max(2, int(r * 0.64)), None,
                         int(a * 0.8), outline=P.ROSEWATER, width=2)
            else:
                c.circle((1816, 28), r, None, a, outline=P.ROSEWATER,
                         width=2)
            if i >= 3 and p < 0.55:
                for k in range(8):
                    ang = k * math.pi / 4 + 0.35
                    r0 = 6 + rmax * 0.25 * p
                    r1 = r0 + 8 + 12 * p
                    c.line((1816 + math.cos(ang) * r0,
                            28 + math.sin(ang) * r0,
                            1816 + math.cos(ang) * r1,
                            28 + math.sin(ang) * r1),
                           color=P.RED if i < 5 else P.ROSEWATER,
                           alpha=int(a * 0.85), width=1)

    def _arrow_points(self, x, y, scale):
        return [(x, y), (x + 45 * scale, y + 12 * scale),
                (x + 24 * scale, y + 27 * scale),
                (x + 36 * scale, y + 54 * scale),
                (x + 21 * scale, y + 57 * scale),
                (x + 9 * scale, y + 30 * scale),
                (x - 9 * scale, y + 45 * scale)]

    def _arrow(self, c, x, y, scale, color, alpha, outline=False):
        pts = self._arrow_points(x, y, scale)
        c.polygon(pts, fill=color, outline=None)
        if outline:
            c.polygon(pts, fill=None, outline=P.CRUST)
            c.line(pts + [pts[0]], color=P.CRUST, alpha=min(255, alpha),
                   width=2)

    # ---------------------------------------------------------------- frame
    def state(self, t):
        wave = []
        for i in range(64):
            v = 0.18 + 0.22 * abs(math.sin(i * 0.63 + t * 5.1))
            v += 0.08 * abs(math.sin(i * 1.71 - t * 7.3))
            wave.append(min(1.0, v))
        hello_wave = []
        for i in range(90):
            v = 0.12 + 0.8 * abs(math.sin(i * 0.31 + 0.4)) * abs(
                math.sin(i * 0.11 + t * 1.7))
            hello_wave.append(min(1.0, v))
        typed = ""
        for a, b in TYPE_WINDOWS:
            if a <= t < b:
                typed = "X"
        flash = 0.0
        for a, b in SEND_WINDOWS:
            flash = max(flash, pulse(t, a, b, 1.0))
        typing = (Q_AT <= t <= Q_AT + Q_LOCK) or (
            Y_AT <= t <= Y_AT + Y_LOCK)
        return {"wave": wave, "hello_wave": hello_wave, "typed": typed,
                "send_flash": flash, "typing": typing,
                "closing": self.closing(t)}

    def render(self, frame_index):
        if frame_index == 0:
            return self.plate.copy()
        t = frame_index / FPS
        state = self.state(t)
        c = tui.Canvas(W, H, (0, 0, 0, 255), scale=S)
        self.draw_plate(c)

        win = tui.Canvas(W, H, (0, 0, 0, 0), scale=S)
        self.draw_chatbox(win, t, state)

        offset = (0.0, 0.0)
        close_amt = self.close_amount(t)
        if close_amt > 0.001:
            arr = np.asarray(win.img, dtype=np.float32)
            gray = arr[:, :, :3].mean(axis=2, keepdims=True)
            arr[:, :, :3] = (arr[:, :, :3] * (1 - 0.85 * close_amt) +
                             gray * 0.85 * close_amt)
            arr[:, :, :3] *= (1 - 0.14 * close_amt)
            win.img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"),
                                      "RGBA")
            offset = (-5 * close_amt, -4 * close_amt)
        elif self.jolt(t) > 0.01:
            offset = (-3 * self.jolt(t), -2 * self.jolt(t))
        if abs(offset[0]) + abs(offset[1]) > 0.01:
            dx = int(round(offset[0] * S))
            dy = int(round(offset[1] * S))
            crop = win.img.crop((-dx, -dy, W, H))
            moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            moved.paste(crop, (0, 0))
            win.img = moved
        c.img.alpha_composite(win.img)

        self.draw_cursor(c, t)
        self.post(c, t, frame_index)

        out = c.img.convert("RGB")
        exact = 1.0 - tui.span(t, 0.0, 0.18)
        if exact > 0.001:
            out = Image.blend(out, self.plate, exact)
        return out

    def draw_chatbox(self, c, t, state):
        c.panel(BOX, P.BASE, 202, radius=16, border=P.SURFACE1,
                border_alpha=180, top=P.MANTLE, bottom=P.CRUST, shadow=0)
        c.rounded_rect(BOX, radius=16,
                       outline=(205, 214, 244, 26), width=1)
        self.draw_title(c, t, state["closing"])
        self.draw_rail(c, t)
        self.draw_sidebar(c, t)
        self.draw_thread(c, t, state)
        self.draw_view_background(c, t)

        rect = self.card_rect(t)
        pose, index = self.pose_id(t)
        glitch = 0.05
        glitch += pulse(t, T_POSE2 - 0.02, T_POSE2 + 0.12, 0.5)
        glitch += pulse(t, T_POSE3 - 0.02, T_POSE3 + 0.14, 0.7)
        glitch += pulse(t, T_POSE4Q - 0.02, T_POSE4Q + 0.14, 1.1)
        glitch += pulse(t, T_POSE5 - 0.03, T_POSE5 + 0.16, 0.95)
        glitch += pulse(t, Y_AT - 0.02, Y_AT + 0.12, 0.6)
        for i, cl in enumerate(CLICKS):
            glitch += pulse(t, cl, cl + 0.10, 0.2 + 0.06 * i)
        glitch += pulse(t, T_CLOSE0, T_CLOSE1, 0.55)
        glitch += 0.5 * self.screen_fx(t)
        glitch = tui.clamp(glitch, 0, 1.35)

        img = self.char.frame(t, pose, index, glitch)
        glow = 0.12
        glow += 0.30 * tui.span(t, Q_AT, Q_AT + 0.4)
        glow += 0.40 * tui.span(t, LAUGH_AT, LAUGH_AT + 0.5)
        glow += 0.25 * tui.span(t, Y_AT, Y_AT + 0.4)
        for i, cl in enumerate(CLICKS):
            glow += (0.30 + 0.06 * i) * pulse(t, cl, cl + 0.16, 1.0)
        glow_color = P.PINK if LAUGH_AT <= t < Y_AT else P.MAUVE
        for i, cl in enumerate(CLICKS):
            if i >= 3 and 0 <= t - cl < 0.18:
                glow_color = P.RED
        c.clipped(VIEW, lambda layer: characters.draw_card(
            layer, img, rect, radius=14, glow=glow,
            border=P.SURFACE1, border_alpha=200, glow_color=glow_color))
        self.draw_view_chrome(c, t, state)
        self.draw_status(c, t, state)
        self.draw_window_controls(c, t)

        hit = 0.0
        for i, cl in enumerate(CLICKS):
            if i >= 3:
                hit = max(hit, pulse(t, cl, cl + 0.12, 1.0))
        if hit > 0.01:
            c.rounded_rect(BOX, radius=16,
                           outline=P.rgba(P.RED, int(210 * hit)),
                           width=2 + int(2 * hit))

    def pose_id(self, t):
        return self.pose(int(round(t * FPS)), t)

    def post(self, c, t, frame_index):
        base = np.asarray(c.img.convert("RGB"), dtype=np.float32)
        arr = base.copy()
        arr *= self.scan
        arr += self.grain * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 12)))
        arr *= self.vignette[:, :, None]
        margin = int(round(60 * S))
        speed = max(1, int(round(46 * S)))
        y = int((t * speed) % (H + 2 * margin)) - margin
        for yy in range(max(0, y - int(round(2 * S))),
                        min(H, y + int(round(3 * S)))):
            arr[yy] = arr[yy] * 0.985 + 255 * 0.015

        g = self.screen_fx(t)
        if g > 0.01:
            rng = random.Random(900 + frame_index)
            out = arr.copy()
            yy0 = 0
            while yy0 < H:
                bh = rng.randint(max(2, int(round(12 * S))),
                                 max(3, int(round(70 * S))))
                dx = int(rng.uniform(-1, 1) * (4 + 18 * g) * S)
                if dx:
                    out[yy0:yy0 + bh] = np.roll(arr[yy0:yy0 + bh], dx, axis=1)
                yy0 += bh
            arr = out
            dx = int((2 + 7 * g) * S)
            arr[:, :, 0] = np.roll(arr[:, :, 0], dx, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -dx, axis=1)
            if 3.91 <= t < 3.935:
                arr = 255 - arr
            p = tui.clamp((t - 3.90) / 0.65)
            sy = int(p * (H + 80 * S)) - int(40 * S)
            for k, alpha in ((0, 0.55), (-int(6 * S), 0.22),
                             (-int(12 * S), 0.10)):
                y0 = max(0, sy + k)
                for yy in range(y0, min(H, y0 + max(1, int(4 * S)))):
                    arr[yy] = arr[yy] * (1 - alpha) + 255 * alpha

        flash = 0.0
        for i, cl in enumerate(CLICKS):
            if i >= 3:
                flash = max(flash, pulse(t, cl, cl + 0.06,
                                         0.16 if i == 5 else 0.10))
        flash += pulse(t, T_CLOSE1 - 0.02, T_CLOSE1 + 0.06, 0.13)
        flash += pulse(t, LAUGH_AT, LAUGH_AT + 0.08, 0.10)
        if flash > 0.001:
            arr = arr * (1 - flash) + 255 * flash
        k = tui.span(t, 0.0, 0.18)
        arr = base * (1 - k) + arr * k
        c.img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"),
                                "RGB").convert("RGBA")


_SHOT = None


def shot():
    global _SHOT
    if _SHOT is None:
        _SHOT = Shot3()
    return _SHOT


def render_frame(frame_index):
    return shot().render(frame_index)
