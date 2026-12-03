import os

os.environ.setdefault("SDL_VIDEO_CENTERED", "1")

import pgzrun
import pygame as pg
from pgzero.constants import keys, mouse

from game.assets import png_asset
from game.display import DISPLAY_BUTTON, Display
from game.session import Game, Mode
from game.story import ROOT
from settings import HEIGHT, TITLE, WIDTH

icon_path = ROOT / "images" / "icon.png"
if png_asset(icon_path, (32, 32), "raw")[0] is not None:
    ICON = str(icon_path)
game = None
display = None


def session():
    global game
    if game is None:
        game = Game()
    return game


def draw():
    global display
    if display is None:
        display = Display()
        display.windowed()
    current = session()
    current.draw(display.canvas)
    if current.mode == Mode.MENU:
        label = "Windowed  [F11]" if display.fullscreen else "Fullscreen  [F11]"
        hovered = DISPLAY_BUTTON.collidepoint(current.pointer)
        current.interface.button(display.canvas, DISPLAY_BUTTON, label, hovered)
    display.present()


def update(dt):
    session().update(dt, keyboard)


def on_key_down(key):
    if key == keys.F11 or (key == keys.RETURN and pg.key.get_mods() & pg.KMOD_ALT):
        if display is not None:
            toggle_display()
    else:
        session().key_down(key)


def toggle_display():
    try:
        display.toggle()
    except pg.error:
        if session().mode == Mode.MENU:
            session().menu_notice = "The display mode could not be changed."
    session().mouse_move((-1, -1))


def on_mouse_move(pos):
    if display is not None:
        session().mouse_move(display.game_point(pos) or (-1, -1))


def on_mouse_down(pos, button):
    if display is None or button != mouse.LEFT:
        return
    point = display.game_point(pos)
    if point is None:
        return
    current = session()
    if current.mode == Mode.MENU and DISPLAY_BUTTON.collidepoint(point):
        toggle_display()
    else:
        current.click(point)


try:
    pgzrun.go()
except SystemExit as error:
    if error.code == 0 and game is not None:
        game.save_on_exit()
    raise
else:
    if game is not None:
        game.save_on_exit()
