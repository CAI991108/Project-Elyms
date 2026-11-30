#!/usr/bin/env python3
"""Aether runtime, faked as a tall TUI in the middle column (80x45 cells).

No Aether GUI is launched. Pipeline stages, streaming template render with
Catppuccin syntax colours, palette and runtime log; APPLY at 7.40 s coincides
with the character bundle's background rewrite. Glass pane (foot alpha 0.65).
"""

import argparse
import time

ESC = "\x1b["
RESET = ESC + "0m"
TEXT = "38;2;205;214;244"
SUBTEXT = "38;2;166;173;200"
OVERLAY = "38;2;108;112;134"
BORDER = "38;2;88;91;112"
BLUE = "38;2;137;180;250"
SAPPHIRE = "38;2;116;199;236"
TEAL = "38;2;148;226;213"
GREEN = "38;2;166;227;161"
YELLOW = "38;2;249;226;175"
PEACH = "38;2;250;179;135"
MAUVE = "38;2;203;166;247"
PINK = "38;2;245;194;231"
LAVENDER = "38;2;180;190;254"
RED = "38;2;243;139;168"

W, H = 80, 45
DURATION = 14.51
T_BOOT = 2.55
T_EXTRACT = 2.85
T_QUANT = 3.65
T_TEMPLATES = 4.55
T_PATCH = 5.80
T_RELOAD = 6.85
T_APPLY = 7.40

STAGES = (
    ("extract palette", T_EXTRACT, T_QUANT),
    ("quantize 16 anchors", T_QUANT, T_TEMPLATES),
    ("render templates", T_TEMPLATES, T_PATCH),
    ("patch foot.ini", T_PATCH, T_RELOAD),
    ("reload character pipeline", T_RELOAD, T_APPLY),
)


def fg(color):
    return ESC + color + "m"


def cup(row, col):
    return ESC + "%d;%dH" % (row, col)


def clamp(value, lo=0.0, hi=1.0):
    return lo if value < lo else hi if value > hi else value


def progress(t, start, end):
    return clamp((t - start) / (end - start))


def bar(fraction, width):
    fraction = clamp(fraction)
    filled = int(round(fraction * width))
    return "[" + "#" * filled + "-" * (width - filled) + "]"


class Screen:
    def __init__(self):
        import sys
        self.out = sys.stdout
        self.out.write(ESC + "2J" + ESC + "?25l")
        self.out.flush()

    def at(self, row, col, text, color=None):
        prefix = cup(row, col)
        if color:
            prefix += fg(color)
        self.out.write(prefix + text + RESET)
        self.out.flush()

    def close(self):
        self.out.write(RESET + ESC + "?25h")
        self.out.flush()


def inner(text):
    return text[:W - 2].ljust(W - 2)


def sep(screen, row, title):
    left = "├─ " + title + " "
    fill = "─" * max(0, W - 2 - len(left) - 1)
    screen.at(row, 1, left + fill + "┤", BORDER)


QUEUE = (
    "foot.ini", "alpha.toml", "character.lua", "theme.toml",
    "foot.header", "foot.status", "bar.qml", "terminal.foot",
    "neovim.lua", "vscode.json", "kitty.conf", "tmux.conf",
    "hypr.lua", "looknfeel.lua", "bindings.lua", "autostart.lua",
    "icons.toml", "cursor.theme", "wallpaper.toml", "aether.lock",
)

