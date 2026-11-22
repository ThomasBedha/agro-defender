"""Game entities: Enemy, Tower, Effect."""
import math
import random

from graphics import layout as L
from graphics import procedural


class Enemy:
    def __init__(self, kind, stats, path_pts, seed):
        self.kind = kind
        self.stats = stats
        self.path_pts = path_pts
        self.path_len = procedural.polyline_length(path_pts)
        self.max_hp = stats["hp"]
        self.hp = stats["hp"]
        self.speed = stats["speed"]
        self.reward = stats["reward"]
        self.damage = stats["damage"]
        self.flying = stats["flying"]
        self.dist = 0.0
        self.seed = seed
        self.age = random.Random(seed).uniform(0, 6.28)
        self.x, self.y = procedural.polyline_point(path_pts, 0.0)
        self.alive = True
        self.reached_end = False

    def update(self, dt):
        self.age += dt
        self.dist += self.speed * dt
        if self.dist >= self.path_len:
            self.reached_end = True
            self.alive = False
            return
        self.x, self.y = procedural.polyline_point(self.path_pts, self.dist)

    def take_damage(self, dmg):
        self.hp -= dmg
        if self.hp <= 0:
            self.alive = False


class Tower:
    def __init__(self, kind, col, row, cfg):
        self.kind = kind
        self.col = col
        self.row = row
        self.x, self.y = L.cell_center(col, row)
        tcfg = cfg["towers"][kind]
        self.range = tcfg["range"]
        self.damage = tcfg["damage"]
        self.cooldown = tcfg["cooldown"]
        self.targets_flying = tcfg["targets_flying"]
        self.cool = 0.0
        self.angle = -math.pi / 2  # aim up by default

    def update(self, dt):
        if self.cool > 0:
            self.cool -= dt


class Effect:
    def __init__(self, kind, color, x1, y1, x2=None, y2=None, ttl=0.15):
        self.kind = kind
        self.color = color
        self.x1, self.y1 = x1, y1
        self.x2 = x2 if x2 is not None else x1
        self.y2 = y2 if y2 is not None else y1
        self.ttl = ttl
        self.max_ttl = ttl

    def update(self, dt):
        self.ttl -= dt
        return self.ttl <= 0
