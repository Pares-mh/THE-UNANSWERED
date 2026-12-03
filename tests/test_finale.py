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

from game.apartment import PLAYER_SPEED
from game.finale import ENDING_IDS, OFFER, ending_row
from game.fonts import load_font
from game.guidance import Difficulty
from game.navigation import required_stop
from game.room317 import CircuitPuzzle
from game.saves import SaveError, SaveSlot
from game.session import Game, Mode
from game.story import ROOT
from tools import finale_play, revelation_play


class FinaleTest(unittest.TestCase):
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
        self.path = self.root / ".saves" / "progress.json"
        self.slot = SaveSlot(self.path)
        self.screen = pg.display.get_surface()
        self.keyboard = SimpleNamespace(**dict.fromkeys(("a", "d", "w", "s", "left", "right", "up", "down"), False))

    def start(self, path=None):
        pg.mixer.stop()
        self.game = Game(path or self.path)
        return self.game

    def press(self, *commands):
        for key in commands:
            self.game.draw(self.screen)
            self.game.key_down(key)

    def action(self, name):
        self.assertTrue(self.game.puzzle_actions[name], getattr(self.game, "feedback", ""))
        self.game.draw(self.screen)
        self.game.click(self.game.interface.action_boxes[name].center)

    def read(self):
        self.assertIsNotNone(self.game.story.dialogue)
        while self.game.story.dialogue:
            self.press(keys.RETURN)

    def use(self, item_id):
        game = self.game
        self.assertEqual(game.mode, Mode.APARTMENT)
        candidates = [*game.world.room["objects"], game.EXIT]
        if item_id == "perfect_lula":
            item = {"point": game.world.cat_position.copy()}
            game.world.cat_wait = 60
        else:
            item = next(item for item in candidates if item["id"] == item_id)
        path = game.routes.path(game.world, item["point"], limit=180)
        self.assertTrue(path, f"No walking route to {item_id}")
        for point in path:
            for axis, target, plus, minus in (("x", point[0], "d", "a"), ("y", point[1], "s", "w")):
                for _ in range(18):
                    gap = target - getattr(game.world.position, axis)
                    if abs(gap) <= 0.05:
                        break
                    key = plus if gap > 0 else minus
                    setattr(self.keyboard, key, True)
                    game.update(min(1 / 90, abs(gap) / PLAYER_SPEED), self.keyboard)
                    setattr(self.keyboard, key, False)
                else:
                    self.fail(f"Couldn't reach {point} toward {item_id} from {game.world.position}")
        nearby = game.nearby()
        self.assertIsNotNone(nearby, item_id)
        self.assertEqual(nearby["id"], item_id)
        self.press(keys.E)

    def talk(self, target):
        self.use(target)
        self.read()

    def solve(self, claims):
        game = self.game
        self.press(keys.TAB)
        for index in sorted(claims):
            claim = game.story.claims[index]
            for _ in range(len(game.story.claims)):
                if game.claim_index == index:
                    break
                self.press(keys.DOWN)
            if game.difficulty == Difficulty.STORY:
                self.assertTrue(game.puzzle_actions.get("Find evidence [R]"))
                self.press(keys.R)
            else:
                initial = game.evidence_index
                self.assertNotIn("Find evidence [R]", game.puzzle_actions)
                self.press(keys.R)
                self.assertEqual(game.evidence_index, initial)
                for _ in game.story.evidence:
                    if list(game.story.evidence)[game.evidence_index] == claim["evidence"]:
                        break
                    self.press(keys.RIGHT)
            self.assertEqual(list(game.story.evidence)[game.evidence_index], claim["evidence"])
            self.press(pg.K_1 + game.VERDICTS.index(claim["verdict"]), keys.RETURN)
            if game.mode == Mode.CORRECTION:
                self.press(keys.RETURN)
            self.assertIn(index, game.solved)
        self.press(keys.ESCAPE)

    def finish_puzzle(self):
        self.action("Check")
        self.action("Continue")

    def play_to_chapter_vii(self):
        game = self.game
        game.click(game.buttons[0].center)
        self.read()
        for item in ("phone", "laptop", "photo", "phone"):
            self.talk(item)
        self.use("morning")
        self.press(keys.RETURN)
        self.read()
        self.use("lab_door")
        for item in ("terminal", "voss", "mira"):
            self.talk(item)
        self.use("timeline")
        self.press(keys.RIGHT, keys.DOWN, keys.DOWN, keys.LEFT, keys.LEFT)
        self.finish_puzzle()
        self.solve(game.story.chapter_claims)
        self.use("casefile")
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.use("campus_door")
        self.talk("saizo_campus")
        for column in range(2):
            game.click(game.comparison.card(column, game.comparison.mismatch).center)
        self.press(pg.K_2)
        self.finish_puzzle()
        self.talk("mira_private")
        for index in (0, 1, 2):
            game.click(game.comparison.region_box(0, index).center)
        self.finish_puzzle()
        self.use("lab_door")
        self.talk("bench")
        self.solve(game.story.second_claims)
        self.press(keys.M)
        self.read()
        self.action("Close")
        self.use("campus_door")
        self.use("home_gate")
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.talk("feed_lula")
        self.talk("echo_bowl")
        self.press(keys.RETURN)
        self.talk("echo_window")
        self.press(keys.RETURN)
        self.talk("memory_card")
        self.use("memory_reader")
        for row, source in enumerate((2, 0, 1)):
            game.click(game.comparison.box(row, source).center)
        self.finish_puzzle()
        self.solve(game.story.third_claims)
        self.talk("memory_message")
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.use("night_depart")
        self.talk("meet317")
        self.use("night_lab_door")
        self.talk("service_notice")
        self.use("iv_corridor")
        self.use("access317")
        self.press(pg.K_2, keys.DOWN, pg.K_2)
        self.finish_puzzle()
        self.use("door317")
        self.use("circuit317")
        for index, turn in enumerate(CircuitPuzzle.initial):
            for _ in range(-turn % 4):
                game.click(game.comparison.box(index).center)
        self.finish_puzzle()
        self.use("diagnostics")
        for index in (16, 17, 18):
            game.click(game.diagnostics.box(index).center)
        self.press(keys.ESCAPE)
        self.solve(game.story.fourth_claims)
        self.use("diagnostics")
        game.click(game.diagnostics.box(19).center)
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.talk("replay_trace")
        self.use("loop_exit")
        self.talk("clock_trace")
        self.solve(set(range(len(game.story.claims))) & game.story.fifth_claims)
        self.use("loop_lab")
        self.talk("sender_cache")
        self.use("live_binding")
        self.press(pg.K_2)
        self.finish_puzzle()
        self.solve(game.story.fifth_claims - game.solved)
        self.talk("fifth_log")
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.talk("original_record")
        self.use("final_reconstruction")
        for choice in (1, 2, 0, 2, 1):
            self.press(pg.K_1 + choice, keys.RIGHT)
        self.finish_puzzle()
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.action("Continue")
        self.press(keys.RETURN)
        self.read()
        self.assertEqual(required_stop(game), "offer")
        self.talk("offer")
        self.assertEqual(game.mode, Mode.DECISION)

    def test_new_game_through_credits_and_all_endings_from_reachable_checkpoint(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty.value):
                self.path = self.root / difficulty.name / "progress.json"
                self.slot = SaveSlot(self.path)
                SaveSlot(self.path.with_suffix(".guidance.json")).write({"difficulty": difficulty.value})
                self.check_campaign_and_endings(difficulty)

    def check_campaign_and_endings(self, difficulty):
        game = self.start()
        self.play_to_chapter_vii()
        self.assertEqual(game.difficulty, difficulty)
        evidence = list(game.story.evidence)
        campaign = self.path.read_bytes()
        for index, ending in enumerate(ENDING_IDS):
            with self.subTest(ending=ending):
                self.press(pg.K_1 + index, keys.RETURN)
                self.assertTrue(game.decision.confirming)
                self.assertNotIn(ending, game.ending_profile.unlocked)
                self.press(keys.ESCAPE, keys.RETURN)
                self.action("Submit choice")
                self.assertEqual(game.ending_id, ending)
                seen = []
                while not game.ending_complete:
                    seen.append(game.ending_scene)
                    game.update(0.05, self.keyboard)
                    game.draw(self.screen)
                    self.action("Continue")
                self.assertEqual(seen[-1], ("original", "loop", "verification", "notification")[index])
                self.assertEqual(self.path.read_bytes(), campaign)
                game.draw(self.screen)
                self.action("Continue")
                self.assertEqual(game.mode, Mode.CREDITS)
                if index == 0:
                    self.assertTrue(self.slot.read()["ending_seen"])
                    campaign = self.path.read_bytes()
                game.draw(self.screen)
                self.action("Endings")
                self.action("Decision checkpoint")
                self.assertEqual(game.mode, Mode.DECISION)
                self.assertEqual(evidence, list(game.story.evidence))
                self.assertEqual(self.path.read_bytes(), campaign)
        self.assertEqual(game.ending_profile.unlocked, set(ENDING_IDS))
        self.assertEqual(self.slot.read()["chapter"], 7)

    def test_legacy_checkpoint_and_navigation_in_both_difficulties(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty):
                self.slot.write(revelation_play.checkpoint("phase6-complete"))
                SaveSlot(self.path.with_suffix(".guidance.json")).write({"difficulty": difficulty.value})
                game = self.start()
                game.click(game.buttons[2].center)
                self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
                self.action("Continue")
                self.press(keys.RETURN)
                self.read()
                self.assertEqual(game.difficulty, difficulty)
                game.draw(self.screen)
                self.talk("perfect_phone")
                self.talk("perfect_saizo")
                self.talk("perfect_echo")
                self.talk("perfect_lula")
                self.talk("offer")
                self.press(keys.RIGHT, keys.H)
                self.assertEqual(len(game.hints), 3 if difficulty == Difficulty.STORY else 2)
                while game.puzzle_actions.get("Next hint") or game.puzzle_actions.get("More help"):
                    self.press(keys.H)
                self.action("Show answer")
                self.assertFalse(game.hint_extra)
                self.action("Reveal answer")
                self.assertIn("verified report", game.hint_extra)
                self.press(keys.ESCAPE, keys.RETURN, keys.RETURN)
                self.assertTrue(game.answered)
                self.action("Skip scene")
                self.action("Replay scene")
                self.assertEqual(game.ending_beat, 0)
                self.action("Skip scene")
                self.action("Continue")
                self.action("Close")

    def test_gallery_locks_replays_and_memories_persist_after_new_game(self):
        game = self.start()
        game.click(game.interface.menu_buttons[4].center)
        with patch.object(game.interface, "button", wraps=game.interface.button) as buttons:
            game.draw(self.screen)
        self.assertEqual(game.mode, Mode.MENU)
        self.assertFalse(any(call.args[2] in ("Endings", "Memories") for call in buttons.call_args_list))
        self.slot.write(finale_play.prepare("final-decision", self.root).read())
        self.assertTrue(game.load_game())
        self.press(keys.RETURN, keys.RETURN)
        self.press(keys.ESCAPE, keys.RETURN)
        game = self.start()
        self.assertTrue(game.answered)
        self.assertTrue(game.show_gallery)
        logo = game.interface.logos[0]
        if logo is None:
            with patch.object(game.interface, "text", wraps=game.interface.text) as text:
                game.draw(self.screen)
            self.assertTrue(any(call.args[1] == "UNANSWERED" for call in text.call_args_list))
        else:
            game.draw(self.screen)
            y = logo.get_bounding_rect().top
            x = next(x for x in range(logo.get_width()) if logo.get_at((x, y)).a == 255)
            self.assertEqual(self.screen.get_at((66 + x, 174 + y)), logo.get_at((x, y)))
        game.click(game.buttons[5].center)
        self.assertEqual(game.mode, Mode.MEMORIES)
        for index in range(4):
            self.assertEqual(game.memory_index, index)
            game.draw(self.screen)
            self.action("Later")
        self.assertIn("Echo", game.finale_art.memories)
        self.press(keys.ESCAPE)
        prior = self.path.read_bytes()
        game.click(game.buttons[0].center)
        self.assertEqual(game.mode, Mode.NEW_GAME_CONFIRM)
        game.draw(self.screen)
        self.press(keys.RETURN)
        self.assertEqual(game.mode, Mode.MENU)
        self.assertEqual(self.path.read_bytes(), prior)
        game.click(game.buttons[0].center)
        game.click(game.buttons[1].center)
        self.read()
        self.press(keys.F5, keys.ESCAPE)
        game.click(game.buttons[1].center)
        normal_campaign = self.path.read_bytes()
        game = self.start()
        self.assertFalse(game.show_gallery)
        self.assertEqual(game.ending_profile.unlocked, {"truth"})
        game.click(game.interface.menu_buttons[4].center)
        self.assertEqual(game.mode, Mode.MENU)
        self.slot.write(finale_play.prepare("final-decision", self.root).read())
        self.assertTrue(game.load_game())
        self.press(keys.RETURN, keys.RETURN, keys.ESCAPE, keys.RETURN)
        self.assertTrue(game.show_gallery)
        self.action("Endings")
        normal_campaign = self.path.read_bytes()
        game.click(ending_row(0).center)
        self.assertEqual(game.mode, Mode.ENDING_SCENE)
        self.action("Skip scene")
        self.action("Continue")
        self.action("Endings")
        self.action("Decision checkpoint")
        self.press(pg.K_4, keys.RETURN, keys.RETURN)
        self.assertEqual(game.ending_id, "unanswered")
        self.assertEqual(self.path.read_bytes(), normal_campaign)
        self.assertEqual(self.start().ending_profile.unlocked, {"truth", "unanswered"})

    def test_invalid_final_save_and_failed_unlock_are_recoverable(self):
        self.slot.write(finale_play.prepare("final-decision", self.root).read())
        game = self.start()
        state = self.slot.read()
        state["evidence"].remove("final_reconstruction")
        with self.assertRaises(SaveError):
            game.restore(state)
        self.assertTrue(game.load_game())
        self.press(keys.RETURN)
        with patch.object(game.ending_profile.slot, "write", side_effect=OSError):
            self.action("Submit choice")
        self.assertEqual(game.mode, Mode.DECISION)
        self.assertTrue(game.decision.confirming)
        self.assertFalse(game.answered)
        self.assertIn("retry", game.decision.notice)
        self.action("Submit choice")
        self.assertTrue(game.answered)

    def test_nine_previews_isolate_saves_and_unlocks(self):
        self.slot.write(revelation_play.checkpoint("phase6-complete"))
        normal = self.path.read_bytes()
        for scene in finale_play.PREVIEWS:
            with self.subTest(scene=scene):
                slot = finale_play.prepare(scene, self.root)
                game = self.start(slot.path)
                finale_play.initialize(game, scene)
                game.draw(self.screen)
                self.assertEqual(slot.path.parent, self.root / ".dev")
                self.assertEqual(game.ending_profile.slot.path.parent, self.root / ".dev")
                if scene.startswith("ending-"):
                    self.assertEqual(game.mode, Mode.ENDING_SCENE)
                elif scene == "memories":
                    self.assertEqual(game.mode, Mode.MEMORIES)
                    self.assertTrue(game.answered)
                elif scene == "credits":
                    self.assertEqual(game.mode, Mode.CREDITS)
                elif scene == "final-decision":
                    self.assertEqual(game.mode, Mode.DECISION)
                    self.press(keys.RETURN, keys.RETURN)
                    self.assertTrue(game.answered)
                else:
                    self.assertEqual(game.mode, Mode.APARTMENT)
                    self.assertNotIn(OFFER, game.story.evidence)
                self.assertEqual(self.path.read_bytes(), normal)
                self.assertFalse(self.path.with_suffix(".endings.json").exists())
