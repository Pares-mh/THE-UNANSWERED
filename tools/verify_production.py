"""Validate production assets and capture native 1280 × 720 QA frames."""

from hashlib import sha256
from statistics import median, quantiles
from tempfile import TemporaryDirectory
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace
import wave

import pygame as pg

from game.assets import png_asset
from game.session import Game, Mode
from game.story import ROOT
from tools.asset_preview import AssetPreview, BROWSERS, ROOMS
from tools.finale_play import initialize, prepare


APPROVED = {
    "rs": "78c18bf1051e5ff20d179aef8967084ba42436d386b8a1b28d0dc4a5af7a5811",
    "lula": "6a6407cd284445408480f40e62b6c2033281916802780e4170af795410a25e8a",
    "echo": "4be969fa8a4fa56ff7b67e98105d89ad0385c29a247978e89e9016f2c39fc33c",
    "npc_saizo": "5dc6b24482b646277a97e6ed1a79be969e2709fba8d1396c8ef175c880278414",
}


def validate(preview, screen):
    for name, expected in APPROVED.items():
        path = ROOT / "images" / f"{name}.png"
        assert sha256(path.read_bytes()).hexdigest() == expected, name
    count = 0
    for index, name in enumerate(BROWSERS["characters"]):
        cat = name in ("lula", "echo")
        filename = name if cat or name == "rs" else f"npc_{name}"
        path = ROOT / "images" / f"{filename}.png"
        width, height, rows = (28, 18, 2) if cat else (24, 33, 4)
        sheet, status = png_asset(path, (width * 3, height * rows), "rgba")
        assert status == "external", (name, status)
        preview.index = index
        for row in range(rows):
            for column in range(3):
                frame = sheet.subsurface((width * column, height * row, width, height))
                assert frame.get_at((0, 0)).a == 0 and frame.get_bounding_rect(min_alpha=230).height > 8, name
                assert frame.get_bounding_rect(min_alpha=230).bottom == height - 2, name
                preview.direction, preview.clip = row, column
                assert preview.draw_character(screen).endswith("external"), name
                count += 1
    for category in ("rooms", "portraits", "menu", "dialogue", "cinematics", "endings", "memories"):
        preview.select_category(category)
        for index, name in enumerate(BROWSERS[category]):
            preview.index = index
            status = preview.draw_room(screen) if category == "rooms" else preview.draw_art(screen)
            assert status.endswith("external"), (category, name, status)
    assert preview.audio.available, "test mixer unavailable"
    for folder in ("sounds", "music"):
        for path in sorted((ROOT / folder).glob("*.wav")):
            with wave.open(str(path), "rb") as sample:
                assert (sample.getnchannels(), sample.getsampwidth(), sample.getframerate()) == (1, 2, 22050), path
                assert sample.getnframes() > 0, path
            assert preview.audio.sound(folder, path.stem) is not None, path
    preview.select_category("audio")
    for index, name in enumerate(BROWSERS["audio"]):
        preview.index = index
        preview.play_audio()
        assert preview.audio_notice.startswith("Playing"), name
    preview.audio.stop()
    print(f"Validated all six sheets ({count} frames), every preview room and still, and every audio cue.")


def capture(root, screen):
    output = ROOT / ".dev" / "release-qa" / "screenshots"
    output.mkdir(parents=True, exist_ok=True)
    game = Game(root / "progress.json")
    game.draw(screen)
    pg.display.flip()
    pg.image.save(screen, output / "main-menu.png")
    game.new_game()
    game.story.dialogue = None
    game.draw(screen)
    pg.display.flip()
    pg.image.save(screen, output / "apartment.png")

    for name in ("campus", "lab", "room317", "campus_glitch", "control", "sunlit"):
        room = game.room(name)
        flags = {"recording": True} if name == "control" else (
            {"diagnostic_power": True} if name == "room317" else {})
        room.draw(screen, 1.4, (), **flags)
        pg.display.flip()
        pg.image.save(screen, output / f"{name}.png")
    night = game.room("night")
    night.echo_alpha = 190
    night.draw(screen, 1.5, ())
    pg.display.flip()
    pg.image.save(screen, output / "echo-window.png")
    for checkpoint in ("final-decision", "ending-truth", "credits", "memories"):
        fixture = prepare(checkpoint, root)
        game = Game(fixture.path)
        initialize(game, checkpoint)
        game.draw(screen)
        pg.display.flip()
        pg.image.save(screen, output / f"{checkpoint}.png")
    return output


def measure(root, screen):
    game = Game(root / "benchmark.json")
    game.new_game()
    game.story.dialogue = None
    keyboard = SimpleNamespace(**dict.fromkeys(("w", "a", "s", "d", "up", "down", "left", "right"), False))
    clock = pg.time.Clock()
    frames = []
    start = perf_counter()
    for index in range(180):
        clock.tick(60)
        stamp = perf_counter()
        game.update(1 / 60, keyboard)
        game.draw(screen)
        pg.display.flip()
        pg.event.pump()
        frames.append((perf_counter() - stamp) * 1000)
    print(f"Native {pg.display.get_driver()} prologue {180 / (perf_counter() - start):.1f} FPS, "
          f"frame work median {median(frames):.1f} ms, p95 {quantiles(frames, n=20)[18]:.1f} ms.")
    rooms = []
    for area in ROOMS:
        room = game.room(area)
        for frame in range(40):
            stamp = perf_counter()
            room.draw(screen, frame / 60, ())
            pg.display.flip()
            rooms.append((perf_counter() - stamp) * 1000)
    print(f"Room render and present across all variants, p95 {quantiles(rooms, n=20)[18]:.1f} ms.")


if __name__ == "__main__":
    pg.mixer.pre_init(22050, -16, 2)
    pg.init()
    try:
        display = pg.display.set_mode((1280, 720))
        pg.display.set_caption("THE UNANSWERED · Production QA")
        with TemporaryDirectory() as directory:
            root = Path(directory)
            validate(AssetPreview(root=root, overlays=True), display)
            print(f"Captures: {capture(root, display)}")
            measure(root, display)
    finally:
        pg.quit()
