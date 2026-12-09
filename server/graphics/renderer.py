import math
import random
from pathlib import Path

import cairo
from PIL import Image, ImageOps

from . import layout as L
from . import palette
from . import procedural
from .scene_graph import Node, DrawNode

KEY_ORDER = ["burung_hantu", "lampu", "pestisida"]

# ---------------------------------------------------------------- pengaturan latar
ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"
SHOW_RICE = False   # False = padi tidak digambar di atas gambar
SHOW_ROAD = True    # False = kalau jalan sudah ada di dalam gambar
GRID_ALPHA = 0.45   # ketebalan warna grid: 0 (hilang) sampai 1 (jelas)


def background_path(wave_number):
    """background_N.jpg untuk gelombang N. Kalau tidak ada, pakai nomor
    sebelumnya, terakhir background.jpg."""
    for n in range(wave_number, 0, -1):
        path = ASSET_DIR / f"background_{n}.jpg"
        if path.exists():
            return path
    return ASSET_DIR / "background.jpg"


def load_background(path, w, h):
    """Muat gambar, skala + potong agar pas w x h. None kalau file tidak ada."""
    if not path.exists():
        return None
    img = ImageOps.fit(Image.open(path).convert("RGB"), (w, h), Image.LANCZOS)
    data = bytearray(img.convert("RGBA").tobytes("raw", "BGRA"))
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, w, h, w * 4)


