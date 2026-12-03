import pygame as pg

from game import art
from game.assets import png
from settings import HEIGHT, PIXEL_SIZE, WIDTH

PLAYER_SPEED = 110
INTERACT_DISTANCE = 34


class Room:
    def __init__(self, room):
        self.room = room
        self.floor = pg.Rect(room["floor"])
        self.furniture = [pg.Rect(item["box"]) for item in room["furniture"]]
        self.canvas = pg.Surface(PIXEL_SIZE).convert()
        self.frame = pg.Surface((WIDTH, HEIGHT)).convert()
        self.detailed = False

    def install_detailed_art(self, area):
        backdrop = png(art.ROOT, f"{area}_detailed_backdrop", PIXEL_SIZE)
        if backdrop is None:
            return False
        # Reuse the authored opaque furniture silhouettes above the actor draw layer.
        pieces = []
        for depth, original, (x, y) in self.pieces:
            cutout = pg.Surface(original.get_size(), pg.SRCALPHA)
            cutout.blit(backdrop, (-x, -y))
            mask = pg.mask.from_surface(original, 170).to_surface(
                setcolor=(255, 255, 255, 255), unsetcolor=(255, 255, 255, 0)
            )
            cutout.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
            pieces.append((depth, cutout, (x, y)))
        self.pieces = pieces
        self.shell = backdrop
        self.detailed = True
        return True

    def reset(self):
        self.position = pg.Vector2(self.room["start"])
        self.facing = "down"
        self.walk_time = 0.0

    @staticmethod
    def feet_at(point):
        return pg.Rect(round(point.x) - 6, round(point.y) - 5, 12, 6)

    def can_stand(self, point):
        feet = self.feet_at(point)
        return self.floor.contains(feet) and feet.collidelist(self.furniture) == -1

    def move(self, direction, dt):
        if direction.length_squared() == 0:
            self.walk_time = 0.0
            return
        if direction.x:
            self.facing = "right" if direction.x > 0 else "left"
        else:
            self.facing = "down" if direction.y > 0 else "up"
        shift = direction.normalize() * PLAYER_SPEED * dt
        before = self.position.copy()
        # Resolve each axis independently so Rs slides along furniture.
        for axis in ("x", "y"):
            proposal = self.position.copy()
            setattr(proposal, axis, getattr(proposal, axis) + getattr(shift, axis))
            if self.can_stand(proposal):
                self.position = proposal
        self.walk_time = self.walk_time + dt if before != self.position else 0.0

    def nearby(self, extra=(), hidden=()):
        candidates = [target for target in (*self.room["objects"], *extra) if target["id"] not in hidden]
        item = min(candidates, key=lambda target: self.position.distance_squared_to(target["point"]))
        return item if self.position.distance_squared_to(item["point"]) <= INTERACT_DISTANCE**2 else None

    @staticmethod
    def sprite_piece(frames, facing, time, position, offset):
        index = 1 + int(time * 7) % 2 if time else 0
        x, y = round(position.x), round(position.y)
        return y, frames[facing][index], (x - offset[0], y - offset[1])

    def draw_pieces(self, pieces):
        for _, image, point in sorted(pieces, key=lambda piece: piece[0]):
            self.canvas.blit(image, point)

    def draw_markers(self, elapsed, marked, nearby):
        for item in self.room["objects"]:
            active = nearby is not None and nearby["id"] == item["id"]
            if item["id"] in marked or active:
                x, y = item["icon"]
                art.draw_mark(self.canvas, (x, y - 17), elapsed, active)

    def present(self, target):
        pg.transform.scale(self.canvas, (WIDTH, HEIGHT), self.frame)
        target.blit(self.frame, (0, 0))


class Apartment(Room):
    CAT_ID = "lula"

    def __init__(self, room, backdrop="apartment_backdrop"):
        super().__init__(room)
        self.shell = png(art.ROOT, backdrop, PIXEL_SIZE) if backdrop else None
        if self.shell is None:
            self.shell = art.apartment_shell(room)
        self.pieces = art.furniture_images(room)
        self.light = art.light_map()
        self.shadows = art.contact_shadows(self.floor, self.furniture)
        self.rain = art.Rain(art.WINDOW.width, art.WINDOW.height, 67, 1148)
        self.rs = art.load_sheet("rs", art.DIRECTIONS, (24, 33), art.rs_frame)
        self.lula = art.load_sheet("lula", ("left", "right"), (28, 18), art.lula_frame)
        if backdrop == "apartment_backdrop":
            self.install_detailed_art("apartment")
        self.reset()

    def reset(self):
        super().reset()
        self.route = [pg.Vector2(point) for point in self.room["lula_route"]]
        self.cat_position = self.route[0].copy()
        self.cat_target = 1
        self.cat_wait = 3.0
        self.cat_facing = "right"
        self.cat_walk = 0.0

    def update_lula(self, dt):
        if self.cat_wait > 0:
            self.cat_wait -= dt
            return
        target = self.route[self.cat_target]
        offset = target - self.cat_position
        if offset.length_squared() <= (23 * dt) ** 2:
            self.cat_position = target.copy()
            self.cat_target = (self.cat_target + 1) % len(self.route)
            self.cat_wait = 1.7 if self.cat_target else 3.5
            self.cat_walk = 0.0
            return
        self.cat_facing = "right" if offset.x > 0 else "left"
        self.cat_position += offset.normalize() * 23 * dt
        self.cat_walk += dt

    def nearby(self, extra=()):
        lula = {"id": "lula", "label": "Pet Lula", "point": self.cat_position}
        return super().nearby((*extra, lula))

    def scene_pieces(self):
        return self.pieces + [
            self.sprite_piece(self.rs, self.facing, self.walk_time, self.position, (12, 30)),
            self.sprite_piece(self.lula, self.cat_facing, self.cat_walk, self.cat_position, (14, 15)),
        ]

    def draw(self, target, elapsed, marked, nearby=None):
        self.canvas.blit(self.shell, (0, 0))
        if not self.detailed:
            self.canvas.blit(self.shadows, (0, 0))
        self.rain.draw(self.canvas, elapsed, art.WINDOW)
        if not self.detailed:
            art.window_trim(self.canvas)
        self.draw_pieces(self.scene_pieces())

        if not self.detailed:
            self.canvas.set_clip(pg.Rect(43, 49, 554, 269))
            self.canvas.blit(self.light, (0, 0), special_flags=pg.BLEND_RGB_ADD)
            self.canvas.set_clip(None)
        self.draw_markers(elapsed, marked, nearby)
        near_lula = nearby is not None and nearby["id"] == self.CAT_ID
        if self.CAT_ID in marked or near_lula:
            art.draw_mark(self.canvas, (round(self.cat_position.x), round(self.cat_position.y) - 22), elapsed, near_lula)
        self.present(target)