CODE = (
    ("# aether render :: foot.ini", OVERLAY),
    ("[colors-dark]", MAUVE),
    ("background = #1e1e2e", BLUE),
    ("foreground = #cdd6f4", TEXT),
    ("regular0   = #45475a", SUBTEXT),
    ("regular1   = #f38ba8", RED),
    ("regular2   = #a6e3a1", GREEN),
    ("regular3   = #f9e2af", YELLOW),
    ("regular4   = #89b4fa", BLUE),
    ("regular5   = #f5c2e7", PINK),
    ("regular6   = #94e2d5", TEAL),
    ("regular7   = #bac2de", SUBTEXT),
    ("", TEXT),
    ("# aether render :: alpha.toml", OVERLAY),
    ("[surface]", MAUVE),
    ("alpha = 0.65", BLUE),
    ("alpha-mode = default", GREEN),
    ("blur = true", GREEN),
    ("", TEXT),
    ("# aether render :: character.lua", OVERLAY),
    ("[character]", MAUVE),
    ("unit = \"pose-04-talk -> pose-06-talk\"", PEACH),
    ("fill = \"loop\"", SAPPHIRE),
    ("background = \"opaque\"", GREEN),
    ("pipeline = \"key -> half-block -> ansi\"", TEAL),
    ("", TEXT),
    ("# aether render :: theme.toml", OVERLAY),
    ("[theme]", MAUVE),
    ("name = \"elyms-01-night\"", PEACH),
    ("wallpaper = \"elyms-01.png\"", SAPPHIRE),
    ("mode = \"dark\"", BLUE),
    ("accent = \"#89b4fa\"", BLUE),
    ("", TEXT),
    ("# aether render :: templates/foot.status", OVERLAY),
    ("theme = \"aether\"", MAUVE),
    ("fx = \"scanline+dirty\"", YELLOW),
    ("", TEXT),
    ("# aether render :: templates/bar.qml", OVERLAY),
    ("BarWidget {", MAUVE),
    ("  color: \"#89b4fa\"", BLUE),
    ("  background: \"transparent\"", GREEN),
    ("}", MAUVE),
    ("", TEXT),
    ("# aether render :: diff", OVERLAY),
    ("- alpha = 0.65", RED),
    ("+ alpha-mode = default", GREEN),
    ("+ character.background = opaque", GREEN),
    ("+ character.pipeline = pose-04-talk -> pose-06-talk", GREEN),
    ("", TEXT),
    ("# aether render :: checksums", OVERLAY),
    ("template  42/42  ok", GREEN),
    ("sha256    9f2c...a71e", SUBTEXT),
    ("bytes     18,432", PEACH),
)

LOG = (
    ("00:00.00  aether 4.32  blueprint elyms-01/night", SUBTEXT),
    ("00:00.08  load wallpaper 3440x1440 png", SUBTEXT),
    ("00:00.21  extract palette: kmeans 16 anchors", BLUE),
    ("00:00.36  luminance map 0.12 / 0.41 / 0.88", SUBTEXT),
    ("00:00.52  quantize 16 colours delta-e 2.1", BLUE),
    ("00:00.67  palette #1e1e2e #cdd6f4 #89b4fa", PEACH),
    ("00:00.84  render templates: 42 targets", BLUE),
    ("00:01.02  foot.header .. ok", GREEN),
    ("00:01.18  foot.status .. ok", GREEN),
    ("00:01.36  foot.ini ..... ok", GREEN),
    ("00:01.51  alpha.toml ... ok", GREEN),
    ("00:01.69  character.lua  ok", GREEN),
    ("00:01.84  bar.qml ...... ok", GREEN),
    ("00:02.01  terminal.foot  ok", GREEN),
    ("00:02.18  contrast 4.51:1 ok", GREEN),
    ("00:02.36  write foot.ini", BLUE),
    ("00:02.51  write theme.toml", BLUE),
    ("00:02.69  patch alpha-mode=default", YELLOW),
    ("00:02.86  patch character.background=opaque", YELLOW),
    ("00:03.04  request foot pipeline reload", YELLOW),
    ("00:03.21  reload window 1/1 ok", GREEN),
    ("00:03.39  character re-render key -> opaque", PEACH),
    ("00:03.56  verify sha256 9f2c...a71e ok", GREEN),
    ("00:03.74  apply wallpaper elyms-01.png", BLUE),
    ("00:03.91  apply foot ......... ok", GREEN),
    ("00:04.08  theme applied", GREEN),
)


def static(screen):
    screen.at(1, 1, "┌" + "─" * (W - 2) + "┐", BORDER)
    screen.at(1, 3, " AETHER // RUNTIME ", LAVENDER)
    for row in range(2, H):
        screen.at(row, 1, "│", BORDER)
        screen.at(row, W, "│", BORDER)
    screen.at(H, 1, "└" + "─" * (W - 2) + "┘", BORDER)
    screen.at(2, 3, inner("blueprint  elyms-01 / night      mode dark      engine 4.32"), SUBTEXT)
    screen.at(3, 3, inner("source     wallpaper/elyms-01.png   key #FF00FF   alpha 0.65"), SUBTEXT)
    screen.at(4, 3, inner("target     foot 1.22 / alpha-mode=default / pose-04-talk->06"), SUBTEXT)
    sep(screen, 5, "PIPELINE")
    sep(screen, 12, "TEMPLATE RENDER")
    sep(screen, 28, "PALETTE")
    sep(screen, 32, "RUNTIME LOG")
    sep(screen, 43, "APPLY")