# ---------------------------------------------------------------- helpers
def rounded_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_text(ctx, text, x, y, size=13, bold=False, color="#e9e4d0", align="left"):
    ctx.select_font_face("Arial", cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    if align == "center":
        x -= ext.width / 2
    elif align == "right":
        x -= ext.width
    palette.set_source(ctx, color)
    ctx.move_to(x, y)
    ctx.show_text(text)
    return ext.width


# ---------------------------------------------------------------- entity draw
def draw_tower_base(ctx, tower, cfg):
    color = cfg["towers"][tower.kind]["color"]
    palette.set_source(ctx, "#2b2b23", 0.85)
    ctx.arc(0, 0, 20, 0, 2 * math.pi)
    ctx.fill()
    palette.set_source(ctx, color)
    ctx.arc(0, 0, 16, 0, 2 * math.pi)
    ctx.fill()
    palette.set_source(ctx, "#1d1d17")
    ctx.set_line_width(2)
    ctx.arc(0, 0, 16, 0, 2 * math.pi)
    ctx.stroke()


def draw_tower_head(ctx, tower, cfg):
    color = cfg["towers"][tower.kind]["color"]
    if tower.kind == "burung_hantu":
        # owl house: a little box
        palette.set_source(ctx, "#5a3b21")
        rounded_rect(ctx, 0, -9, 22, 18, 4)
        ctx.fill()
        palette.set_source(ctx, "#2a1c10")
        ctx.arc(15, 0, 4, 0, 2 * math.pi)
        ctx.fill()
    elif tower.kind == "lampu":
        palette.set_source(ctx, color, 0.35)
        ctx.arc(0, 0, 26, 0, 2 * math.pi)
        ctx.fill()
        palette.set_source(ctx, "#c98a1e")
        ctx.rectangle(0, -4, 20, 8)
        ctx.fill()
        palette.set_source(ctx, "#ffe27a")
        ctx.arc(21, 0, 5, 0, 2 * math.pi)
        ctx.fill()
    else:  # pestisida
        palette.set_source(ctx, "#4a4a44")
        ctx.rectangle(0, -3, 24, 6)
        ctx.fill()
        palette.set_source(ctx, color)
        ctx.arc(24, 0, 5, 0, 2 * math.pi)
        ctx.fill()


def draw_enemy(ctx, enemy, cfg):
    t = enemy.age
    radius = cfg["enemies"][enemy.kind]["radius"]
    drawer = procedural.ENEMY_DRAWERS[enemy.kind]
    if enemy.kind in ("kresek", "blas"):
        drawer(ctx, t, radius, seed=enemy.seed)
    else:
        drawer(ctx, t, radius)
    # hp bar
    w = max(18, radius * 2.2)
    hpf = max(0.0, enemy.hp / enemy.max_hp)
    ctx.set_source_rgba(0, 0, 0, 0.55)
    ctx.rectangle(-w / 2, -radius - 12, w, 4)
    ctx.fill()
    ctx.set_source_rgba(0.85, 0.25, 0.20, 1)
    ctx.rectangle(-w / 2, -radius - 12, w * hpf, 4)
    ctx.fill()


# ---------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, width=L.W, height=L.H):
        self.w = width
        self.h = height
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        self._bg = None
        self._bg_key = None
        self._images = {}   # gambar yang sudah dimuat

    # -------- static background (cached) --------
    def _bg_key_for(self, game):
        return (round(game.growth, 1), game.wave_index if not game.wave_active else -1)

    def _build_bg(self, game):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h)
        ctx = cairo.Context(s)

        image = self._image_for(game)
        if image is not None:
            # satu gambar penuh untuk area sawah
            ctx.set_source_surface(image, 0, L.GRID_Y)
            ctx.rectangle(0, L.GRID_Y, L.FIELD_W, L.FIELD_H)
            ctx.fill()
        else:
            # soil base
            grad = cairo.LinearGradient(0, L.GRID_Y, 0, L.BOTTOM_Y)
            grad.add_color_stop_rgb(0, 0.24, 0.30, 0.18)
            grad.add_color_stop_rgb(1, 0.17, 0.22, 0.13)
            ctx.set_source(grad)
            ctx.rectangle(0, L.GRID_Y, L.FIELD_W, L.FIELD_H)
            ctx.fill()

        # field cells + rice
        path_cells = game.path_cells
        buildable = [(col, row) for row in range(L.ROWS) for col in range(L.COLS)
                     if (col, row) not in path_cells]
        for col, row in buildable:
            x = col * L.CELL
            y = L.GRID_Y + row * L.CELL
            if image is None:
                # paddy cell base
                shade = 0.9 + 0.1 * ((col * 7 + row * 3) % 3) / 2
                ctx.set_source_rgba(0.18 * shade, 0.34 * shade, 0.16 * shade, 1)
                ctx.rectangle(x + 2, y + 2, L.CELL - 4, L.CELL - 4)
                ctx.fill()
            if image is None or SHOW_RICE:
                # rice clumps
                rng = random.Random(col * 131 + row * 17 + 7)
                for i in range(3):
                    px = x + rng.uniform(14, L.CELL - 14)
                    py = y + rng.uniform(28, L.CELL - 8)
                    ctx.save()
                    ctx.translate(px, py)
                    procedural.draw_rice(ctx, seed=col * 1000 + row * 100 + i,
                                         growth=game.growth, cell_size=L.CELL)
                    ctx.restore()

        # grid tipis: hanya di petak yang bisa dibangun menara
        for col, row in buildable:
            ctx.rectangle(col * L.CELL + 2.5, L.GRID_Y + row * L.CELL + 2.5,
                          L.CELL - 5, L.CELL - 5)
        ctx.set_line_width(3)
        ctx.set_source_rgba(0, 0, 0, GRID_ALPHA * 0.4)   # bayangan
        ctx.stroke_preserve()
        ctx.set_line_width(1)
        ctx.set_source_rgba(1, 1, 1, GRID_ALPHA)         # garis terang
        ctx.stroke()

        if image is not None and not SHOW_ROAD:
            return s

        # enemy path (dirt road)
        pts = game.path_pts
        ctx.set_line_width(L.CELL * 0.62)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        palette.set_source(ctx, "#6b5333")
        procedural.catmull_rom_to_path(ctx, pts)
        ctx.stroke()
        # dashed centre
        ctx.set_line_width(2)
        ctx.set_dash([10, 12])
        palette.set_source(ctx, "#d8c89a", 0.5)
        procedural.catmull_rom_to_path(ctx, pts)
        ctx.stroke()
        ctx.set_dash([])

        return s

    # -------- node builders --------
    def _build_scene(self, game, cfg):
        root = Node("root")

        # towers
        for tower in game.towers:
            tn = Node("tower")
            tn.translate(tower.x, tower.y)
            tn.add(DrawNode("base", lambda ctx, t=tower: draw_tower_base(ctx, t, cfg)))
            head = Node("head")
            head.rotate(tower.angle)
            head.add(DrawNode("barrel", lambda ctx, t=tower: draw_tower_head(ctx, t, cfg)))
            tn.add(head)
            root.add(tn)

        # enemies
        for e in game.enemies:
            en = Node("enemy")
            en.translate(e.x, e.y)
            en.add(DrawNode("pest", lambda ctx, e=e: draw_enemy(ctx, e, cfg)))
            root.add(en)

        # tracers / effects
        for fx in game.effects:
            root.add(DrawNode("fx", lambda ctx, fx=fx: self._draw_fx(ctx, fx)))

        # HUD on top
        root.add(DrawNode("hud", lambda ctx: draw_hud(ctx, game, cfg)))
        return root

    def _draw_fx(self, ctx, fx):
        a = max(0.0, fx.ttl / fx.max_ttl)
        if fx.kind == "tracer":
            ctx.set_line_width(2.2)
            ctx.set_source_rgba(*fx.color, a)
            ctx.move_to(fx.x1, fx.y1)
            ctx.line_to(fx.x2, fx.y2)
            ctx.stroke()
        elif fx.kind == "hit":
            ctx.set_source_rgba(*fx.color, a * 0.8)
            ctx.arc(fx.x2, fx.y2, 4 + (1 - a) * 8, 0, 2 * math.pi)
            ctx.fill()

    # -------- main draw --------
    def draw(self, game, cfg):
        bg_key = self._bg_key_for(game)
        if self._bg is None or bg_key != self._bg_key:
            self._bg = self._build_bg(game)
            self._bg_key = bg_key

        ctx = cairo.Context(self.surface)
        ctx.set_operator(cairo.OPERATOR_SOURCE)
        ctx.set_source_rgb(0.10, 0.12, 0.08)
        ctx.paint()
        ctx.set_source_surface(self._bg, 0, 0)
        ctx.paint()

        scene = self._build_scene(game, cfg)
        scene.draw(ctx)
        return self.surface


