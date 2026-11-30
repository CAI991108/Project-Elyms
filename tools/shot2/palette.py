"""Catppuccin Mocha palette shared by the shot2 renderer."""

BASE = "#1E1E2E"
MANTLE = "#181825"
CRUST = "#11111B"
SURFACE0 = "#313244"
SURFACE1 = "#45475A"
SURFACE2 = "#585B70"
OVERLAY0 = "#6C7086"
OVERLAY1 = "#7F849C"
OVERLAY2 = "#9399B2"
SUBTEXT0 = "#A6ADC8"
SUBTEXT1 = "#BAC2DE"
TEXT = "#CDD6F4"
LAVENDER = "#B4BEFE"
BLUE = "#89B4FA"
SAPPHIRE = "#74C7EC"
SKY = "#89DCEB"
TEAL = "#94E2D5"
GREEN = "#A6E3A1"
YELLOW = "#F9E2AF"
PEACH = "#FAB387"
MAROON = "#EBA0AC"
RED = "#F38BA8"
MAUVE = "#CBA6F7"
PINK = "#F5C2E7"
FLAMINGO = "#F2CDCD"
ROSEWATER = "#F5E0DC"


def rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def rgba(value, alpha=255):
    return rgb(value) + (int(alpha),)


def mix(a, b, amount):
    """Mix two #rrggbb strings; amount=0 -> a, 1 -> b."""
    ar, ag, ab = rgb(a)
    br, bg, bb = rgb(b)
    amount = max(0.0, min(1.0, amount))
    return (
        int(ar + (br - ar) * amount),
        int(ag + (bg - ag) * amount),
        int(ab + (bb - ab) * amount),
    )


def shade(value, factor):
    r, g, b = rgb(value)
    return (max(0, min(255, int(r * factor))),
            max(0, min(255, int(g * factor))),
            max(0, min(255, int(b * factor))))
