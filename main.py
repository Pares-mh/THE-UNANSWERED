import pgzrun
from pgzero.constants import mouse

from game.session import Game
from game.story import ROOT
from settings import HEIGHT, TITLE, WIDTH

ICON = str(ROOT / "images" / "icon.png")
game = None


def session():
    global game
    if game is None:
        game = Game()
    return game


def draw():
    session().draw(screen.surface)


def update(dt):
    session().update(dt, keyboard)


def on_key_down(key):
    session().key_down(key)


def on_mouse_move(pos):
    session().mouse_move(pos)


def on_mouse_down(pos, button):
    if button == mouse.LEFT:
        session().click(pos)


pgzrun.go()
