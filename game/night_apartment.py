"""Chapter III lighting, props and non-solid feline actors."""

import pygame as pg

from game import art
from game.apartment import Apartment, Room
from game.assets import png
from game.fonts import load_font
from settings import PIXEL_SIZE


def echo_frame(direction, step):
    if step:
        frame = art.lula_frame(direction, step)
        frame.fill((255, 207, 175, 255), special_flags=pg.BLEND_RGBA_MULT)
        return frame
    frame = pg.Surface((28, 18), pg.SRCALPHA)
    art.ellipse(frame, (7, 11, 18, 135), (2, 13, 24, 5))
    art.polygon(frame, "#3d292a", [(4, 13), (5, 9), (10, 6), (15, 6), (17, 3), (22, 4),
                                  (24, 7), (23, 13), (19, 16), (5, 16)])
    art.ellipse(frame, "#93644d", (6, 7, 16, 9))
    art.line(frame, "#593933", (4, 14), (13, 15), 2)
    art.line(frame, "#ad7754", (8, 14), (15, 14))
    for x in (9, 12, 15):
        art.line(frame, "#603c34", (x, 8), (x + 1, 11))
    art.polygon(frame, "#b07b56", [(16, 8), (16, 2), (19, 5), (22, 4), (24, 2), (25, 8), (23, 12), (18, 12)])
    art.line(frame, "#734937", (19, 6), (20, 8))
    art.line(frame, "#734937", (22, 6), (22, 8))
    art.rect(frame, "#442f30", 23, 8, 2, 1)
    art.rect(frame, "#d5aa7d", 21, 10, 4, 2)
    art.ellipse(frame, "#c39168", (17, 13, 7, 3))
    return pg.transform.flip(frame, True, False) if direction == "left" else frame


class NightApartment(Apartment):
    CAT_ID = "night_lula"

    def __init__(self, room):
        super().__init__(room, backdrop=None)
        self.shell.fill((155, 170, 200), special_flags=pg.BLEND_RGB_MULT)
        self.shell = png(art.ROOT, "apartment_night_backdrop", PIXEL_SIZE) or self.shell
        self.install_detailed_art("apartment_night")
        self.moonlight()
        self.echo = art.load_sheet("echo", ("left", "right"), (28, 18), echo_frame)
        self.bowl_pieces = {}
        for key, label in (("feed_lula", "LULA"), ("echo_bowl", "ECHO")):
            item = next(obj for obj in room["objects"] if obj["id"] == key)
            x, y = item["point"]
            for full in (False, True) if key == "feed_lula" else (False,):
                bowl = pg.Surface((26, 23), pg.SRCALPHA)
                art.ellipse(bowl, (10, 14, 22, 145), (0, 6, 25, 10))
                art.ellipse(bowl, "#574641" if key == "echo_bowl" else "#3b525a", (1, 3, 23, 11))
                art.ellipse(bowl, "#b59a84" if key == "echo_bowl" else "#98adb0", (2, 2, 21, 8))
                art.ellipse(bowl, "#2b3037", (4, 4, 17, 5))
                if full:
                    for fx, fy in ((7, 5), (12, 5), (16, 6), (10, 7), (14, 7)):
                        art.rect(bowl, "#ac8058", fx, fy, 2, 1)
                name = load_font("IBMPlexMono-Regular.ttf", 7).render(label, False, "#dfc9ad")
                art.rect(bowl, "#242633", 3, 13, 20, 9)
                bowl.blit(name, name.get_rect(center=(13, 17)))
                self.bowl_pieces[key, full] = (y, bowl, (x - 13, y - 9))

    def reset(self):
        super().reset()
        self.fed = False
        self.guiding = False
        self.echo_alpha = 0
        self.distortion = False
        self.visible_objects = ()

    def moonlight(self):
        light = pg.Surface(self.shell.get_size()).convert()
        light.fill("black")
        for stage in range(24, 0, -1):
            strength = 1 - stage / 25
            color = tuple(round(value * strength) for value in (12, 22, 38))
            art.ellipse(light, color, (344 - stage * 4, 104 - stage * 3, stage * 8, stage * 6))
        self.light.blit(light, (0, 0), special_flags=pg.BLEND_RGB_ADD)

    def nearby(self):
        lula = {"id": "night_lula", "label": "Pet and observe Lula", "point": self.cat_position}
        return Room.nearby(self, (lula,), hidden={
            item["id"] for item in self.room["objects"] if item["id"] not in self.visible_objects
        })

    def update_lula(self, dt):
        if not self.guiding or self.cat_target >= len(self.route):
            self.cat_walk = 0
            return
        target = self.route[self.cat_target]
        offset = target - self.cat_position
        travel = 58 * dt
        if offset.length_squared() <= travel**2:
            self.cat_position = target.copy()
            self.cat_target += 1
            self.cat_walk = 0
        else:
            self.cat_position += offset.normalize() * travel
            self.cat_facing = "left"
            self.cat_walk += dt

    def scene_pieces(self):
        pieces = super().scene_pieces() + [
            self.bowl_pieces["feed_lula", self.fed], self.bowl_pieces["echo_bowl", False],
        ]
        if self.echo_alpha:
            frame = self.echo["left"][0]
            if self.echo_alpha < 255:
                frame = frame.copy()
                frame.set_alpha(self.echo_alpha)
            pieces.append((114, frame, (307, 99)))
        return pieces

    def draw(self, target, elapsed, marked, nearby=None):
        super().draw(target, elapsed, marked, nearby)
        if "memory_card" in self.visible_objects:
            art.rect(target, "#293742", 434, 274, 10, 5)
            art.line(target, "#af9a6d", (438, 276), (443, 276), 1)
        if self.distortion:
            pg.draw.line(target, "#476474", (588, 181), (790, 181), 2)
            pg.draw.line(target, "#354f60", (619, 201), (817, 201))
