import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg
from pgzero.constants import keys
from pgzero.loaders import set_root

from game.saves import SaveSlot
from game.session import Game, Mode
from game.story import ROOT


class ChapterOneTest(unittest.TestCase):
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
        self.path = Path(directory.name) / "progress.json"
        self.game = Game(self.path)
        self.screen = pg.display.get_surface()
        self.addCleanup(pg.mixer.stop)

    def walk(self, x, y):
        for axis, target, positive, negative in (
            ("x", x, "d", "a"), ("y", y, "s", "w")
        ):
            for _ in range(400):
                delta = target - getattr(self.game.world.position, axis)
                if abs(delta) < 2:
                    break
                keyboard = dict.fromkeys(("a", "d", "w", "s", "left", "right", "up", "down"), False)
                keyboard[positive if delta > 0 else negative] = True
                self.game.update(1 / 60, SimpleNamespace(**keyboard))
            else:
                self.fail(f"Blocked heading to {(x, y)} from {self.game.world.position}")

    def talk(self):
        for _ in range(15):
            if self.game.story.dialogue is None:
                return
            self.game.draw(self.screen)
            self.game.key_down(keys.RETURN)
        self.fail("Dialogue failed to close")

    def use(self, target):
        self.assertIsNotNone(self.game.nearby())
        self.assertEqual(self.game.nearby()["id"], target)
        self.game.key_down(keys.E)

    def read(self, target):
        self.use(target)
        self.assertIsNotNone(self.game.story.dialogue)
        self.talk()

    def resume_from_menu(self):
        self.game = Game(self.path)
        self.game.draw(self.screen)
        self.game.click(self.game.buttons[2].center)

    def enter_campus(self):
        game = self.game
        game.new_game()
        self.talk()
        self.walk(245, 257)
        self.read("phone")
        self.walk(274, 156)
        self.walk(194, 151)
        self.read("laptop")
        self.walk(128, 151)
        self.read("photo")
        self.walk(268, 156)
        self.walk(268, 253)
        self.walk(243, 253)
        self.read("phone")
        self.assertTrue(game.story.complete)
        self.walk(324, 307)
        self.use("morning")
        self.assertEqual(game.mode, Mode.MORNING)
        for _ in range(205):
            game.update(1 / 60, None)
        self.assertEqual(game.area, "campus")
        self.assertEqual(game.story.dialogue, "summons")
        self.talk()

    def test_playthrough_and_completed_checkpoint(self):
        self.enter_campus()
        game = self.game
        self.assertIn("voss_message", game.story.evidence)
        # Campus facade stops Rs before the threshold.
        self.walk(320, 149)
        for _ in range(60):
            game.world.move(pg.Vector2(0, -1), 1 / 60)
        self.assertAlmostEqual(game.world.feet_at(game.world.position).top, 137, delta=2)
        self.walk(320, 296)
        self.walk(192, 285)
        self.read("saizo_campus")
        self.walk(192, 296)
        self.walk(320, 296)
        self.walk(288, 244)
        self.read("directory")
        self.walk(320, 166)
        self.walk(117, 153)
        self.read("library")
        self.walk(117, 165)
        self.walk(572, 158)
        self.read("walkway")
        self.walk(572, 165)
        self.walk(320, 149)
        self.use("lab_door")

        self.walk(318, 203)
        self.walk(111, 215)
        self.use("timeline")
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.assertIn("audit", game.notice)
        self.walk(145, 161)
        self.read("terminal")
        for _ in range(60):
            game.world.move(pg.Vector2(0, -1), 1 / 60)
        self.assertAlmostEqual(game.world.feet_at(game.world.position).top, 152, delta=2)
        self.walk(229, 193)
        self.read("mira")
        self.walk(396, 203)
        self.read("voss")
        self.assertTrue(game.story.timeline_available)

        self.resume_from_menu()
        game = self.game
        self.assertEqual(game.area, "lab")
        self.assertTrue(game.story.timeline_available)
        self.assertFalse(game.story.complete)
        self.walk(476, 228)
        self.use("casefile")
        self.assertIn("Finish the timeline", game.notice)
        self.walk(476, 215)
        self.walk(111, 215)
        self.use("timeline")
        self.assertEqual(game.mode, Mode.TIMELINE)
        game.draw(self.screen)
        game.key_down(keys.RETURN)
        self.assertNotIn("reconstruction", game.story.evidence)
        for key in (keys.RIGHT, keys.DOWN, keys.DOWN, keys.LEFT, keys.LEFT, keys.RETURN):
            game.key_down(key)
        self.assertIn("reconstruction", game.story.evidence)
        game.key_down(keys.ESCAPE)

        game.key_down(keys.J)
        for page in (0, 1, 2):
            self.assertEqual(game.journal_page, page)
            game.draw(self.screen)
            game.key_down(keys.RIGHT)
        game.key_down(keys.J)
        game.key_down(keys.TAB)
        self.assertEqual(game.mode, Mode.BOARD)
        game.key_down(pg.K_1)
        game.key_down(keys.RETURN)
        self.assertFalse(game.solved)
        for claim, (evidence, verdict) in zip(sorted(game.story.chapter_claims), (
            ("security_audit", pg.K_1), ("transcript", pg.K_2), ("security_audit", pg.K_3),
            ("reconstruction", pg.K_2),
        )):
            self.assertEqual(game.claim_index, claim)
            for _ in game.story.evidence:
                if list(game.story.evidence)[game.evidence_index] == evidence:
                    break
                game.key_down(keys.RIGHT)
            game.key_down(verdict)
            game.key_down(keys.RETURN)
            self.assertIn(claim, game.solved)
            game.draw(self.screen)
            game.key_down(keys.DOWN)
        game.key_down(keys.TAB)
        self.walk(476, 215)
        self.walk(476, 228)
        self.use("casefile")
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        game.draw(self.screen)

        self.resume_from_menu()
        game = self.game
        self.assertEqual(game.area, "lab")
        self.assertTrue(game.story.complete)
        self.assertEqual(game.solved, game.story.chapter_claims)
        self.assertEqual(len(game.story.evidence), 9)
        self.walk(319, 228)
        self.walk(319, 322)
        self.use("campus_door")
        self.assertEqual(game.area, "campus")
        self.use("lab_door")
        self.assertEqual(game.area, "lab")

    def test_manual_prologue_save_and_bad_saves(self):
        game = self.game
        game.click(game.buttons[2].center)
        self.assertEqual(game.mode, Mode.MENU)
        self.assertIn("missing", game.menu_notice)
        for contents in ("{broken", "[]", '{"version": 999}', '{"version": 1, "area": []}'):
            self.path.write_text(contents, encoding="utf-8")
            game.click(game.buttons[2].center)
            self.assertEqual(game.mode, Mode.MENU)
            self.assertTrue(game.menu_notice)
        game.new_game()
        self.talk()
        self.walk(245, 257)
        self.read("phone")
        game.key_down(keys.F5)
        self.assertIn("saved", game.notice)
        position = game.world.position.copy()
        self.resume_from_menu()
        game = self.game
        self.assertEqual(game.world.position, position)
        self.assertEqual(list(game.story.evidence), ["saizo_text"])
        self.assertFalse(game.story.complete)
        state = json.loads(self.path.read_text(encoding="utf-8"))
        state["position"] = [float("inf"), -100]
        self.path.write_text(json.dumps(state), encoding="utf-8")
        self.resume_from_menu()
        self.assertEqual(list(self.game.world.position), self.game.world.room["start"])

    def test_failed_atomic_replace_preserves_previous_checkpoint(self):
        slot = SaveSlot(self.path)
        slot.write({"area": "apartment"})
        self.game.new_game()
        self.talk()
        with patch("game.saves.os.replace", side_effect=PermissionError):
            self.game.key_down(keys.F5)
        self.assertIn("Could not write", self.game.notice)
        self.assertEqual(slot.read(), {"version": 1, "area": "apartment"})
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])


if __name__ == "__main__":
    unittest.main()
