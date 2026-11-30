"""Shot 3B v2 — 5.2 s hand-off, with a more violent render-end exit.

Front (the jealous line) gets more room; Elyms' card tears into bands and the
view reports RENDER STOPPED; the chat then collapse-fragments into the terminal
line over the Nanally wallpaper.
"""

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shot3"))

import scene as s3  # noqa: E402
import characters  # noqa: E402
import palette as P  # noqa: E402
import tui  # noqa: E402

W, H, FPS = s3.W, s3.H, s3.FPS
S = s3.S
DURATION = 5.2
FRAMES = 156
WORK_B = HERE.parents[1] / "work/shot3"

NEW_HDR_Y = 1722
NEW_BUBBLE_Y = 1762
STRIP = (360, 530, 1560, 550)
LINE = "等等，你桌面上别的女人是谁？"

T_LINE0 = 0.70
T_LINE1 = 1.70
T_HOLD = 1.85
T_EXIT0 = 1.85
T_EXIT1 = 2.60
T_CLOSE = 2.85
T_KILL = 2.95
T_COLLAPSE_END = 3.40
T_STRIP = 3.35
T_STRIP_LINE0 = 3.50
T_STRIP_LINE1 = 4.15

characters.POSE_NAMES[1] = ("pose-01-talk", 180)


def pulse(t, start, end, amount=1.0):
    if t <= start or t >= end:
        return 0.0
    x = (t - start) / (end - start)
    return amount * math.sin(math.pi * x)


def pos_b(t):
    keys = [(0.00, (1770, 116)), (2.40, (1770, 116)), (2.70, (1816, 28)),
            (2.85, (1816, 28)), (3.10, (1780, 70)), (3.60, (1600, 300)),
            (4.20, (1450, 520)), (5.20, (1480, 820))]
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        t0, p0 = keys[i]
        t1, p1 = keys[i + 1]
        if t0 <= t <= t1:
            k = tui.ease_in_out((t - t0) / (t1 - t0))
            return (tui.lerp(p0[0], p1[0], k), tui.lerp(p0[1], p1[1], k))
    return keys[-1][1]


def scale_b(t):
    s = 0.88
    if 2.60 <= t <= 2.95:
        s = 1.12
    s += 0.20 * pulse(t, 2.85, 3.05, 1.0)
    if t >= 2.95:
        s = 0.88
    return s


