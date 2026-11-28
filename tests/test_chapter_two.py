import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg
from pgzero.constants import keys
from pgzero.loaders import set_root

from game.comparison import PhoneComparison, PhotoComparison
from game.fonts import load_font
from game.guidance import Difficulty
from game.navigation import chapter_tasks, required_stop
from game.saves import SaveSlot
from game.session import Game, Mode
from game.story import ROOT


class ChapterTwoTest(unittest.TestCase):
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
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "progress.json"
        self.slot = SaveSlot(self.path)
        self.screen = pg.display.get_surface()

    def legacy_save(self):
        self.slot.write({
            "area": "lab", "position": [476, 228], "complete": True,
            "evidence": ["saizo_text", "notes", "portrait", "unknown_text", "voss_message",
                         "security_audit", "transcript", "shift_sheet", "reconstruction"],
            "solved": [0, 3, 4, 5, 6], "explored": ["saizo_campus"],
        })

    def load(self):
        pg.mixer.stop()
        self.game = Game(self.path)
        self.game.draw(self.screen)
        self.game.click(self.game.buttons[2].center)
        return self.game

    def walk(self, x, y):
        keyboard = SimpleNamespace(a=False, d=False, w=False, s=False,
                                   left=False, right=False, up=False, down=False)
        for axis, target, plus, minus in (("x", x, "d", "a"), ("y", y, "s", "w")):
            for _ in range(460):
                delta = target - getattr(self.game.world.position, axis)
                if abs(delta) < 2:
                    break
                movement = plus if delta > 0 else minus
                setattr(keyboard, movement, True)
                self.game.update(1 / 60, keyboard)
                setattr(keyboard, movement, False)
            else:
                self.fail(f"Blocked heading toward {(x, y)} from {self.game.world.position}")

    def use(self, target):
        nearby = self.game.nearby()
        self.assertIsNotNone(nearby)
        self.assertEqual(nearby["id"], target)
        self.game.key_down(keys.E)

    def read(self):
        self.assertIsNotNone(self.game.story.dialogue)
        for _ in range(12):
            if not self.game.story.dialogue:
                return
            self.game.draw(self.screen)
            self.game.key_down(keys.RETURN)
        self.fail("Dialogue did not close")

    def action(self, action):
        self.game.click(self.game.interface.action_boxes[action].center)

    def check_claim(self, index, evidence, verdict):
        game = self.game
        for _ in range(len(game.story.claims)):
            if game.claim_index == index:
                break
            game.key_down(keys.DOWN)
        for _ in game.story.evidence:
            if list(game.story.evidence)[game.evidence_index] == evidence:
                break
            self.action("Next evidence")
        game.click(game.interface.verdict_boxes[verdict].center)
        self.action("Check")

    def test_full_chapter_two_in_both_difficulties(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty):
                self.playthrough(difficulty)

    def playthrough(self, difficulty):
        self.legacy_save()
        SaveSlot(self.path.with_suffix(".guidance.json")).write({"difficulty": difficulty.value})
        legacy = self.slot.read()
        game = self.load()
        self.assertFalse(game.in_chapter_two)
        self.assertTrue(game.story.complete)
        self.assertEqual(game.solved, set(legacy["solved"]))
        self.assertEqual(list(game.story.evidence), legacy["evidence"])
        if difficulty == Difficulty.STORY:
            self.use("casefile")
            self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
            self.action("Continue")
        else:
            game.key_down(keys.M)
        self.assertEqual(game.mode, Mode.CHAPTER_TWO_TITLE)
        for _ in range(42):
            game.update(0.05, None)
        self.assertTrue(game.in_chapter_two)
        self.read()
        self.assertIn("Meet Saizo", game.objective)
        self.assertEqual(self.slot.read()["chapter"], 2)
        self.walk(319, 228)
        self.walk(319, 322)
        self.use("campus_door")
        self.assertNotIn("mira_private", game.marked_objects())
        self.assertFalse(any(item["evidence"] == "archive_provenance" for item in game.story.claims))
        self.walk(320, 296)
        self.walk(192, 296)
        self.use("saizo_campus")
        self.read()
        self.assertIsInstance(game.comparison, PhoneComparison)
        game.draw(self.screen)
        self.assertFalse(game.puzzle_actions["Continue"])
        self.action("Check")
        self.assertTrue(game.puzzle_actions["Explain"])
        self.action("Explain")
        self.assertIn("same sender", game.feedback)
        game.key_down(keys.H)
        self.assertEqual(len(game.hints), 3 if difficulty == Difficulty.STORY else 2)
        game.draw(self.screen)
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.mode, Mode.COMPARISON)
        self.action("Close")
        self.assertIn("Compare", game.objective)
        self.use("saizo_campus")
        for key in (keys.DOWN, keys.SPACE, keys.RIGHT, keys.SPACE, pg.K_1, keys.RETURN):
            game.key_down(key)
        self.assertNotIn("phone_comparison", game.story.evidence)
        game.key_down(keys.Q)
        self.assertEqual(game.story.dialogue, "saizo_question")
        self.read()
        self.assertEqual(game.mode, Mode.COMPARISON)
        self.assertEqual(game.comparison.selected, [1, 1])
        game.key_down(keys.H)
        self.assertIn("establish", game.hints[0])
        self.action("Close")
        game.click(game.comparison.answer_box(1).center)
        self.action("Check")
        self.assertIn("phone_comparison", game.story.evidence)
        self.action("Continue")

        game = self.load()
        self.assertEqual(game.difficulty, difficulty)
        self.assertIn("Mira", game.objective)
        self.assertEqual("mira_private" in game.marked_objects(), difficulty == Difficulty.STORY)
        self.walk(192, 296)
        self.walk(550, 253)
        self.use("mira_private")
        self.read()
        self.assertIsInstance(game.comparison, PhotoComparison)
        game.draw(self.screen)
        for index, (_, (x, y, w, h), _, _) in enumerate(game.comparison.regions):
            box = (x * 2, y * 2, w * 2, h * 2)
            first, second = (pg.image.tobytes(image.subsurface(box), "RGB") for image in game.photo_images)
            self.assertEqual(first != second, index in game.comparison.mismatches)
        game.key_down(keys.SPACE)
        game.click(game.comparison.region_box(1, 3).center)
        self.action("Check")
        self.assertFalse(game.comparison.done)
        self.assertTrue(game.puzzle_actions["Explain"])
        game.key_down(keys.H)
        self.assertIn("fixtures", game.hints[0])
        while game.puzzle_actions.get("Next hint"):
            game.key_down(keys.H)
        if difficulty == Difficulty.DETECTIVE:
            self.assertTrue(game.puzzle_actions["More help"])
            game.key_down(keys.H)
        self.assertTrue(game.puzzle_actions["Show answer"])
        self.assertFalse(game.hint_extra)
        self.action("Show answer")
        self.assertTrue(game.hint_confirmation)
        self.assertFalse(game.hint_extra)
        game.key_down(keys.H)
        self.assertFalse(game.hint_extra)
        game.key_down(keys.RETURN)
        self.assertIn("Room plaque", game.hint_extra)
        self.assertNotIn("photo_findings", game.story.evidence)
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.comparison.selected, {0, 3})
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.use("mira_private")
        for index in (0, 1, 2):
            game.click(game.comparison.region_box(index % 2, index).center)
        self.action("Check")
        self.assertIn("photo_findings", game.story.evidence)
        self.assertTrue(game.puzzle_actions["Continue"])
        game.draw(self.screen)
        game.key_down(keys.RETURN)
        self.assertIn("archive", game.objective)
        self.walk(320, 253)
        self.walk(320, 149)
        self.use("lab_door")
        self.walk(321, 163)
        self.use("bench")
        self.read()
        self.assertIn("archive_provenance", game.story.evidence)
        game.key_down(keys.J)
        game.draw(self.screen)
        game.key_down(keys.ESCAPE)
        game.key_down(keys.TAB)
        narrator = game.story.narrator_claim
        self.check_claim(narrator, "archive_provenance", 0)
        self.assertEqual(game.mode, Mode.BOARD)
        self.assertNotIn(narrator, game.solved)
        self.check_claim(narrator, "archive_provenance", 2)
        self.assertEqual(game.mode, Mode.CORRECTION)
        self.assertFalse(self.slot.read()["corrected"])
        game = self.load()
        self.assertEqual(game.mode, Mode.CORRECTION)
        for _ in range(31):
            game.update(0.05, None)
        game.draw(self.screen)
        for _ in range(35):
            game.update(0.05, None)
        self.assertTrue(game.story.corrected)
        self.assertIn("Previous explanation withdrawn", game.feedback)
        self.assertFalse(game.puzzle_actions["Continue"])
        for index, (evidence, verdict) in zip(sorted(game.story.second_claims), (
            ("phone_comparison", 1), ("saizo_account", 2), ("photo_findings", 1),
        )):
            self.check_claim(index, evidence, verdict)
            self.assertIn(index, game.solved)
        self.assertTrue(game.puzzle_actions["Continue"])
        self.action("Continue")
        self.read()
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        game.draw(self.screen)
        self.action("Close")
        self.assertIn("Return to the apartment", game.objective)

        game = self.load()
        self.assertTrue(game.story.second_complete)
        self.assertTrue(game.story.corrected)
        self.assertEqual(game.area, "lab")
        self.assertEqual(game.difficulty, difficulty)
        self.assertEqual(game.solved, set(legacy["solved"]) | game.story.second_claims)
        self.assertEqual(len(game.story.evidence), 14)
        self.assertIn("Return to the apartment", game.objective)
        self.assertEqual(required_stop(game), "campus_door")
        self.walk(319, 163)
        self.walk(319, 322)
        self.use("campus_door")
        self.assertEqual(required_stop(game), "home_gate")
        self.assertIn("south", game.objective)
        game.click(game.interface.objectives_box.center)
        self.assertEqual(game.mode, Mode.OBJECTIVES)
        game.draw(self.screen)
        if difficulty == Difficulty.STORY:
            self.assertTrue(game.route_visible)
            game.key_down(keys.G)
            self.assertFalse(game.route_visible)
            game.key_down(keys.G)
        game.key_down(keys.ESCAPE)
        gate = next(item for item in game.world.room["objects"] if item["id"] == "home_gate")
        path = game.routes.path(game.world, gate["point"], limit=80)
        self.assertTrue(path)
        self.assertLessEqual(pg.Vector2(path[-1]).distance_to(gate["point"]), 18)
        game.draw(self.screen)
        self.walk(320, 270)
        self.walk(320, 319)
        self.use("home_gate")
        self.assertEqual(game.area, "home")
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertTrue(game.checkpoint_saved)
        self.assertFalse(game.puzzle_actions["Continue"])
        self.assertTrue(all(done for _, done in chapter_tasks(game)[1]))
        game.draw(self.screen)
        self.action("Close")
        self.assertIn("You are home", game.objective)
        game = self.load()
        self.assertEqual(game.area, "home")
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertEqual(len(game.story.evidence), 14)

    def test_impossible_chapter_two_checkpoints_are_rejected(self):
        self.legacy_save()
        state = self.slot.read()
        state.update(chapter=2, corrected=True)
        self.slot.write(state)
        game = self.load()
        self.assertEqual(game.mode, Mode.MENU)
        self.assertIn("Chapter II progression", game.menu_notice)
        state["corrected"] = False
        state["evidence"].append("photo_findings")
        self.slot.write(state)
        game = self.load()
        self.assertEqual(game.mode, Mode.MENU)
        self.assertIn("Chapter II progression", game.menu_notice)

    def test_optional_tutorial_tracks_actions_and_continue(self):
        game = self.game = Game(self.path)
        game.new_game()
        self.read()
        game.click(game.interface.tutorial_box.center)
        self.assertEqual(game.mode, Mode.TUTORIAL)
        self.action("Skip tutorial")
        self.assertIsNone(game.tutorial_step)
        game.key_down(keys.T)
        self.action("Start tutorial")
        self.assertIn("Walk", game.tutorial_step)
        self.walk(245, 257)
        self.assertIn("Saizo", game.tutorial_step)
        self.use("phone")
        self.read()
        self.walk(274, 156)
        self.walk(194, 151)
        self.use("laptop")
        self.read()
        self.assertIn("Press J", game.tutorial_step)
        game.key_down(keys.J)
        game.click(game.interface.journal_tasks.center)
        self.assertEqual(game.mode, Mode.OBJECTIVES)
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.mode, Mode.JOURNAL)
        game.key_down(keys.H)
        game.key_down(keys.ESCAPE)
        game.key_down(keys.ESCAPE)
        self.assertIn("Truth Board", game.tutorial_step)
        self.walk(128, 151)
        self.use("photo")
        self.read()
        self.walk(268, 156)
        self.walk(268, 253)
        self.walk(243, 253)
        self.use("phone")
        self.read()
        game.key_down(keys.TAB)
        self.assertIn("F5", game.tutorial_step)
        game.key_down(keys.ESCAPE)
        game.key_down(keys.F5)
        self.assertIn("Continue", game.tutorial_step)
        game = self.load()
        self.assertEqual(game.tutorial_step, "Tutorial complete.")
        self.assertTrue(game.story.complete)
