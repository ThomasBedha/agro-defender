"""Color helpers: hex, lerp, palette for game."""
import cairo


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def set_source(ctx, hex_color, alpha=1.0):
    r, g, b = rgb(hex_color)
    ctx.set_source_rgba(r, g, b, alpha)


def lerp_color(c1, c2, u):
    """Linear interpolation per channel between two hex colors, u in [0,1]."""
    a = rgb(c1)
    b = rgb(c2)
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def set_lerp(ctx, c1, c2, u, alpha=1.0):
    r, g, b = lerp_color(c1, c2, u)
    ctx.set_source_rgba(r, g, b, alpha)


# Rice color by growth stage: light green -> dark green -> gold
RICE_YOUNG = "#7ec850"
RICE_MID = "#3e8f3a"
RICE_GOLD = "#e0b23a"


def rice_color(u):
    if u < 0.5:
        return lerp_color(RICE_YOUNG, RICE_MID, u / 0.5)
    return lerp_color(RICE_MID, RICE_GOLD, (u - 0.5) / 0.5)


def color_tuple_to_hex(t):
    return "#%02x%02x%02x" % tuple(int(round(c * 255)) for c in t)
