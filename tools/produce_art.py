"""Rebuild the original production art without touching owner-approved sheets."""

from random import Random
from struct import pack
from unittest.mock import patch

import pygame as pg

from game import art
from game.assets import PORTRAIT_IDS, png
from game.finale_art import FinaleArt
from game.fonts import load_font
from game.session import Game
from game.story import ROOT
from settings import PIXEL_SIZE


INK, STEEL, SLATE, GOLD, RED = "#0d1117", "#1c2938", "#66788a", "#c6a46c", "#a63f4b"
OUTLINE = "#161a24"
ROOMS = {
    "apartment": "apartment", "night": "apartment_night", "sunlit": "sunlit_apartment",
    "campus": "campus", "campus_night": "campus_night", "lab": "lab", "lab_night": "lab_night",
    "restricted": "restricted", "room317": "room317", "loop317": "loop317",
    "campus_glitch": "campus_glitch", "lab_glitch": "lab_glitch", "control": "control",
}


def npc(direction, step, voss):
    frame = pg.Surface((24, 33), pg.SRCALPHA)
    coat, seam, skin, shade, hair, shine = (
        ("#35404c", "#626976", "#c69b83", "#9b7164", "#434149", "#8d8585") if voss else
        ("#365b5c", "#699d96", "#d39d7e", "#a97462", "#332630", "#68505a")
    )
    y = abs(step)
    side = direction in ("left", "right")
    back = direction == "up"
    art.ellipse(frame, (13, 17, 23, 105), (3, 27, 18, 5))
    for x, rise in ((7 - step, 0), (13 + step, y)):
        art.rect(frame, OUTLINE, x, 21, 5, 9 - rise)
        art.rect(frame, "#343944", x + 1, 23, 3, 5 - rise)
        art.rect(frame, "#777477", x - int(side), 29 - rise, 5 + side, 2)
    shoulder = 4 if voss else 5
    art.polygon(frame, OUTLINE, [(shoulder, 15 + y), (9, 11 + y), (16, 11 + y),
                                (23 - shoulder, 15 + y), (23 - shoulder, 23 + y), (shoulder, 23 + y)])
    art.polygon(frame, coat, [(shoulder + 1, 16 + y), (9, 13 + y), (16, 13 + y),
                             (22 - shoulder, 16 + y), (21 - shoulder, 22 + y), (shoulder + 1, 22 + y)])
    art.line(frame, seam, (shoulder + 2, 16 + y), (8, 14 + y))
    art.line(frame, OUTLINE, (12, 15 + y), (12, 22 + y))
    art.rect(frame, shade, shoulder + 1, 21 + y - step, 2, 2)
    if not back:
        art.polygon(frame, "#b9aaa1" if voss else "#c6bcaa", [(10, 13 + y), (15, 13 + y), (12, 17 + y)])
        art.rect(frame, "#70505d" if voss else GOLD, 12, 15 + y, 1, 4 if voss else 2)
        if not voss:
            art.rect(frame, "#b8bfac", 15, 18 + y, 2, 3)
    if not voss and (back or side):
        art.polygon(frame, hair, [(9, 6 + y), (12, 6 + y), (10, 13 + y),
                                  (6, 16 + y), (5, 13 + y), (8, 11 + y)])
        art.rect(frame, seam, 7, 10 + y, 3, 1)
    art.rect(frame, OUTLINE, 7, 3 + y, 11, 10)
    art.rect(frame, hair if back else shade, 8, 4 + y, 9, 8)
    if not back:
        art.rect(frame, skin, 10, 5 + y, 7, 6)
        if side:
            art.rect(frame, skin, 17, 8 + y, 2, 2)
            art.rect(frame, OUTLINE, 15, 7 + y, 2, 1)
        else:
            art.rect(frame, OUTLINE, 9, 7 + y, 2, 1)
            art.rect(frame, OUTLINE, 14, 7 + y, 2, 1)
        if voss:
            art.line(frame, "#6d6364", (8, 8 + y), (17, 8 + y))
            art.rect(frame, "#c8d0c8", 15, 8 + y, 2, 1)
            art.rect(frame, "#81675f", 12, 11 + y, 4, 1)
    art.polygon(frame, hair, [(6, 6 + y), (7, 3 + y), (10, 1 + y), (16, 2 + y),
                              (18, 4 + y), (16, 5 + y), (12, 4 + y), (8, 7 + y)])
    art.line(frame, shine, (8, 4 + y), (14, 2 + y))
    if back:
        art.rect(frame, hair, 8, 5 + y, 9, 6)
        art.line(frame, shine, (9, 5 + y), (9, 10 + y))
    return pg.transform.flip(frame, True, False) if direction == "left" else frame


