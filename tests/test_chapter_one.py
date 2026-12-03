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

from game.guidance import Difficulty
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

    def set_difficulty(self, difficulty):
        if self.game.mode != Mode.MENU:
            self.game.key_down(keys.ESCAPE)
        self.game.click(self.game.buttons[3].center)
        self.assertEqual(self.game.mode, Mode.DIFFICULTY)
        self.game.draw(self.screen)
        self.game.click(self.game.buttons[list(Difficulty).index(difficulty)].center)
        self.game.click(self.game.buttons[2].center)
        if self.game.mode == Mode.PAUSE:
            self.game.key_down(keys.ESCAPE)
        self.assertEqual(self.game.difficulty, difficulty)

    def click_action(self, action):
        self.game.click(self.game.interface.action_boxes[action].center)

    def enter_campus(self, read_summons=True):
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
        if read_summons:
            self.talk()

    def test_playthrough_and_completed_checkpoint(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty.value):
                self.game = Game(self.path)
                self.set_difficulty(difficulty)
                self.playthrough(difficulty)

    def playthrough(self, difficulty):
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
        self.assertEqual(game.difficulty, difficulty)
        self.assertTrue(all(game.puzzle_actions[action] for action in ("Check", "Explain", "Hint", "Close")))
        self.click_action("Explain")
        self.assertIn("earlier", game.feedback)
        first_layout = list(game.timeline_cards)
        game.key_down(keys.H)
        self.assertIn("earliest", game.hints[0])
        self.click_action("Close")
        self.assertEqual(game.mode, Mode.TIMELINE)
        self.assertEqual(first_layout, game.timeline_cards)
        self.click_action("Continue")
        self.assertEqual(game.mode, Mode.TIMELINE)
        game.draw(self.screen)
        game.key_down(keys.RETURN)
        self.assertNotIn("reconstruction", game.story.evidence)
        for key in (keys.RIGHT, keys.DOWN, keys.DOWN, keys.LEFT, keys.LEFT, keys.RETURN):
            game.key_down(key)
        self.assertIn("reconstruction", game.story.evidence)
        self.assertTrue(game.puzzle_actions["Continue"])
        self.click_action("Continue")
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.assertIn("0/4", game.objective)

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
        self.assertTrue(game.puzzle_actions["Explain"])
        short_feedback = game.feedback
        self.click_action("Explain")
        self.assertNotEqual(game.feedback, short_feedback)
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
            if claim == min(game.story.chapter_claims):
                game.key_down(pg.K_2)
                self.click_action("Check")
                self.assertNotIn(claim, game.solved)
                game.key_down(keys.X)
                self.assertIn("conflicting observation", game.feedback)
            game.key_down(verdict)
            game.key_down(keys.RETURN)
            self.assertIn(claim, game.solved)
            game.draw(self.screen)
            game.key_down(keys.DOWN)
        self.assertTrue(game.puzzle_actions["Continue"])
        self.click_action("Continue")
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.assertIn("incident file", game.objective)
        self.walk(476, 215)
        self.walk(476, 228)
        self.use("casefile")
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        game.draw(self.screen)

        self.resume_from_menu()
        game = self.game
        self.assertEqual(game.area, "lab")
        self.assertTrue(game.story.complete)
        self.assertEqual(game.difficulty, difficulty)
        self.assertEqual(game.solved, game.story.chapter_claims)
        self.assertEqual(len(game.story.evidence), 9)
        self.walk(319, 228)
        self.walk(319, 322)
        self.use("campus_door")
        self.assertEqual(game.area, "campus")
        self.assertNotIn("saizo_campus", game.marked_objects())
        self.use("lab_door")
        self.assertEqual(game.area, "lab")

    def test_progressive_hints_and_mid_campaign_switch(self):
        game = self.game
        game.new_game()
        game.key_down(keys.H)
        self.assertIn("current exchange", game.hints[0])
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.story.line, 0)
        self.talk()
        self.assertIn("phone", game.marked_objects())
        game.key_down(keys.J)
        game.key_down(keys.H)
        self.assertIn("Saizo", game.hints[0])
        self.click_action("Next hint")
        self.assertIn("coffee table", game.hints[game.hint_index])
        game.key_down(keys.H)
        self.assertIn("press E", game.hints[game.hint_index])
        self.assertFalse(game.puzzle_actions["Next hint"])
        game.draw(self.screen)
        self.click_action("Close")
        self.assertEqual(game.mode, Mode.JOURNAL)
        game.key_down(keys.J)

        self.walk(245, 257)
        self.read("phone")
        position = game.world.position.copy()
        self.assertNotIn("phone", game.marked_objects())
        self.assertIn("laptop", game.guide.detail)
        self.set_difficulty(Difficulty.DETECTIVE)
        self.assertEqual(game.world.position, position)
        self.assertIn("saizo_text", game.story.evidence)
        self.assertEqual(game.marked_objects(), ())
        game.key_down(keys.H)
        self.assertIn("desk", game.hints[0])
        self.assertEqual(len(game.hints), 2)
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.nearby()["id"], "phone")
        self.set_difficulty(Difficulty.STORY)
        self.assertIn("laptop", game.marked_objects())

    def test_lab_guidance_tracks_missing_records_and_board_context(self):
        self.enter_campus()
        game = self.game
        self.walk(320, 149)
        self.use("lab_door")
        self.assertIn("0/3", game.objective)
        self.assertNotIn("timeline", game.marked_objects())
        game.key_down(keys.TAB)
        claim_before = game.claim_index
        game.key_down(keys.H)
        self.assertIn("more evidence", game.hints[0])
        self.assertFalse(game.hint_solution)
        self.assertNotIn("03:17", " ".join(game.hints))
        self.click_action("Close")
        self.assertEqual(game.mode, Mode.BOARD)
        self.assertEqual(game.claim_index, claim_before)
        self.click_action("Close")
        self.walk(318, 202)
        self.walk(145, 161)
        self.read("terminal")
        self.assertIn("1/3", game.objective)
        self.assertIn("Mira", game.guide.detail)
        self.assertNotIn("security audit", game.guide.detail)
        self.assertNotIn("terminal", game.marked_objects())
        game.key_down(keys.TAB)
        game.key_down(keys.H)
        self.assertIn("VERITAS security audit", game.hints[2])
        self.click_action("Close")
        self.click_action("Close")
        self.set_difficulty(Difficulty.DETECTIVE)
        self.resume_from_menu()
        self.assertEqual(self.game.difficulty, Difficulty.DETECTIVE)
        self.assertIn("security_audit", self.game.story.evidence)
        self.assertIn("1/3", self.game.objective)

    def test_confession_claim_guides_player_to_missing_transcript(self):
        self.enter_campus()
        game = self.game
        self.walk(320, 149)
        self.use("lab_door")
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty.value):
                self.set_difficulty(difficulty)
                game.key_down(keys.TAB)
                claim_index = next(index for index, claim in enumerate(game.story.claims)
                                   if claim["evidence"] == "transcript")
                for _ in range((claim_index - game.claim_index) % len(game.story.claims)):
                    game.key_down(keys.DOWN)
                evidence_index = list(game.story.evidence).index("unknown_text")
                for _ in range((evidence_index - game.evidence_index) % len(game.story.evidence)):
                    game.key_down(keys.RIGHT)
                game.key_down(pg.K_1)
                with patch.object(game.interface, "text", wraps=game.interface.text) as render_text:
                    game.draw(self.screen)
                    self.assertTrue(any("MISSING" == call.args[1] for call in render_text.call_args_list))
                    self.assertEqual(any("Get the transcript from Dr. Voss" in call.args[1]
                                         for call in render_text.call_args_list), difficulty == Difficulty.STORY)
                self.click_action("Check")
                self.assertEqual("Dr. Voss" in game.feedback, difficulty == Difficulty.STORY)
                self.click_action("Explain")
                if difficulty == Difficulty.STORY:
                    self.assertIn("central aisle", game.feedback)
                else:
                    game.key_down(keys.H)
                    self.assertNotIn("Dr. Voss", " ".join(game.hints))
                    self.click_action("Next hint")
                    self.click_action("More help")
                    self.assertIn("Dr. Voss", game.hints[game.hint_index])
                    self.assertFalse(game.hint_solution)
                    game.key_down(keys.ESCAPE)
                self.assertNotIn(claim_index, game.solved)
                self.assertFalse(game.puzzle_actions["Continue"])
                game.key_down(keys.ESCAPE)
                self.assertEqual(game.mode, Mode.APARTMENT)
        self.walk(318, 203)
        self.walk(396, 203)
        self.read("voss")
        self.set_difficulty(Difficulty.STORY)
        game.key_down(keys.TAB)
        self.assertEqual(game.claim_index, claim_index)
        self.assertFalse(game.current_claim_next_step())
        game.key_down(pg.K_1)
        self.click_action("Find evidence [R]")
        self.assertEqual(list(game.story.evidence)[game.evidence_index], "transcript")
        self.assertEqual(game.verdict, "Verified")
        self.assertNotIn(claim_index, game.solved)
        game.key_down(pg.K_2)
        game.key_down(keys.RETURN)
        self.assertIn(claim_index, game.solved)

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
        state.pop("explored")
        state["position"] = [float("inf"), -100]
        self.path.write_text(json.dumps(state), encoding="utf-8")
        self.resume_from_menu()
        self.assertEqual(list(self.game.world.position), self.game.world.room["start"])

    def test_closing_and_returning_to_menu_resume_position_and_evidence(self):
        self.enter_campus(read_summons=False)
        self.assertTrue(self.game.save_on_exit())
        self.resume_from_menu()
        self.assertEqual(self.game.story.dialogue, "summons")
        self.talk()
        self.walk(320, 149)
        self.use("lab_door")
        self.walk(318, 202)
        self.walk(145, 161)
        self.use("terminal")
        self.game.key_down(keys.RETURN)
        before_close = self.game.world.position.copy()
        line = self.game.story.line
        self.assertTrue(self.game.save_on_exit())
        self.resume_from_menu()
        self.assertEqual(self.game.world.position, before_close)
        self.assertEqual(self.game.story.dialogue, "terminal")
        self.assertEqual(self.game.story.line, line)
        self.talk()
        self.walk(160, 162)
        before_menu = self.game.world.position.copy()
        self.game.key_down(keys.ESCAPE)
        self.game.click(self.game.buttons[1].center)
        self.assertEqual(self.game.mode, Mode.MENU)
        self.game.key_down(keys.RETURN)
        self.assertEqual(self.game.world.position, before_menu)
        self.assertIn("security_audit", self.game.story.evidence)

    def test_failed_atomic_replace_preserves_previous_checkpoint(self):
        self.game.new_game()
        self.talk()
        slot = SaveSlot(self.path)
        slot.write({"area": "apartment"})
        with patch("game.saves.os.replace", side_effect=PermissionError):
            self.game.key_down(keys.F5)
        self.assertIn("Could not write", self.game.notice)
        self.assertEqual(slot.read(), {"version": 1, "area": "apartment"})
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])


if __name__ == "__main__":
    unittest.main()