def stage_rows(screen, t):
    for index, (label, start, end) in enumerate(STAGES):
        row = 6 + index
        fraction = progress(t, start, end)
        done = fraction >= 1.0
        active = start <= t < end
        tag = "ok" if done else ("run" if active else "wait")
        color = GREEN if done else (YELLOW if active else OVERLAY)
        screen.at(row, 3,
                  inner("[%d] %-24s %s %3d%%  %s"
                        % (index + 1, label, bar(fraction, 12),
                           int(fraction * 100), tag)), color)
    overall = progress(t, T_BOOT, T_APPLY)
    screen.at(11, 3,
              inner("build %s %3d%%   elapsed %05.2fs   templates 42"
                    % (bar(overall, 20), int(overall * 100),
                       max(0.0, t - T_BOOT))), SUBTEXT)


def code_rows(screen, t):
    if t < T_TEMPLATES:
        fraction = progress(t, T_QUANT, T_TEMPLATES)
        done = int(fraction * len(QUEUE))
        for index in range(15):
            row = 13 + index
            if index < len(QUEUE):
                state = "ok" if index < done else ("..." if index == done else "wait")
                color = GREEN if index < done else (YELLOW if index == done else OVERLAY)
                screen.at(row, 3,
                          inner("queue %02d  %-20s %s"
                                % (index + 1, QUEUE[index], state)), color)
            else:
                screen.at(row, 3, " " * (W - 2))
        return
    shown = min(len(CODE), int((t - T_TEMPLATES) / 0.07) + 6)
    start = max(0, shown - 15)
    window = CODE[start:shown]
    for index in range(15):
        row = 13 + index
        if index < len(window):
            text, color = window[index]
            screen.at(row, 3, inner(text), color)
        else:
            screen.at(row, 3, " " * (W - 2))


def palette_rows(screen, t):
    colors = (
        ("1e1e2e", "base"), ("cdd6f4", "text"), ("89b4fa", "blue"),
        ("f5c2e7", "pink"), ("a6e3a1", "green"), ("fab387", "peach"),
        ("cba6f7", "mauve"), ("94e2d5", "teal"),
    )
    reveal = int(progress(t, T_QUANT, T_TEMPLATES) * len(colors))
    line = ""
    for index, (hexcode, name) in enumerate(colors):
        if index < reveal:
            r, g, b = int(hexcode[0:2], 16), int(hexcode[2:4], 16), int(hexcode[4:6], 16)
            line += "%s██%s %-5s " % (ESC + "38;2;%d;%d;%dm" % (r, g, b), RESET, name)
        else:
            line += "▒▒ %-5s " % name
    screen.at(29, 3, inner(line), SUBTEXT)
    screen.at(30, 3, inner("contrast 4.51:1   anchors 16   dither off   delta-e 2.1"), OVERLAY)
    screen.at(31, 3, inner("wallpaper elyms-01.png  3440x1440  quantised to 16"), SUBTEXT)


def log_rows(screen, t):
    shown = min(len(LOG), int(max(0.0, t - T_BOOT) / 0.13) + 1)
    start = max(0, shown - 10)
    window = LOG[start:shown]
    for index in range(10):
        row = 33 + index
        if index < len(window):
            text, color = window[index]
            screen.at(row, 3, inner(text), color)
        else:
            screen.at(row, 3, " " * (W - 2))


def footer(screen, t):
    if t >= T_APPLY:
        left = "[ APPLY ] applied"
        right = "theme aether / bg opaque"
        color = GREEN
    else:
        left = "[ APPLY ] in %.2fs" % max(0.0, T_APPLY - t)
        right = "waiting for pipeline reload"
        color = YELLOW
    screen.at(44, 3, inner(left + "   " + right), color)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-at", type=float, required=True)
    args = parser.parse_args()
    screen = Screen()
    static(screen)
    for row in list(range(6, 12)) + list(range(13, 28)) + list(range(29, 32)) + list(range(33, 43)) + [44]:
        screen.at(row, 3, " " * (W - 2))
    while True:
        t = time.time() - args.start_at
        if t < T_BOOT - 0.2:
            time.sleep(0.01)
            continue
        stage_rows(screen, t)
        code_rows(screen, t)
        palette_rows(screen, t)
        log_rows(screen, t)
        footer(screen, t)
        if t > DURATION + 0.4:
            break
        time.sleep(0.10)
    screen.close()


if __name__ == "__main__":
    main()
