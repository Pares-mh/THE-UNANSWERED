"""Opt-in, save-isolated viewer for the runtime artwork and audio contracts."""

import argparse
from functools import lru_cache, partial

import pygame as pg

from game import art
from game.apartment import Room
from game.assets import DIALOGUE_ART, LOGO_SIZE, PORTRAIT_SIZE, PORTRAIT_IDS, png_asset
from game.audio import AMBIENCE, EFFECTS, VOLUME_KEYS
from game.chapter_art import InvestigationRoom, npc_frame
from game.finale_art import FinaleArt
from game.night_apartment import echo_frame
from game.session import Game
from game.story import ROOT
from settings import AMBER, HEIGHT, INK, MUTED, PAPER, PIXEL_SIZE, WIDTH


ROOMS = ("apartment", "home", "night", "iv_home", "campus", "campus_night", "lab", "lab_night",
         "restricted", "room317", "loop317", "campus_glitch", "lab_glitch", "control", "sunlit")
CAST = ("rs", "lula", "echo", "saizo", "dr_voss", "mira")
CINEMATICS = tuple(f"cinematic_chapter_{number}" for number in ("i", "ii", "iii", "iv", "v", "vi", "vii"))
MUSIC = (*ROOMS, "menu", "endings", "credits", "memories", *(f"ending_{key}" for key in FinaleArt.LABELS))
BROWSERS = {
    "characters": CAST,
    "rooms": ROOMS,
    "portraits": PORTRAIT_IDS,
    "menu": ("menu_background", "logo_unanswered", "logo_answered", "icon"),
    "dialogue": (*DIALOGUE_ART.values(), "original_rs_recording"),
    "cinematics": CINEMATICS,
    "endings": tuple(FinaleArt.LABELS),
    "memories": ("rs", "lula", "echo", "saizo"),
    "audio": (*AMBIENCE, *EFFECTS, *(f"music/{scene}" for scene in MUSIC)),
}


