import math
import random

import cairo

from . import palette


# ---------------------------------------------------------------- L-system
def l_system(axiom, rules, depth):
    s = axiom
    for _ in range(depth):
        s = "".join(rules.get(ch, ch) for ch in s)
    return s


def turtle(commands, angle_deg, step=1.0, start_heading=-math.pi / 2):
    """Interpret L-system string. Returns list of (x1,y1,x2,y2) segments."""
    angle = math.radians(angle_deg)
    x = y = 0.0
    heading = start_heading
    stack = []
    segs = []
    for ch in commands:
        if ch == "F":
            nx = x + math.cos(heading) * step
            ny = y + math.sin(heading) * step
            segs.append((x, y, nx, ny))
            x, y = nx, ny
        elif ch == "+":
            heading -= angle
        elif ch == "-":
            heading += angle
        elif ch == "[":
            stack.append((x, y, heading))
        elif ch == "]":
            x, y, heading = stack.pop()
    return segs


def rice_segments(seed, depth=3, angle=21):
    rng = random.Random(seed)
    a = angle + rng.uniform(-4, 4)
    s = l_system("X", {"X": "F[+X][-X]FX", "F": "FF"}, depth)
    return turtle(s, a, step=1.0), rng


# ---------------------------------------------------------------- rice plant
def draw_rice(ctx, seed, growth, cell_size):
    """Draw one rice clump at local origin (0,0), growing upward (-y)."""
    growth = max(0.0, min(1.0, growth))
    colour = palette.rice_color(growth)
    r, g, b = colour

    target_h = (10 + 26 * growth)  # px height of the tallest stalk
    segs, rng = rice_segments(seed, depth=2 if growth < 0.4 else 3)

    # normalize height so max |y| fits target_h
    max_y = max((abs(s[3]) for s in segs), default=1.0) or 1.0
    scale = target_h / max_y

    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(1.3)
    ctx.set_source_rgba(r, g, b, 0.95)
    for x1, y1, x2, y2 in segs:
        ctx.move_to(x1 * scale, y1 * scale)
        ctx.line_to(x2 * scale, y2 * scale)
    ctx.stroke()

    # extra tillers fanning outward
    n_tillers = int(2 + 4 * growth)
    ctx.set_line_width(1.1)
    for i in range(n_tillers):
        fan = rng.uniform(-0.7, 0.7)
        h = target_h * rng.uniform(0.5, 0.9)
        ctx.move_to(0, 0)
        ctx.curve_to(
            math.sin(fan) * h * 0.2, -h * 0.4,
            math.sin(fan) * h * 0.5, -h * 0.8,
            math.sin(fan) * h, -h,
        )
    ctx.stroke()

    # grain heads (malai) in later growth
    if growth > 0.55:
        ctx.set_source_rgba(0.88, 0.72, 0.25, 0.95)
        n_heads = int(1 + 3 * growth)
        for i in range(n_heads):
            hx = rng.uniform(-6, 6)
            hy = -target_h * rng.uniform(0.7, 1.0)
            for k in range(5):
                ctx.arc(hx + rng.uniform(-1.2, 1.2), hy + k * 2.2, 2.1, 0, 2 * math.pi)
                ctx.fill()


