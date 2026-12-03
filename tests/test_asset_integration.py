import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import wave

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame as pg
from pgzero.constants import keys

from game import art
from game.assets import png_asset
from game.audio import Audio, FADE_SECONDS
from game.fonts import load_font
from game.session import Game, Mode
from tools.asset_preview import AssetPreview, BROWSERS
from tools.finale_play import prepare


class AssetIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        pg.display.set_mode((1280, 720))
        load_font.cache_clear()

    @classmethod
    def tearDownClass(cls):
        png_asset.cache_clear()
        load_font.cache_clear()
        pg.quit()

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.screen = pg.display.get_surface()
        pg.mixer.stop()

    def image(self, name, size, alpha=False, color="#b35575"):
        path = self.root / "images" / f"{name}.png"
        path.parent.mkdir(exist_ok=True)
        image = pg.Surface(size, pg.SRCALPHA if alpha else 0)
        image.fill(color)
        pg.image.save(image, path)
        return path

    def wav(self, folder, name):
        path = self.root / folder / f"{name}.wav"
        path.parent.mkdir(exist_ok=True)
        with wave.open(str(path), "wb") as sample:
            sample.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
            sample.writeframes(b"\x00\x00" * 22050)
        return path

    def test_sprite_validation_preserves_alpha_order_and_fallback(self):
        valid = self.image("rs", (72, 132), alpha=True)
        sheet = pg.Surface((72, 132), pg.SRCALPHA)
        for row in range(4):
            for column in range(3):
                sheet.set_at((column * 24 + 4, row * 33 + 3), (39 + row, 59 + column, 221, 90))
        pg.image.save(sheet, valid)
        small = self.image("lula", (28, 18), alpha=True)
        opaque = self.image("echo", (84, 36))
        bad = self.root / "images" / "npc_saizo.png"
        bad.write_bytes(b"corrupt")
        truncated = bad.with_name("torn.png")
        truncated.write_bytes(valid.read_bytes()[:32])
        with patch("game.art.ROOT", self.root):
            sheets = art.load_sheet("rs", art.DIRECTIONS, (24, 33), art.rs_frame)
            self.assertEqual(tuple(sheets), ("down", "left", "right", "up"))
            for row, direction in enumerate(art.DIRECTIONS):
                for column, frame in enumerate(sheets[direction]):
                    self.assertEqual(frame.get_at((4, 3)), pg.Color(39 + row, 59 + column, 221, 90))
            self.assertIs(png_asset(valid, (72, 132), "rgba")[0], png_asset(valid, (72, 132), "rgba")[0])
            self.assertIn("wrong size", png_asset(small, (84, 36), "rgba")[1])
            self.assertIn("alpha", png_asset(opaque, (84, 36), "rgba")[1])
            self.assertEqual(png_asset(bad, (72, 132), "rgba")[1], "invalid PNG")
            self.assertEqual(png_asset(truncated, (72, 132), "rgba")[1], "unreadable PNG")
            self.assertEqual(png_asset(bad.with_name("missing.png"), (72, 132))[1], "missing")
            fallback = art.load_sheet("lula", ("left", "right"), (28, 18), art.lula_frame)
            self.assertEqual(fallback["left"][0].get_size(), (28, 18))
            self.assertEqual(fallback["right"][2].get_at((0, 0)).a, 0)

    def test_day_and_night_shells_keep_geometry_and_layers(self):
        names = {"apartment": "apartment", "night": "apartment_night", "campus": "campus", "lab": "lab"}
        original = Game(self.root / "before.json")
        for backdrop in names.values():
            self.image(f"{backdrop}_backdrop", (640, 360))
        self.image("campus_detailed_backdrop", (640, 360), color="#465b67")
        with patch("game.art.ROOT", self.root):
            game = Game(self.root / "after.json")
            for area in names:
                with self.subTest(area=area):
                    before, after = original.room(area), game.room(area)
                    self.assertEqual(after.shell.get_at((0, 0)),
                                     pg.Color("#465b67" if area == "campus" else "#b35575"))
                    self.assertEqual(after.floor, before.floor)
                    self.assertEqual(after.furniture, before.furniture)
                    self.assertEqual(after.room["objects"], before.room["objects"])
                    target = after.room["objects"][0]["point"]
                    self.assertEqual(game.routes.path(after, target), original.routes.path(before, target))
                    after.draw(self.screen, 0, ())
            self.assertTrue(game.room("lab").people)
            self.assertTrue(game.room("lab").room_light)
            self.assertTrue(game.room("apartment").light)

    def test_menu_portraits_and_illustrations_load_or_fall_back(self):
        self.image("menu_background", (640, 360))
        self.image("logo_unanswered", (320, 90), alpha=True)
        self.image("logo_answered", (319, 90), alpha=True)
        self.image("portrait_saizo", (96, 96), alpha=True)
        self.image("dialogue_echo_window", (640, 360))
        self.image("cinematic_chapter_i", (640, 360))
        with patch("game.art.ROOT", self.root):
            ui = Game(self.root / "isolated.json").interface
            self.assertEqual(ui.menu_background.get_at((0, 0)), pg.Color("#b35575"))
            self.assertEqual(ui.logos[0].get_size(), (640, 180))
            self.assertIsNone(ui.logos[1])
            self.assertEqual(ui.speaker_art(self.screen, "Saizo · 11:46 PM", 502), 226)
            self.assertEqual(ui.speaker_art(self.screen, "Unknown sender", 502), 109)
            self.assertEqual(ui.dialogue_art("echo_window").get_size(), (1280, 720))
            self.assertIsNone(ui.dialogue_art("offer"))
            ui.morning(self.screen, 1.0)
            self.assertNotEqual(self.screen.get_at((0, 0)), pg.Color("#0D1117"))

    def test_fades_crossfade_and_mix_independent_buses(self):
        for name in ("menu", "lab"):
            self.wav("music", name)
        for name in ("rain", "sunlight", "footstep"):
            self.wav("sounds", name)
        audio = Audio(self.root, self.root / "audio.json")
        self.assertTrue(audio.available)
        self.assertIs(audio.sound("music", "menu"), audio.sound("music", "menu"))
        audio.set_music("menu")
        audio.set_ambience(rain=1)
        audio.update(FADE_SECONDS)
        rain = audio.ambience["rain"]
        first, second = audio.tracks
        self.assertAlmostEqual(first.level, 0.65)
        self.assertAlmostEqual(rain.level, 0.20)
        audio.set_music("lab")
        audio.set_ambience(sunlight=0.4)
        audio.update(FADE_SECONDS / 2)
        self.assertAlmostEqual(first.level, 0.325)
        self.assertAlmostEqual(second.level, 0.325)
        self.assertAlmostEqual(rain.level, 0.10)
        self.assertAlmostEqual(audio.ambience["sunlight"].level, 0.2)
        self.assertTrue(audio.set_volume("music", 0.5))
        self.assertTrue(audio.set_volume("effects", 0.25))
        self.assertTrue(audio.set_volume("master", 0.5))
        self.assertAlmostEqual(second.channel.get_volume(), 0.325 * 0.5 * 0.5, delta=0.01)
        self.assertAlmostEqual(rain.channel.get_volume(), 0.10 * 0.25 * 0.5, delta=0.01)
        self.assertTrue(audio.effect("footstep"))
        audio.update(FADE_SECONDS / 2)
        self.assertIsNone(first.name)
        self.assertFalse(first.channel.get_busy())
        audio.set_music("missing")
        audio.update(FADE_SECONDS)
        self.assertIsNone(second.name)
        audio.stop()
        self.assertEqual(Audio(self.root, audio.settings.path).volumes, audio.volumes)

    def test_personal_ending_score_continues_into_credits_without_overlapping(self):
        track = self.wav("soundtrack", "beautiful_lie")
        game = Game(self.root / "private.json")
        game.ending_profile.unlocked.update(("beautiful", "truth"))
        audio = game.audio
        game.update(0, None)
        audio.update(FADE_SECONDS)
        self.assertEqual(audio.scene, "menu")

        game.start_ending("beautiful")
        game.update(0, None)
        self.assertEqual(audio.scene, "beautiful_lie")
        self.assertEqual([voice.name for voice in audio.tracks if voice.name], ["menu"])
        audio.update(FADE_SECONDS)
        voice = next(voice for voice in audio.tracks if voice.name)
        sound = voice.sound
        self.assertEqual(voice.name, "beautiful_lie")
        self.assertIs(sound, audio.beautiful_lie_sound())
        self.assertTrue(audio.set_volume("music", 0.5))
        self.assertTrue(audio.set_volume("master", 0.8))
        audio.update(FADE_SECONDS)
        self.assertAlmostEqual(voice.channel.get_volume(), 0.65 * 0.5 * 0.8, delta=0.01)

        game.advance_ending(skip=True)
        game.update(0, None)
        game.advance_ending()
        game.update(0, None)
        self.assertEqual(game.mode, Mode.CREDITS)
        self.assertIs(voice.sound, sound)
        self.assertEqual(voice.target, 0.65)
        game.show_endings()
        game.update(0, None)
        self.assertEqual([item.name for item in audio.tracks if item.name], ["beautiful_lie"])
        audio.update(FADE_SECONDS)
        self.assertEqual([item.name for item in audio.tracks if item.name], ["endings"])
        game.start_ending("truth")
        game.update(0, None)
        self.assertEqual(audio.scene, "ending_ideal")
        audio.stop()

        track.write_bytes(b"corrupt")
        fallback = Game(self.root / "fallback.json")
        fallback.ending_profile.unlocked.add("beautiful")
        fallback.start_ending("beautiful")
        fallback.update(0, None)
        self.assertEqual(fallback.audio.scene, "ending_ideal")
        fallback.advance_ending(skip=True)
        fallback.advance_ending()
        fallback.update(0, None)
        self.assertEqual(fallback.audio.scene, "credits")

    def test_local_excerpts_play_once_and_return_to_stock_music(self):
        track = self.wav("soundtrack", "beautiful_lie")
        (track.parent / "excerpts.json").write_text(
            '{"menu_excerpt":{"start":0.1,"duration":0.7,"volume":0.5},'
            '"reunion_excerpt":{"start":0.2,"duration":0.5,"volume":0.25}}',
            encoding="utf-8",
        )
        game = Game(self.root / "private.json")
        audio = game.audio
        game.update(0, None)
        voice = next(voice for voice in audio.tracks if voice.name)
        self.assertEqual(voice.name, "menu_excerpt")
        self.assertTrue(voice.one_shot)
        self.assertAlmostEqual(voice.sound.get_length(), 0.7, places=2)
        self.assertAlmostEqual(voice.target, 0.325)
        sound = voice.sound
        game.mode, game.difficulty_return = Mode.DIFFICULTY, Mode.MENU
        game.update(0, None)
        self.assertIs(voice.sound, sound)
        voice.channel.stop()
        game.update(0, None)
        game.update(0, None)
        self.assertEqual(audio.scene, "menu")
        game.show_main_menu()
        game.update(0, None)
        self.assertEqual(audio.scene, "menu")

        self.assertTrue(game.load_game(prepare("chapter7-start", self.root).read()))
        game.update(0, None)
        self.assertEqual(audio.scene, "sunlit")
        audio.update(FADE_SECONDS)
        game.interact("perfect_echo")
        game.update(0, None)
        self.assertEqual(audio.scene, "reunion_excerpt")
        self.assertNotIn("reunion_excerpt", [voice.name for voice in audio.tracks])
        audio.update(FADE_SECONDS)
        voice = next(voice for voice in audio.tracks if voice.name)
        self.assertEqual(voice.name, "reunion_excerpt")
        self.assertAlmostEqual(voice.sound.get_length(), 0.5, places=2)
        self.assertAlmostEqual(voice.target, 0.1625)
        voice.channel.stop()
        game.update(0, None)
        game.update(0, None)
        self.assertEqual(audio.scene, "sunlit")
        game.interact("perfect_echo")
        game.update(0, None)
        self.assertEqual(audio.scene, "sunlit")

    def test_optional_audio_fallback_and_settings_without_device(self):
        corrupt = self.root / "sounds" / "door.wav"
        corrupt.parent.mkdir()
        corrupt.write_bytes(b"not audio")
        audio = Audio(self.root)
        self.assertFalse(audio.effect("door"))
        self.assertFalse(audio.effect("message"))
        settings = self.root / "settings.json"
        settings.write_text('{"version": 1, "master": true, "music": 8, "effects": 0.5}', encoding="utf-8")
        with patch("game.audio.pg.mixer.get_init", return_value=None):
            offline = Audio(self.root, settings)
            self.assertFalse(offline.available)
            self.assertEqual(offline.volumes, {"master": 1.0, "music": 1.0, "effects": 0.5})
            self.assertTrue(offline.set_volume("master", 0.3))
            self.assertFalse(offline.effect("footstep"))
            offline.set_ambience(1, 1)
            offline.set_music("lab")
            offline.update(1)
        self.assertEqual(Audio(self.root, settings).volumes["master"], 0.3)

    def test_title_and_pause_audio_persist_independent_of_campaign(self):
        path = self.root / "campaign.json"
        path.write_bytes(b"untouched campaign")
        game = Game(path)
        game.click(game.buttons[-1].center)
        self.assertEqual(game.mode, Mode.AUDIO)
        game.key_down(keys.LEFT)
        slider = game.interface.volume_sliders[1]
        game.click((slider.left, slider.centery))
        game.draw(self.screen)
        game.key_down(keys.ESCAPE)
        self.assertEqual(game.mode, Mode.MENU)
        game = Game(path)
        self.assertEqual(game.audio.volumes, {"master": 0.95, "music": 0.0, "effects": 1.0})
        self.assertEqual(path.read_bytes(), b"untouched campaign")
        game.new_game()
        checkpoint = path.read_bytes()
        game.key_down(keys.ESCAPE)
        game.click(game.buttons[-1].center)
        self.assertEqual(game.mode, Mode.AUDIO)
        game.click(game.interface.audio_back.center)
        self.assertEqual(game.mode, Mode.PAUSE)
        self.assertEqual(path.read_bytes(), checkpoint)

    def test_preview_browses_every_asset_category_without_touching_saves(self):
        saves = self.root / ".saves"
        saves.mkdir()
        for name in ("progress", "progress.endings", "progress.guidance", "progress.audio"):
            (saves / f"{name}.json").write_bytes(b"original")
        developer = self.root / ".dev"
        developer.mkdir()
        other = developer / "phase7-final-decision.endings.json"
        other.write_bytes(b"developer ending")
        preview = AssetPreview(root=self.root, overlays=True)
        for category, items in BROWSERS.items():
            preview.select_category(category)
            for item in items:
                self.assertEqual(preview.item, item)
                preview.draw(self.screen)
                preview.move_item(1)
        preview.select_category("characters")
        preview.key(pg.K_RIGHT)
        for _ in range(3):
            preview.key(pg.K_SPACE)
        self.assertEqual((preview.direction, preview.clip), (1, 3))
        preview.update(0.15)
        preview.draw(self.screen)
        preview.select_category("audio")
        preview.key(pg.K_SPACE)
        preview.key(pg.K_2)
        preview.key(pg.K_LEFT)
        self.assertTrue((developer / "asset-preview.audio.json").exists())
        self.assertFalse((developer / "asset-preview.json").exists())
        self.assertFalse((developer / "asset-preview.endings.json").exists())
        self.assertEqual(other.read_bytes(), b"developer ending")
        self.assertTrue(all(path.read_bytes() == b"original" for path in saves.iterdir()))
