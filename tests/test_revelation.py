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
from game.saves import SaveError, SaveSlot
from game.session import Game, Mode
from game.story import ROOT
from tools.revelation_play import PREVIEWS, legacy_checkpoint, prepare


class RevelationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        pg.display.set_mode((1280, 720))
        set_root(str(ROOT / "main.py"))
        load_font.cache_clear()

    @classmethod
    def tearDownClass(cls):
        load_font.cache_clear()
        pg.quit()

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.normal = SaveSlot(self.root / ".saves" / "progress.json")
        self.screen = pg.display.get_surface()
        self.keyboard = SimpleNamespace(**dict.fromkeys(("a", "d", "w", "s", "left", "right", "up", "down"), False))

    def load(self, slot):
        pg.mixer.stop()
        self.game = Game(slot.path)
        self.game.load_game()
        self.assertNotEqual(self.game.mode, Mode.MENU, self.game.menu_notice)
        return self.game

    def press(self, *commands):
        for key in commands:
            self.game.key_down(key)

    def action(self, label):
        self.assertTrue(self.game.puzzle_actions[label])
        self.game.click(self.game.interface.action_boxes[label].center)

    def read(self):
        self.assertIsNotNone(self.game.story.dialogue)
        while self.game.story.dialogue:
            self.game.draw(self.screen)
            self.press(keys.RETURN)

    def use(self, item_id):
        game = self.game
        item = next(item for item in game.world.room["objects"] if item["id"] == item_id)
        path = game.routes.path(game.world, item["point"], limit=150)
        self.assertTrue(path, f"No walkable route to {item_id}")
        for point in path:
            for axis, value, plus, minus in (("x", point[0], "d", "a"), ("y", point[1], "s", "w")):
                for _ in range(18):
                    gap = value - getattr(game.world.position, axis)
                    if abs(gap) <= 1.6:
                        break
                    key = plus if gap > 0 else minus
                    setattr(self.keyboard, key, True)
                    game.update(1 / 90, self.keyboard)
                    setattr(self.keyboard, key, False)
                else:
                    self.fail(f"Walking to {item_id} stuck at {game.world.position} on the way to {point}")
        self.assertEqual(game.nearby()["id"], item_id)
        self.press(keys.E)

    def verify_claim(self, index, evidence, verdict):
        game = self.game
        while game.claim_index != index:
            self.press(keys.DOWN)
        while list(game.story.evidence)[game.evidence_index] != evidence:
            self.action("Next evidence")
        game.click(game.interface.verdict_boxes[verdict].center)
        self.action("Check")
        self.assertIn(index, game.solved)

    def test_both_modes_continue_from_legacy_into_saved_chapter_six(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty):
                self.play(difficulty)

    def play(self, difficulty):
        state = legacy_checkpoint()
        self.normal.write(state)
        SaveSlot(self.normal.path.with_suffix(".guidance.json")).write({"difficulty": difficulty.value})
        game = self.load(self.normal)
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertEqual(game.difficulty, difficulty)
        if difficulty == Difficulty.STORY:
            self.action("Continue")
        else:
            self.press(keys.ESCAPE, keys.M)
        self.assertEqual(game.mode, Mode.REVELATION_TITLE)
        for _ in range(46):
            game.update(0.05, self.keyboard)
        self.assertEqual(game.area, "loop317")
        self.assertEqual(self.normal.read()["chapter"], 5)
        self.read()
        self.assertEqual(required_stop(game), "replay_trace")
        self.use("loop_exit")
        self.assertIn("Check the rack speaker", game.notice)
        self.use("replay_trace")
        self.read()
        self.use("loop_exit")
        self.assertEqual(game.area, "campus_glitch")
        with patch.object(game.interface, "navigation") as nav:
            game.draw(self.screen)
            _, _, signs, target, route = nav.call_args.args
            self.assertIn("COURTYARD CLOCK", [item["sign"] for item in signs])
            self.assertEqual(bool(target), difficulty == Difficulty.STORY)
            self.assertEqual(bool(route), difficulty == Difficulty.STORY)
        self.press(keys.H)
        self.assertIn("clock", " ".join(game.hints).lower())
        self.assertNotRegex(" ".join(game.hints), r"RS-01[67]|simulat")
        self.press(keys.ESCAPE)
        self.use("loop_lab")
        self.assertIn("clock", game.notice)
        self.use("clock_trace")
        self.read()
        self.use("loop_entry")
        self.assertEqual(game.area, "loop317")
        self.use("loop_exit")
        self.use("loop_lab")
        self.assertEqual(game.area, "lab_glitch")
        self.use("sender_cache")
        self.assertIsNone(game.story.dialogue)
        self.assertIn("both narrator claims", game.notice)
        self.press(keys.TAB)
        claims = sorted(game.story.fifth_claims)
        self.verify_claim(claims[0], "replay_trace", 1)
        self.verify_claim(claims[1], "clock_trace", 1)
        self.action("Continue")
        self.use("loop_campus")
        self.assertEqual(required_stop(game), "loop_lab")
        self.use("loop_lab")
        self.use("live_binding")
        self.assertIn("preserved message cache", game.notice)
        self.use("sender_cache")
        self.read()
        self.assertIn("RS-016", game.story.evidence["sender_cache"][0])
        game = self.load(self.normal)
        self.assertEqual(required_stop(game), "live_binding")
        self.use("live_binding")
        self.action("Check")
        self.assertIn("Choose a symbol", game.feedback)
        if difficulty == Difficulty.STORY:
            game.click(game.comparison.box(1).center)
        else:
            self.press(keys.RIGHT, keys.SPACE)
        self.action("Check")
        self.assertEqual(game.comparison.selected, 1)
        self.assertIn("RS-017", game.story.evidence["live_binding"][1])
        game.draw(self.screen)
        self.action("Continue")
        self.use("fifth_log")
        self.assertIn("Truth Board", game.notice)
        self.press(keys.TAB)
        self.verify_claim(claims[2], "live_binding", 0)
        self.action("Continue")
        self.use("fifth_log")
        self.read()
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertTrue(game.checkpoint_saved)
        self.assertTrue(all(done for _, done in chapter_tasks(game)[1]))
        self.assertEqual(self.normal.read()["chapter"], 5)
        game = self.load(self.normal)
        self.action("Continue")
        self.press(keys.RETURN)
        self.assertEqual(game.area, "control")
        self.assertEqual(self.normal.read()["chapter"], 6)
        self.read()
        self.use("final_reconstruction")
        self.assertIn("north console", game.notice)
        self.use("original_record")
        self.read()
        self.assertIn("emotional and personal incentives", game.story.evidence["original_record"][1])
        self.use("final_reconstruction")
        self.assertEqual(game.mode, Mode.COMPARISON)
        self.press(pg.K_1, keys.RETURN)
        self.assertIn("isn't supported", game.feedback)
        self.action("Explain")
        self.assertIn("accepted account", game.feedback)
        self.action("Hint")
        self.assertEqual(len(game.hints), 3 if difficulty == Difficulty.STORY else 2)
        while game.puzzle_actions.get("Next hint") or game.puzzle_actions.get("More help"):
            self.press(keys.H)
        self.action("Show answer")
        self.assertTrue(game.hint_confirmation)
        self.assertFalse(game.hint_extra)
        self.action("Reveal answer")
        self.assertIn("choose 2", game.hint_extra)
        self.press(keys.ESCAPE, keys.ESCAPE)
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.use("final_reconstruction")
        self.assertEqual(game.comparison.selected[0], 0)
        for index, choice in enumerate((1, 2, 0, 2, 1)):
            self.assertEqual(game.comparison.page, index)
            if difficulty == Difficulty.STORY:
                game.click(game.comparison.box(choice).center)
            else:
                self.press(pg.K_1 + choice)
            game.draw(self.screen)
            if index < 4:
                self.action("Later") if difficulty == Difficulty.STORY else self.press(keys.RIGHT)
        self.action("Check")
        self.assertIn("Reconstruction complete", game.feedback)
        self.press(keys.RETURN)
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertTrue(game.checkpoint_saved)
        self.assertFalse(game.puzzle_actions["Continue"])
        self.assertTrue(all(done for _, done in chapter_tasks(game)[1]))
        self.press(keys.RETURN, keys.ESCAPE, keys.M)
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        game = self.load(self.normal)
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertTrue(set(state["evidence"]) <= game.story.evidence.keys())
        self.assertEqual(game.solved, set(state["solved"]) | set(claims))

    def test_nine_presets_restore_in_independent_slots(self):
        self.normal.write(legacy_checkpoint())
        original = self.normal.path.read_bytes()
        for scene, (_, area, position, _, _) in PREVIEWS.items():
            with self.subTest(scene=scene):
                slot = prepare(scene, self.root)
                game = self.load(slot)
                self.assertEqual(game.area, area)
                self.assertEqual(game.world.position, position)
                self.assertEqual(slot.path.parent, self.root / ".dev")
                if game.story.dialogue:
                    self.read()
                if game.mode == Mode.CHAPTER_COMPLETE:
                    self.press(keys.ESCAPE)
                self.press(keys.F5)
                self.assertEqual(self.normal.path.read_bytes(), original)
                self.assertFalse(self.normal.path.with_suffix(".guidance.json").exists())

    def test_rejects_out_of_sequence_records_and_missing_dependencies(self):
        complete = prepare("phase6-complete", self.root).read()
        game = Game(self.normal.path)
        required = {item for step in game.sixth_content["reconstruction"] for item in step["records"]}
        self.assertEqual(len(required), 10)
        for item in required | {"fifth_log"}:
            with self.subTest(item=item):
                state = {**complete, "evidence": [entry for entry in complete["evidence"] if entry != item]}
                with self.assertRaises(SaveError):
                    game.restore(state)
        for state in ({**complete, "solved": complete["solved"][:-1]},
                      {**complete, "area": "lab_glitch"},
                      {**complete, "chapter": 7}):
            with self.assertRaises(SaveError):
                game.restore(state)

    def test_final_checkpoint_failure_can_be_retried(self):
        slot = prepare("chapter6-reconstruction", self.root)
        game = self.load(slot)
        self.use("final_reconstruction")
        self.action("Check")
        self.assertIn("Choose a conclusion", game.feedback)
        for choice in (1, 2, 0, 2, 1):
            self.press(pg.K_1 + choice, keys.RIGHT)
        with patch.object(game.slot, "write", side_effect=OSError):
            self.action("Check")
        self.assertNotIn("final_reconstruction", slot.read()["evidence"])
        self.press(keys.ESCAPE)
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertFalse(game.checkpoint_saved)
        self.press(keys.ESCAPE, keys.F5, keys.M)
        self.assertTrue(game.checkpoint_saved)
        self.assertEqual(self.load(slot).mode, Mode.CHAPTER_COMPLETE)

    def test_drop_in_recording_and_backdrop_do_not_change_route_geometry(self):
        images = self.root / "images"
        images.mkdir()
        for name, size in (("control_backdrop", (640, 360)), ("original_rs_recording", (112, 34))):
            image = pg.Surface(size)
            image.fill("#7b6773")
            pg.image.save(image, images / f"{name}.png")
        original = Game(self.normal.path).room("control")
        with patch("game.art.ROOT", self.root):
            replaced = Game(self.normal.path).room("control")
        self.assertEqual(replaced.shell.get_at((0, 0)), pg.Color("#7b6773"))
        self.assertEqual(replaced.recording.get_at((0, 0)), pg.Color("#7b6773"))
        self.assertEqual(replaced.furniture, original.furniture)
        self.assertEqual(replaced.room["objects"], original.room["objects"])