class Shot3B(s3.Shot3):
    def __init__(self):
        super().__init__()
        wp = Image.open(WORK_B / "assets/wallpaper-nanally.jpeg").convert("RGB")
        self.wallpaper = ImageOps.fit(wp, (W, H), Image.LANCZOS).convert("RGBA")
        self.base = s3.shot().render(299)
        self.base_arr = np.asarray(self.base, dtype=np.float32)
        self.scroll_provider = self.scroll_b

    def scroll_b(self, t):
        # B11: scroll 0.50–0.70, then type 0.70–1.70, lock 1.70.
        if t <= 0.50:
            return 842.0
        if t >= 0.70:
            return 982.0
        return tui.lerp(842.0, 982.0, tui.ease_in_out((t - 0.50) / 0.20))

    def pose(self, frame_index, t):
        if t < 0.45:
            return 6, 74 + frame_index
        return 1, 30 + frame_index - int(0.45 * FPS)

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
        return {"wave": wave, "hello_wave": hello_wave, "typed": "",
                "send_flash": 0.0,
                "typing": 0.45 <= t < T_LINE1,
                "offline": t >= T_EXIT0,
                "closing": T_CLOSE <= t < T_KILL,
                "killed": t >= T_KILL}

    # ------------------------------------------------------------ thread
    def draw_messages(self, c, t, state, scroll):
        tt = t + 10.0
        def y(v):
            return v - scroll

        self.draw_question(c, tt, y(s3.Q_HDR_Y), y(s3.Q_BUBBLE_Y))
        self.draw_sticker(c, tt, y(s3.ST_HDR_Y), y(s3.ST_BUBBLE_Y))
        self.draw_answer(c, tt, y(s3.Y_HDR_Y), y(s3.Y_BUBBLE_Y))
        if 0.40 <= t < T_LINE0:
            self.draw_typing(c, t, y(NEW_HDR_Y), "ELYMS is typing", P.MAUVE)
        if t >= T_LINE0:
            self.draw_new_message(c, t, y(NEW_HDR_Y), y(NEW_BUBBLE_Y))

    def draw_new_message(self, c, t, y_hdr, y_bub):
        c.avatar((364, y_hdr, 400, y_hdr + 36), "E", P.MAUVE, P.CRUST,
                 radius=9, size=15)
        c.text((412, y_hdr + 4), "ELYMS", P.MAUVE, 13, bold=True)
        c.text((472, y_hdr + 6), "19:46", P.OVERLAY0, 9)
        c.panel((412, y_bub, 812, y_bub + 80), P.BASE, 160, radius=10,
                border=P.SURFACE1, border_alpha=170)
        text = s3.scramble_text(LINE, t, T_LINE0, T_LINE1, seed=9)
        c.text((432, y_bub + 24), text, P.TEXT, 16, cjk=True)

    # ------------------------------------------------------------- card
    def draw_chatbox(self, c, t, state):
        c.panel(s3.BOX, P.BASE, 202, radius=16, border=P.SURFACE1,
                border_alpha=180, top=P.MANTLE, bottom=P.CRUST, shadow=0)
        c.rounded_rect(s3.BOX, radius=16,
                       outline=(205, 214, 244, 26), width=1)
        self.draw_title_b(c, t, state)
        self.draw_rail(c, t)
        self.draw_sidebar(c, t + 10.0)
        self.draw_thread(c, t, state)
        self.draw_view_background(c, t)

        tg = t + 10.0
        rect = self.card_rect(tg)
        pose, index = self.pose_id(t)
        glitch = 0.05
        glitch += pulse(t, 0.45, 0.60, 0.5)
        glitch += 0.7 * pulse(t, T_EXIT0, T_EXIT1, 1.0)
        glitch += pulse(t, T_CLOSE, T_CLOSE + 0.12, 0.8)
        img = self.char.frame(tg, pose, index, tui.clamp(glitch, 0, 1.3))

        exitp = tui.span(t, T_EXIT0, T_EXIT1)
        if exitp < 1.0:
            glow = 0.12
            glow += 0.30 * tui.span(tg, s3.Q_AT, s3.Q_AT + 0.4)
            glow += 0.40 * tui.span(tg, s3.LAUGH_AT, s3.LAUGH_AT + 0.5)
            glow += 0.25 * tui.span(tg, s3.Y_AT, s3.Y_AT + 0.4)
            glow = glow * (1 - exitp) + 0.45 * exitp
            layer = tui.Canvas(W, H, (0, 0, 0, 0), scale=S)
            rr = (rect[0] - 80 * exitp, rect[1] + 12 * exitp,
                  rect[2] - 80 * exitp, rect[3] + 12 * exitp)
            characters.draw_card(layer, img, rr, radius=14,
                                 glow=glow, border=P.SURFACE1,
                                 border_alpha=200,
                                 glow_color=P.RED if exitp > 0.01 else P.MAUVE)
            view_rect = layer.srect(s3.VIEW)
            crop = layer.img.crop(view_rect)
            base_x, base_y = c.sx(s3.VIEW[0]), c.sy(s3.VIEW[1])
            if exitp <= 0.001:
                c.img.alpha_composite(crop, (base_x, base_y))
            else:
                rng = random.Random(777 + int(t * 30))
                bands = 18
                bh = max(1, crop.height // bands)
                for i in range(bands):
                    y0 = i * bh
                    y1 = min(crop.height, y0 + bh)
                    if y1 <= y0:
                        continue
                    band = crop.crop((0, y0, crop.width, y1))
                    dx = int(rng.uniform(-1, 1) * (4 + 36 * exitp) * S)
                    dy = int(rng.uniform(-1, 1) * (3 + 24 * exitp) * S)
                    a = band.getchannel("A").point(
                        lambda v: int(v * (1 - exitp)))
                    band.putalpha(a)
                    c.img.alpha_composite(band, (base_x + dx,
                                                 base_y + y0 + dy))

        self.draw_view_chrome_b(c, t, state)
        self.draw_status_b(c, t, state)
        self.draw_window_controls_b(c, t)

    def draw_title_b(self, c, t, state):
        c.hline(s3.BOX[0] + 12, s3.BOX[2] - 12, 48, P.SURFACE1, 190)
        c.text((24, 18), "◆", P.MAUVE, 14)
        c.text((48, 18), "aether", P.OVERLAY2, 12)
        c.text((98, 18), "://", P.SURFACE2, 12)
        c.text((124, 18), "chat", P.TEXT, 12)
        c.text((164, 18), "/", P.SURFACE2, 12)
        c.text((174, 18), "#first-contact", P.MAUVE, 12)
        if state["killed"]:
            c.text((1518, 20), "●", P.RED, 10)
            c.text((1532, 18), "KILLED", P.RED, 11, bold=True)
            c.text((1594, 18), "process terminated", P.OVERLAY1, 10)
        elif state["closing"]:
            c.text((1518, 20), "●", P.OVERLAY1, 10)
            spin = "◐◓◑◒"[int(t * 12) % 4]
            c.text((1532, 18), spin + " closing…", P.YELLOW, 11, bold=True)
        elif state["offline"]:
            c.text((1518, 20), "●", P.OVERLAY1, 10)
            c.text((1532, 18), "OFFLINE", P.OVERLAY1, 11, bold=True)
            c.text((1594, 18), "signal lost", P.OVERLAY0, 10)
        else:
            c.text((1518, 20), "●", P.GREEN, 10)
            c.text((1532, 18), "LIVE", P.GREEN, 11, bold=True)
            c.text((1588, 18), "42 ms", P.TEAL, 11)
        c.text((1740, 18), s3.clock_hm(t + 10.0), P.OVERLAY1, 11)

    def draw_view_chrome_b(self, c, t, state):
        gw = max(1, int(round((s3.VIEW[2] - s3.VIEW[0]) * S)))
        gh = max(1, int(round(118 * S)))
        grad = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for y in range(gh):
            a = int(225 * (y / max(1, gh - 1)) ** 1.15)
            gd.line((0, y, gw, y), fill=(11, 11, 19, a))
        c.img.alpha_composite(grad, (c.sx(s3.VIEW[0]),
                                     c.sy(s3.VIEW[3] - 118)))

        off = state["offline"]
        c.text((s3.VIEW[0] + 16, s3.VIEW[1] + 6), "ELYMS", P.MAUVE, 14,
               bold=True)
        c.text((s3.VIEW[0] + 76, s3.VIEW[1] + 8), "●",
               P.OVERLAY1 if off else P.GREEN, 9)
        c.text((s3.VIEW[0] + 88, s3.VIEW[1] + 7),
               "OFFLINE" if off else "ONLINE",
               P.OVERLAY1 if off else P.GREEN, 9)
        c.text((s3.VIEW[0] + 186, s3.VIEW[1] + 8), "FOOT // 160×90",
               P.OVERLAY1, 9)
        pill_label = "● STOPPED" if off else "● LIVE"
        pill_color = P.OVERLAY1 if off else P.RED
        c.pill((s3.VIEW[2] - 132, s3.VIEW[1] + 4,
                s3.VIEW[2] - 8, s3.VIEW[1] + 26),
               pill_label, P.CRUST, pill_color, 225, 9, bold=True,
               outline=P.SURFACE1)

        c.text((s3.VIEW[0] + 16, 982), "ELYMS", P.TEXT, 22, bold=True)
        c.text((s3.VIEW[0] + 16, 1014), "first contact", P.OVERLAY1, 10)
        status = "● offline" if off else ("● typing" if state["typing"] else "● idle")
        color = P.OVERLAY1 if off else (P.PINK if state["typing"] else P.OVERLAY1)
        c.text((s3.VIEW[0] + 128, 1014), status, color, 9)
        c.text((s3.VIEW[0] + 16, 1030),
               "elyms-01 · render stopped" if off
               else "elyms-01 · 160×90 · 30 fps",
               P.RED if off else P.OVERLAY0, 9)
        vals = ([0.05] * 30 if (off or not state["typing"])
                else state.get("wave", [0.2] * 30))
        c.waveform((s3.VIEW[0] + 178, 1000, s3.VIEW[2] - 156, 1032),
                   vals, P.TEAL, 220, 3)
        for index, label in enumerate(("MIC", "CAM", "●")):
            rect = (s3.VIEW[2] - 144 + index * 42, 996,
                    s3.VIEW[2] - 108 + index * 42, 1032)
            c.panel(rect, P.SURFACE0, 210, radius=8, border=P.SURFACE1,
                    border_alpha=120)
            c.text((rect[0] + 8, rect[1] + 9), label, P.SUBTEXT0, 8,
                   bold=True)
        if off:
            a = tui.span(t, T_EXIT0, T_EXIT0 + 0.10)
            c.text((s3.VIEW[0] + 150, 466), "RENDER STOPPED", P.RED, 16,
                   bold=True, alpha=int(235 * a))
            c.text((s3.VIEW[0] + 150, 492), "signal lost · 160×90",
                   P.OVERLAY1, 9, alpha=int(220 * a))

    def draw_status_b(self, c, t, state):
        c.hline(356, 1236, 1058, P.SURFACE1, 120)
        closing = state["closing"]
        killed = state.get("killed", False)
        offline = state.get("offline", False)
        if killed:
            label, color, latency, third = "KILLED", P.RED, "—", "CLOSED"
        elif closing:
            label, color, latency, third = "CLOSING", P.YELLOW, "—", "CLOSED"
        elif offline:
            label, color, latency, third = (
                "DISCONNECTED", P.OVERLAY1, "—", "TLS 1.3")
        else:
            label, color, latency, third = (
                "CONNECTED", P.GREEN, "42 ms", "TLS 1.3")
        c.text((360, 1064), label, color, 8, bold=True, spacing=1)
        c.text((438, 1064), "·", P.SURFACE1, 8)
        c.text((446, 1064), latency, P.TEAL, 8)
        c.text((492, 1064), "·", P.SURFACE1, 8)
        c.text((500, 1064), third, P.OVERLAY0, 8)
        c.text((1140, 1064), s3.clock_hms(t + 10.0), P.OVERLAY0, 8)
        c.text((1200, 1064), "aether 4.32", P.OVERLAY0, 8)

    def draw_window_controls_b(self, c, t):
        near = 2.55 <= t <= 2.95
        press = pulse(t, T_CLOSE, T_CLOSE + 0.08, 1.0)
        r = 5 + (1.5 if near else 0) - 1.0 * press
        if near:
            c.circle((1816, 28), 14, None, 55, outline=P.RED, width=2)
        for i, color in enumerate((P.RED, P.YELLOW, P.GREEN)):
            x = 1816 + i * 18
            c.circle((x, 28), r, color, 235)
            c.circle((x, 28), r, None, 90, outline=P.CRUST, width=1)
        a = tui.span(t, 2.58, 2.68) * (1.0 - tui.span(t, T_CLOSE, T_CLOSE + 0.08))
        if a > 0.01:
            rect = (1672, 44, 1808, 68)
            c.panel(rect, P.CRUST, int(232 * a), radius=5,
                    border=P.SURFACE1, border_alpha=int(170 * a))
            c.text((1680, 50), "×", P.RED, 10, bold=True, alpha=int(235 * a))
            c.text((1694, 50), "close", P.SUBTEXT1, 9,
                   alpha=int(235 * a))

    # ------------------------------------------------------------ strip
    def draw_strip(self, c, t):
        a = tui.span(t, T_STRIP, T_STRIP + 0.20)
        if a <= 0.01:
            return
        jx = int(math.sin(t * 37) * 2)
        jy = int(math.cos(t * 29) * 1.5)
        rect = (220 + jx, 450 + jy, 1700 + jx, 600 + jy)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rounded_rectangle(
            tuple(int(round(v * S)) for v in
                  (rect[0] - 14, rect[1] - 14, rect[2] + 14, rect[3] + 14)),
            radius=max(1, int(round(10 * S))), fill=P.rgba(P.RED, 48))
        glow = glow.filter(ImageFilter.GaussianBlur(
            max(1, int(round(22 * S)))))
        c.img.alpha_composite(glow)
        c.panel(rect, P.CRUST, int(246 * a), radius=6,
                border=P.RED, border_alpha=int(245 * a))
        c.panel((rect[0], rect[1], rect[2], rect[1] + 28),
                P.RED, int(235 * a), radius=5)
        c.text((rect[0] + 14, rect[1] + 8), "⚠ ELYMS DIAGNOSTIC",
               P.CRUST, 12, bold=True, spacing=1, alpha=int(245 * a))
        c.text((rect[2] - 250, rect[1] + 8), "WARNING // UNRESOLVED",
               P.CRUST, 10, bold=True, spacing=1, alpha=int(235 * a))
        c.text((rect[0] + 24, rect[1] + 44), "⚠", P.RED, 40, bold=True,
               alpha=int(245 * a))
        text = s3.scramble_text(LINE, t, T_STRIP_LINE0, T_STRIP_LINE1, seed=11)
        c.text((rect[0] + 82, rect[1] + 44), text, P.RED, 36, cjk=True,
               alpha=int(245 * a))
        sub = "SUBJECT: NANALLY · STATUS: UNRESOLVED"
        sub_w = c.text_width(sub, 11, bold=True)
        c.text((rect[2] - 16 - sub_w, rect[1] + 100), sub, P.PINK, 11,
               bold=True, alpha=int(225 * a))
        sy = rect[1] + 32 + int((t * 120) % 90)
        c.line((rect[0] + 2, sy, rect[2] - 2, sy),
               color=P.RED, alpha=150, width=2)
        if s3.blink(t, 0.4):
            c.rounded_rect(rect, radius=6,
                           outline=P.ROSEWATER, width=2)
        if t >= T_STRIP_LINE1 and s3.blink(t, 0.6):
            x = rect[0] + 82 + c.text_width(LINE, 36, cjk=True) + 6
            c.panel((x, rect[1] + 40, x + 4, rect[1] + 88), P.RED,
                    int(235 * a), radius=1)

    # ------------------------------------------------------------ cursor
    def draw_cursor_b(self, c, t):
        if t >= 2.90:
            return
        x, y = pos_b(t)
        scale = scale_b(t)
        for k in (4, 3, 2, 1):
            gx, gy = pos_b(max(0.0, t - k * 0.033))
            ga = 16 + 8 * (4 - k)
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
        self._arrow(c, x, y, scale, P.ROSEWATER, 250, outline=True)
        if 2.60 <= t <= 2.95:
            c.circle((1816, 28), 14, None, 60, outline=P.RED, width=2)
        age = t - T_CLOSE
        if 0 <= age < 0.32:
            r = int(4 + 52 * (age / 0.32))
            c.circle((1816, 28), r, None, int(210 * (1 - age / 0.32)),
                     outline=P.ROSEWATER, width=2)

    # ------------------------------------------------------------- frame
    def post_b(self, c, t, frame_index):
        tg = t + 10.0  # global shot3 time; keeps A/B post phase continuous
        arr = np.asarray(c.img.convert("RGB"), dtype=np.float32).copy()
        arr *= self.scan
        arr += self.grain * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(tg * 12)))
        arr *= self.vignette[:, :, None]
        margin = int(round(60 * S))
        speed = max(1, int(round(46 * S)))
        y = int((tg * speed) % (H + 2 * margin)) - margin
        for yy in range(max(0, y - int(round(2 * S))),
                        min(H, y + int(round(3 * S)))):
            arr[yy] = arr[yy] * 0.985 + 255 * 0.015

        g = pulse(t, T_EXIT0, T_EXIT1, 0.65)
        g += pulse(t, T_CLOSE, T_COLLAPSE_END, 1.0)
        if g > 0.01:
            rng = random.Random(300 + frame_index)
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
            dx = int((2 + 6 * g) * S)
            arr[:, :, 0] = np.roll(arr[:, :, 0], dx, axis=1)
            arr[:, :, 2] = np.roll(arr[:, :, 2], -dx, axis=1)
            p = tui.clamp((t - T_CLOSE) / (T_COLLAPSE_END - T_CLOSE))
            sy = int(p * (H + 80 * S)) - int(40 * S)
            for k, alpha in ((0, 0.45), (-int(6 * S), 0.18)):
                y0 = max(0, sy + k)
                for yy in range(y0, min(H, y0 + max(1, int(4 * S)))):
                    arr[yy] = arr[yy] * (1 - alpha) + 255 * alpha
        if t >= T_STRIP:
            w = tui.span(t, T_STRIP, T_STRIP + 0.20)
            # B5: stronger "whole desktop is angry" tint.
            arr[:, :, 0] = np.clip(arr[:, :, 0] + 42 * w, 0, 255)
            arr[:, :, 1] *= (1 - 0.20 * w)
            arr[:, :, 2] *= (1 - 0.26 * w)
            sy = int(((t - T_STRIP) * 160 * S) % (H + 80 * S)) - int(40 * S)
            for yy in range(max(0, sy), min(H, sy + max(1, int(3 * S)))):
                arr[yy] = arr[yy] * 0.68 + np.array([255, 52, 72]) * 0.32
        flash = pulse(t, T_CLOSE, T_CLOSE + 0.07, 0.14)
        if flash > 0.001:
            arr = arr * (1 - flash) + 255 * flash
        c.img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"),
                                "RGB").convert("RGBA")

    def _background(self, t):
        # B6: wallpaper fades in with the collapse, not a hard cut at 2.85.
        fade0 = T_CLOSE + 0.35 * (T_COLLAPSE_END - T_CLOSE)
        p = tui.span(t, fade0, fade0 + 0.20)
        if p <= 0.001:
            return self.desktop
        if p >= 0.999:
            return self.wallpaper
        return Image.blend(self.desktop.convert("RGBA"), self.wallpaper, p)

    def render(self, frame_index):
        t = frame_index / FPS
        state = self.state(t)
        c = tui.Canvas(W, H, (0, 0, 0, 255), scale=S)
        c.img.paste(self._background(t).convert("RGBA"), (0, 0))

        win = tui.Canvas(W, H, (0, 0, 0, 0), scale=S)
        self.draw_chatbox(win, t, state)
        collapse = tui.span(t, T_CLOSE, T_COLLAPSE_END)
        title_h = max(1, int(round(48 * S)))
        if collapse > 0.001:
            rng = random.Random(555 + frame_index)
            bands = 36
            body_h = H - title_h
            bh = max(1, body_h // bands)
            for i in range(bands):
                y0 = title_h + i * bh
                y1 = min(H, y0 + bh)
                if y1 <= y0:
                    continue
                band = win.img.crop((0, y0, W, y1))
                ty = int(H / 2 + (y0 - H / 2) * (1 - collapse))
                dx = int(rng.uniform(-1, 1) * (4 + 30 * collapse) * S)
                a = band.getchannel("A").point(
                    lambda v: int(v * (1 - collapse)))
                band.putalpha(a)
                c.img.alpha_composite(band, (dx, ty))
            # title bar stays independent of the body for 0.5 s after KILLED
            fade = 1.0 - tui.span(t, T_KILL + 0.50, T_KILL + 0.62)
            if fade > 0.001:
                title = win.img.crop((0, 0, W, title_h))
                if fade < 0.999:
                    a = title.getchannel("A").point(
                        lambda v: int(v * fade))
                    title.putalpha(a)
                c.img.alpha_composite(title, (0, 0))
        else:
            c.img.alpha_composite(win.img)

        self.draw_strip(c, t)
        self.draw_cursor_b(c, t)
        self.post_b(c, t, frame_index)
        return c.img.convert("RGB")

    def render_tail(self, t):
        """Wallpaper + warning + post only; used by shot4's 2K handoff."""
        c = tui.Canvas(W, H, (0, 0, 0, 255), scale=S)
        c.img.paste(self.wallpaper.convert("RGBA"), (0, 0))
        self.draw_strip(c, t)
        self.post_b(c, t, int(round(t * FPS)))
        return c.img.convert("RGB")


_SHOT = None


def shot():
    global _SHOT
    if _SHOT is None:
        _SHOT = Shot3B()
    return _SHOT


def render_frame(frame_index):
    return shot().render(frame_index)
