"""Cached pixel-art backdrops for the final apartment, cinematics and memories."""

from functools import partial
from random import Random

import pygame as pg

from game import art
from game.apartment import Apartment, Room
from game.chapter_art import npc_frame
from game.night_apartment import echo_frame
from settings import HEIGHT, PIXEL_SIZE, WIDTH


def replacement(name, size):
    path = art.ROOT / "images" / f"{name}.png"
    if path.is_file():
        try:
            image = pg.image.load(str(path)).convert()
            if image.get_size() == size:
                return image
        except (OSError, pg.error):
            pass
    return None


class SunlitApartment(Apartment):
    CAT_ID = "perfect_lula"

    def __init__(self, room):
        super().__init__(room)
        self.echo = art.load_sheet("echo", ("left", "right"), (28, 18), echo_frame)
        self.saizo = art.load_sheet("npc_saizo", art.DIRECTIONS, (24, 33), partial(npc_frame, "#546944"))
        self.echo_position = pg.Vector2(next(item["point"] for item in room["objects"] if item["id"] == "perfect_echo"))
        self.saizo_position = pg.Vector2(next(item["point"] for item in room["objects"] if item["id"] == "perfect_saizo"))
        self.shell.fill((45, 27, 8), special_flags=pg.BLEND_RGB_ADD)
        for y in range(art.WINDOW.top, art.WINDOW.bottom):
            layer = y - art.WINDOW.top
            pg.draw.line(self.shell, (183 + layer, 194 + layer, 190 + layer // 2),
                         (art.WINDOW.left, y), (art.WINDOW.right - 1, y))
        art.ellipse(self.shell, "#f8db9e", (350, 55, 22, 22))
        art.window_trim(self.shell)
        self.shell = replacement("sunlit_apartment_backdrop", PIXEL_SIZE) or self.shell
        self.sunlight = pg.Surface(PIXEL_SIZE).convert()
        self.sunlight.fill("black")
        for x in (302, 343, 383):
            art.polygon(self.sunlight, (30, 21, 7), [(x, 96), (x + 29, 96), (x + 98, 251), (x + 48, 251)])
        for x in (308, 347, 387):
            art.polygon(self.sunlight, (43, 30, 13), [(x, 96), (x + 18, 96), (x + 82, 234), (x + 51, 234)])

    def nearby(self):
        lula = {"id": self.CAT_ID, "label": "Pet Lula", "point": self.cat_position}
        return Room.nearby(self, (lula,))

    def scene_pieces(self):
        return super().scene_pieces() + [
            self.sprite_piece(self.echo, "left", 0, self.echo_position, (14, 15)),
            self.sprite_piece(self.saizo, "down", 0, self.saizo_position, (12, 30)),
        ]

    def draw(self, target, elapsed, marked, nearby=None):
        self.canvas.blit(self.shell, (0, 0))
        self.draw_pieces(self.scene_pieces())
        self.canvas.blit(self.sunlight, (0, 0), special_flags=pg.BLEND_RGB_ADD)
        self.draw_markers(elapsed, marked, nearby)
        near_lula = nearby is not None and nearby["id"] == self.CAT_ID
        if self.CAT_ID in marked or near_lula:
            art.draw_mark(self.canvas, self.cat_position - (0, 20), elapsed, near_lula)
        self.present(target)


class FinaleArt:
    LABELS = {
        "ideal": ("RS'S APARTMENT", "08:00 AM"),
        "original": ("ORIGINAL RS'S APARTMENT", "EARLY MORNING"),
        "reset": ("RS'S APARTMENT", "11:46 PM"),
        "notification": ("RS'S APARTMENT", "11:48 PM"),
        "loop": ("RS'S APARTMENT", "08:00 AM"),
        "recognition": ("UNIVERSITY RESEARCH FORUM", "AWARD NOTIFICATION"),
        "verification": ("VERITAS", "VERIFICATION RECORD"),
    }

    def __init__(self, apartment, sunlight):
        self.apartment = apartment
        self.sunlight = sunlight
        self.scenes = {}
        self.memories = {}

    def scene(self, name):
        if name not in self.scenes:
            native = replacement(f"finale_{name}", PIXEL_SIZE)
            if native:
                frame = pg.transform.scale(native, (WIDTH, HEIGHT))
            elif name in ("recognition", "verification"):
                frame = self.terminal(name)
            else:
                frame = self.room_frame(name)
            self.scenes[name] = frame
        return self.scenes[name]

    def room_frame(self, name):
        day = name in ("ideal", "loop")
        frame = pg.Surface((WIDTH, HEIGHT)).convert()
        if day:
            # A fixed composition prevents the ending or a gallery replay from moving the live actors.
            room = SunlitApartment(self.sunlight.room)
            room.position.update(334, 239)
            room.cat_position.update(339, 226)
        else:
            room = Apartment(self.apartment.room)
            if name == "original":
                room.position.update(189, 156)
                room.cat_position.update(231, 155)
        room.draw(frame, 1.2, ())
        if name == "original":
            frame.fill((21, 12, 6), special_flags=pg.BLEND_RGB_ADD)
        elif name == "loop":
            frame.fill((217, 227, 245), special_flags=pg.BLEND_RGB_MULT)
        elif name == "notification":
            pg.draw.circle(frame, "#d4aa75", (464, 452), 17, 2)
            pg.draw.circle(frame, "#edcf95", (464, 452), 8, 2)
        return frame

    @staticmethod
    def terminal(name):
        warm = name == "recognition"
        panel = pg.Surface(PIXEL_SIZE).convert()
        panel.fill("#262218" if warm else "#111b27")
        for y in range(0, 360, 4):
            art.line(panel, "#28261e" if warm else "#141f2a", (0, y), (639, y))
        edge = "#a7834d" if warm else "#506c80"
        art.rect(panel, edge, 112, 70, 416, 161)
        art.rect(panel, "#242331" if warm else "#172431", 117, 75, 406, 151)
        art.rect(panel, edge, 132, 92, 376, 3)
        if warm:
            art.ellipse(panel, "#b39864", (293, 108, 55, 55))
            art.ellipse(panel, "#6a563a", (299, 114, 43, 43))
            art.polygon(panel, "#b39864", [(315, 141), (321, 123), (327, 141), (342, 143), (321, 151), (301, 143)])
        for y in range(173 if warm else 111, 215, 11):
            art.rect(panel, "#645b50" if warm else "#3a5567", 155, y, 105 + (y % 5) * 36, 3)
        return pg.transform.scale(panel, (WIDTH, HEIGHT))

    def memory(self, person):
        if person not in self.memories:
            artboard = replacement(f"memory_{person.lower()}", (332, 192))
            if artboard is None:
                artboard = self.illustration(person)
            self.memories[person] = pg.transform.scale(artboard, (498, 288))
        return self.memories[person]

    def illustration(self, person):
        light, shadow = {
            "Rs": ("#e1aa73", "#333443"), "Lula": ("#b3c7bb", "#37464a"),
            "Echo": ("#e9bc80", "#604554"), "Saizo": ("#a6bbb7", "#374956"),
        }[person]
        frame = pg.Surface((332, 192)).convert()
        frame.fill(shadow)
        for size in range(146, 38, -4):
            fade = (146 - size) / 210
            color = pg.Color(shadow).lerp(pg.Color(light), fade)
            art.ellipse(frame, color, (166 - size, 89 - size // 2, size * 2, size))
        rng = Random(1148)
        for index in range(80):
            frame.set_at((rng.randrange(332), rng.randrange(192)), light if index % 5 == 0 else shadow)
        art.rect(frame, "#222632", 0, 141, 332, 51)
        art.line(frame, light, (0, 141), (331, 141))
        images = {
            "Rs": self.apartment.rs["right"][0], "Lula": self.apartment.lula["right"][0],
            "Echo": self.sunlight.echo["left"][0], "Saizo": self.sunlight.saizo["left"][0],
        }
        portrait = pg.transform.scale_by(images[person], 4)
        frame.blit(portrait, portrait.get_rect(midbottom=(166, 155)))
        return frame
