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

from game.fonts import load_font
from game.guidance import Difficulty
from game.navigation import chapter_tasks, required_stop
from game.saves import SaveSlot
from game.session import Game, Mode
from game.story import ROOT, load_content


class ChapterThreeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.mixer.pre_init(22050)
        pg.init()
        pg.display.set_mode((1280, 720))
        load_font.cache_clear()
        set_root(str(ROOT / "main.py"))

    @classmethod
    def tearDownClass(cls):
        load_font.cache_clear()
        pg.quit()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "progress.json"
        self.slot = SaveSlot(self.path)
        self.screen = pg.display.get_surface()
        self.idle = SimpleNamespace(a=False, d=False, w=False, s=False,
                                   left=False, right=False, up=False, down=False)

    def legacy_home(self):
        return {
            "area": "home", "chapter": 2, "position": [324, 260], "complete": True, "corrected": True,
            "second_complete": True, "evidence": [
                *load_content("prologue")["evidence"], *load_content("chapter_one")["evidence"],
                *load_content("chapter_two")["evidence"],
            ], "solved": [0, *range(3, 11)],
        }

    def load(self, path=None):
        pg.mixer.stop()
        self.game = Game(path or self.path)
        self.game.click(self.game.buttons[2].center)
        return self.game

    def tick_scene(self, frames):
        for _ in range(frames):
            self.game.update(0.05, self.idle)

    def walk(self, x, y):
        for axis, target, plus, minus in (("x", x, "d", "a"), ("y", y, "s", "w")):
            for _ in range(460):
                delta = target - getattr(self.game.world.position, axis)
                if abs(delta) < 2:
                    break
                key = plus if delta > 0 else minus
                setattr(self.idle, key, True)
                self.game.update(1 / 60, self.idle)
                setattr(self.idle, key, False)
            else:
                self.fail(f"Could not walk to {(x, y)} from {self.game.world.position}")

    def use(self, target):
        item = self.game.nearby()
        self.assertIsNotNone(item)
        self.assertEqual(item["id"], target)
        self.game.key_down(keys.E)

    def read(self):
        self.assertIsNotNone(self.game.story.dialogue)
        lines = []
        for _ in range(10):
            if not self.game.story.dialogue:
                return lines
            lines.append(tuple(self.game.story.current_line))
            self.game.draw(self.screen)
            self.game.key_down(keys.RETURN)
        self.fail("Dialogue did not close")

    def action(self, action):
        self.game.click(self.game.interface.action_boxes[action].center)

    def test_full_chapter_three_in_both_difficulties(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty):
                self.playthrough(difficulty)

    def playthrough(self, difficulty):
        legacy = self.legacy_home()
        self.slot.write(legacy)
        SaveSlot(self.path.with_suffix(".guidance.json")).write({"difficulty": difficulty.value})
        game = self.load()
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertFalse(game.in_chapter_three)
        if difficulty == Difficulty.STORY:
            self.action("Continue")
        else:
            game.key_down(keys.ESCAPE)
            game.key_down(keys.M)
        self.assertEqual(game.mode, Mode.CHAPTER_THREE_TITLE)
        self.tick_scene(47)
        self.assertEqual(game.area, "night")
        self.read()
        self.assertEqual(self.slot.read()["chapter"], 3)
        game.key_down(keys.M)
        self.assertIsNone(game.story.dialogue)
        self.assertEqual(required_stop(game), "feed_lula")
        game.draw(self.screen)

        self.walk(370, 259)
        self.use("night_lula")
        lines = self.read()
        self.assertTrue(any("white chin" in text for _, text in lines))
        self.walk(402, 265)
        self.use("echo_bowl")
        self.assertIn("Lula's bowl", game.notice)
        self.assertNotIn("bowl_observation", game.story.evidence)
        self.walk(355, 265)
        self.use("feed_lula")
        self.read()
        self.assertTrue(game.story.fed_lula)
        self.assertTrue(self.slot.read()["fed_lula"])
        self.walk(402, 265)
        self.use("echo_bowl")
        self.assertIn(("Narrator", "Both cats are here. Their bowls are ready, just as they always were."), self.read())
        self.assertEqual(game.mode, Mode.ECHO_SCENE)
        self.tick_scene(30)
        self.assertEqual(required_stop(game), "echo_window")
        game = self.load()
        game.draw(self.screen)
        self.assertEqual(game.world.echo_alpha, 255)
        path = game.routes.path(game.world, (328, 126), limit=128)
        self.assertTrue(path)
        self.assertLessEqual(pg.Vector2(path[-1]).distance_to((328, 126)), 18)
        self.walk(328, 265)
        self.walk(328, 127)
        self.use("echo_window")
        self.read()
        self.assertEqual(game.mode, Mode.ECHO_SCENE)
        self.tick_scene(6)
        game.draw(self.screen)
        self.assertTrue(game.world.distortion)
        self.tick_scene(15)
        game.draw(self.screen)
        self.assertEqual(game.world.echo_alpha, 0)
        self.assertEqual(required_stop(game), "memory_card")
        start = game.world.cat_position.copy()
        for _ in range(270):
            game.update(1 / 60, self.idle)
            self.assertTrue(game.world.can_stand(game.world.cat_position))
        self.assertNotEqual(start, game.world.cat_position)
        self.assertEqual(game.world.cat_position, pg.Vector2(253, 154))

        self.walk(328, 154)
        self.walk(219, 149)
        self.use("memory_card")
        self.assertFalse(any("317" in text for _, text in self.read()))
        self.walk(180, 151)
        self.use("memory_reader")
        self.assertEqual(game.mode, Mode.COMPARISON)
        self.assertTrue(all(game.puzzle_actions[name] for name in ("Check", "Explain", "Hint", "Close")))
        game.draw(self.screen)
        self.action("Check")
        self.assertIn("all three", game.feedback)
        for row in range(3):
            game.click(game.comparison.box(row, row).center)
        self.action("Check")
        self.assertIn("misplaced", game.feedback)
        self.assertNotIn("memory_comparison", game.story.evidence)
        self.action("Explain")
        self.assertIn("dates", game.feedback)
        self.action("Hint")
        while game.puzzle_actions.get("Next hint"):
            game.key_down(keys.H)
        if difficulty == Difficulty.DETECTIVE:
            game.key_down(keys.H)
        self.action("Show answer")
        self.assertFalse(game.hint_extra)
        game.key_down(keys.H)
        self.assertFalse(game.hint_extra)
        self.action("Reveal answer")
        self.assertIn("Household note", game.hint_extra)
        game.key_down(keys.ESCAPE)
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.mode, Mode.APARTMENT)
        game = self.load()
        self.assertFalse("memory_comparison" in game.story.evidence)
        self.walk(180, 151)
        self.use("memory_reader")
        game.click(game.comparison.box(0, 2).center)
        for key in (keys.DOWN, pg.K_1, keys.DOWN, pg.K_2, keys.RETURN):
            game.key_down(key)
        self.assertTrue(game.comparison.done)
        self.action("Continue")

        game.key_down(keys.TAB)
        self.assertEqual(game.mode, Mode.BOARD)
        expected = (("bowl_observation", 2), ("echo_sighting", 2), ("memory_card", 0), ("memory_comparison", 1))
        for index, (evidence, verdict) in zip(sorted(game.story.third_claims), expected):
            self.assertEqual(game.claim_index, index)
            while list(game.story.evidence)[game.evidence_index] != evidence:
                self.action("Next evidence")
            game.click(game.interface.verdict_boxes[verdict].center)
            self.action("Check")
            self.assertIn(index, game.solved)
            game.key_down(keys.DOWN)
        self.assertTrue(game.board_done)
        self.assertNotIn("directory_reference", game.story.evidence)
        self.action("Continue")
        self.walk(268, 153)
        self.walk(268, 253)
        self.walk(243, 253)
        self.use("memory_message")
        lines = self.read()
        self.assertEqual([text for speaker, text in lines if speaker == "Unknown sender"],
                         ["Memories are not evidence of the present.", "You are closer than you think."])
        self.assertIn(("Attached directory reference", "Room 317."), lines)
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertTrue(game.checkpoint_saved)
        self.assertFalse(game.puzzle_actions["Continue"])
        self.assertTrue(all(done for _, done in chapter_tasks(game)[1]))
        game.draw(self.screen)
        game = self.load()
        self.assertTrue(game.story.third_complete)
        self.assertEqual(game.difficulty, difficulty)
        self.assertEqual(set(game.story.evidence), set(legacy["evidence"]) | set(load_content("chapter_three")["evidence"]))
        self.assertEqual(game.solved, set(legacy["solved"]) | game.story.third_claims)

    def test_invalid_night_progress_and_isolated_slot(self):
        self.slot.write(self.legacy_home())
        baseline = self.path.read_bytes()
        dev_path = self.path.with_name("developer.json")
        dev = SaveSlot(dev_path)
        state = self.legacy_home()
        state.update(area="night", chapter=3, fed_lula=True, position=[328, 160])
        state["evidence"].append("echo_sighting")
        dev.write(state)
        game = self.load(dev_path)
        self.assertEqual(game.mode, Mode.MENU)
        self.assertIn("Chapter III progression", game.menu_notice)
        state["evidence"].insert(-1, "bowl_observation")
        dev.write(state)
        game = self.load(dev_path)
        self.assertEqual(game.area, "night")
        game.key_down(keys.F5)
        self.assertEqual(dev.read()["chapter"], 3)
        self.assertEqual(self.path.read_bytes(), baseline)

    def test_night_uses_drop_in_cat_sheets(self):
        images = self.path.parent / "images"
        images.mkdir()
        for name, color in (("echo", "#af7355"), ("lula", "#51413b")):
            sheet = pg.Surface((84, 36), pg.SRCALPHA)
            sheet.fill(color, pg.Rect(0, 0, 28, 18))
            pg.image.save(sheet, images / f"{name}.png")
        with patch("game.art.ROOT", self.path.parent):
            room = Game(self.path).room("night")
        self.assertEqual(room.echo["left"][0].get_at((3, 3)), pg.Color("#af7355"))
        self.assertEqual(room.lula["left"][0].get_at((3, 3)), pg.Color("#51413b"))
        self.assertEqual(room.echo["right"][0].get_at((3, 3)).a, 0)
