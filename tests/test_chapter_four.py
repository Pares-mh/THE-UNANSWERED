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
from game.room317 import CircuitPuzzle
from game.saves import SaveSlot
from game.session import Game, Mode
from game.story import ROOT, load_content


class ChapterFourTest(unittest.TestCase):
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
        self.path = Path(folder.name) / "progress.json"
        self.slot = SaveSlot(self.path)
        self.screen = pg.display.get_surface()
        self.keyboard = SimpleNamespace(a=False, d=False, w=False, s=False,
                                        left=False, right=False, up=False, down=False)

    @staticmethod
    def legacy():
        evidence = []
        for name in ("prologue", "chapter_one", "chapter_two", "chapter_three"):
            evidence.extend(load_content(name)["evidence"])
        return {"chapter": 3, "area": "night", "position": [243, 253], "complete": True,
                "corrected": True, "second_complete": True, "fed_lula": True, "evidence": evidence,
                "solved": [0, *range(3, 15)]}

    def load(self, path=None):
        pg.mixer.stop()
        self.game = Game(path or self.path)
        self.game.click(self.game.buttons[2].center)
        return self.game

    def walk(self, x, y):
        game = self.game
        for axis, target, plus, minus in (("x", x, "d", "a"), ("y", y, "s", "w")):
            for _ in range(460):
                delta = target - getattr(game.world.position, axis)
                if abs(delta) < 2:
                    break
                key = plus if delta > 0 else minus
                setattr(self.keyboard, key, True)
                game.update(1 / 60, self.keyboard)
                setattr(self.keyboard, key, False)
            else:
                self.fail(f"Cannot walk toward {(x, y)} from {game.world.position}")

    def press(self, *commands):
        for key in commands:
            self.game.key_down(key)

    def use(self, target):
        nearby = self.game.nearby()
        self.assertIsNotNone(nearby)
        self.assertEqual(nearby["id"], target)
        self.press(keys.E)

    def read(self):
        self.assertIsNotNone(self.game.story.dialogue)
        while self.game.story.dialogue:
            self.game.draw(self.screen)
            self.press(keys.RETURN)

    def action(self, name):
        self.game.click(self.game.interface.action_boxes[name].center)

    def test_full_chapter_four_in_both_modes(self):
        for difficulty in Difficulty:
            with self.subTest(difficulty=difficulty):
                self.playthrough(difficulty)

    def playthrough(self, difficulty):
        legacy = self.legacy()
        self.slot.write(legacy)
        SaveSlot(self.path.with_suffix(".guidance.json")).write({"difficulty": difficulty.value})
        game = self.load()
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        if difficulty == Difficulty.STORY:
            self.action("Continue")
        else:
            self.press(keys.ESCAPE, keys.M)
        self.assertEqual(game.mode, Mode.CHAPTER_FOUR_TITLE)
        for _ in range(48):
            game.update(0.05, self.keyboard)
        self.assertIn("call_saizo", game.story.dialogue)
        self.read()
        self.assertEqual(required_stop(game), "night_depart")
        self.walk(324, 308)
        self.use("night_depart")
        self.assertEqual(game.area, "campus_night")
        game.draw(self.screen)
        self.walk(320, 149)
        self.use("night_lab_door")
        self.assertIn("shelter", game.notice)
        self.walk(320, 296)
        self.walk(192, 296)
        self.use("meet317")
        self.read()
        self.walk(192, 296)
        self.walk(320, 296)
        self.walk(320, 149)
        self.use("night_lab_door")
        self.walk(318, 218)
        self.walk(433, 121)
        self.use("iv_corridor")
        self.assertEqual(required_stop(game), "iv_lab")
        self.walk(319, 322)
        self.use("iv_lab")
        self.walk(433, 228)
        self.walk(476, 228)
        self.use("service_notice")
        self.read()
        self.walk(433, 228)
        self.walk(433, 121)
        self.use("iv_corridor")
        self.walk(392, 143)
        self.use("access317")
        self.assertEqual(game.mode, Mode.COMPARISON)
        game.draw(self.screen)
        self.press(pg.K_1, keys.DOWN, pg.K_1, keys.RETURN)
        self.assertFalse(game.story.access_open)
        self.action("Explain")
        self.assertIn("current handoff", game.feedback)
        self.action("Hint")
        while game.puzzle_actions.get("Next hint") or game.puzzle_actions.get("More help"):
            self.press(keys.H)
        self.action("Show answer")
        self.assertFalse(game.hint_extra)
        self.action("Reveal answer")
        self.assertIn("West Triangle", game.hint_extra)
        self.press(keys.ESCAPE, keys.ESCAPE)
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.use("access317")
        game.click(game.comparison.box(0, 1).center)
        self.press(keys.DOWN, pg.K_2, keys.RETURN)
        self.assertTrue(game.story.access_open)
        self.action("Continue")
        self.walk(320, 143)
        self.walk(320, 116)
        self.use("door317")
        self.assertEqual(game.area, "room317")
        game.draw(self.screen)

        self.walk(319, 226)
        self.walk(167, 165)
        self.use("diagnostics")
        self.assertIn("Restore power", game.notice)
        self.walk(320, 226)
        self.walk(506, 227)
        self.use("circuit317")
        game.draw(self.screen)
        self.action("Check")
        self.assertIn("has not reached", game.feedback)
        self.press(keys.SPACE)
        self.assertNotEqual(game.comparison.turns, list(CircuitPuzzle.initial))
        self.action("Reset")
        self.assertEqual(game.comparison.turns, list(CircuitPuzzle.initial))
        for index, initial in enumerate(CircuitPuzzle.initial):
            for _ in range(-initial % 4):
                game.click(game.comparison.box(index).center)
        self.assertTrue(game.comparison.powered()[1])
        game.draw(self.screen)
        self.action("Check")
        self.assertIn("power317", game.story.evidence)
        self.action("Continue")

        self.walk(167, 227)
        self.walk(167, 165)
        self.use("diagnostics")
        self.assertEqual(game.mode, Mode.DIAGNOSTICS)
        self.assertEqual(list(game.diagnostics.items)[:17], list(range(1, 18)))
        self.assertNotIn(19, game.diagnostics.items)
        game.draw(self.screen)
        game.click(game.diagnostics.box(16).center)
        self.press(keys.RIGHT)
        game.click(game.diagnostics.box(18).center)
        self.assertTrue(game.story.TERMINAL_EVIDENCE <= game.story.evidence.keys())
        self.press(keys.H, keys.ESCAPE, keys.ESCAPE)
        self.assertEqual(game.mode, Mode.APARTMENT)
        self.press(keys.TAB)
        for index, (item, verdict) in zip(sorted(game.story.fourth_claims), (
            ("subject_index", 0), ("subject_index", 2), ("unfinished016", 1), ("saizo_records", 2),
        )):
            self.assertEqual(game.claim_index, index)
            while list(game.story.evidence)[game.evidence_index] != item:
                self.action("Next evidence")
            game.click(game.interface.verdict_boxes[verdict].center)
            self.action("Check")
            self.assertIn(index, game.solved)
            self.press(keys.DOWN)
        self.action("Continue")
        self.use("diagnostics")
        game.click(game.diagnostics.box(19).center)
        game.draw(self.screen)
        self.action("Continue")
        self.assertEqual(game.mode, Mode.WING_BLACKOUT)
        game = self.load()
        self.assertEqual(game.mode, Mode.WING_BLACKOUT)
        for _ in range(31):
            game.update(0.05, self.keyboard)
        game.draw(self.screen)
        self.assertIn("room_saizo", game.hidden_objects)
        for _ in range(12):
            game.update(0.05, self.keyboard)
        self.assertTrue(game.story.disappeared)
        self.assertIn("saizo_missing", game.story.dialogue)
        self.read()
        self.assertEqual(game.mode, Mode.CHAPTER_COMPLETE)
        self.assertTrue(game.checkpoint_saved)
        self.assertTrue(game.puzzle_actions["Continue"])
        self.assertTrue(all(done for _, done in chapter_tasks(game)[1]))
        game.draw(self.screen)
        game = self.load()
        self.assertTrue(game.story.fourth_complete)
        self.assertEqual(game.solved, set(legacy["solved"]) | game.story.fourth_claims)
        self.assertEqual(set(game.story.evidence), set(legacy["evidence"]) | set(load_content("chapter_four")["evidence"]))
        self.press(keys.ESCAPE)
        self.walk(319, 165)
        self.walk(319, 322)
        self.use("iv_restricted")
        game = self.load()
        self.assertEqual(game.area, "restricted")
        self.assertTrue(game.story.fourth_complete)
        self.assertIn("corridor_saizo", game.hidden_objects)

    def test_diagnostic_warning_renders_chapter_five_transition(self):
        chapter = load_content("chapter_four")
        state = self.legacy()
        state.update(chapter=4, area="room317", position=[165, 160], met_saizo=True, access_open=True)
        state["evidence"].extend(key for key in chapter["evidence"] if key != "warning317")
        state["solved"].extend(range(15, 15 + len(chapter["claims"])))
        self.slot.write(state)
        game = self.load()
        self.use("diagnostics")
        game.click(game.diagnostics.box(19).center)
        game.draw(self.screen)
        self.action("Continue")
        self.assertEqual(game.mode, Mode.WING_BLACKOUT)
        game.draw(self.screen)
        for _ in range(41):
            game.update(0.05, self.keyboard)
        self.read()
        game.draw(self.screen)
        self.assertTrue(self.slot.read()["fourth_complete"])
        self.action("Continue")
        self.assertEqual(game.mode, Mode.REVELATION_TITLE)
        with patch.object(game.interface, "chapter_card", wraps=game.interface.chapter_card) as card:
            game.draw(self.screen)
            for _ in range(16):
                game.update(0.05, self.keyboard)
            game.draw(self.screen)
        self.assertTrue(all(call.args[2:4] == ("CHAPTER V", "The Seventeenth Version")
                            for call in card.call_args_list))
        self.assertEqual(card.call_count, 2)
        for _ in range(30):
            game.update(0.05, self.keyboard)
        self.assertEqual(game.area, "loop317")
        self.assertEqual(self.slot.read()["chapter"], 5)

    def test_rejects_unpowered_terminal_evidence_and_keeps_slots_isolated(self):
        self.slot.write(self.legacy())
        original = self.path.read_bytes()
        preview_path = self.path.with_name("preview.json")
        preview = SaveSlot(preview_path)
        state = self.legacy()
        state.update(area="room317", chapter=4, met_saizo=True, access_open=True)
        state["evidence"].extend(("service_notice", "subject_index"))
        preview.write(state)
        game = self.load(preview_path)
        self.assertEqual(game.mode, Mode.MENU)
        self.assertIn("Chapter IV progression", game.menu_notice)
        state["evidence"].remove("subject_index")
        preview.write(state)
        game = self.load(preview_path)
        self.assertEqual(required_stop(game), "circuit317")
        self.press(keys.F5)
        self.assertEqual(preview.read()["chapter"], 4)
        self.assertEqual(self.path.read_bytes(), original)

    def test_circuit_requires_reciprocal_ports(self):
        circuit = CircuitPuzzle()
        self.assertFalse(circuit.powered()[1])
        circuit.turns = [0] * 9
        self.assertTrue(circuit.powered()[1])
        for index in (0, 1, 2, 3, 5):
            circuit.turns[index] = 1
            self.assertFalse(circuit.powered()[1])
            circuit.turns[index] = 0

    def test_replacement_room_backdrop_preserves_route_geometry(self):
        images = self.path.parent / "images"
        images.mkdir()
        target = pg.Surface((640, 360))
        target.fill("#5b6482")
        pg.image.save(target, images / "room317_backdrop.png")
        original = Game(self.path).room("room317")
        with patch("game.art.ROOT", self.path.parent):
            replaced = Game(self.path).room("room317")
        self.assertEqual(replaced.shell.get_at((0, 0)), pg.Color("#5b6482"))
        self.assertEqual(replaced.furniture, original.furniture)
        self.assertEqual(replaced.room["objects"], original.room["objects"])
