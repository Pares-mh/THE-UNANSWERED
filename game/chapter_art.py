"""Cached procedural scenery for Chapter I's two locations."""

from functools import partial
from random import Random

import pygame as pg

from game import art
from game.assets import png
from game.apartment import Room
from game.art import ellipse, line, polygon, rect
from game.fonts import load_font
from settings import PIXEL_SIZE


def paving(surface, box, colors, seed, cell=(25, 12)):
    rng = Random(seed)
    clip = surface.get_clip()
    surface.set_clip(box)
    x, y, w, h = box
    for row, top in enumerate(range(y, y + h, cell[1])):
        for left in range(x - (row % 2) * (cell[0] // 2), x + w, cell[0]):
            rect(surface, rng.choice(colors), left, top, cell[0] - 1, cell[1] - 1)
            line(surface, colors[-1], (left + 1, top + 1), (left + 8, top + 1))
    surface.set_clip(clip)


def facade(surface, box, door, lit):
    x, y, w, h = box
    front = y + h - 4
    rect(surface, "#202a36", x + 4, front - 4, w + 8, 11)
    rect(surface, "#323944", x, y - 33, w, h + 32)
    for top in range(y - 16, front, 6):
        line(surface, "#434a53", (x + 1, top), (x + w - 2, top))
        for left in range(x + 5 + top % 4, x + w - 1, 13):
            line(surface, "#283541", (left, top), (left, top + 4))
    polygon(surface, "#202d3c", [(x - 3, y - 20), (x + 7, y - 39),
                                (x + w - 9, y - 39), (x + w + 4, y - 20)])
    for top in range(y - 37, y - 20, 4):
        line(surface, "#344254", (x + 8, top), (x + w - 9, top))
    rect(surface, "#536072", x - 3, y - 20, w + 7, 3)
    for left in range(x + 12, x + w - 23, 29):
        if abs(left + 9 - door) < 33:
            continue
        rect(surface, "#657080", left - 2, y + 2, 22, 28)
        rect(surface, "#192735", left, y + 4, 18, 23)
        rect(surface, "#425568", left + 2, y + 6, 14, 18)
        line(surface, "#6b7b89", (left + 8, y + 5), (left + 8, y + 25))
        line(surface, "#728492", (left, y + 13), (left + 17, y + 13))
        rect(surface, "#26303d", left - 3, y + 28, 24, 3)
    rect(surface, "#5a6774", door - 25, y - 7, 50, h + 5)
    rect(surface, "#18242e", door - 21, y + 1, 42, h - 3)
    rect(surface, "#605749" if lit else "#354b5c", door - 18, y + 5, 36, h - 10)
    for left in (door - 16, door + 2):
        rect(surface, "#a29169" if lit else "#526779", left, y + 8, 14, 19)
        line(surface, "#80909a", (left + 2, y + 10), (left + 11, y + 10))
        line(surface, "#d2b17a" if lit else "#647382", (left + 11, y + 30), (left + 11, y + 34))
    for offset in range(3):
        rect(surface, ("#556371", "#3b4b5a", "#2d3f4d")[offset],
             door - 26 - offset * 3, front + offset * 3, 52 + offset * 6, 3)
    rect(surface, "#80919c", door - 22, y - 9, 44, 2)


def planter(surface, box, seed):
    rng = Random(seed)
    x, y, w, h = box
    ellipse(surface, "#243a42", (x - 10, y + 8, w + 23, h))
    rect(surface, "#57646b", x, y + 8, w, h - 8)
    rect(surface, "#253738", x + 4, y + 10, w - 8, h - 16)
    line(surface, "#34434d", (x, y + h - 3), (x + w, y + h - 3), 3)
    for _ in range(105):
        left = rng.randrange(x + 5, x + w - 8)
        top = rng.randrange(y + 12, y + h - 10)
        rect(surface, rng.choice(("#314641", "#486052", "#57705e", "#2c4746")),
             left, top, rng.randrange(1, 5), rng.randrange(1, 3))
    for cx in (x + 31, x + w - 31):
        ellipse(surface, "#25383d", (cx - 23, y + 17, 55, 18))
        polygon(surface, "#37393b", [(cx - 3, y + 29), (cx - 2, y - 2),
                                     (cx + 2, y - 7), (cx + 3, y + 28)])
        for _ in range(45):
            dx, dy = rng.randrange(-23, 24), rng.randrange(-24, 11)
            if (dx / 24) ** 2 + ((dy + 6) / 19) ** 2 < 1:
                ellipse(surface, rng.choice(("#233c3d", "#2b4646", "#385753", "#456459")),
                        (cx + dx - 4, y + dy - 3, 9, 7))


def campus(room):
    surface = pg.Surface(PIXEL_SIZE).convert()
    surface.fill("#1a2934")
    for y in range(32, 333):
        line(surface, (35 + y // 36, 49 + y // 26, 57 + y // 20), (12, y), (628, y))
    paving(surface, (16, 88, 608, 240), ("#334956", "#364c59", "#3a505c", "#415562"), 21)
    polygon(surface, "#506475", [(251, 144), (388, 144), (413, 327), (229, 327)])
    paving(surface, (230, 151, 181, 176), ("#465969", "#4b5e6d", "#4d6170", "#526573"), 6)
    rng = Random(742)
    for _ in range(170):
        x, y = rng.randrange(22, 612), rng.randrange(140, 327)
        line(surface, rng.choice(("#526b77", "#405968", "#314954")), (x, y),
             (min(622, x + rng.randrange(3, 19)), y))
    for box, door in zip(room["furniture"][:3], (117, 320, 572)):
        facade(surface, box["box"], door, door == 320)
    for piece, seed in zip(room["furniture"][3:5], (223, 314)):
        planter(surface, piece["box"], seed)
    x, y, w, h = room["furniture"][5]["box"]
    ellipse(surface, "#273d48", (x - 12, y + 8, w + 32, 21))
    rect(surface, "#536369", x + 5, y + 2, w - 10, 7)
    for left in range(x + 8, x + w - 5, 33):
        rect(surface, "#1a2936", left, y - 14, 3, 31)
    polygon(surface, "#293d4c", [(x - 4, y - 13), (x + 8, y - 26),
                                 (x + w - 8, y - 26), (x + w + 4, y - 13)])
    for left in range(x + 10, x + w - 2, 7):
        line(surface, "#425969", (left, y - 25), (left - 5, y - 15))
    rect(surface, "#536776", x - 4, y - 13, w + 8, 2)
    for entry in room["furniture"][6:]:
        left, top, _, _ = entry["box"]
        ellipse(surface, "#4f6269", (left - 17, top - 5, 38, 14))
        ellipse(surface, "#354550", (left - 3, top + 1, 22, 7))
        rect(surface, "#253340", left + 2, top - 27, 3, 32)
        rect(surface, "#705e4e", left - 3, top - 29, 13, 5)
        rect(surface, "#ceb587", left - 1, top - 27, 9, 2)
    if not room.get("missing_directory"):
        rect(surface, "#263746", 281, 226, 15, 15)
        rect(surface, "#596c71", 279, 223, 19, 8)
        for top in (225, 228):
            line(surface, "#acb0a0", (282, top), (294, top))
    return surface, [], [], None


def monitor(surface, x, y, color):
    rect(surface, "#161f29", x, y, 33, 19)
    rect(surface, "#526170", x + 1, y + 1, 31, 17)
    rect(surface, "#203740", x + 3, y + 3, 27, 13)
    for offset, length in ((5, 15), (8, 20), (11, 11)):
        rect(surface, color, x + 6, y + offset, length, 1)
    rect(surface, "#1b252f", x + 14, y + 18, 5, 4)
    rect(surface, "#87939b", x + 8, y + 22, 17, 2)
    rect(surface, "#2d3947", x + 5, y + 27, 23, 5)
    line(surface, "#7a8390", (x + 7, y + 28), (x + 25, y + 28))


def lab(room):
    surface = pg.Surface(PIXEL_SIZE).convert()
    surface.fill("#121923")
    rect(surface, "#243440", 39, 46, 562, 286)
    rect(surface, "#384956", 45, 48, 550, 56)
    for left in range(46, 595, 12):
        line(surface, "#32404b", (left, 49), (left, 103))
    for left, width in ((75, 139), (231, 136), (402, 167)):
        rect(surface, "#697984", left, 57, width, 35)
        rect(surface, "#253945", left + 2, 59, width - 4, 30)
        rect(surface, "#344d5b", left + 5, 62, width - 10, 23)
        for dx in range(16, width - 10, 31):
            line(surface, "#56717d", (left + dx, 62), (left + dx - 12, 84))
        line(surface, "#627781", (left + 3, 85), (left + width - 4, 85))
    paving(surface, tuple(room["floor"]), ("#36454e", "#394852", "#3c4b54", "#45545b"), 17, (31, 23))
    rect(surface, "#5f6060", 450, 106, 3, 85)
    rect(surface, "#5f6060", 450, 189, 143, 2)
    for x in range(455, 594, 10):
        line(surface, "#a18c64", (x, 190), (x + 3, 188), 2)
    rect(surface, "#738089", 289, 320, 59, 8)
    rect(surface, "#293b45", 293, 322, 51, 6)

    light = pg.Surface(PIXEL_SIZE).convert()
    light.fill("black")
    for cx, cy, tint in ((143, 127, (10, 27, 31)), (152, 240, (8, 18, 26)),
                         (470, 252, (24, 19, 10)), (323, 117, (10, 16, 19))):
        for ring in range(18, 0, -1):
            ellipse(light, tuple(round(value * (1 - ring / 21)) for value in tint),
                    (cx - ring * 5, cy - ring * 3, ring * 10, ring * 6))
    surface.blit(light, (0, 0), special_flags=pg.BLEND_RGB_ADD)

    pieces, lights = [], []
    for item in room["furniture"]:
        x, y, w, h = item["box"]
        kind = item["kind"]
        image = pg.Surface((w + 12, h + 25), pg.SRCALPHA)
        ellipse(image, (13, 20, 27, 120), (1, h + 9, w + 10, 14))
        if kind == "rack":
            rect(image, "#19232e", 1, 0, w + 1, h + 13)
            rect(image, "#586574", 3, 0, w - 3, 7)
            rect(image, "#303e4c", 4, 7, w - 7, h + 2)
            for top in range(13, h + 6, 11):
                rect(image, "#1a2632", 6, top, w - 11, 8)
                for stripe in (2, 4, 6):
                    line(image, "#3d5062", (8, top + stripe), (20, top + stripe))
                lights.append((x + 24, y - 13 + top + 4))
                rect(image, "#70818d", 21, top + 2, 2, 1)
                rect(image, "#3f4b55", 21, top + 5, 2, 1)
        elif kind == "chair":
            rect(image, "#24303b", 4, 13, w - 6, h)
            rect(image, "#626876", 5, 11, w - 8, 6)
            rect(image, "#414d5c", 6, 20, w - 10, 8)
            line(image, "#6d7b83", (3, h + 14), (w - 1, h + 14))
        else:
            rect(image, "#242d35", 1, 12, w, h + 1)
            rect(image, "#555854" if kind == "briefing" else "#526471", 1, 10, w, h - 5)
            rect(image, "#73716a" if kind == "briefing" else "#72818c", 2, 10, w - 2, 2)
            line(image, "#3b4550", (2, h + 4), (w - 1, h + 4))
            if kind in ("terminal", "workstation"):
                for offset, tint in ((10, "#76aeb1"), (53, "#678faa")):
                    monitor(image, offset, 0, tint)
                    lights.append((x + offset + 30, y + 1))
                rect(image, "#23323d", w - 16, 14, 11, 18)
                rect(image, "#a6a697", w - 25, 27, 12, 8)
                for top in (18, 21, 25):
                    line(image, "#556875", (w - 13, top), (w - 8, top))
                line(image, "#29313b", (w - 24, 30), (w - 17, 30))
            elif kind == "bench":
                for offset in (11, 43, 75):
                    rect(image, "#273541", offset, 6, 24, 15)
                    rect(image, "#485b65", offset + 2, 8, 20, 6)
                    rect(image, "#95ae7e", offset + 4, 9, 11, 2)
                    line(image, "#22303a", (offset + 15, 21), (offset + 22, 28))
                ellipse(image, "#bbb5a5", (104, 21, 9, 9))
                for position in (9, 41, 73):
                    rect(image, "#c2a274", position, 24, 8, 2)
            else:
                for offset, color in ((14, "#b9b9a8"), (43, "#c7bb9f"), (84, "#939187"), (107, "#c6c1b2")):
                    rect(image, color, offset, 15 + offset % 7, 20, 14)
                    for top in range(18 + offset % 7, 27 + offset % 7, 3):
                        line(image, "#747976", (offset + 2, top), (offset + 14, top))
        pieces.append((y + h, image, (x, y - 13)))
    return surface, pieces, lights, light


def npc_frame(color, direction, step):
    image = art.rs_frame(direction, step)
    for y in range(12, 24):
        for x in range(4, 21):
            if image.get_at((x, y))[:3] == (57, 70, 83):
                image.set_at((x, y), color)
    return image


class InvestigationRoom(Room):
    COATS = {"saizo": "#546944", "mira": "#507b7c", "dr_voss": "#817365"}

    def __init__(self, name, room, rs):
        super().__init__(room)
        self.rs = rs
        outdoors = name in ("campus", "campus_night", "campus_glitch")
        self.shell, self.pieces, self.lights, self.room_light = (campus if outdoors else lab)(room)
        self.shadows = None if outdoors else art.contact_shadows(self.floor, self.furniture)
        self.external_shell = False
        self.rain_area = pg.Rect(16, 33, 608, 295) if name == "campus" else pg.Rect((0, 0), PIXEL_SIZE)
        self.rain = art.Rain(*self.rain_area.size, 96 if name == "campus" else 138, 742) if outdoors else None
        self.name = name
        self.recurrence = name in ("loop317", "campus_glitch", "lab_glitch")
        if name in ("campus_night", "lab_night", "restricted", "room317"):
            tint = (114, 132, 164) if name.endswith("_night") else (153, 85, 106)
            self.shell.fill(tint, special_flags=pg.BLEND_RGB_MULT)
            if not outdoors:
                for _, image, _ in self.pieces:
                    image.fill((165, 144, 159, 255), special_flags=pg.BLEND_RGBA_MULT)
        if name == "lab_night":
            self.paint_door(433, "#536273")
        elif name == "restricted":
            self.paint_door(320, "#744758")
            self.paint_conduit()
        elif name == "room317":
            self.paint_conduit()
            rect(self.shell, "#191926", 85, 59, 258, 31)
            rect(self.shell, "#3b2d41", 87, 61, 254, 27)
            for x in range(94, 333, 47):
                rect(self.shell, "#242436", x, 65, 36, 17)
                line(self.shell, "#634953", (x + 4, 80), (x + 30, 80))
        elif self.recurrence:
            tint = (132, 143, 171) if outdoors else (150, 139, 162)
            self.shell.fill(tint, special_flags=pg.BLEND_RGB_MULT)
            if name == "loop317":
                self.paint_conduit()
                rect(self.shell, "#3a3546", 373, 109, 22, 28)
                rect(self.shell, "#171b25", 376, 111, 16, 23)
                for y in range(115, 132, 4):
                    line(self.shell, "#675b68", (378, y), (390, y))
        elif name == "control":
            self.shell.fill((115, 133, 151), special_flags=pg.BLEND_RGB_MULT)
            rect(self.shell, "#1c2934", 212, 49, 216, 48)
            rect(self.shell, "#64717b", 218, 55, 204, 36)
            rect(self.shell, "#303b46", 222, 58, 196, 29)
            line(self.shell, "#3e4b54", (281, 86), (309, 58), 2)
            line(self.shell, "#3b4752", (299, 86), (327, 58), 2)
            self.recording = self.load_recording()
        self.load_backdrop(name)
        if self.recurrence:
            self.distortion = self.shell.subsurface((85, 75, 184, 6)).copy()
        if name == "campus_glitch":
            clock_font = load_font("IBMPlexMono-Regular.ttf", 11)
            self.clock_faces = tuple(clock_font.render(f"03:17:{second:02d}", False, "#d5b486")
                                     for second in range(3))
        self.monitor_faces = [
            pg.Rect(x + offset + 3, y - 10, 27, 13)
            for item in room["furniture"] if item["kind"] == "terminal"
            for x, y, _, _ in (item["box"],)
            for offset in (10, 53)
        ]
        self.archive_screens = []
        if name == "lab":
            for tint in ("#87adab", "#75999b"):
                image = pg.Surface((33, 32), pg.SRCALPHA)
                monitor(image, 0, 0, tint)
                self.archive_screens.append((154, image, (304, 100)))
        self.people = []
        for item in room["objects"]:
            if "actor" in item:
                actor = item["actor"]
                frames = art.load_sheet(f"npc_{actor}", art.DIRECTIONS, (24, 33),
                                        partial(npc_frame, self.COATS[actor]))
                piece = self.sprite_piece(frames, "down", 0, pg.Vector2(item["point"]), (12, 30))
                self.people.append((item["id"], piece))
        self.reset()

    def load_backdrop(self, name):
        if self.install_detailed_art(name):
            self.external_shell = True
            return
        replacement = png(art.ROOT, f"{name}_backdrop", PIXEL_SIZE)
        if replacement is not None:
            self.shell = replacement
            self.external_shell = True

    def load_recording(self):
        image = png(art.ROOT, "original_rs_recording", (112, 34), "alpha")
        if image is not None:
            return image
        image = pg.Surface((112, 34)).convert()
        image.fill("#222f3b")
        for y in range(2, 34, 3):
            line(image, "#2e3f4a", (0, y), (111, y))
        portrait = self.rs["down"][0].copy()
        portrait.fill((173, 191, 205, 255), special_flags=pg.BLEND_RGBA_MULT)
        image.blit(portrait, (44, 5))
        rect(image, "#ae8779", 7, 6, 3, 2)
        rect(image, "#4b6173", 89, 24, 15, 2)
        return image

    def paint_door(self, x, frame):
        rect(self.shell, frame, x - 23, 54, 46, 52)
        rect(self.shell, "#131723", x - 20, 57, 40, 48)
        rect(self.shell, "#2f2d3e", x - 18, 59, 36, 43)
        line(self.shell, "#67616a", (x, 60), (x, 101))
        rect(self.shell, "#ab7668", x + 8, 84, 4, 2)

    def paint_conduit(self):
        for y in (94, 97, 100):
            line(self.shell, "#533542", (50, y), (590, y))
        for x in (64, 175, 465, 580):
            line(self.shell, "#462b40", (x, 57), (x, 106), 2)
            rect(self.shell, "#9c4952", x - 7, 96, 14, 4)
        for x in range(225, 420, 8):
            line(self.shell, "#65404b", (x, 313), (x + 4, 309))

    def draw(self, target, elapsed, marked, nearby=None, hidden=(), archive=False, diagnostic_power=False,
             recording=False):
        self.canvas.blit(self.shell, (0, 0))
        if self.external_shell and self.room_light is not None and not self.detailed:
            self.canvas.blit(self.room_light, (0, 0), special_flags=pg.BLEND_RGB_ADD)
        if self.shadows is not None and not self.detailed:
            self.canvas.blit(self.shadows, (0, 0))
        if self.recurrence and 7.8 < elapsed % 8.0 < 7.94:
            self.canvas.blit(self.distortion, (89, 75))
        if self.name == "campus_glitch":
            rect(self.canvas, "#212731", 249, 109, 59, 19)
            rect(self.canvas, "#4b555d", 250, 110, 57, 17)
            rect(self.canvas, "#212731", 251, 111, 55, 15)
            self.canvas.blit(self.clock_faces[int(elapsed) % 3], (253, 111))
        if self.name == "control":
            if recording:
                self.canvas.blit(self.recording, (264, 56))
            else:
                rect(self.canvas, "#b99373", 361, 73, 3, 2)
        player = self.sprite_piece(self.rs, self.facing, self.walk_time, self.position, (12, 30))
        visible_people = [piece for name, piece in self.people if name not in hidden]
        if archive and self.archive_screens:
            visible_people.append(self.archive_screens[int(elapsed % 9.5 > 9.2)])
        self.draw_pieces([*self.pieces, *visible_people, player])
        if self.name == "room317" and self.detailed and diagnostic_power:
            for x in (120, 163):
                rect(self.canvas, "#193238", x, 107, 27, 12)
                for y, length in ((109, 16), (112, 21), (115, 11)):
                    line(self.canvas, "#7caea4", (x + 3, y), (x + length, y))
        if self.name in ("room317", "lab_night") and not self.detailed:
            for screen in self.monitor_faces:
                if self.name == "room317" and not diagnostic_power:
                    pg.draw.rect(self.canvas, "#20202b", screen)
                elif elapsed % 7.5 > 7.25:
                    line(self.canvas, "#667476", (screen.left, screen.centery), (screen.right - 1, screen.centery))
        for index, (x, y) in enumerate(() if self.detailed else self.lights):
            palette = ("#b18682", "#78525d") if self.name in ("restricted", "room317") else ("#9dc39a", "#45685f")
            color = palette[(int(elapsed * 3) + index * 3) % 7 >= 4]
            rect(self.canvas, color, x, y, 2, 1)
        if self.rain:
            if self.name in ("campus_night", "campus_glitch") or "home_gate" not in hidden:
                rect(self.canvas, "#435864", 296, 319, 48, 4)
                line(self.canvas, "#9b8870", (296, 322), (344, 322))
                polygon(self.canvas, "#b7a383", [(315, 313), (325, 313), (320, 317)])
            self.rain.draw(self.canvas, elapsed, self.rain_area)
        self.draw_markers(elapsed, marked, nearby)
        self.present(target)