class AssetPreview:
    def __init__(self, category="characters", item=None, overlays=False, root=ROOT):
        self.game = Game(root / ".dev" / "asset-preview.json")
        self.ui = self.game.interface
        self.audio = self.game.audio
        self.audio.stop()
        self.overlays = dict.fromkeys(("anchors", "colliders", "interactions"), overlays)
        self.tabs = tuple(pg.Rect(19 + 139 * index, 10, 130, 34) for index in range(len(BROWSERS)))
        self.previous = pg.Rect(20, 674, 116, 31)
        self.following = pg.Rect(145, 674, 101, 31)
        self.time = 0.0
        self.direction = self.clip = self.volume_index = 0
        self.audio_notice = ""
        self.frames = {}
        self.category = category
        self.index = BROWSERS[category].index(item) if item else 0

    @property
    def item(self):
        return BROWSERS[self.category][self.index]

    def select_category(self, category):
        if category != self.category:
            self.category, self.index = category, 0
            self.direction = self.clip = 0
            self.audio_notice = ""
            self.audio.stop()

    def move_item(self, step):
        self.index = (self.index + step) % len(BROWSERS[self.category])
        self.direction = self.clip = 0
        self.audio_notice = ""

    def change_volume(self, value):
        if not self.audio.set_volume(VOLUME_KEYS[self.volume_index], value):
            self.audio_notice = "Volume changed for this preview. It could not be saved."

    def play_audio(self):
        name = self.item
        folder, stem = name.split("/", 1) if name.startswith("music/") else ("sounds", name)
        if not self.audio.available:
            self.audio_notice = "No audio device."
            return
        if self.audio.sound(folder, stem) is None:
            self.audio_notice = "Missing or unreadable audio."
            return
        self.audio.set_music(stem if folder == "music" else None)
        self.audio.set_ambience(rain=0.6 if name == "rain" else 0, sunlight=0.25 if name == "sunlight" else 0)
        if name in EFFECTS:
            self.audio.effect(name)
        self.audio_notice = f"Playing {name}."

    def key(self, key):
        if key == pg.K_TAB:
            categories = tuple(BROWSERS)
            self.select_category(categories[(categories.index(self.category) + 1) % len(categories)])
        elif key in (pg.K_UP, pg.K_DOWN):
            self.move_item(1 if key == pg.K_DOWN else -1)
        elif key in (pg.K_a, pg.K_c, pg.K_i):
            label = {pg.K_a: "anchors", pg.K_c: "colliders", pg.K_i: "interactions"}[key]
            self.overlays[label] = not self.overlays[label]
        elif self.category == "characters":
            if key in (pg.K_LEFT, pg.K_RIGHT):
                count = 2 if self.item in ("lula", "echo") else 4
                self.direction = (self.direction + (1 if key == pg.K_RIGHT else -1)) % count
            elif key == pg.K_SPACE:
                self.clip = (self.clip + 1) % 4
        elif self.category == "audio":
            if pg.K_1 <= key <= pg.K_3:
                self.volume_index = key - pg.K_1
            elif key in (pg.K_LEFT, pg.K_RIGHT):
                value = self.audio.volumes[VOLUME_KEYS[self.volume_index]]
                self.change_volume(value + (0.05 if key == pg.K_RIGHT else -0.05))
            elif key == pg.K_SPACE:
                self.play_audio()
            elif key == pg.K_s:
                self.audio.stop()
                self.audio_notice = "Stopped."

    def click(self, point):
        for index, box in enumerate(self.tabs):
            if box.collidepoint(point):
                self.select_category(tuple(BROWSERS)[index])
                return
        if self.previous.collidepoint(point):
            self.move_item(-1)
        elif self.following.collidepoint(point):
            self.move_item(1)
        elif self.category == "audio":
            for index, box in enumerate(self.ui.volume_sliders):
                if box.collidepoint(point):
                    self.volume_index = index
                    self.change_volume((point[0] - box.x) / (box.width - 1))
                    return

    def update(self, dt):
        self.time += dt
        self.audio.update(dt)

    def image(self, name, size, mode="opaque"):
        image, status = png_asset(art.ROOT / "images" / f"{name}.png", size, mode)
        return image, f"images/{name}.png · {status}"

    def draw_character(self, surface):
        name = self.item
        cat = name in ("echo", "lula")
        filename = name if name in ("rs", "lula", "echo") else f"npc_{name}"
        cell = (28, 18) if cat else (24, 33)
        directions = ("left", "right") if cat else art.DIRECTIONS
        anchor = (14, 15) if cat else (12, 30)
        direction = directions[self.direction]
        if name not in self.frames:
            fallback = {"rs": art.rs_frame, "lula": art.lula_frame, "echo": echo_frame}.get(name)
            if fallback is None:
                fallback = partial(npc_frame, InvestigationRoom.COATS[name])
            self.frames[name] = art.load_sheet(filename, directions, cell, fallback)
        frame = self.clip if self.clip < 3 else 1 + int(self.time * 7) % 2
        source = self.frames[name][direction][frame]
        zoom = 10
        x, y = 640 - anchor[0] * zoom, 480 - anchor[1] * zoom
        pg.draw.rect(surface, "#263444", (x, y, cell[0] * zoom, cell[1] * zoom))
        surface.blit(self.scaled(source, zoom), (x, y))
        if self.overlays["anchors"]:
            self.cross(surface, (640, 480), AMBER)
        if self.overlays["colliders"] and name == "rs":
            pg.draw.rect(surface, "#6ad9bd", (580, 430, 120, 60), 2)
        _, status = self.image(filename, (cell[0] * 3, cell[1] * len(directions)), "rgba")
        state = ("idle", "walk A", "walk B", "walking loop")[self.clip]
        self.ui.text(surface, f"{direction.upper()} · {state} · {cell[0]} × {cell[1]} cell",
                     640, 563, "mono", AMBER, "midtop")
        return status

    @staticmethod
    def cross(surface, point, color):
        x, y = point
        pg.draw.line(surface, color, (x - 7, y), (x + 7, y), 2)
        pg.draw.line(surface, color, (x, y - 7), (x, y + 7), 2)

    @staticmethod
    @lru_cache(maxsize=32)
    def scaled(image, factor):
        return pg.transform.scale_by(image, factor)

    def draw_room(self, surface):
        room = self.game.room(self.item)
        room.draw(surface, self.time, ())
        if self.overlays["colliders"]:
            for box in (room.floor, *room.furniture, Room.feet_at(room.position)):
                pg.draw.rect(surface, "#6ad9bd", tuple(value * 2 for value in box), 2)
        if self.overlays["anchors"]:
            self.cross(surface, room.position * 2, AMBER)
            for attribute in ("cat_position", "echo_position", "saizo_position"):
                point = getattr(room, attribute, None)
                if point is not None:
                    self.cross(surface, point * 2, AMBER)
            for entry in room.room["objects"]:
                if "actor" in entry:
                    self.cross(surface, pg.Vector2(entry["point"]) * 2, AMBER)
        if self.overlays["interactions"]:
            points = room.room["objects"]
            if self.item == "apartment":
                points = [*points, self.game.EXIT]
            for entry in points:
                x, y = (2 * value for value in entry["point"])
                pg.draw.circle(surface, "#d3a9e7", (x, y), 68, 1)
                self.cross(surface, (x, y), "#d3a9e7")
                self.ui.text(surface, entry["id"], x + 10, y - 18, "mono", PAPER)
        backdrop = {"home": "apartment", "iv_home": "apartment", "night": "apartment_night",
                    "sunlit": "sunlit_apartment"}.get(self.item, self.item)
        if room.detailed:
            return self.image(f"{backdrop}_detailed_backdrop", PIXEL_SIZE)[1]
        return self.image(f"{backdrop}_backdrop", PIXEL_SIZE)[1]

    def draw_art(self, surface):
        item = self.item
        if self.category == "endings":
            surface.blit(self.game.finale_art.scene(item), (0, 0))
            return self.image(f"finale_{item}", PIXEL_SIZE)[1]
        if self.category == "memories":
            image = self.game.finale_art.memory(item.title())
            surface.blit(image, image.get_rect(center=(640, 352)))
            return self.image(f"memory_{item}", (332, 192))[1]
        if self.category == "menu" and item != "icon":
            self.ui.menu(surface, self.time, 0, "", item == "logo_answered")
            return self.image(item, LOGO_SIZE, "rgba")[1] if item.startswith("logo") else self.image(item, PIXEL_SIZE)[1]
        if self.category == "portraits":
            image, status = self.image(f"portrait_{item}", PORTRAIT_SIZE, "rgba")
        elif item == "icon":
            image, status = self.image(item, (32, 32), "alpha")
        elif item == "original_rs_recording":
            image = self.game.room("control").recording
            status = self.image(item, (112, 34), "alpha")[1]
        else:
            image, status = self.image(item, PIXEL_SIZE)
        if image is None:
            self.ui.text(surface, "Optional artwork unavailable", 640, 345, "heading", MUTED, "center")
        else:
            scale = min(4, 520 // image.get_height())
            image = self.scaled(image, max(1, scale))
            surface.blit(image, image.get_rect(center=(640, 352)))
        return status

    def draw(self, surface):
        surface.fill(INK)
        if self.category == "characters":
            status = self.draw_character(surface)
            controls = "Left / Right Direction  ·  Space Cycle frames  ·  A Anchor  ·  C Collider"
        elif self.category == "rooms":
            status = self.draw_room(surface)
            controls = "A Anchors  ·  C Colliders  ·  I Interaction positions"
        elif self.category == "audio":
            self.ui.audio_settings(surface, self.audio, self.volume_index, self.audio_notice, preview=True)
            status = f"{self.item} · {'Device active' if self.audio.available else 'No audio device'}"
            controls = "Space Play  ·  S Stop  ·  1–3 Select volume  ·  Left / Right Adjust"
        else:
            status = self.draw_art(surface)
            controls = "Up / Down Browse  ·  Tab Next category"
        pg.draw.rect(surface, INK, (0, 0, WIDTH, 56))
        for box, category in zip(self.tabs, BROWSERS):
            active = category == self.category
            pg.draw.rect(surface, "#293543" if active else "#151e28", box)
            pg.draw.rect(surface, AMBER if active else "#364554", box, 1)
            self.ui.text(surface, category.title(), *box.center, "body", PAPER, "center")
        pg.draw.rect(surface, INK, (0, 660, WIDTH, 60))
        self.ui.button(surface, self.previous, "Previous", False)
        self.ui.button(surface, self.following, "Next", False)
        self.ui.text(surface, status, 263, 668, "mono", PAPER)
        self.ui.text(surface, controls, 263, 691, "small", MUTED)
        self.ui.text(surface, f"{self.index + 1}/{len(BROWSERS[self.category])}  ·  Esc Exit",
                     1256, 691, "small", MUTED, "topright")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enable", action="store_true", help="explicitly enable the developer viewer")
    parser.add_argument("--category", choices=BROWSERS, default="characters")
    parser.add_argument("--item", help="initial asset ID for the selected category")
    parser.add_argument("--overlays", action="store_true", help="start with all debug overlays enabled")
    parser.add_argument("--list", action="store_true", help="list asset IDs without opening the viewer")
    args = parser.parse_args()
    if not args.enable:
        parser.error("developer mode is disabled by default; pass --enable")
    if args.item and args.item not in BROWSERS[args.category]:
        parser.error(f"unknown {args.category} item; use --list")
    if args.list:
        for category, items in BROWSERS.items():
            print(f"{category}: {', '.join(items)}")
        return
    pg.init()
    try:
        screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption("THE UNANSWERED · Asset Preview")
        preview = AssetPreview(args.category, args.item, args.overlays)
        clock = pg.time.Clock()
        while True:
            dt = min(clock.tick(60) / 1000, 0.05)
            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                    return
                if event.type == pg.KEYDOWN:
                    preview.key(event.key)
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    preview.click(event.pos)
            preview.update(dt)
            preview.draw(screen)
            pg.display.flip()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