def save_image(name, frame):
    pg.image.save(frame, ROOT / "images" / f"{name}.png")


def symbol(frame, x, y, size, color):
    pg.draw.lines(frame, color, True, [(x, y-size), (x+size, y), (x, y+size), (x-size, y)], 1)
    art.line(frame, color, (x, y-size//2), (x, y+size//4))
    art.rect(frame, color, x, y+size//2, 1, 1)


def sill(frame, perfect, night):
    glass = pg.Rect(297, 54, 110, 41)
    top, bottom = ("#839ca1", "#dabb8c") if perfect else (
        ("#17263d", "#374357") if night else ("#253b53", "#607084"))
    for y in range(glass.height):
        color = pg.Color(top).lerp(pg.Color(bottom), y / glass.height)
        art.line(frame, color, (glass.left, glass.top+y), (glass.right-1, glass.top+y))
    rng = Random(317)
    art.ellipse(frame, "#ffdea3" if perfect else "#a9bdcc", (368, 57, 18, 18))
    for x in range(298, 403, 7):
        height = rng.randrange(6, 25)
        art.rect(frame, "#635a59" if perfect else "#25364d", x, 95-height, 6, height)
        for y in range(99-height, 95, 5):
            if rng.randrange(3):
                art.rect(frame, "#b6a382" if perfect else "#758194", x+2, y, 2, 1)
    art.window_trim(frame)


def light_pool(frame, center, size, tint):
    """Paint a soft, static pool at native pixel resolution."""
    layer = pg.Surface(size)
    for band in range(20, 0, -1):
        bounds = pg.Rect(0, 0, size[0] * band // 20, size[1] * band // 20)
        bounds.center = layer.get_rect().center
        glow = [(channel * (21 - band) ** 2) // 400 for channel in tint]
        pg.draw.ellipse(layer, glow, bounds)
    frame.blit(layer, layer.get_rect(center=center), special_flags=pg.BLEND_RGB_ADD)


def floor_texture(frame, floor, seed):
    rng = Random(seed)
    for _ in range(floor.width * floor.height // 58):
        x = rng.randrange(floor.left + 2, floor.right - 10)
        y = rng.randrange(floor.top + 2, floor.bottom - 2)
        tone = frame.get_at((x, y))
        delta = rng.choice((-8, -5, 5, 8))
        color = [min(255, max(0, channel + delta)) for channel in tone[:3]]
        art.line(frame, color, (x, y), (x + rng.choice((0, 1, 3, 5)), y))


def elaborate_shell(room, area):
    frame = room.shell.copy()
    if not area.startswith("campus") and getattr(room, "room_light", None) is not None:
        frame.blit(room.room_light, (0, 0), special_flags=pg.BLEND_RGB_SUB)
    floor_texture(frame, room.floor, 317 + sum(map(ord, area)))
    if area in ("apartment", "night", "sunlit"):
        sill(frame, area == "sunlit", area == "night")
        for x, w in ((108, 100), (218, 53), (444, 109)):
            art.rect(frame, "#253442", x, 90, w, 3)
            art.line(frame, "#647179", (x, 90), (x+w-1, 90))
        for x, color, h in ((113, "#645462", 11), (119, "#7e6960", 13), (126, "#3b5269", 8),
                            (133, "#777668", 10), (144, "#514856", 12), (151, "#777072", 7)):
            art.rect(frame, color, x, 90-h, 5, h)
            art.line(frame, "#9e9690", (x+1, 92-h), (x+3, 92-h))
        art.rect(frame, "#121e29", 225, 64, 24, 20)
        pg.draw.rect(frame, "#7a7168", (226, 65, 22, 18), 1)
        symbol(frame, 236, 74, 5, SLATE)
        for x in (439, 450, 535, 545):
            art.rect(frame, "#3c4657", x, 94, 4, 1)
        clip = frame.get_clip()
        frame.set_clip(room.floor)
        light_pool(frame, (241, 130), (255, 190), (53, 26, 10))
        light_pool(frame, (357, 137), (200, 190), (25, 30, 43) if area != "sunlit" else (51, 36, 16))
        frame.set_clip(clip)
    elif area.startswith("campus"):
        rng = Random(489)
        for x in range(23, 618, 17):
            y = rng.choice((308, 316))
            if not 225 < x < 420:
                color = "#50616c" if area == "campus" else "#354756"
                art.line(frame, color, (x, y), (x+rng.randrange(3, 11), y))
        for x in (234, 396):
            for index in range(5):
                w = (5-index)*2
                art.line(frame, ("#879085" if area == "campus" else "#616070"),
                         (x-w, 157+index*3), (x+w, 157+index*3))
        for x in (107, 212, 425, 523):
            art.line(frame, "#576978", (x, 45), (x+16, 45))
        if area.endswith("glitch"):
            for x, y, w in ((102, 81, 36), (483, 61, 65), (440, 92, 15)):
                art.line(frame, "#624652", (x, y), (x+w, y))
        clip = frame.get_clip()
        frame.set_clip(room.floor.clip((16, 138, 608, 190)))
        for x, y in ((236, 151), (397, 151), (258, 284), (386, 284)):
            light_pool(frame, (x, y + 9), (130, 73), (38, 27, 16))
            for offset, length in ((8, 24), (11, 34), (14, 11), (20, 20)):
                art.line(frame, "#657368" if area == "campus" else "#5b5149",
                         (x-length//2, y+offset), (x+length//2, y+offset))
        frame.set_clip(clip)
    else:
        # These trims follow fixed wall planes and leave floor markers and collisions alone.
        warn = area in ("restricted", "room317", "loop317", "lab_glitch")
        edge, lamp = ("#594251", "#a85f64") if warn else ("#465565", "#8bafb2")
        for x in (51, 580):
            art.rect(frame, "#202834", x, 55, 6, 46)
            art.line(frame, edge, (x, 56), (x, 99))
            art.rect(frame, lamp, x+2, 63, 2, 9)
        for x in range(64, 575, 24):
            if area not in ("room317", "loop317") or not 80 < x < 350:
                art.rect(frame, edge, x, 98, 12, 2)
        for x in (58, 526):
            art.line(frame, edge, (x, 303), (x+52, 303))
            for offset in range(0, 45, 5):
                art.line(frame, edge, (x+offset, 309), (x+offset+3, 306))
        if area == "control":
            for x in (230, 385):
                art.rect(frame, "#121d27", x, 61, 25, 26)
                for y in range(65, 85, 4):
                    art.line(frame, lamp, (x+4, y), (x+19-y%5, y))
        clip = frame.get_clip()
        frame.set_clip(room.floor)
        if warn:
            for point in ((103, 140), (530, 177)):
                light_pool(frame, point, (225, 175), (50, 13, 20))
        else:
            light_pool(frame, (316, 142), (485, 175), (9, 18, 30))
        frame.set_clip(clip)
    return frame


def portrait(sprite, index):
    frame = pg.Surface((96, 96), pg.SRCALPHA)
    warm = index in (0, 1, 6)
    background = "#3c313b" if warm else "#203346"
    edge = "#967559" if warm else "#5b7e8f"
    art.rect(frame, background, 2, 2, 92, 92)
    for w in range(82, 20, -8):
        color = pg.Color(background).lerp(pg.Color(edge), (84-w)/110)
        art.ellipse(frame, color, (48-w//2, 39-w//3, w, w*2//3))
    pg.draw.rect(frame, edge, (2, 2, 92, 92), 1)
    crop = sprite.subsurface((0, 0, sprite.get_width(), 16)) if index < 5 else sprite
    zoom = pg.transform.scale_by(crop, 5 if index < 5 else 3)
    frame.set_clip((3, 3, 90, 90))
    frame.blit(zoom, zoom.get_rect(midtop=(48, 10 if index < 5 else 22)))
    frame.set_clip(None)
    art.line(frame, edge, (8, 86), (87, 86))
    return frame


def capture(room, **flags):
    frame = pg.Surface((1280, 720)).convert()
    room.draw(frame, 1.25, (), **flags)
    return pg.transform.scale(frame, PIXEL_SIZE)


def still(frame, accent=GOLD):
    result = frame.copy()
    pg.draw.rect(result, accent, (12, 19, 616, 313), 1)
    for x in (38, 602):
        symbol(result, x, 27, 5, accent)
    art.rect(result, INK, 0, 332, 640, 28)
    return result


def projected(frame, focus, accent):
    """Reframe a room around a diegetic detail, keeping its source pixels sharp."""
    shot = frame.subsurface(focus)
    return still(pg.transform.scale(shot, PIXEL_SIZE), accent)


def menu_art(campus):
    frame = pg.Surface(PIXEL_SIZE).convert()
    frame.fill(INK)
    vista = pg.transform.scale(campus.subsurface((192, 41, 365, 273)), (490, 368))
    frame.blit(vista, (211, 37))
    # A lit research entrance and its wet paving form the right-hand focal point.
    light_pool(frame, (383, 166), (285, 168), (67, 45, 28))
    light_pool(frame, (464, 259), (345, 214), (25, 35, 54))
    rng = Random(1148)
    for _ in range(180):
        x, y = rng.randrange(350, 638), rng.randrange(195, 336)
        shade = 58 + rng.randrange(23)
        art.line(frame, (shade, shade - 5, shade - 15), (x, y), (min(638, x + rng.randrange(1, 11)), y))
    veil = pg.Surface(PIXEL_SIZE, pg.SRCALPHA)
    for x in range(640):
        alpha = max(22, 255 - max(0, x-202)*3//4)
        pg.draw.line(veil, (9, 15, 24, alpha), (x, 0), (x, 359))
    frame.blit(veil, (0, 0))
    symbol(frame, 541, 102, 26, GOLD)
    return frame


def logos_and_icon():
    for word in ("unanswered", "answered"):
        logo = pg.Surface((320, 90), pg.SRCALPHA)
        small = load_font("IBMPlexMono-Regular.ttf", 13).render("T H E", False, GOLD)
        logo.blit(small, (5, 5))
        font = load_font("LibreCaslonText-Regular.ttf", 35)
        title = font.render(word.upper(), False, "#eee6d6")
        if title.get_width() > 308:
            title = pg.transform.scale(title, (308, title.get_height()))
        logo.blit(title, (4, 28))
        art.line(logo, GOLD, (4, 77), (149, 77))
        symbol(logo, 162, 77, 5, GOLD)
        art.line(logo, SLATE, (175, 77), (311, 77))
        save_image(f"logo_{word}", logo)
    icon = pg.Surface((32, 32), pg.SRCALPHA)
    art.rect(icon, "#141f2b", 1, 1, 30, 30)
    pg.draw.rect(icon, SLATE, (1, 1, 30, 30), 1)
    symbol(icon, 16, 16, 11, GOLD)
    save_image("icon", icon)
    data = (ROOT / "images" / "icon.png").read_bytes()
    (ROOT / "images" / "windows.ico").write_bytes(
        pack("<HHHBBBBHHII", 0, 1, 1, 32, 32, 0, 0, 1, 32, len(data), 22) + data
    )


def baseline_png(root, name, size, mode="opaque"):
    if name.endswith("_backdrop"):
        return None
    return png(root, name, size, mode)


def produce():
    for voss, name in ((True, "dr_voss"), (False, "mira")):
        save_image(f"npc_{name}", art.sprite_sheet(lambda direction, step: npc(direction, step, voss),
                                                  art.DIRECTIONS, (24, 33)))
    slot = ROOT / ".dev" / "production-art.json"
    with (patch("game.apartment.png", baseline_png), patch("game.night_apartment.png", baseline_png),
          patch("game.chapter_art.png", baseline_png), patch("game.finale_art.png", baseline_png)):
        source = Game(slot)
        for area, file in ROOMS.items():
            save_image(f"{file}_backdrop", elaborate_shell(source.room(area), area))
    game = Game(slot)
    apartments = game.apartment, game.room("sunlit")
    finale = FinaleArt(*apartments)
    sources = {
        "rs": apartments[0].rs["down"][0], "original_rs": apartments[0].rs["right"][0],
        "saizo": apartments[1].saizo["down"][0], "dr_voss": npc("down", 0, True),
        "mira": npc("down", 0, False), "lula": apartments[0].lula["right"][0],
        "echo": apartments[1].echo["left"][0],
    }
    for index, name in enumerate(PORTRAIT_IDS):
        save_image(f"portrait_{name}", portrait(sources[name], index))
    for name in ("Rs", "Lula", "Echo", "Saizo"):
        memory = finale.illustration(name)
        for corner in ((12, 12), (319, 12), (12, 179), (319, 179)):
            symbol(memory, *corner, 4, GOLD)
        save_image(f"memory_{name.lower()}", memory)
    feed = pg.Surface((112, 34)).convert()
    feed.fill(STEEL)
    art.rect(feed, "#293d4d", 27, 2, 58, 29)
    feed.blit(sources["original_rs"], (45, 1))
    for y in range(2, 34, 4):
        art.line(feed, "#425a65", (5, y), (30, y))
        art.line(feed, "#425a65", (82, y), (106, y))
    art.rect(feed, RED, 5, 5, 3, 2)
    save_image("original_rs_recording", feed)
    control = game.room("control")
    control.recording = feed
    night = game.room("night")
    night.echo_alpha = 255
    day = capture(game.room("campus"))
    save_image("menu_background", menu_art(game.room("campus_night").shell))
    shot = capture(night)
    if apartments[0].detailed:
        detail = apartments[0].shell
        save_image("dialogue_laptop_detail", projected(detail, (56, 61, 276, 155), GOLD))
        save_image("dialogue_phone_detail", projected(detail, (94, 157, 276, 155), "#83a7bb"))
    save_image("dialogue_echo_window", projected(shot, (235, 46, 225, 127), "#83a7bb"))
    save_image("dialogue_veritas_offer", still(capture(apartments[1])))
    scenes = (day, capture(game.room("lab")), shot, capture(game.room("room317"), diagnostic_power=True),
              capture(game.room("campus_glitch")), capture(control, recording=True), capture(apartments[1]))
    for index, (number, scene) in enumerate(zip(("i", "ii", "iii", "iv", "v", "vi", "vii"), scenes)):
        save_image(f"cinematic_chapter_{number}", still(scene, RED if index in (3, 4) else GOLD))
    for key in FinaleArt.LABELS:
        scene = finale.terminal(key) if key in ("recognition", "verification") else finale.room_frame(key)
        if key in ("recognition", "verification"):
            frame = pg.transform.scale(scene, PIXEL_SIZE)
            art.line(frame, SLATE, (138, 199), (501, 199))
            symbol(frame, 484, 108, 10, GOLD if key == "recognition" else RED)
        else:
            frame = pg.transform.scale(scene, PIXEL_SIZE)
        if key == "notification":
            frame = projected(frame, (128, 116, 320, 180), GOLD)
            notification = projected(apartments[0].shell, (94, 157, 276, 155), GOLD) if apartments[0].detailed else frame
            save_image("dialogue_opening_notification", notification)
        else:
            frame = still(frame, RED if key in ("loop", "verification") else GOLD)
        save_image(f"finale_{key}", frame)
    logos_and_icon()


if __name__ == "__main__":
    pg.display.init()
    pg.font.init()
    pg.display.set_mode((1, 1), pg.HIDDEN)
    try:
        produce()
    finally:
        pg.quit()
