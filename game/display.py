"""Fit the logical game surface to a window or the native fullscreen display."""

import pygame as pg

from settings import HEIGHT, WIDTH


GAME_SIZE = (WIDTH, HEIGHT)
DISPLAY_BUTTON = pg.Rect(1001, 654, 205, 38)


class Display:
    def __init__(self):
        self.fullscreen = False
        self.window_size = None
        self.canvas = pg.Surface(GAME_SIZE).convert()
        self.scaled = None

    @staticmethod
    def viewport(size):
        return pg.Rect((0, 0), GAME_SIZE).fit(pg.Rect((0, 0), size))

    def windowed(self):
        desktop = pg.display.get_desktop_sizes()[0]
        size = self.window_size or self.viewport(
            (min(WIDTH, max(1, desktop[0] - 32)), min(HEIGHT, max(1, desktop[1] - 96)))
        ).size
        pg.display.set_mode(tuple(max(1, dimension) for dimension in size), pg.RESIZABLE)

    def toggle(self):
        if self.fullscreen:
            self.windowed()
        else:
            self.window_size = pg.display.get_surface().get_size()
            pg.display.set_mode(pg.display.get_desktop_sizes()[0], pg.NOFRAME)
        self.fullscreen = not self.fullscreen

    def game_point(self, point):
        box = self.viewport(pg.display.get_surface().get_size())
        if not box.collidepoint(point):
            return None
        return ((point[0] - box.x) * WIDTH // box.width,
                (point[1] - box.y) * HEIGHT // box.height)

    def present(self):
        target = pg.display.get_surface()
        box = self.viewport(target.get_size())
        if box.size == GAME_SIZE:
            if box.size != target.get_size():
                target.fill("#080b10")
            target.blit(self.canvas, box)
        else:
            if box.size != target.get_size():
                target.fill("#080b10")
            if box.width and box.height:
                if self.scaled is None or self.scaled.get_size() != box.size:
                    self.scaled = pg.Surface(box.size, depth=self.canvas)
                pg.transform.scale(self.canvas, box.size, self.scaled)
                target.blit(self.scaled, box)
