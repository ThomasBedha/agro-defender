"""Game engine: state, wave spawning, towers, economy, scoring.

Server-authoritative. The renderer mirrors this state into the scene graph.
"""
import math

from graphics import layout as L
from engine.entities import Enemy, Tower, Effect
from engine import path as path_mod

KEY_ORDER = ["burung_hantu", "lampu", "pestisida"]
WEATHER = [0.9, 1.1, 1.2, 1.0, 1.3, 1.1, 0.8, 1.0]


class Game:
    def __init__(self, cfg):
        self.cfg = cfg
        self.reset()

    # ------------------------------------------------------------ setup
    def reset(self):
        cfg = self.cfg
        self.gold = cfg["start_gold"]
        self.max_hp = cfg["field_hp"]
        self.field_hp = cfg["field_hp"]
        self.wave_index = 0
        self.wave_active = False
        self.spawn_queue = []
        self.spawn_timer = 0.0
        self.spawn_interval = 1.0
        self.paused = False
        self.speed = 1
        self.selected = 0
        self.finished = False
        self.towers = []
        self.enemies = []
        self.effects = []
        self.losses = {k: 0.0 for k in cfg["enemies"]}
        self.total_spawned = 0
        self.total_in_wave = 0
        self.path_pts = path_mod.path_points()
        self.path_cells = path_mod.path_cell_set()

        # HUD button rects (hit-tested server side)
        by = L.BOTTOM_Y + 8
        self.btn_start = (14, by, 186, 30)
        self.btn_pause = (212, by, 100, 30)
        self.btn_speed = (322, by, 60, 30)

    # ------------------------------------------------------------ derived
    @property
    def phase_name(self):
        if self.wave_index < len(self.cfg["waves"]):
            return self.cfg["waves"][self.wave_index]["phase"]
        return "Panen"

    @property
    def weather(self):
        i = min(self.wave_index, len(WEATHER) - 1)
        return WEATHER[i]

    @property
    def growth(self):
        n = len(self.cfg["waves"])
        u = self.wave_index / max(1, n - 1)
        return max(0.08, min(1.0, u))

    def wave_label(self):
        return f"{min(self.wave_index + 1, self.cfg['wave_count'])}/{self.cfg['wave_count']}"

    def wave_progress(self):
        if self.total_in_wave == 0:
            return 0.0
        alive = len(self.enemies)
        done = self.total_in_wave - len(self.spawn_queue) - alive
        return max(0.0, min(1.0, done / self.total_in_wave))

    def yield_ton_ha(self):
        base = self.cfg["base_yield_ton_ha"]
        return base * max(0.0, self.field_hp) / self.max_hp

    def stars(self):
        frac = self.field_hp / self.max_hp
        if frac >= 0.9:
            return 3
        if frac >= 0.7:
            return 2
        if frac >= 0.5:
            return 1
        return 0

    # ------------------------------------------------------------ input
    def _in(self, rect, x, y):
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def handle_click(self, x, y):
        if self.finished:
            return
        # tower cards
        idx = L.tower_card_index(x, y)
        if idx is not None:
            self.selected = idx
            return
        # bottom buttons
        if self._in(self.btn_start, x, y):
            self.start_wave()
            return
        if self._in(self.btn_pause, x, y):
            self.toggle_pause()
            return
        if self._in(self.btn_speed, x, y):
            self.cycle_speed()
            return
        # grid build
        cell = L.cell_at(x, y)
        if cell is None or self.wave_active:
            return
        self.build(cell[0], cell[1])

    def build(self, col, row):
        if (col, row) in self.path_cells:
            return
        for t in self.towers:
            if t.col == col and t.row == row:
                return
        kind = KEY_ORDER[self.selected]
        cost = self.cfg["towers"][kind]["cost"]
        if self.gold < cost:
            return
        self.gold -= cost
        self.towers.append(Tower(kind, col, row, self.cfg))

    def start_wave(self):
        if self.wave_active or self.finished:
            return
        if self.wave_index >= len(self.cfg["waves"]):
            return
        wave = self.cfg["waves"][self.wave_index]
        queue = []
        for kind, count in wave["spawns"]:
            queue.extend([kind] * int(round(count * self.weather)))
        self.spawn_queue = queue
        self.total_in_wave = len(queue)
        self.total_spawned = 0
        self.spawn_interval = wave["interval"]
        self.spawn_timer = 0.0
        self.wave_active = True
        self.paused = False

    def toggle_pause(self):
        if self.wave_active and not self.finished:
            self.paused = not self.paused

    def cycle_speed(self):
        self.speed = 1 if self.speed != 1 else 2

    # ------------------------------------------------------------ update
    def update(self, dt):
        if self.paused or self.finished:
            return
        dt = dt * self.speed

        # spawn
        if self.spawn_queue:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                kind = self.spawn_queue.pop(0)
                self.spawn_enemy(kind)
                self.spawn_timer = self.spawn_interval

        # enemies
        for e in self.enemies:
            e.update(dt)
            if e.reached_end:
                self.damage_field(e)

        # towers
        for t in self.towers:
            t.update(dt)
            if t.cool <= 0:
                target = self._acquire(t)
                if target is not None:
                    self._fire(t, target)
                    t.cool = t.cooldown

        # effects
        self.effects = [fx for fx in self.effects if not fx.update(dt)]

        # cleanup
        for e in self.enemies:
            if not e.alive and e.hp > 0 and not e.reached_end:
                pass
        self.enemies = [e for e in self.enemies if e.alive]

        # wave end
        if self.wave_active and not self.spawn_queue and not self.enemies:
            self.end_wave()

    def spawn_enemy(self, kind):
        stats = self.cfg["enemies"][kind]
        seed = (self.wave_index * 97 + self.total_spawned * 13 + 5) & 0xFFFFFF
        self.total_spawned += 1
        self.enemies.append(Enemy(kind, stats, self.path_pts, seed))

    def damage_field(self, enemy):
        dmg = enemy.damage
        self.field_hp = max(0.0, self.field_hp - dmg)
        frac = dmg / self.max_hp * 100.0
        self.losses[enemy.kind] = self.losses.get(enemy.kind, 0.0) + frac
        if self.field_hp <= 0:
            self.finished = True
            self.wave_active = False

    def _acquire(self, tower):
        best = None
        best_dist = 1e9
        for e in self.enemies:
            if e.flying and not tower.targets_flying:
                continue
            d = math.hypot(e.x - tower.x, e.y - tower.y)
            if d <= tower.range and d < best_dist:
                best_dist = d
                best = e
        return best

    def _fire(self, tower, target):
        tower.angle = math.atan2(target.y - tower.y, target.x - tower.x)
        color = self._tower_rgb(tower.kind)
        self.effects.append(Effect("tracer", color, tower.x, tower.y,
                                   target.x, target.y, 0.12))
        self.effects.append(Effect("hit", color, target.x, target.y,
                                   target.x, target.y, 0.22))
        target.take_damage(tower.damage)
        if not target.alive and not target.reached_end:
            self.gold += target.reward

    def _tower_rgb(self, kind):
        from graphics.palette import rgb
        return rgb(self.cfg["towers"][kind]["color"])

    def end_wave(self):
        self.wave_active = False
        self.paused = False
        self.gold += 20  # akhir gelombang bonus
        self.effects.clear()
        self.wave_index += 1
        if self.wave_index >= len(self.cfg["waves"]):
            self.finished = True
