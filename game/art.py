import math
from pathlib import Path
from random import Random

import pygame as pg

from game.assets import png

from settings import PIXEL_SIZE

ROOT = Path(__file__).resolve().parent.parent
WINDOW = pg.Rect(296, 53, 112, 43)
DIRECTIONS = ("down", "left", "right", "up")


def rect(surface, color, x, y, w, h):
    pg.draw.rect(surface, color, (x, y, w, h))


def line(surface, color, start, end, width=1):
    pg.draw.line(surface, color, start, end, width)


def ellipse(surface, color, box):
    pg.draw.ellipse(surface, color, box)


def polygon(surface, color, points):
    pg.draw.polygon(surface, color, points)


def boards(surface, area):
    x, y, w, h = area
    rng = Random(317)
    colors = ("#25313e", "#283442", "#293645", "#2b3744", "#2c3946")
    for row, top in enumerate(range(y, y + h, 8)):
        offset = -(row * 17) % 65 - 65
        while offset < w:
            left = max(0, offset)
            right = min(w, offset + 65)
            if right > left:
                length = right - left
                rect(surface, rng.choice(colors), x + left, top, length, min(8, y + h - top))
                if top + 7 < y + h:
                    line(surface, "#202a35", (x + left, top + 7), (x + right - 1, top + 7))
                if length > 14 and top + 3 < y + h:
                    shift = rng.randrange(2, 8)
                    line(surface, "#303d4a", (x + left + shift, top + 3),
                         (x + left + shift + rng.randrange(3, length - shift), top + 3))
            offset += 65