# ---------------------------------------------------------------- HUD
def draw_hud(ctx, game, cfg):
    # top bar
    palette.set_source(ctx, "#20261b")
    ctx.rectangle(0, 0, L.W, L.TOP)
    ctx.fill()
    palette.set_source(ctx, "#323a29")
    ctx.set_line_width(2)
    ctx.move_to(0, L.TOP)
    ctx.line_to(L.W, L.TOP)
    ctx.stroke()

    draw_text(ctx, "AGRO DEFENDER", 14, 30, 18, True, "#cfe08a")
    draw_text(ctx, f"Level {game.level_index + 1}: {game.level_name}", 160, 30, 13, False, "#bfe0a0")
    draw_text(ctx, f"Poin Tani: {game.gold}", 420, 30, 14, True, "#f0d36a")
    draw_text(ctx, f"Gelombang: {game.wave_label()}", 570, 30, 14, False, "#e9e4d0")
    draw_text(ctx, f"Fase: {game.phase_name}", 700, 30, 12, False, "#bfe0a0")
    draw_text(ctx, f"Cuaca x{game.weather:.1f}", 830, 30, 13, True, "#9fd0e0")
    draw_text(ctx, f"Padi: {max(0, game.field_hp):.0f}%", 900, 30, 12, True,
              "#e88" if game.field_hp < 40 else "#cfe08a")

    # tower panel
    palette.set_source(ctx, "#20261b")
    ctx.rectangle(L.PANEL_X, L.PANEL_Y, L.PANEL_W, L.PANEL_H)
    ctx.fill()
    draw_text(ctx, "Menara PHT", L.PANEL_X + L.PANEL_W / 2, L.PANEL_Y + 4, 13, True,
              "#cfe08a", align="center")
    for i, key in enumerate(KEY_ORDER):
        tcfg = cfg["towers"][key]
        rx, ry, rw, rh = L.tower_card_rect(i)
        selected = (game.selected == i)
        palette.set_source(ctx, "#2f3827" if selected else "#272d20")
        rounded_rect(ctx, rx, ry, rw, rh, 8)
        ctx.fill()
        if selected:
            palette.set_source(ctx, "#cfe08a")
            ctx.set_line_width(2)
            rounded_rect(ctx, rx, ry, rw, rh, 8)
            ctx.stroke()
        palette.set_source(ctx, tcfg["color"])
        ctx.arc(rx + 24, ry + 26, 13, 0, 2 * math.pi)
        ctx.fill()
        draw_text(ctx, f"{i + 1}. {tcfg['name']}", rx + 44, ry + 24, 11, True, "#e9e4d0")
        draw_text(ctx, f"Biaya {tcfg['cost']}", rx + 44, ry + 42, 11, False, "#f0d36a")
        draw_text(ctx, f"DMG {tcfg['damage']}  RNG {tcfg['range']}", rx + 12, ry + 66, 10,
                  False, "#a9b89a")
        dmg_type = "udara" if tcfg["targets_flying"] else "darat"
        draw_text(ctx, f"target: {dmg_type}", rx + 12, ry + 84, 10, False, "#a9b89a")

    # bottom bar
    palette.set_source(ctx, "#20261b")
    ctx.rectangle(0, L.BOTTOM_Y, L.W, L.BOTTOM_H)
    ctx.fill()
    palette.set_source(ctx, "#323a29")
    ctx.set_line_width(2)
    ctx.move_to(0, L.BOTTOM_Y)
    ctx.line_to(L.W, L.BOTTOM_Y)
    ctx.stroke()

    # wave progress
    px, py, pw, ph = 14, L.BOTTOM_Y + 46, 430, 10
    palette.set_source(ctx, "#11150e")
    rounded_rect(ctx, px, py, pw, ph, 5)
    ctx.fill()
    palette.set_source(ctx, "#8fc35a")
    rounded_rect(ctx, px, py, max(2, pw * game.wave_progress()), ph, 5)
    ctx.fill()

    # buttons
    _button(ctx, game.btn_start, "Mulai Gelombang" if not game.wave_active else "Gelombang...",
            enabled=not game.wave_active)
    _button(ctx, game.btn_pause, "Lanjut" if game.paused else "Jeda", enabled=game.wave_active)
    _button(ctx, game.btn_speed, f"{game.speed:g}x", enabled=True)

    if game.paused:
        draw_text(ctx, "DIJEDA", L.FIELD_W / 2, L.GRID_Y + L.FIELD_H / 2, 34, True,
                  "#f0d36a", align="center")

    if game.finished:
        _draw_result(ctx, game, cfg)