# ---------------------------------------------------------------- pests
def draw_tikus(ctx, t, radius=11):
    """Rice field rat: body ellipse, head, ears, swaying bezier tail."""
    ctx.set_source_rgba(0.42, 0.33, 0.27, 1)
    ctx.save()
    ctx.scale(radius / 11, radius / 11)
    # tail (behind body)
    ctx.set_line_width(2.0)
    ctx.set_source_rgba(0.55, 0.45, 0.38, 1)
    sway = math.sin(t * 8) * 7
    ctx.move_to(-9, 0)
    ctx.curve_to(-18, sway, -20, -sway, -26, sway * 0.5)
    ctx.stroke()
    # body
    ctx.set_source_rgba(0.42, 0.33, 0.27, 1)
    ctx.save()
    ctx.scale(1.5, 1.0)
    ctx.arc(0, 0, 8, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    # head
    ctx.arc(11, -2, 6, 0, 2 * math.pi)
    ctx.fill()
    # ears
    ctx.arc(8, -8, 3.2, 0, 2 * math.pi)
    ctx.arc(15, -8, 3.2, 0, 2 * math.pi)
    ctx.fill()
    # eye
    ctx.set_source_rgba(0.05, 0.05, 0.05, 1)
    ctx.arc(13, -3, 1.3, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def draw_penggerek(ctx, t, radius=8):
    """Stem borer moth: body + two wings flapping via x-scale."""
    flap = 0.35 + 0.65 * abs(math.cos(t * 12))
    ctx.save()
    ctx.scale(radius / 8, radius / 8)
    # wings mirrored
    for side in (1, -1):
        ctx.save()
        ctx.scale(side * flap, 1)
        ctx.set_source_rgba(0.86, 0.82, 0.66, 0.95)
        ctx.move_to(0, 0)
        ctx.curve_to(10, -10, 18, -6, 14, 4)
        ctx.curve_to(10, 8, 4, 4, 0, 2)
        ctx.close_path()
        ctx.fill()
        ctx.restore()
    # body
    ctx.set_source_rgba(0.35, 0.25, 0.18, 1)
    ctx.save()
    ctx.scale(0.7, 1.6)
    ctx.arc(0, 0, 4, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.restore()


def draw_wereng(ctx, t, radius=6):
    """Brown planthopper: small ellipse + two wings."""
    ctx.save()
    ctx.scale(radius / 6, radius / 6)
    ctx.set_source_rgba(0.55, 0.40, 0.20, 1)
    ctx.save()
    ctx.scale(1.4, 0.9)
    ctx.arc(0, 0, 5, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.set_source_rgba(0.75, 0.68, 0.45, 0.9)
    for side in (1, -1):
        ctx.move_to(0, -1)
        ctx.line_to(side * 7, -5)
        ctx.line_to(side * 6, 1)
        ctx.close_path()
        ctx.fill()
    ctx.restore()


def draw_kresek(ctx, t, radius=9, seed=0):
    """Bacterial blight spore cluster: circles with noised radius."""
    rng = random.Random(seed)
    ctx.set_source_rgba(0.72, 0.78, 0.35, 0.9)
    for i in range(7):
        ang = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(0, radius)
        rr = rng.uniform(2.2, 4.5)
        ctx.arc(math.cos(ang) * dist, math.sin(ang) * dist, rr, 0, 2 * math.pi)
        ctx.fill()


def draw_keong(ctx, t, radius=12):
    """Golden apple snail: spiral shell plus soft body."""
    ctx.save()
    ctx.scale(radius / 12, radius / 12)
    ctx.set_source_rgba(0.64, 0.50, 0.24, 1)
    ctx.arc(0, 0, 10, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(0.44, 0.33, 0.16, 1)
    ctx.set_line_width(1.6)
    for k in range(3):
        ctx.arc(0, 0, 9 - k * 2.6, 0, 2 * math.pi)
        ctx.stroke()
    ctx.set_source_rgba(0.78, 0.65, 0.40, 1)
    ctx.arc(9, 4, 4.5, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def draw_blas(ctx, t, radius=8):
    """Rice blast: diamond-shaped lesions drifting like spores."""
    ctx.save()
    ctx.scale(radius / 8, radius / 8)
    wobble = math.sin(t * 6) * 2
    ctx.set_source_rgba(0.55, 0.50, 0.32, 0.95)
    for i in range(3):
        ctx.save()
        ctx.translate(i * 5 - 5, wobble + i * 3 - 3)
        ctx.move_to(0, -6)
        ctx.line_to(4, 0)
        ctx.line_to(0, 6)
        ctx.line_to(-4, 0)
        ctx.close_path()
        ctx.fill()
        ctx.restore()
    ctx.set_source_rgba(0.72, 0.68, 0.48, 0.9)
    ctx.arc(0, 0, 2.4, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


ENEMY_DRAWERS = {
    "tikus": draw_tikus,
    "penggerek": draw_penggerek,
    "wereng": draw_wereng,
    "kresek": draw_kresek,
    "keong": draw_keong,
    "blas": draw_blas,
}


# ---------------------------------------------------------------- path
def catmull_rom_to_path(ctx, pts, closed=False):
    """Build a smooth path through points with Catmull-Rom -> cubic Bezier."""
    n = len(pts)
    if n < 2:
        return
    ctx.move_to(*pts[0])
    if n == 2:
        ctx.line_to(*pts[1])
        return
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        ctx.curve_to(c1x, c1y, c2x, c2y, *p2)


def polyline_point(pts, dist):
    """Point + heading at arc-length `dist` along polyline. Returns (x,y)."""
    if dist <= 0:
        return pts[0]
    total = 0.0
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        seg = math.hypot(x2 - x1, y2 - y1)
        if total + seg >= dist:
            t = (dist - total) / seg if seg else 0
            return (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)
        total += seg
    return pts[-1]


def polyline_length(pts):
    return sum(
        math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        for i in range(len(pts) - 1)
    )