def apartment_shell(room):
    surface = pg.Surface(PIXEL_SIZE).convert()
    surface.fill("#0c1118")
    x, y, w, h = room["floor"]
    rect(surface, "#111a24", x - 8, 45, w + 16, h + 68)
    rect(surface, "#344456", x, 49, w, y - 49)
    for top in range(50, y - 8):
        color = (34 + (top - 50) // 5, 48 + (top - 50) // 6, 64 + (top - 50) // 6)
        line(surface, color, (x, top), (x + w - 1, top))
    for column in range(x + 8, x + w, 16):
        line(surface, "#303e4e", (column, 50), (column, 94))
    rect(surface, "#171f2b", x, 96, w, 8)
    line(surface, "#465465", (x, 96), (x + w - 1, 96))
    boards(surface, room["floor"])
    rect(surface, "#131e2a", x - 5, 49, 5, y + h - 49)
    rect(surface, "#141f2b", x + w, 49, 5, y + h - 49)
    rect(surface, "#101923", x - 5, y + h, w + 10, 9)
    line(surface, "#3f4d5d", (x, y + h), (x + w - 1, y + h))

    # Rain glass and the buildings across the street.
    rect(surface, "#101823", 290, 49, 124, 52)
    pg.draw.rect(surface, "#687989", (292, 50, 120, 50), 2)
    pg.draw.rect(surface, "#1a293d", WINDOW)
    rng = Random(71)
    for left in range(298, 407, 7):
        height = rng.randrange(8, 32)
        rect(surface, rng.choice(("#263d56", "#24364c", "#30445a")), left, 95 - height, 6, height)
        for tier in range(99 - height, 93, 5):
            if rng.random() < 0.45:
                rect(surface, rng.choice(("#776e60", "#54677d")), left + 2, tier, 2, 1)
    window_trim(surface)
    rect(surface, "#506378", 288, 99, 128, 3)
    line(surface, "#6a7c8e", (288, 99), (415, 99))
    # Curtains, wall print and threshold.
    polygon(surface, "#222d3c", [(285, 50), (298, 50), (290, 98), (275, 98)])
    polygon(surface, "#252f40", [(405, 50), (420, 50), (429, 98), (413, 98)])
    line(surface, "#3a475a", (290, 52), (281, 95), 2)
    line(surface, "#3a475a", (415, 52), (422, 95), 2)
    rect(surface, "#695647", 470, 58, 47, 31)
    rect(surface, "#232e3e", 472, 60, 43, 27)
    polygon(surface, "#435469", [(473, 83), (486, 69), (495, 77), (500, 71), (514, 83)])
    rect(surface, "#9b8470", 502, 64, 4, 4)
    rect(surface, "#475362", 294, 313, 60, 5)
    rect(surface, "#202a36", 299, 305, 50, 9)
    for column in range(301, 348, 4):
        line(surface, "#364351", (column, 307), (column, 311))
    rug(surface)
    return surface


def window_trim(surface):
    rect(surface, "#293a50", 350, 53, 3, 43)
    line(surface, "#586a7e", (350, 54), (350, 95))
    rect(surface, "#3b4d62", 296, 76, 112, 2)


def rug(surface):
    polygon(surface, "#141c27", [(124, 184), (290, 184), (299, 268), (126, 268)])
    polygon(surface, "#47424b", [(126, 181), (287, 181), (295, 263), (122, 263)])
    polygon(surface, "#6a5556", [(132, 186), (282, 186), (288, 257), (129, 257)])
    polygon(surface, "#3f3c49", [(136, 189), (278, 189), (284, 253), (133, 253)])
    for row in range(195, 252, 8):
        for column in range(139 + (row % 3) * 4, 278, 12):
            polygon(surface, "#524955", [(column, row - 2), (column + 3, row), (column, row + 2), (column - 3, row)])
    for column in range(126, 294, 4):
        line(surface, "#766465", (column, 262), (column, 265 + column % 3))


def furniture_images(room):
    makers = {"desk": desk, "shelf": shelf, "bed": bed, "sofa": sofa,
              "table": table, "nightstand": nightstand, "plant": plant}
    pieces = []
    for item in room["furniture"]:
        x, y, w, h = item["box"]
        surface = pg.Surface((w + 12, h + 30), pg.SRCALPHA)
        makers[item["kind"]](surface, w, h)
        pieces.append((y + h, surface, (x - 4, y - 22)))
    return pieces


def contact_shadows(floor, furniture):
    """Cache floor shadows behind furniture, without changing its depth or collision."""
    layer = pg.Surface(PIXEL_SIZE, pg.SRCALPHA)
    layer.set_clip(floor)
    for box in furniture:
        for offset, alpha in ((17, 18), (12, 31), (7, 48)):
            pg.draw.polygon(layer, (5, 9, 15, alpha), (
                (box.left + 2, box.bottom - 5), (box.right - 2, box.bottom - 5),
                (box.right + offset, box.bottom + offset // 2),
                (box.left + offset, box.bottom + offset // 2),
            ))
    layer.set_clip(None)
    return layer


def wood(surface, w, h, top):
    rect(surface, "#141923", 6, 23, w + 3, h + 2)
    rect(surface, "#59483f", 4, 22, w, h)
    rect(surface, "#806959", 4, 22, w, top)
    line(surface, "#a18a70", (5, 22), (w + 2, 22))
    rect(surface, "#3b3031", 6, 24 + top, w - 4, max(1, h - top - 5))
    for column in (7, w - 3):
        rect(surface, "#372d30", column, 22 + h - 5, 3, 6)
    rng = Random(w)
    for _ in range(w // 4):
        x = rng.randrange(6, w - 1)
        y = rng.randrange(24, 21 + top)
        line(surface, "#796151", (x, y), (min(w + 2, x + rng.randint(2, 10)), y))


def desk(surface, w, h):
    wood(surface, w, h, 25)
    # Frame with a tabby portrait.
    rect(surface, "#35292a", 17, 16, 17, 22)
    rect(surface, "#bc9566", 18, 16, 15, 20)
    rect(surface, "#4a4b4e", 20, 18, 11, 15)
    polygon(surface, "#ad8568", [(21, 29), (21, 22), (25, 24), (29, 22), (30, 30), (26, 32)])
    rect(surface, "#654e46", 24, 24, 3, 2)
    rect(surface, "#ddba93", 24, 28, 4, 2)
    # Laptop lid, terminal lines and keyboard.
    rect(surface, "#151e2b", 70, 12, 40, 23)
    rect(surface, "#54637a", 71, 12, 38, 2)
    rect(surface, "#274963", 73, 15, 34, 17)
    rect(surface, "#47728c", 73, 15, 34, 3)
    for y, w_line in ((21, 15), (24, 23), (27, 19)):
        rect(surface, "#8db2c7", 77, y, w_line, 1)
    polygon(surface, "#a0aab2", [(71, 33), (109, 33), (116, 42), (65, 42)])
    polygon(surface, "#394756", [(73, 34), (108, 34), (112, 39), (69, 39)])
    for x in range(73, 111, 4):
        line(surface, "#6d7987", (x, 36), (x, 37))
    # Brass lamp, loose papers and cup.
    ellipse(surface, "#b29064", (128, 40, 20, 5))
    line(surface, "#cfab72", (138, 41), (138, 13), 2)
    polygon(surface, "#d9a963", [(127, 14), (132, 5), (144, 5), (150, 14)])
    rect(surface, "#f1cf8b", 127, 14, 23, 2)
    polygon(surface, "#c0b49b", [(41, 28), (57, 27), (60, 40), (44, 42)])
    line(surface, "#877e77", (45, 32), (55, 31))
    line(surface, "#877e77", (46, 35), (56, 34))
    ellipse(surface, "#b6af98", (156, 31, 9, 8))
    ellipse(surface, "#524541", (158, 32, 5, 4))
    rect(surface, "#374759", 7, 35, 24, 7)
    rect(surface, "#697c84", 9, 36, 21, 2)
    line(surface, "#ae9a7c", (11, 40), (26, 40))
    line(surface, "#434046", (112, 28), (121, 27))
    line(surface, "#434046", (121, 27), (123, 24))


def shelf(surface, w, h):
    wood(surface, w, h, 14)
    rect(surface, "#624f45", 4, 5, w, 17)
    rect(surface, "#241f28", 7, 7, w - 6, 23)
    for x, height, color in ((10, 14, "#756766"), (15, 17, "#636d82"), (20, 12, "#a58c65"),
                              (24, 16, "#8e665f"), (32, 18, "#566e79"), (38, 13, "#a39178")):
        rect(surface, color, x, 27 - height, 4, height)
        rect(surface, "#262c39", x, 24, 4, 1)
    line(surface, "#937a65", (5, 30), (w + 2, 30))
    rect(surface, "#67594c", 11, 36, w - 14, 12)
    rect(surface, "#a39076", 25, 40, 8, 2)


def bed(surface, w, h):
    rect(surface, "#151b26", 7, 24, w, h + 3)
    rect(surface, "#6f5b53", 4, 14, w, h + 8)
    rect(surface, "#998372", 4, 14, w, 3)
    rect(surface, "#9da5a5", 9, 28, w - 10, h - 13)
    for x in (15, 58):
        rect(surface, "#697782", x, 32, 38, 18)
        rect(surface, "#bac1ba", x + 1, 30, 35, 16)
        line(surface, "#d0d0c2", (x + 3, 31), (x + 32, 31))
    rect(surface, "#425569", 7, 52, w - 6, h - 36)
    rect(surface, "#79808a", 7, 51, w - 6, 8)
    line(surface, "#a0a4a4", (8, 51), (w, 51))
    for x in range(12, w, 7):
        line(surface, "#516577", (x, 61), (x + 1, h + 13))
    for y in (70, 75, 84, 89):
        line(surface, "#647081", (9, y), (w - 1, y))
    for x in range(16, w - 4, 7):
        rect(surface, "#84919b", x, 76, 2, 1)
    rect(surface, "#354358", 7, h - 1, w - 6, 15)
    for y in range(h + 1, h + 14, 3):
        line(surface, "#566474", (8, y), (w, y))
    rect(surface, "#57474a", 4, h + 18, w, 4)


def sofa(surface, w, h):
    rect(surface, "#18202b", 5, 24, w + 4, h + 1)
    rect(surface, "#3a404e", 4, 22, w, h)
    rect(surface, "#4c5563", 4, 22, 13, h)
    rect(surface, "#6a7480", 4, 22, 3, h)
    for y in (29, 68):
        rect(surface, "#626b76", 19, y, 29, 36)
        line(surface, "#74808b", (20, y), (46, y))
        rect(surface, "#505a66", 43, y + 2, 5, 32)
    for y in (24, 104):
        rect(surface, "#515967", 16, y, 36, 7)
        line(surface, "#737c86", (16, y), (50, y))
    polygon(surface, "#967a70", [(20, 38), (32, 35), (38, 50), (25, 54)])
    line(surface, "#b29480", (21, 39), (25, 52))


def table(surface, w, h):
    wood(surface, w, h, 30)
    rect(surface, "#3c4d5a", 13, 30, 18, 13)
    line(surface, "#8f9ca1", (14, 41), (30, 41))
    rect(surface, "#c1a284", 20, 25, 12, 10)
    rect(surface, "#796a68", 21, 27, 10, 1)
    rect(surface, "#171c27", 73, 33, 10, 17)
    rect(surface, "#3c546d", 74, 35, 8, 12)
    rect(surface, "#b0cbce", 75, 37, 6, 2)
    rect(surface, "#91a1a9", 77, 48, 2, 1)
    ellipse(surface, "#685749", (46, 29, 13, 8))
    ellipse(surface, "#9e9381", (47, 29, 10, 6))
    ellipse(surface, "#483c36", (49, 30, 6, 4))


def nightstand(surface, w, h):
    wood(surface, w, h, 19)
    rect(surface, "#a79c86", 10, 25, 13, 10)
    ellipse(surface, "#72858d", (12, 26, 8, 8))
    line(surface, "#303d49", (16, 28), (16, 31))
    line(surface, "#303d49", (16, 31), (19, 31))


def plant(surface, w, h):
    ellipse(surface, "#1a242f", (4, 34, 21, 10))
    polygon(surface, "#8e7061", [(5, 27), (24, 27), (21, 42), (8, 42)])
    rect(surface, "#a17e6c", 4, 26, 21, 4)
    for tip, color in (((5, 11), "#617c72"), ((23, 9), "#758b77"), ((14, 3), "#87a08a"),
                       ((2, 18), "#4a6d66"), ((26, 16), "#53756e")):
        line(surface, "#526c65", (14, 28), tip, 2)
        polygon(surface, color, [tip, (tip[0] + 5, tip[1] + 1), (14, 25)])


def light_map():
    surface = pg.Surface(PIXEL_SIZE).convert()
    surface.fill((0, 0, 0))
    for cx, cy, rx, ry, color in (
        (245, 121, 161, 93, (29, 18, 7)),
        (245, 108, 52, 43, (33, 22, 10)),
        (355, 111, 148, 126, (5, 12, 25)),
        (192, 120, 66, 44, (4, 10, 17)),
    ):
        light = pg.Surface(PIXEL_SIZE).convert()
        light.fill((0, 0, 0))
        for step in range(40, 0, -1):
            radius = step / 40
            intensity = (1 - radius * 0.94) ** 2
            ellipse(light, tuple(round(value * intensity) for value in color),
                    (cx - rx * radius, cy - ry * radius, 2 * rx * radius, 2 * ry * radius))
        surface.blit(light, (0, 0), special_flags=pg.BLEND_RGB_ADD)
    return surface


def rs_frame(direction, step):
    surface = pg.Surface((24, 33), pg.SRCALPHA)
    ellipse(surface, (10, 15, 23, 125), (2, 26, 20, 6))
    bob = abs(step) % 2
    outline = "#141a25"
    hair = "#201d27"
    coat = "#394653"
    skin = "#bd9176"
    shadow = "#9c715f"
    if direction in ("left", "right"):
        rect(surface, outline, 8, 20, 10, 10)
        rect(surface, "#333b49", 9, 21, 8, 6)
        rect(surface, "#77818b", 7 - step, 29, 5, 2)
        rect(surface, "#9c9b93", 13 + step, 28, 6, 2)
        polygon(surface, outline, [(6, 12 + bob), (16, 11 + bob), (20, 22 + bob), (5, 23 + bob)])
        polygon(surface, coat, [(8, 13 + bob), (15, 13 + bob), (17, 21 + bob), (7, 22 + bob)])
        line(surface, "#69737c", (11, 15 + bob), (12 + step, 20 + bob), 2)
        rect(surface, skin, 11 + step, 20 + bob, 3, 2)
        rect(surface, shadow, 10, 7 + bob, 7, 7)
        rect(surface, skin, 14, 6 + bob, 4, 6)
        rect(surface, "#d5a184", 17, 8 + bob, 2, 2)
        rect(surface, "#3c2c31", 16, 7 + bob, 2, 1)
        rect(surface, "#4c383a", 16, 11 + bob, 2, 2)
        polygon(surface, hair, [(8, 4 + bob), (11, 1 + bob), (16, 2 + bob), (18, 5 + bob),
                                (15, 6 + bob), (12, 11 + bob), (8, 10 + bob)])
        line(surface, "#45414a", (11, 4 + bob), (15, 3 + bob))
        return pg.transform.flip(surface, True, False) if direction == "left" else surface

    rect(surface, outline, 7, 19, 10, 10)
    for x, offset in ((7, step), (13, -step)):
        rect(surface, "#333b49", x, 21 + offset, 4, 7)
        rect(surface, "#626d78", x - 1, 28 + offset, 6, 2)
    polygon(surface, outline, [(5, 14 + bob), (9, 11 + bob), (15, 11 + bob),
                               (19, 14 + bob), (20, 23 + bob), (4, 23 + bob)])
    polygon(surface, coat, [(6, 15 + bob), (10, 12 + bob), (14, 12 + bob),
                            (18, 15 + bob), (17, 22 + bob), (7, 22 + bob)])
    line(surface, "#697480", (7, 15 + bob), (16, 15 + bob))
    if direction == "up":
        line(surface, "#282f3e", (12, 16 + bob), (12, 22 + bob))
        polygon(surface, hair, [(6, 6 + bob), (8, 2 + bob), (15, 1 + bob),
                                (18, 5 + bob), (17, 12 + bob), (10, 13 + bob), (7, 10 + bob)])
        line(surface, "#4b444a", (9, 4 + bob), (14, 3 + bob))
        return surface
    line(surface, "#202735", (12, 14 + bob), (12, 22 + bob))
    rect(surface, skin, 5, 21 + bob - step, 2, 3)
    rect(surface, shadow, 17, 21 + bob + step, 2, 3)
    rect(surface, shadow, 8, 6 + bob, 8, 8)
    rect(surface, skin, 9, 6 + bob, 7, 6)
    rect(surface, "#3a2a2d", 9, 8 + bob, 2, 1)
    rect(surface, "#3a2a2d", 14, 8 + bob, 2, 1)
    rect(surface, "#5a403c", 11, 11 + bob, 3, 1)
    rect(surface, "#4b3636", 12, 12 + bob, 2, 2)
    polygon(surface, hair, [(6, 7 + bob), (7, 3 + bob), (10, 1 + bob), (16, 2 + bob),
                            (18, 5 + bob), (17, 8 + bob), (13, 5 + bob), (8, 8 + bob)])
    line(surface, "#46404a", (8, 4 + bob), (14, 3 + bob))
    return surface


def lula_frame(direction, step):
    surface = pg.Surface((28, 18), pg.SRCALPHA)
    ellipse(surface, (10, 15, 22, 110), (3, 13, 23, 4))
    if step == 0:
        ellipse(surface, "#302a2d", (4, 7, 21, 9))
        ellipse(surface, "#6f6056", (5, 7, 16, 7))
        for x in (8, 12, 16):
            line(surface, "#483d3b", (x, 8), (x + 1, 11))
        polygon(surface, "#554540", [(17, 10), (18, 5), (21, 7), (24, 6), (25, 12), (22, 15), (18, 13)])
        ellipse(surface, "#ddd6c3", (19, 12, 6, 3))
        line(surface, "#282631", (22, 10), (23, 10))
        line(surface, "#8c7865", (10, 15), (18, 14), 2)
        return pg.transform.flip(surface, True, False) if direction == "left" else surface
    tail_height = 5 - int(step == 1) * 2
    line(surface, "#322c31", (10, 10), (4, 8), 3)
    line(surface, "#554941", (4, 8), (2, tail_height), 2)
    ellipse(surface, "#302a2d", (6, 6, 16, 9))
    ellipse(surface, "#6f6056", (7, 6, 13, 7))
    for x in (9, 13, 16):
        line(surface, "#483d3b", (x, 7), (x + 1, 10))
    rect(surface, "#756257", 9 + step, 12, 3, 3)
    rect(surface, "#e1d9c5", 18 - step, 12, 3, 4)
    polygon(surface, "#554540", [(17, 9), (17, 3), (20, 6), (22, 5), (24, 3), (25, 11), (22, 14), (18, 12)])
    polygon(surface, "#ddd6c3", [(19, 11), (22, 10), (25, 11), (23, 14), (20, 14)])
    rect(surface, "#ada06d", 22, 8, 2, 1)
    rect(surface, "#594046", 24, 10, 1, 1)
    return pg.transform.flip(surface, True, False) if direction == "left" else surface


def sprite_sheet(draw_frame, directions, cell):
    sheet = pg.Surface((cell[0] * 3, cell[1] * len(directions)), pg.SRCALPHA)
    for row, direction in enumerate(directions):
        for col, step in enumerate((0, -1, 1)):
            sheet.blit(draw_frame(direction, step), (col * cell[0], row * cell[1]))
    return sheet


def load_sheet(name, directions, cell, draw_frame):
    size = (cell[0] * 3, cell[1] * len(directions))
    sheet = png(ROOT, name, size, "rgba")
    if sheet is None:
        sheet = sprite_sheet(draw_frame, directions, cell)
    return {
        direction: [sheet.subsurface((col * cell[0], row * cell[1], *cell)) for col in range(3)]
        for row, direction in enumerate(directions)
    }


class Rain:
    def __init__(self, width, height, count, seed):
        rng = Random(seed)
        self.width = width
        self.height = height
        self.drops = [
            (rng.uniform(0, width), rng.uniform(0, height), rng.uniform(37, 106), rng.randrange(3, 10))
            for _ in range(count)
        ]

    def draw(self, surface, elapsed, area):
        old_clip = surface.get_clip()
        surface.set_clip(area)
        for x, y, speed, length in self.drops:
            left = area.x + int((x - elapsed * speed * 0.21) % self.width)
            top = area.y + int((y + elapsed * speed) % self.height)
            color = "#72899d" if length >= 7 else "#52697f"
            line(surface, color, (left, top), (left - 2, top + length))
        surface.set_clip(old_clip)


def draw_mark(surface, point, elapsed, active):
    x, y = point
    y += round(math.sin(elapsed * 3) * 2)
    pg.draw.circle(surface, "#202a35", (x, y), 4)
    pg.draw.circle(surface, "#b8d0d5" if active else "#829caa", (x, y), 3, 1)