def _button(ctx, rect, label, enabled=True):
    x, y, w, h = rect
    palette.set_source(ctx, "#3a4530" if enabled else "#2a2f24")
    rounded_rect(ctx, x, y, w, h, 7)
    ctx.fill()
    palette.set_source(ctx, "#556b43" if enabled else "#3a4030")
    ctx.set_line_width(1.5)
    rounded_rect(ctx, x, y, w, h, 7)
    ctx.stroke()
    draw_text(ctx, label, x + w / 2, y + h / 2 + 5, 12, True,
              "#e9e4d0" if enabled else "#7a7a6a", align="center")


def _draw_result(ctx, game, cfg):
    palette.set_source(ctx, "#000000", 0.6)
    ctx.rectangle(0, 0, L.W, L.H)
    ctx.fill()
    cx, cy = L.W / 2, L.H / 2
    palette.set_source(ctx, "#20261b")
    rounded_rect(ctx, cx - 220, cy - 130, 440, 260, 14)
    ctx.fill()
    palette.set_source(ctx, "#cfe08a")
    ctx.set_line_width(2)
    rounded_rect(ctx, cx - 220, cy - 130, 440, 260, 14)
    ctx.stroke()

    draw_text(ctx, "HASIL PANEN", cx, cy - 88, 22, True, "#cfe08a", align="center")
    draw_text(ctx, "Makin sedikit padi yang hilang, makin tinggi hasil dan bintangmu.",
              cx, cy - 62, 11, False, "#a9b89a", align="center")
    y = cy - 38
    for kind, lost in game.losses.items():
        if lost > 0:
            draw_text(ctx, f"- {cfg['enemies'][kind]['name']}: {lost:.0f}%", cx - 170, y,
                      13, False, "#e0b0a0")
            y += 22
    draw_text(ctx, f"Hasil: {game.yield_ton_ha():.2f} / {cfg['base_yield_ton_ha']} ton/ha",
              cx, cy + 62, 15, True, "#f0d36a", align="center")
    draw_text(ctx, f"{game.stars()} bintang", cx, cy + 92, 16, True, "#ffe27a",
              align="center")
    hint = "Klik untuk level berikutnya" if game.level_won else "Klik untuk coba lagi"
    if game.level_won and game.level_index + 1 >= game.level_count:
        hint = "Semua level selesai — klik untuk ulang"
    draw_text(ctx, hint, cx, cy + 116, 11, False, "#a9b89a", align="center")
