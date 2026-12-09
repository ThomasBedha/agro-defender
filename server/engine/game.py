"""Game state, wave spawning, towers, economy, and scoring."""
import math

from graphics import layout as L
from engine.config import apply_level
from engine.entities import Enemy, Tower, Effect
from engine import path as path_mod

TOWER_KINDS = ["burung_hantu", "lampu", "pestisida"]


class Game:
    def __init__(self, cfg, level_index=0):
        self.base_cfg = cfg
        self.level_count = len(cfg.get("levels", [cfg]))
        self.screen = "menu"           # menu -> levels -> play
        self.best_stars = {}
        self.reset(level_index)

    def reset(self, level_index=None):
        if level_index is None:
            level_index = getattr(self, "level_index", 0)
        self.level_index = level_index
        if "levels" in self.base_cfg:
            self.cfg = apply_level(self.base_cfg, level_index)
        else:
            self.cfg = self.base_cfg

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
        self.level_won = False
        self.towers = []
        self.enemies = []
        self.effects = []
        self.losses = {kind: 0.0 for kind in cfg["enemies"]}
        self.total_spawned = 0
        self.total_in_wave = 0
        self.new_pests_seen = set()
        # Mengambil jalur sesuai level yang dipilih.
        level_path = cfg.get("path_cells")

        # Mengubah jalur menjadi koordinat pixel.
        self.path_pts = path_mod.path_points(level_path)

        # Menentukan petak yang dilewati jalan.
        self.path_cells = path_mod.path_cell_set(level_path)

        # Menentukan petak yang boleh dibangun menara.
        self.buildable = L.buildable_cells(level_path)
        self.events = []
        self.shot_counts = {}

        bottom_y = L.BOTTOM_Y + 8
        self.btn_start = (14, bottom_y, 186, 30)
        self.btn_pause = (212, bottom_y, 100, 30)
        self.btn_speed = (322, bottom_y, 60, 30)
        self.btn_menu = (846, bottom_y, 100, 30)

    # ------------------------------------------------------------ layar
    def open_levels(self):
        self.screen = "levels"
    def is_level_unlocked(self, index):
    # """Memeriksa apakah level sudah terbuka."""
    # Level pertama selalu terbuka.
        if index == 0:
            return True
    # Level berikutnya terbuka jika level sebelumnya
    # sudah pernah diselesaikan.
        return self.best_stars.get(index - 1, 0) > 0

    def back_to_menu(self):
        self.screen = "menu"

    def start_level(self, index):
        if index < 0 or index >= self.level_count:
            return

    # Periksa apakah level sudah terbuka.
        if not self.is_level_unlocked(index):
            return

    # Reset kondisi permainan.
        self.reset(index)

    # Masuk ke permainan.
        self.screen = "play"

        self.log_event("level_start", index=index)

    @property
    def phase_name(self):
        if self.wave_index < len(self.cfg["waves"]):
            return self.cfg["waves"][self.wave_index]["phase"]
        return "Panen"

    @property
    def weather(self):
        return self.cfg.get("weather_factor", 1.0)

    @property
    def growth(self):
        total = len(self.cfg["waves"])
        value = self.wave_index / max(1, total - 1)
        return max(0.08, min(1.0, value))

    @property
    def level_name(self):
        return self.cfg.get("level_name", "Latihan")

    def wave_label(self):
        total = len(self.cfg["waves"])
        return f"{min(self.wave_index + 1, total)}/{total}"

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
        fraction = self.field_hp / self.max_hp
        if fraction >= 0.9:
            return 3
        if fraction >= 0.65:
            return 2
        if fraction > 0:
            return 1
        return 0

    def _in(self, rect, x, y):
        rx, ry, width, height = rect
        return rx <= x <= rx + width and ry <= y <= ry + height

    def handle_click(self, x, y):
        if self.screen == "menu":
            if L.in_rect(L.MENU_BTN, x, y):
                self.open_levels()
                self.log_event("screen", name="levels")
            return
        if self.screen == "levels":
            if L.in_rect(L.LEVEL_BACK, x, y):
                self.back_to_menu()
                self.log_event("screen", name="menu")
                return
            index = L.level_circle_at(x, y)
            if index is not None:
                self.start_level(index)
            return

        if self.finished:
            if self.level_won:
        # Level berhasil diselesaikan.
        # Kembali ke menu pemilihan level.
                self.open_levels()
                self.log_event("screen", name="levels")

            else:
        # Jika kalah, ulangi level yang sama.
                self.start_level(self.level_index)

            return
        if self._in(self.btn_menu, x, y):
            self.back_to_menu()
            self.log_event("screen", name="menu")
            return
        index = L.tower_card_index(x, y)
        if index is not None:
            self.selected = index
            return
        if self._in(self.btn_start, x, y):
            self.start_wave()
            return
        if self._in(self.btn_pause, x, y):
            self.toggle_pause()
            return
        if self._in(self.btn_speed, x, y):
            self.cycle_speed()
            return
        cell = L.cell_at(x, y)
        if cell is None or self.wave_active:
            return
        self.build(cell[0], cell[1])

    def build(self, col, row):
        if (col, row) in self.path_cells:
            return False
        for tower in self.towers:
            if tower.col == col and tower.row == row:
                return False
        kind = TOWER_KINDS[self.selected]
        cost = self.cfg["towers"][kind]["cost"]
        if self.gold < cost:
            return False
        self.gold -= cost
        self.towers.append(Tower(kind, col, row, self.cfg))
        self.log_event("build", tower=kind)
        return True

    def start_wave(self):
        if self.wave_active or self.finished:
            return False
        if self.wave_index >= len(self.cfg["waves"]):
            return False
        wave = self.cfg["waves"][self.wave_index]
        queue = []
        for kind, count in wave["spawns"]:
            queue.extend([kind] * max(1, int(round(count * self.weather))))
        self.spawn_queue = queue
        self.total_in_wave = len(queue)
        self.total_spawned = 0
        self.spawn_interval = wave["interval"]
        self.spawn_timer = 0.0
        self.wave_active = True
        self.paused = False
        return True

    def toggle_pause(self):
        if self.wave_active and not self.finished:
            self.paused = not self.paused

    def cycle_speed(self):
        self.speed = 1 if self.speed != 1 else 2

    def update(self, dt):
        if self.screen != "play":
            return
        if self.paused or self.finished:
            return
        dt = dt * self.speed

        if self.spawn_queue:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                kind = self.spawn_queue.pop(0)
                self.spawn_enemy(kind)
                self.spawn_timer = self.spawn_interval

        for enemy in self.enemies:
            enemy.update(dt)
            if enemy.reached_end:
                self.damage_field(enemy)

        for tower in self.towers:
            tower.update(dt)
            if tower.cool <= 0:
                target = self._acquire(tower)
                if target is not None:
                    self._fire(tower, target)
                    tower.cool = tower.cooldown

        self.effects = [fx for fx in self.effects if not fx.update(dt)]
        self.enemies = [enemy for enemy in self.enemies if enemy.alive]

        if self.wave_active and not self.spawn_queue and not self.enemies:
            self.end_wave()

    def spawn_enemy(self, kind):
        stats = self.cfg["enemies"][kind]
        seed = (self.wave_index * 97 + self.total_spawned * 13 + 5) & 0xFFFFFF
        self.total_spawned += 1
        self.enemies.append(Enemy(kind, stats, self.path_pts, seed))
        if kind not in self.new_pests_seen:
            self.new_pests_seen.add(kind)
            self.log_event("pest", kind=kind)

    def damage_field(self, enemy):
        self.field_hp = max(0.0, self.field_hp - enemy.damage)
        fraction = enemy.damage / self.max_hp * 100.0
        self.losses[enemy.kind] = self.losses.get(enemy.kind, 0.0) + fraction
        self.log_event("leak", kind=enemy.kind)
        if self.field_hp <= 0:
            self.finished = True
            self.wave_active = False

    def _acquire(self, tower):
        best = None
        best_dist = 1e9
        for enemy in self.enemies:
            if enemy.flying and not tower.targets_flying:
                continue
            dist = math.hypot(enemy.x - tower.x, enemy.y - tower.y)
            if dist <= tower.range and dist < best_dist:
                best_dist = dist
                best = enemy
        return best

    def _fire(self, tower, target):
        tower.angle = math.atan2(target.y - tower.y, target.x - tower.x)
        color = self._tower_rgb(tower.kind)
        self.effects.append(Effect("tracer", color, tower.x, tower.y,
                                   target.x, target.y, 0.12))
        self.effects.append(Effect("hit", color, target.x, target.y,
                                   target.x, target.y, 0.22))
        target.take_damage(tower.damage)
        self.shot_counts[tower.kind] = self.shot_counts.get(tower.kind, 0) + 1
        if not target.alive and not target.reached_end:
            self.gold += target.reward
            self.log_event("kill", tower=tower.kind)

    def _tower_rgb(self, kind):
        from graphics.palette import rgb
        return rgb(self.cfg["towers"][kind]["color"])

    def end_wave(self):
        self.wave_active = False
        self.paused = False
        self.gold += 20
        self.effects.clear()
        self.wave_index += 1
        if self.wave_index >= len(self.cfg["waves"]):
            self.finished = True
            self.level_won = self.field_hp > 0
            stars = self.stars()
            if stars > self.best_stars.get(self.level_index, 0):
                self.best_stars[self.level_index] = stars
            self.log_event("level_done", won=self.level_won, stars=stars)

    def log_event(self, event_type, **data):
        self.events.append({"type": event_type, **data})
        if len(self.events) > 40:
            self.events = self.events[-40:]

    def take_events(self):
        events, self.events = self.events, []
        return events

    def take_shots(self):
        """How many shots each tower fired since the last frame."""
        counts, self.shot_counts = self.shot_counts, {}
        return counts
