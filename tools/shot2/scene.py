"""Shot 2 — first contact.

6.93 s, 2560x1440 (v0.0.2, 4/3) or 1920x1080 (v0.0.1), 30 fps.  The shot
starts on shot1's final frame, clears the remaining aether panes, moves the
character card to the right, then builds a chatbox canvas around it.  The
'hello hello' effect resolves inside the 2.5 s formation budget; the rest is
the greeting beat that leaves room for the voice track added later.

The scene is authored in 1920x1080 design coordinates; the 1440p profile
scales every Canvas call by 4/3 and renders at 2560x1440.  The character card
is anchored to shot1 v0.0.2's tail (800x1350 at 56,33), so its design rect is
600x1012.5 at (42,24.75) rather than the 1080p 614x1037 at (19,11).
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import characters
import hello
import palette as P
import profile as prof
import tui
from paths import BUNDLE

PROFILE = prof.get_profile()
W, H = PROFILE.out_w, PROFILE.out_h
S = PROFILE.scale
FPS = 30
DURATION = PROFILE.duration
FRAMES = PROFILE.frames

# --- master clock -----------------------------------------------------------
T_CLEAR0 = 0.05
T_CLEAR1 = 0.42
T_MOVE0 = 0.25
T_MOVE1 = 0.65
T_FORM0 = 0.72
T_FORM1 = 1.55
T_UI0 = 1.05
T_UI1 = 1.80
T_SEND = 2.02
T_HELLO0 = 2.05
T_HELLO1 = 2.95
T_FORM_END = 3.20
T_TALK0 = 2.28          # hello voice starts: pose-04-idle -> pose-06-talk
T_POSE_BACK = 3.20      # back to pose-04 before the greeting bubble
T_GREET = 3.35
T_GREET_LOCK = T_GREET + 0.38
T_NAME = 5.72
T_WAIT = 6.05

BOX = (8, 8, 1912, 1072)
TITLE_H = 40
RAIL = (8, 48, 76, 1072)
SIDEBAR = (76, 48, 340, 1072)
THREAD = (340, 48, 1252, 1072)
VIEW = (1272, 64, 1884, 1044)
CHAR_START = PROFILE.char_start
CHAR_FLOAT = (1280, 56, 1880, 1068)
CHAR_INSET = (1323, 120, 1833, 980)
T_EMBED0 = 1.55
T_EMBED1 = 2.05

# old shot1 panes, in this profile's design frame
OLD_PANES = PROFILE.old_panes

CJK16 = 16
CJK15 = 15


def clock_hms(t):
    """Status-bar clock: starts 19:45:57, t-driven."""
    total = 19 * 3600 + 45 * 60 + 57 + int(t)
    return "%02d:%02d:%02d" % (total // 3600, (total // 60) % 60, total % 60)


def clock_hm(t):
    """Title/sidebar/message clock: 19:45, then 19:46 from t=3.0."""
    return "19:46" if t >= 3.0 else "19:45"



def visible(t, start):
    return t >= start


def pulse(t, start, end, amount=1.0):
    if t <= start or t >= end:
        return 0.0
    x = (t - start) / (end - start)
    return amount * math.sin(math.pi * x)


def blink(t, period=0.5):
    return (t % period) < period * 0.55


def scramble_text(target, t, start, end, seed=0):
    """Per-character garble that locks left to right."""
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


class Shot2:
    def __init__(self):
        characters.set_bundle(BUNDLE)
        characters.set_scale(S)
        self.char = characters.CharRenderer(
            *PROFILE.char_out, exact_rect=PROFILE.char_exact,
            shot1_last=PROFILE.shot1_last)
        self.chat_layer = None
        self.base_plate = Image.open(PROFILE.shot1_last).convert("RGB")
        if self.base_plate.size != (W, H):
            raise SystemExit("base plate is %s, expected %s"
                             % (self.base_plate.size, (W, H)))

        big = self.base_plate.resize(
            (int(round(2074 * S)), int(round(1166 * S))), Image.LANCZOS)
        big = big.filter(ImageFilter.GaussianBlur(15 * S))
        arr = np.asarray(big, dtype=np.float32)
        arr *= 0.94
        # catppuccin dusk tint
        gradient = np.zeros_like(arr)
        yy = np.linspace(0, 1, arr.shape[0])[:, None]
        gradient[:, :, 0] = 30 + 20 * (1 - yy)
        gradient[:, :, 1] = 28 + 12 * (1 - yy)
        gradient[:, :, 2] = 52 + 30 * (1 - yy)
        arr = arr * 0.90 + gradient * 0.10
        # darken the old pane ghosts further
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        for rect in OLD_PANES:
            md.rounded_rectangle(
                tuple(int(round(v * S)) for v in rect),
                radius=int(round(18 * S)), fill=190)
        mask = mask.filter(ImageFilter.GaussianBlur(18 * S))
        dark = Image.new("RGB", (W, H), (11, 11, 19))
        big = Image.composite(
            dark, Image.fromarray(np.clip(arr, 0, 255).astype("uint8")),
            mask.point(lambda v: int(255 * 0.80)))
        self.blur_big = big
        self.blur_plate = big.crop((
            int(round(77 * S)), int(round(43 * S)),
            int(round(1997 * S)), int(round(1123 * S))))
        # aurora behind the glass
        aurora = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ad = ImageDraw.Draw(aurora)
        ad.ellipse(tuple(int(round(v * S)) for v in (-300, -250, 700, 650)),
                   fill=P.rgba(P.MAUVE, 42))
        ad.ellipse(tuple(int(round(v * S)) for v in (1200, 300, 2200, 1300)),
                   fill=P.rgba(P.BLUE, 34))
        ad.ellipse(tuple(int(round(v * S)) for v in (500, 700, 1400, 1500)),
                   fill=P.rgba(P.PINK, 26))
        aurora = aurora.filter(ImageFilter.GaussianBlur(160 * S))
        self.aurora = aurora

        # vignette / scanline / grain plates
        yy, xx = np.mgrid[0:H, 0:W]
        nx = (xx - W / 2) / (W / 2)
        ny = (yy - H / 2) / (H / 2)
        r = np.sqrt(nx * nx + ny * ny)
        self.vignette = np.clip(1.0 - 0.20 * np.clip(r - 0.35, 0, None) ** 1.4,
                                0.62, 1.0).astype(np.float32)
        self.scan = np.ones((H, 1, 1), dtype=np.float32)
        step = max(2, int(round(4 * S)))
        half = max(2, int(round(2 * S)))
        self.scan[::step] = 0.965
        self.scan[::half] = 0.99
        rng = np.random.default_rng(20261119)
        self.grain = rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)

    # ---------------------------------------------------------------- plate
    def draw_plate(self, c, t):
        if t < 0.22:
            img = self.base_plate
        else:
            drift_x = int(round((8 + 6 * math.sin(t * 0.23)) * S))
            drift_y = int(round((5 + 4 * math.sin(t * 0.17 + 1.2)) * S))
            crop_x = int(round(77 * S)) + drift_x
            crop_y = int(round(43 * S)) + drift_y
            img = self.blur_big.crop((crop_x, crop_y, crop_x + W, crop_y + H))
            if t < 0.62:
                k = tui.span(t, 0.22, 0.62)
                blended = Image.blend(self.base_plate, img, k)
                img = blended
        c.img.paste(img.convert("RGBA"), (0, 0))
        if t > 0.35:
            c.img.alpha_composite(self.aurora)
        # faint grid, like a terminal stage
        if t > 0.35:
            grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(grid)
            alpha = int(10 * tui.span(t, 0.35, 0.9))
            cell = max(2, int(round(48 * S)))
            for x in range(0, W, cell):
                gd.line((x, 0, x, H), fill=P.rgba(P.OVERLAY0, alpha))
            for y in range(0, H, cell):
                gd.line((0, y, W, y), fill=P.rgba(P.OVERLAY0, alpha))
            c.img.alpha_composite(grid)


    # ------------------------------------------------------------ old panes
    def draw_clear(self, c, t):
        if t < 0.02 or t > 1.62:
            return
        # a dark slab grows down each old pane; it stays until the chatbox covers it
        wipe = tui.ease_in_out(tui.span(t, 0.12, 0.46))
        for index, rect in enumerate(OLD_PANES):
            x0, y0, x1, y1 = rect
            cover = int((y1 - y0) * wipe)
            if cover <= 0:
                continue
            slab = (x0, y0, x1, y0 + cover)
            c.panel(slab, P.CRUST, 244, radius=10,
                    border=P.SURFACE1, border_alpha=150,
                    top=P.MANTLE, bottom=P.CRUST)
            for yy in range(y0 + 8, y0 + cover, 11):
                c.hline(x0 + 6, x1 - 6, yy, P.SURFACE1, 55)
            if cover > 24:
                c.text((x0 + 12, y0 + 10), "// cleared", P.OVERLAY0, 9)
            if wipe < 0.999:
                c.hline(x0, x1, y0 + cover, P.MAUVE, 190, 2)
                c.hline(x0, x1, y0 + cover + 2, P.PINK, 90, 1)
        # the old character pane is a hole once the card has left it
        if t > 0.34:
            c.panel(CHAR_START, P.CRUST, 244, radius=18,
                    border=P.SURFACE1, border_alpha=130,
                    top=P.MANTLE, bottom=P.CRUST)
            for yy in range(CHAR_START[1] + 20, CHAR_START[3], 17):
                c.hline(CHAR_START[0] + 10, CHAR_START[2] - 10, yy,
                        P.SURFACE1, 40)
            c.text((CHAR_START[0] + 18, CHAR_START[3] - 38),
                   "// char detached", P.OVERLAY0, 9)


    def draw_clear_hud(self, c, t):
        # command HUD, floating above the character
        if 0.03 < t < 0.62:
            cmd = "elyms@prism:~$ clear --all"
            typed = cmd[: max(0, int(tui.span(t, 0.03, 0.17) * len(cmd)))]
            hud = (660, 884, 1112, 944)
            c.panel(hud, P.CRUST, 238, radius=6,
                    border=P.SURFACE1, border_alpha=160)
            c.text((674, 894), "aether // clear", P.OVERLAY1, 9)
            c.text((674, 914), typed, P.GREEN, 12)
            if blink(t, 0.18):
                c.text((674 + c.text_width(typed, 12), 914), "▌", P.TEXT, 12)
            if t > 0.18:
                c.text((1000, 914), "[ ok ]", P.TEAL, 12)

    # ------------------------------------------------------------- builder
    def builder_rect(self, t):
        p = tui.ease_in_out(tui.span(t, T_FORM0, T_FORM1))
        a = (620, 350, 1300, 730)
        return tui.lerp_rect(a, BOX, p)

    def draw_builder(self, c, t, rect):
        """Compact build log HUD; the chatbox itself is the growing window."""
        if t < T_FORM0 - 0.02 or t > 1.42:
            return
        alpha = 1.0 - tui.span(t, 1.28, 1.42)
        if alpha <= 0.01:
            return
        x0 = max(rect[0] + 18, 360)
        y0 = max(rect[1] + 18, 112)
        hud = (x0, y0, x0 + 560, y0 + 236)
        c.panel(hud, P.CRUST, int(238 * alpha), radius=9,
                border=P.SURFACE1, border_alpha=int(220 * alpha))
        c.hline(x0 + 1, hud[2] - 1, y0 + 26, P.SURFACE1, int(190 * alpha))
        for i, color in enumerate((P.RED, P.YELLOW, P.GREEN)):
            c.circle((x0 + 16 + i * 14, y0 + 13), 4, color, int(230 * alpha))
        c.text((x0 + 60, y0 + 7), "aether://build", P.SUBTEXT1, 10,
               alpha=int(240 * alpha))
        c.text((hud[2] - 58, y0 + 7), "4.32", P.OVERLAY0, 8,
               alpha=int(200 * alpha))
        progress = tui.span(t, 0.78, 1.10)
        logs = [
            ("$ aether build --target chatbox", P.TEXT),
            ("[ok] surface  2560x1440 @ 30", P.GREEN),
            ("[ok] palette  catppuccin/mocha", P.GREEN),
            ("[..] shell    cells 256x72", P.YELLOW),
            ("[..] thread   #first-contact", P.YELLOW),
            ("[..] viewport capture 160x90", P.YELLOW),
            ("[..] hello.effect compile", P.MAUVE),
        ]
        shown = int(tui.span(t, 0.76, 1.22) * len(logs)) + 1
        for index, (line, color) in enumerate(logs[:shown]):
            c.text((x0 + 14, y0 + 38 + index * 17), line[:52], color, 10,
                   alpha=int(238 * alpha))
        bar = (x0 + 14, hud[3] - 24, hud[2] - 14, hud[3] - 12)
        c.progress(bar, progress, P.MAUVE, P.SURFACE0, int(230 * alpha))
        c.text((x0 + 14, hud[3] - 10), "[%s] %d%%" % (
            "#" * int(progress * 18) + "-" * (18 - int(progress * 18)),
            int(progress * 100)), P.SUBTEXT0, 9, alpha=int(220 * alpha))


    def draw_cursor(self, c, t):
        if not (0.80 < t < 2.06):
            return
        keys = [
            (0.80, (820, 330)),
            (1.02, (300, 210)),
            (1.28, (620, 520)),
            (1.52, (980, 260)),
            (1.76, (720, 610)),
            (1.94, (1176, 952)),
        ]
        if t <= keys[0][0]:
            x, y = keys[0][1]
        elif t >= keys[-1][0]:
            x, y = keys[-1][1]
        else:
            x, y = keys[-1][1]
            for i in range(len(keys) - 1):
                t0, p0 = keys[i]
                t1, p1 = keys[i + 1]
                if t0 <= t <= t1:
                    k = tui.ease_in_out((t - t0) / (t1 - t0))
                    x = int(tui.lerp(p0[0], p1[0], k))
                    y = int(tui.lerp(p0[1], p1[1], k))
                    break
        # click ripples on the way
        for click in (1.02, 1.52, 1.94):
            age = t - click
            if 0 <= age < 0.28:
                r = int(5 + 22 * (age / 0.28))
                c.circle((x, y), r, None, int(180 * (1 - age / 0.28)),
                         outline=P.MAUVE, width=2)
        # arrow
        pts = [(x, y), (x + 15, y + 4), (x + 8, y + 9), (x + 12, y + 18),
               (x + 7, y + 19), (x + 3, y + 10), (x - 3, y + 15)]
        c.polygon(pts, fill=P.rgba(P.ROSEWATER, 250))
        c.line(pts + [pts[0]], color=P.CRUST, alpha=230, width=1)
        c.panel((x + 14, y + 18, x + 64, y + 34), P.CRUST, 210, radius=3)
        c.text((x + 18, y + 21), "ELYMS", P.MAUVE, 9, bold=True)

    # -------------------------------------------------------------- chatbox
    def draw_chatbox(self, c, t, state):
        # outer glass
        c.panel(BOX, P.BASE, 202, radius=16, border=P.SURFACE1,
                border_alpha=180, top=P.MANTLE, bottom=P.CRUST, shadow=0)
        c.rounded_rect(BOX, radius=16, outline=(205, 214, 244, 26), width=1)
        self.draw_title(c, t)
        self.draw_rail(c, t)
        self.draw_sidebar(c, t)
        self.draw_thread(c, t, state)
        self.draw_view_background(c, t)
        self.draw_status(c, t, state)

    def draw_title(self, c, t):
        c.hline(BOX[0] + 12, BOX[2] - 12, 48, P.SURFACE1, 190)
        c.text((24, 18), "◆", P.MAUVE, 14)
        c.text((48, 18), "aether", P.OVERLAY2, 12)
        c.text((98, 18), "://", P.SURFACE2, 12)
        c.text((124, 18), "chat", P.TEXT, 12)
        c.text((164, 18), "/", P.SURFACE2, 12)
        c.text((174, 18), "#first-contact", P.MAUVE, 12)
        c.text((1518, 20), "●", P.GREEN, 10)
        c.text((1532, 18), "LIVE", P.GREEN, 11, bold=True)
        c.text((1588, 18), "42 ms", P.TEAL, 11)
        c.text((1644, 18), clock_hm(t), P.OVERLAY1, 11)

    def draw_window_controls(self, c, t):
        p = tui.span(t, 1.45, 1.65)
        if p <= 0.01:
            return
        for index, color in enumerate((P.RED, P.YELLOW, P.GREEN)):
            x = 1816 + index * 18
            c.circle((x, 28), 5, color, int(235 * p))
            c.circle((x, 28), 5, None, int(90 * p), outline=P.CRUST, width=1)

    def draw_rail(self, c, t):
        c.vline(76, 48, 1072, P.SURFACE1, 150)
        items = [
            ("E", P.MAUVE, True),
            ("#", P.BLUE, False),
            ("◆", P.TEAL, False),
            ("~", P.PEACH, False),
            ("+", P.SURFACE1, False),
        ]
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

    def draw_sidebar(self, c, t):
        c.panel((76, 48, 340, 1072), P.MANTLE, 110, radius=0,
                border=None)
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
        channels = [
            ("first-contact", True, "0"),
            ("general", False, ""),
            ("voice-lab", False, ""),
            ("renders", False, ""),
        ]
        for index, (name, selected, badge) in enumerate(channels):
            y = 162 + index * 26
            if selected:
                c.panel((84, y - 3, 332, y + 21), P.SURFACE0, 190,
                        radius=5)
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
            c.avatar((92, y, 110, y + 18), name[0].upper(), color, P.CRUST,
                     radius=5, size=9)
            c.text((118, y + 1), name, P.SUBTEXT1, 11)
            c.circle((294, y + 9), 3, dot, 230)
            c.text((300, y + 2), status, P.OVERLAY0, 7)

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
        # bottom gradient for the nameplate
        gw = max(1, int(round((VIEW[2] - VIEW[0]) * S)))
        gh = max(1, int(round(118 * S)))
        grad = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for y in range(gh):
            a = int(225 * (y / max(1, gh - 1)) ** 1.15)
            gd.line((0, y, grad.width, y), fill=(11, 11, 19, a))
        c.img.alpha_composite(
            grad, (int(round(VIEW[0] * S)),
                   int(round((VIEW[3] - 118) * S))))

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
               "● speaking" if state.get("speaking") else "● idle",
               P.PINK if state.get("speaking") else P.OVERLAY1, 9)
        c.text((VIEW[0] + 16, 1030),
               "elyms-01 · 160×90 · 30 fps", P.OVERLAY0, 9)
        vals = state.get("wave", [0.2] * 30)
        c.waveform((VIEW[0] + 250, 1000, VIEW[2] - 156, 1032),
                   vals, P.TEAL, 220, 3)
        for index, label in enumerate(("MIC", "CAM", "●")):
            rect = (VIEW[2] - 144 + index * 42, 996,
                    VIEW[2] - 108 + index * 42, 1032)
            c.panel(rect, P.SURFACE0, 210, radius=8, border=P.SURFACE1,
                    border_alpha=120)
            c.text((rect[0] + 8, rect[1] + 9), label, P.SUBTEXT0, 8, bold=True)

    def draw_embed_chrome(self, c, t, rect):
        if not (T_EMBED0 - 0.02 < t < T_EMBED1 + 0.02):
            return
        fade = 1.0 - tui.span(t, T_EMBED1 - 0.12, T_EMBED1 + 0.02)
        if fade <= 0.01:
            return
        c.dashed_rect((rect[0] - 4, rect[1] - 4, rect[2] + 4, rect[3] + 4),
                      P.MAUVE, int(225 * fade))
        pill = (rect[0] + 8, rect[3] - 32, rect[0] + 170, rect[3] - 10)
        c.panel(pill, P.CRUST, int(210 * fade), radius=4)
        c.text((pill[0] + 8, pill[1] + 7), "CAPTURE 160×90", P.MAUVE, 10,
               bold=True, alpha=int(240 * fade))
        if t < T_EMBED1 - 0.05:
            y = int(rect[1] + (rect[3] - rect[1]) *
                    tui.span(t, T_EMBED0 + 0.03, T_EMBED1 - 0.05))
            c.hline(rect[0], rect[2], y, P.ROSEWATER, int(190 * fade), 2)
            c.hline(rect[0], rect[2], y + 2, P.PINK, int(80 * fade), 2)

    def draw_status(self, c, t, state):
        c.hline(356, 1236, 1052, P.SURFACE1, 120)
        c.text((360, 1058), "CONNECTED", P.GREEN, 8, bold=True, spacing=1)
        c.text((438, 1058), "·", P.SURFACE1, 8)
        c.text((446, 1058), "42 ms", P.TEAL, 8)
        c.text((492, 1058), "·", P.SURFACE1, 8)
        c.text((500, 1058), "TLS 1.3", P.OVERLAY0, 8)
        c.text((1140, 1058), clock_hms(t), P.OVERLAY0, 8)
        c.text((1200, 1058), "aether 4.32", P.OVERLAY0, 8)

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

        if t < T_SEND:
            self.draw_waiting_thread(c, t)
        else:
            self.draw_hello_message(c, t, state)
            if t >= T_GREET:
                self.draw_greeting(c, t, state)
            else:
                self.draw_typing(c, t, 600, "ELYMS is typing", P.MAUVE)

        # scrollbar
        c.panel((1238, 140, 1244, 880), P.SURFACE0, 90, radius=3)
        c.panel((1238, 260, 1244, 520), P.SURFACE2, 160, radius=3)
        self.draw_composer(c, t, state)

    def draw_composer(self, c, t, state):
        c.panel((356, 916, 1236, 1024), P.BASE, 190, radius=10,
                border=P.SURFACE1, border_alpha=180)
        typed = state.get("typed", "")
        c.text((374, 936), ">", P.MAUVE, 18, bold=True)
        if typed:
            c.text((400, 940), typed, P.TEXT, 15)
            x = 400 + c.text_width(typed, 15) + 2
        else:
            placeholder = "message #first-contact"
            color = P.OVERLAY1
            if t >= T_WAIT:
                placeholder = "waiting for you…"
                color = P.MAUVE
            c.text((400, 940), placeholder, color, 15)
            x = 394
        if blink(t, 0.6):
            c.panel((x, 938, x + 2, 960), P.MAUVE, 220, radius=1)
        c.hline(370, 1220, 982, P.SURFACE1, 90)
        c.text((374, 992), "@", P.SUBTEXT0, 12)
        c.text((402, 992), ":)", P.SUBTEXT0, 10)
        c.text((430, 992), "+", P.SUBTEXT0, 13)
        c.text((470, 994), "ENTER to send · SHIFT+ENTER newline",
               P.OVERLAY0, 8)
        flash = pulse(t, T_SEND - 0.10, T_SEND + 0.12, 1.0)
        send_fill = P.PINK if flash > 0.3 else P.MAUVE
        c.panel((1140, 932, 1220, 976), send_fill, 240, radius=8)
        c.text((1156, 944), "SEND", P.CRUST, 12, bold=True)
        if flash > 0.3:
            c.panel((1136, 928, 1224, 980), P.ROSEWATER, int(120 * flash),
                    radius=10)

    def draw_waiting_thread(self, c, t):
        c.avatar((364, 190, 400, 226), "a", P.SURFACE1, P.SUBTEXT0,
                 radius=8, size=14)
        c.text((412, 194), "aether", P.SUBTEXT1, 13, bold=True)
        c.text((468, 196), "19:44", P.OVERLAY0, 9)
        c.text((412, 218), "channel is live. the character is still", P.SUBTEXT0, 12)
        c.text((412, 236), "assembling its surface.", P.SUBTEXT0, 12)
        if t > 0.7:
            self.draw_typing(c, t, 300, "ELYMS is building", P.MAUVE)

    def draw_hello_message(self, c, t, state):
        pop = tui.span(t, T_SEND, T_SEND + 0.10)
        c.avatar((364, 180, 400, 216), "E", P.MAUVE, P.CRUST, radius=9,
                 size=15)
        c.text((412, 184), "ELYMS", P.MAUVE, 13, bold=True)
        c.badge((472, 184, 510, 201), "HOST", P.BLUE, P.CRUST, 8)
        c.text((522, 186), "19:45", P.OVERLAY0, 9)
        c.text((1128, 186), "first message", P.OVERLAY0, 9)
        bubble = (412, 216, 1190, 560)
        c.panel(bubble, P.BASE, 150, radius=10, border=P.SURFACE1,
                border_alpha=170)
        c.text((430, 230), "hello_hello.wav", P.SUBTEXT0, 10)
        c.text((430, 246), "terminal-native · 0.8 s", P.OVERLAY0, 9)
        c.text((1108, 230), "0x01", P.OVERLAY0, 9)

        if t < T_HELLO0 + 0.05:
            # a small pre-roll cursor
            c.text((430, 290), "█", P.MAUVE, 26)
        else:
            lock = tui.span(t, T_HELLO0 + 0.15, T_HELLO1)
            glitch = 1.0 - lock
            glitch += pulse(t, 2.55, 2.80, 0.6)
            glitch = tui.clamp(glitch, 0, 1.25)
            hello.draw(c, 801, 288, t, lock, glitch, int(t * 30), 104,
                       alpha=pop)
        # media player under the effect word
        if t > T_HELLO1 - 0.25:
            c.text((430, 432), "▶", P.GREEN, 11)
            elapsed = tui.clamp(t - 2.28, 0, 0.75)
            c.text((450, 430), "replay" if t >= 3.03 else "play",
                   P.SUBTEXT0, 10)
            c.text((508, 430), "00:00.%d / 00:00.8" % int(elapsed * 10),
                   P.OVERLAY0, 9)
            vals = state.get("hello_wave", [0.2] * 40)
            c.waveform((620, 436, 1150, 474), vals, P.TEAL, 170, 3)
            c.text((430, 490), "transcript", P.OVERLAY0, 9)
            c.text((430, 506), "hello hello", P.PINK, 12, bold=True)
            if t > T_HELLO1:
                c.text((1120, 490), "✓✓ read", P.TEAL, 9)
            c.pill((430, 524, 470, 544), "♥ 1", P.SURFACE0, P.PINK, 210, 9)
            c.pill((478, 524, 518, 544), "◆ 2", P.SURFACE0, P.LAVENDER, 210, 9)
            c.text((1160, 528), clock_hm(t), P.OVERLAY0, 8)

    def draw_greeting(self, c, t, state):
        # first greeting bubble
        c.avatar((364, 584, 400, 620), "E", P.MAUVE, P.CRUST, radius=9,
                 size=15)
        c.text((412, 588), "ELYMS", P.MAUVE, 13, bold=True)
        c.text((472, 590), clock_hm(t), P.OVERLAY0, 9)
        bubble1 = (412, 620, 1090, 700)
        c.panel(bubble1, P.BASE, 160, radius=10, border=P.SURFACE1,
                border_alpha=170)
        target1 = "镜头对面的人，你好呀。"
        text1 = scramble_text(target1, t, T_GREET, T_GREET + 0.38, seed=2)
        c.text((432, 644), text1, P.TEXT, 16, cjk=True)
        if t > T_GREET_LOCK:
            c.text((1032, 644), "▸", P.TEAL, 12)
            c.text((1050, 646), "00:03", P.TEAL, 9)
            c.text((412, 712), "·", P.LAVENDER, 9)
            c.text((426, 710), "seen", P.OVERLAY0, 9)

        if t >= T_NAME:
            bubble2 = (412, 736, 1000, 812)
            c.panel(bubble2, P.BASE, 160, radius=10,
                    border=P.SURFACE1, border_alpha=170)
            target2 = "你叫什么名字？"
            text2 = scramble_text(target2, t, T_NAME, T_NAME + 0.34, seed=3)
            c.text((432, 760), text2, P.TEXT, 16, cjk=True)
            if t > T_NAME + 0.34:
                c.text((926, 760), "✓✓", P.TEAL, 9)
            self.draw_typing(c, t, 826, "ELYMS is waiting for you", P.MAUVE)
        else:
            self.draw_typing(c, t, 736, "ELYMS is typing", P.MAUVE)
        # a floating reaction
        if t > 4.9:
            p = tui.span(t, 4.9, 5.15)
            c.pill((1010, 664, 1076, 688), "♥ first", P.SURFACE0, P.PINK,
                   int(210 * p), 9)

    def draw_typing(self, c, t, y, label, color):
        dots = "." * (1 + int(t * 3) % 3)
        c.text((412, y), label, P.OVERLAY1, 10)
        c.text((412 + c.text_width(label, 10), y), dots, color, 10, bold=True)

    # -------------------------------------------------------------- frame
    def char_rect(self, t):
        move = tui.ease_in_out(tui.span(t, T_MOVE0, T_MOVE1))
        rect = tui.lerp_rect(CHAR_START, CHAR_FLOAT, move)
        if 0 < move < 1:
            lift = int(10 * math.sin(math.pi * move))
            rect = (rect[0], rect[1] - lift, rect[2], rect[3] - lift)
        if t >= T_EMBED0:
            p = tui.ease_in_out(tui.span(t, T_EMBED0, T_EMBED1))
            rect = tui.lerp_rect(CHAR_FLOAT, CHAR_INSET, p)
        return rect

    def render(self, frame_index):
        if frame_index == 0:
            # exact shot1 tail; continuity is a hard requirement at the cut
            return self.base_plate.copy()
        t = frame_index / FPS
        state = self.state(t)
        c = tui.Canvas(W, H, (0, 0, 0, 255), scale=S)
        self.draw_plate(c, t)
        self.draw_clear(c, t)

        # character rect and pose: silent build -> hello -> greeting
        rect = self.char_rect(t)
        if t < T_TALK0:
            pose = "pose-04-idle"
            index = (frame_index + 21) % 180
        elif t < T_POSE_BACK:
            pose = "pose-06-talk"
            index = (frame_index - int(T_TALK0 * FPS)) % 180
        else:
            pose = "pose-04-talk"
            index = (frame_index - int(T_POSE_BACK * FPS) + 22) % 180
        glitch = 0.05
        glitch += pulse(t, T_MOVE0, T_MOVE0 + 0.22, 0.9)
        glitch += pulse(t, 0.55, 0.74, 0.55)
        glitch += pulse(t, T_GREET - 0.14, T_GREET + 0.08, 0.5)
        glitch += pulse(t, 4.55, 4.70, 0.45)
        glitch += pulse(t, 6.55, 6.75, 0.55)
        glitch = tui.clamp(glitch, 0, 1.2)
        exact = 1.0 - tui.span(t, 0.0, 0.14)
        img = self.char.frame(t, pose, index, glitch, exact_blend=exact)

        # builder + chatbox
        if t >= T_FORM0:
            b_rect = self.builder_rect(t)
            chat_alpha = tui.span(t, 0.88, 1.06)
            if chat_alpha > 0.01:
                layer = tui.Canvas(W, H, (0, 0, 0, 0), scale=S)
                self.draw_chatbox(layer, t, state)
                # crop to the box before scaling: no double inset (F)
                crop_box = tuple(int(round(v * S)) for v in BOX)
                content = layer.img.crop(crop_box)
                rw = max(2, int(round((b_rect[2] - b_rect[0]) * S)))
                rh = max(2, int(round((b_rect[3] - b_rect[1]) * S)))
                scaled = content.resize((rw, rh), Image.LANCZOS)
                if chat_alpha < 0.999:
                    a = scaled.getchannel("A").point(
                        lambda v: int(v * chat_alpha))
                    scaled.putalpha(a)
                c.img.alpha_composite(
                    scaled, (int(round(b_rect[0] * S)),
                             int(round(b_rect[1] * S))))

        # character card, under the forming builder but above the plate
        glow = 0.12 + 0.55 * tui.span(t, T_GREET, T_GREET + 0.5)
        glow += 0.25 * pulse(t, 3.35, 3.95, 1.0)
        if t >= T_GREET:
            # slow push-in on the character, clipped to its viewport
            zoom = 1.0 + 0.030 * tui.span(t, T_GREET, 6.9)
            cx = (rect[0] + rect[2]) / 2
            cy = (rect[1] + rect[3]) / 2
            zw = (rect[2] - rect[0]) * zoom
            zh = (rect[3] - rect[1]) * zoom
            zrect = (cx - zw / 2, cy - zh / 2, cx + zw / 2, cy + zh / 2)
            c.clipped(VIEW, lambda layer: characters.draw_card(
                layer, img, zrect, radius=14, glow=glow,
                border=P.SURFACE1, border_alpha=200))
        elif t >= T_EMBED1:
            c.clipped(VIEW, lambda layer: characters.draw_card(
                layer, img, rect, radius=14, glow=glow,
                border=P.SURFACE1, border_alpha=200))
        else:
            if T_MOVE0 < t < T_MOVE1:
                ghost = self.char_rect(t - 1 / FPS)
                c.panel(ghost, P.MAUVE, 10, radius=18,
                        border=P.SKY, border_alpha=35)
            characters.draw_card(c, img, rect, radius=18, glow=glow,
                                 border=P.SURFACE1, border_alpha=200)

        # the clear HUD sits above the moving card
        self.draw_clear_hud(c, t)

        # build logs float above the card until the chatbox takes over
        if t >= T_FORM0:
            self.draw_builder(c, t, self.builder_rect(t))

        # the character's pointer is what assembles the surface
        self.draw_cursor(c, t)

        # capture chrome follows the card while it embeds
        self.draw_embed_chrome(c, t, rect)

        # viewport overlays sit above the card
        chrome = tui.span(t, 1.96, 2.12)
        if chrome > 0.01:
            ov = tui.Canvas(W, H, (0, 0, 0, 0), scale=S)
            self.draw_view_chrome(ov, t, state)
            c.composite(ov, chrome)

        # first-contact toast
        toast = tui.span(t, 5.96, 6.12) * (1.0 - tui.span(t, 6.48, 6.68))
        if toast > 0.01:
            c.panel((760, 142, 1170, 180), P.CRUST, int(238 * toast),
                    radius=8, border=P.MAUVE, border_alpha=int(180 * toast))
            c.circle((784, 161), 7, P.GREEN, int(220 * toast))
            c.text((778, 155), "✓", P.CRUST, 10, bold=True,
                   alpha=int(240 * toast))
            c.text((802, 154), "first contact established", P.TEXT, 11,
                   alpha=int(240 * toast))
            c.text((1080, 156), "19:46", P.OVERLAY1, 9,
                   alpha=int(220 * toast))

        # window controls stay at the top-right of the whole layout
        self.draw_window_controls(c, t)

        # post
        self.post(c, t, frame_index)
        return c.img.convert("RGB")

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
        typed_count = int(tui.clamp((t - 1.30) / 0.70) * len("hello hello"))
        typed = "hello hello"[:typed_count] if t < T_SEND else ""
        return {
            "wave": wave,
            "hello_wave": hello_wave,
            "speaking": (T_TALK0 <= t <= 2.98) or (3.36 <= t <= 5.63),
            "typed": typed,
        }

    def post(self, c, t, frame_index):
        base = np.asarray(c.img.convert("RGB"), dtype=np.float32)
        arr = base.copy()
        # scanline + grain + vignette
        arr *= self.scan
        arr += self.grain * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 12)))
        arr *= self.vignette[:, :, None]
        # slow bright scan band
        margin = int(round(60 * S))
        speed = max(1, int(round(46 * S)))
        y = int((t * speed) % (H + 2 * margin)) - margin
        for yy in range(max(0, y - int(round(2 * S))),
                        min(H, y + int(round(3 * S)))):
            arr[yy] = arr[yy] * 0.985 + 255 * 0.015
        # occasional whole-frame chromatic tear
        g = pulse(t, 0.34, 0.44, 1.0) + pulse(t, 3.20, 3.32, 0.9)
        if g > 0.2:
            dx = int(round((1 + g * 3) * S))
            arr[:, :, 0] = np.roll(arr[:, :, 0], dx, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -dx, axis=1)
        # impact flash when the word locks
        lock_flash = pulse(t, 2.68, 2.94, 0.14)
        if lock_flash > 0.001:
            arr = arr * (1 - lock_flash) + 255 * lock_flash
        # ease from the untouched shot1 tail into the film texture
        k = tui.span(t, 0.0, 0.18)
        arr = base * (1 - k) + arr * k
        c.img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGB").convert("RGBA")


def render_frame(frame_index):
    return shot().render(frame_index)


_SHOT = None


def shot():
    global _SHOT
    if _SHOT is None:
        _SHOT = Shot2()
    return _SHOT
