"""Behavior checks for Agro Defender."""
import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "server"
sys.path.insert(0, str(SERVER))


class ConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((SERVER / "data" / "config.json").read_text(encoding="utf-8"))

    def test_enemy_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(self.config["enemy_weights"].values()), 1.0, places=6)

    def test_enemy_weights_match_luas_serangan(self):
        luas = {"penggerek": 35_287, "tikus": 27_918, "kresek": 22_575, "wereng": 6_036}
        total = sum(luas.values())
        for kind, value in luas.items():
            self.assertAlmostEqual(self.config["enemy_weights"][kind], value / total, places=3)

    def test_three_levels_have_waves(self):
        self.assertEqual(len(self.config["levels"]), 3)
        self.assertTrue(all(level["waves"] for level in self.config["levels"]))

    def test_level_difficulty_increases(self):
        levels = self.config["levels"]
        self.assertEqual([level["weather_factor"] for level in levels], [1.0, 1.1, 1.2])
        self.assertTrue(levels[0]["start_gold"] > levels[1]["start_gold"] > levels[2]["start_gold"])

    def test_new_pests_appear_in_order(self):
        levels = self.config["levels"]
        self.assertEqual(levels[0]["new_pests"], [])
        self.assertEqual(levels[1]["new_pests"], ["keong"])
        self.assertEqual(levels[2]["new_pests"], ["blas"])

    def test_every_wave_uses_known_enemies(self):
        known = set(self.config["enemies"])
        for level in self.config["levels"]:
            for wave in level["waves"]:
                for kind, count in wave["spawns"]:
                    self.assertIn(kind, known)
                    self.assertGreater(count, 0)


class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((SERVER / "data" / "config.json").read_text(encoding="utf-8"))
        cls.pests = json.loads((ROOT / "client" / "data" / "pests.json").read_text(encoding="utf-8"))
        cls.sources = json.loads((ROOT / "client" / "data" / "sources.json").read_text(encoding="utf-8"))

    def test_every_enemy_has_a_guide(self):
        self.assertEqual(set(self.pests), set(self.config["enemies"]))
        for pest in self.pests.values():
            for field in ("name", "kind", "source", "cause", "treatment", "note"):
                self.assertTrue(pest[field].strip(), field)

    def test_sources_have_required_types_and_links(self):
        self.assertGreaterEqual(len(self.sources), 6)
        self.assertTrue({"buku", "jurnal", "laporan"}.issubset({item["type"] for item in self.sources}))
        for item in self.sources:
            for field in ("title", "author", "year", "url", "used_for"):
                self.assertIn(field, item)
            self.assertTrue(item["url"].startswith("https://"))

    def test_student_identity_is_visible(self):
        text = (ROOT / "client" / "index.html").read_text(encoding="utf-8")
        for nim in ("252410103012", "252410103059", "252410103088", "252410103047"):
            self.assertIn(nim, text)


class GameTests(unittest.TestCase):
    def setUp(self):
        from engine.config import load_config
        from engine.game import Game

        self.cfg = load_config()
        self.Game = Game

    def test_levels_load_their_own_settings(self):
        game = self.Game(self.cfg, 1)
        self.assertEqual(game.weather, 1.1)
        self.assertEqual(game.gold, self.cfg["levels"][1]["start_gold"])
        self.assertEqual(len(game.cfg["waves"]), 3)

    def test_weather_multiplies_spawn_count(self):
        game = self.Game(self.cfg, 2)
        game.start_wave()
        base = sum(count for _, count in game.cfg["waves"][0]["spawns"])
        self.assertGreater(len(game.spawn_queue), base)

    def test_tower_cannot_be_built_on_the_road(self):
        game = self.Game(self.cfg, 0)
        road = next(iter(game.path_cells))
        before = game.gold
        self.assertFalse(game.build(road[0], road[1]))
        self.assertEqual(game.gold, before)

    def test_tower_costs_gold(self):
        game = self.Game(self.cfg, 0)
        cell = next(iter(game.buildable))
        cost = game.cfg["towers"]["burung_hantu"]["cost"]
        start = game.gold
        self.assertTrue(game.build(cell[0], cell[1]))
        self.assertEqual(game.gold, start - cost)

    def test_enemies_that_reach_the_end_damage_the_field(self):
        game = self.Game(self.cfg, 0)
        game.screen = "play"
        game.spawn_enemy("tikus")
        for _ in range(4000):
            game.update(0.125)
            if not game.enemies:
                break
        self.assertLess(game.field_hp, game.max_hp)

    def test_new_pest_event_fires_once(self):
        game = self.Game(self.cfg, 1)
        game.screen = "play"
        game.spawn_enemy("keong")
        game.spawn_enemy("keong")
        events = [e for e in game.take_events() if e["type"] == "pest"]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["kind"], "keong")

    def test_screen_flow_menu_levels_play(self):
        from graphics import layout as L

        game = self.Game(self.cfg, 0)
        self.assertEqual(game.screen, "menu")
        game.handle_click(L.MENU_BTN[0] + 5, L.MENU_BTN[1] + 5)
        self.assertEqual(game.screen, "levels")
        cx, cy = L.LEVEL_SPOTS[2]
        game.handle_click(cx, cy)
        self.assertEqual(game.screen, "play")
        self.assertEqual(game.level_index, 2)
        game.handle_click(game.btn_menu[0] + 5, game.btn_menu[1] + 5)
        self.assertEqual(game.screen, "menu")

    def test_update_does_nothing_outside_play(self):
        game = self.Game(self.cfg, 0)
        game.start_wave()
        before = len(game.enemies)
        game.update(1.0)
        self.assertEqual(len(game.enemies), before)

    def test_fire_reports_tower_shots(self):
        game = self.Game(self.cfg, 0)
        game.screen = "play"
        game.selected = 1
        cell = next(iter(game.buildable))
        game.build(cell[0], cell[1])
        game.spawn_enemy("penggerek")
        tower = game.towers[0]
        game._fire(tower, game.enemies[0])
        shots = game.take_shots()
        self.assertEqual(shots.get("lampu"), 1)
        self.assertEqual(game.take_shots(), {})

    def test_render_each_level(self):
        from graphics.renderer import Renderer

        renderer = Renderer()
        for level in range(3):
            game = self.Game(self.cfg, level)
            surface = renderer.draw(game, self.cfg)
            self.assertEqual(surface.get_width(), 960)
            self.assertEqual(surface.get_height(), 540)


if __name__ == "__main__":
    unittest.main()
