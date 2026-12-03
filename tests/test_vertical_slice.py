import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg
from pgzero.constants import keys
from pgzero.loaders import set_root

from game.fonts import FONT_DIR, load_font
from game.session import Game, Mode
from game.story import ROOT


class VerticalSliceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.mixer.pre_init(22050)
        pg.init()
        pg.display.set_mode((1280, 720))
        set_root(str(ROOT / "main.py"))

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.game = Game(Path(directory.name) / "progress.json")
        self.surface = pg.display.get_surface()
        self.addCleanup(pg.mixer.stop)

    def close_dialogue(self):
        while self.game.story.dialogue:
            self.game.draw(self.surface)
            self.game.key_down(keys.RETURN)

    def walk_to(self, x, y):
        apartment = self.game.apartment
        for axis, target in (("x", x), ("y", y)):
            for _ in range(360):
                delta = target - getattr(apartment.position, axis)
                if abs(delta) < 2:
                    break
                direction = pg.Vector2(delta, 0) if axis == "x" else pg.Vector2(0, delta)
                apartment.move(direction, 1 / 60)
            else:
                self.fail(f"Blocked while walking to {(x, y)} from {apartment.position}")

    def interact(self, expected):
        self.assertEqual(self.game.apartment.nearby()["id"], expected)
        self.game.key_down(keys.E)
        self.assertIsNotNone(self.game.story.dialogue)
        self.close_dialogue()

    def test_prologue_and_truth_board(self):
        game = self.game
        game.draw(self.surface)
        game.click(game.buttons[0].center)
        self.close_dialogue()
        self.assertEqual(game.mode, Mode.APARTMENT)
        game.key_down(keys.TAB)
        self.assertEqual(game.mode, Mode.APARTMENT)
        game.key_down(keys.J)
        game.draw(self.surface)
        game.key_down(keys.ESCAPE)

        self.walk_to(245, 257)
        self.interact("phone")
        self.assertFalse(game.story.unknown_pending)
        self.walk_to(274, 156)
        self.interact("lula")
        self.walk_to(194, 151)
        self.interact("laptop")
        self.walk_to(128, 151)
        self.interact("photo")
        self.assertTrue(game.story.unknown_pending)

        self.walk_to(268, 156)
        self.walk_to(268, 253)
        self.walk_to(243, 253)
        self.interact("phone")
        self.assertTrue(game.story.complete)
        self.assertEqual(game.notice, "Prologue complete")
        self.interact("phone")
        self.assertEqual(len(game.story.evidence), 4)

        game.key_down(keys.J)
        game.draw(self.surface)
        game.key_down(keys.J)
        game.key_down(keys.ESCAPE)
        game.draw(self.surface)
        game.click(game.buttons[0].center)
        self.assertEqual(game.mode, Mode.APARTMENT)
        game.key_down(keys.TAB)
        self.assertEqual(game.mode, Mode.BOARD)
        game.key_down(keys.RETURN)
        self.assertIn("Select a verdict", game.feedback)
        game.key_down(pg.K_1)
        game.key_down(keys.RETURN)
        self.assertFalse(game.solved)

        for expected, (evidence, number) in enumerate(((3, pg.K_1), (2, pg.K_2), (3, pg.K_3))):
            while game.evidence_index != evidence:
                game.key_down(keys.RIGHT)
            game.key_down(number)
            game.key_down(keys.RETURN)
            self.assertIn(expected, game.solved)
            game.draw(self.surface)
            game.key_down(keys.DOWN)
        self.assertEqual(len(game.solved), 3)
        game.key_down(keys.ESCAPE)
        game.key_down(keys.ESCAPE)
        game.click(game.buttons[1].center)
        game.click(game.buttons[0].center)
        game.click(game.buttons[1].center)
        self.assertFalse(game.story.evidence)

    def test_movement_collision_and_cat_route(self):
        apartment = self.game.apartment
        for direction, facing in (((1, 0), "right"), ((-1, 0), "left"), ((0, -1), "up"), ((0, 1), "down")):
            apartment.move(pg.Vector2(direction), 1 / 60)
            self.assertEqual(apartment.facing, facing)

        start = apartment.position.copy()
        apartment.move(pg.Vector2(1, -1), 1 / 60)
        self.assertAlmostEqual(start.distance_to(apartment.position), 110 / 60)
        for _ in range(360):
            apartment.move(pg.Vector2(0, -1), 1 / 60)
        clearance = apartment.feet_at(apartment.position).top - apartment.floor.top
        self.assertIn(clearance, (0, 1, 2))

        self.walk_to(apartment.position.x, 154)
        self.walk_to(194, 154)
        for _ in range(90):
            apartment.move(pg.Vector2(0, -1), 1 / 60)
        clearance = apartment.feet_at(apartment.position).top - apartment.furniture[0].bottom
        self.assertIn(clearance, (0, 1, 2))
        cat_start = apartment.cat_position.copy()
        cat_moved = False
        for _ in range(1800):
            apartment.update_lula(1 / 60)
            self.assertTrue(apartment.can_stand(apartment.cat_position))
            cat_moved |= apartment.cat_position != cat_start
        self.assertTrue(cat_moved)
        self.game.new_game()
        self.close_dialogue()
        start = apartment.position.copy()
        keyboard = SimpleNamespace(a=False, d=True, w=True, s=False, left=False,
                                   right=False, up=False, down=False)
        self.game.update(1 / 60, keyboard)
        self.assertGreater(apartment.position.x, start.x)
        self.assertLess(apartment.position.y, start.y)

    def test_exit_posts_quit(self):
        pg.event.clear()
        self.game.click(self.game.buttons[1].center)
        self.assertTrue(pg.event.get(pg.QUIT))

    def test_bundled_fonts_work_with_system_font_lookup_broken(self):
        load_font.cache_clear()
        self.addCleanup(load_font.cache_clear)
        failure = TypeError("expected str, bytes or os.PathLike object, not int")
        with (
            patch.object(pg.font, "SysFont", side_effect=failure),
            patch.object(pg.font, "match_font", side_effect=failure),
            patch.object(pg.font, "get_fonts", side_effect=failure),
            patch.object(pg.font, "Font", wraps=pg.font.Font) as font,
        ):
            game = Game(self.game.slot.path)
            game.draw(self.surface)
            game.click(game.buttons[0].center)
            self.assertEqual(game.mode, Mode.APARTMENT)
            game.draw(self.surface)

            paths = [args[0] for args, _ in font.call_args_list]
            self.assertEqual(len(paths), len(game.interface.fonts))
            self.assertTrue(all(path and Path(path).parent == FONT_DIR for path in paths))
            self.assertIs(game.interface.fonts["title"], load_font("LibreCaslonText-Regular.ttf", 88))
            self.assertEqual(font.call_count, len(paths))

    def test_missing_and_corrupt_fonts_use_cached_default(self):
        load_font.cache_clear()
        self.addCleanup(load_font.cache_clear)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "corrupt.ttf").write_bytes(b"invalid font")
            with patch("game.fonts.FONT_DIR", root), patch.object(pg.font, "Font", wraps=pg.font.Font) as font:
                for filename in ("missing.ttf", "corrupt.ttf"):
                    with self.subTest(filename=filename):
                        font.reset_mock()
                        loaded = load_font(filename, 20)
                        self.assertIs(load_font(filename, 20), loaded)
                        self.assertGreater(loaded.render("Fallback", True, "white").get_width(), 0)
                        self.assertEqual(font.call_args_list, [call(str(root / filename), 20), call(None, 20)])


if __name__ == "__main__":
    unittest.main()
