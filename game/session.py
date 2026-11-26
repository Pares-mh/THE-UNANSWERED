from enum import Enum, auto

import pygame as pg
from pgzero.constants import keys
from pgzero.loaders import sounds

from game.apartment import Apartment
from game.interface import Interface
from game.story import Prologue, load_content


class Mode(Enum):
    MENU = auto()
    APARTMENT = auto()
    PAUSE = auto()
    JOURNAL = auto()
    BOARD = auto()


class Game:
    VERDICTS = ("Verified", "Contradicted", "Insufficient Evidence")

    def __init__(self):
        self.apartment = Apartment(load_content("apartment"))
        self.interface = Interface(self.apartment)
        self.content = load_content("prologue")
        self.mode = Mode.MENU
        self.selection = 0
        self.elapsed = 0.0
        self.story = None
        self.message_sound = None
        if pg.mixer.get_init():
            sounds.rain.set_volume(0.44)
            sounds.rain.play(loops=-1)
            self.message_sound = sounds.message
            self.message_sound.set_volume(0.65)

    def new_game(self):
        self.apartment.reset()
        self.story = Prologue(self.content)
        self.mode = Mode.APARTMENT
        self.notice = ""
        self.notice_time = 0.0
        self.claim_index = 0
        self.evidence_index = 0
        self.verdict = None
        self.solved = set()
        self.feedback = ""

    def update(self, dt, keyboard):
        dt = min(dt, 0.05)
        if self.mode in (Mode.MENU, Mode.APARTMENT):
            self.elapsed += dt
        if self.mode != Mode.APARTMENT:
            return
        self.notice_time = max(0.0, self.notice_time - dt)
        if self.story.dialogue:
            return
        direction = pg.Vector2(
            int(keyboard.d or keyboard.right) - int(keyboard.a or keyboard.left),
            int(keyboard.s or keyboard.down) - int(keyboard.w or keyboard.up),
        )
        self.apartment.move(direction, dt)
        self.apartment.update_lula(dt)

    def draw(self, surface):
        if self.mode == Mode.MENU:
            self.interface.menu(surface, self.elapsed, self.selection)
            return
        collected = self.story.evidence
        marked = []
        if "notes" not in collected:
            marked.append("laptop")
        if "portrait" not in collected:
            marked.append("photo")
        if "saizo_text" not in collected or self.story.unknown_pending:
            marked.append("phone")
        nearby = self.apartment.nearby() if self.mode == Mode.APARTMENT and not self.story.dialogue else None
        self.apartment.draw(surface, self.elapsed, marked, nearby)
        self.interface.hud(surface, self.story, nearby, self.notice if self.notice_time > 0 else "")
        if self.mode == Mode.PAUSE:
            self.interface.pause(surface, self.selection)
        elif self.mode == Mode.JOURNAL:
            self.interface.journal(surface, self.story)
        elif self.mode == Mode.BOARD:
            self.interface.board(surface, self.story, self.claim_index, self.evidence_index,
                                 self.verdict, self.solved, self.feedback)
        elif self.story.dialogue:
            self.interface.dialogue(surface, *self.story.current_line)

    def menu_action(self):
        if self.mode == Mode.MENU:
            if self.selection == 0:
                self.new_game()
            else:
                self.quit()
            return
        if self.selection == 0:
            self.mode = Mode.APARTMENT
        elif self.selection == 1:
            self.mode = Mode.MENU
            self.selection = 0
        else:
            self.quit()

    @staticmethod
    def quit():
        pg.event.post(pg.event.Event(pg.QUIT))

    @property
    def buttons(self):
        if self.mode == Mode.MENU:
            return self.interface.menu_buttons
        if self.mode == Mode.PAUSE:
            return self.interface.pause_buttons
        return ()

    def mouse_move(self, point):
        for index, box in enumerate(self.buttons):
            if box.collidepoint(point):
                self.selection = index
                break

    def click(self, point):
        for index, box in enumerate(self.buttons):
            if box.collidepoint(point):
                self.selection = index
                self.menu_action()
                break

    def notify(self, message):
        self.notice = message
        self.notice_time = 4.0

    def key_down(self, key):
        if self.buttons:
            if key in (keys.UP, keys.W):
                self.selection = (self.selection - 1) % len(self.buttons)
            elif key in (keys.DOWN, keys.S):
                self.selection = (self.selection + 1) % len(self.buttons)
            elif key in (keys.RETURN, keys.SPACE):
                self.menu_action()
            elif key == keys.ESCAPE and self.mode == Mode.PAUSE:
                self.mode = Mode.APARTMENT
            return

        if self.mode == Mode.JOURNAL:
            if key in (keys.ESCAPE, keys.J):
                self.mode = Mode.APARTMENT
            return
        if self.mode == Mode.BOARD:
            self.board_key(key)
            return

        if key == keys.ESCAPE:
            self.mode = Mode.PAUSE
            self.selection = 0
        elif self.story.dialogue:
            if key == keys.RETURN:
                self.advance_dialogue()
        elif key == keys.E:
            nearby = self.apartment.nearby()
            if nearby:
                self.story.interact(nearby["id"])
        elif key == keys.J:
            self.mode = Mode.JOURNAL
        elif key == keys.TAB:
            if self.story.board_available:
                self.mode = Mode.BOARD
            else:
                self.notify("The Truth Board opens after the new message.")

    def advance_dialogue(self):
        waiting_before = self.story.unknown_pending
        collected = self.story.advance()
        if collected == "unknown_text":
            self.notify("Prologue complete")
        elif self.story.unknown_pending and not waiting_before:
            self.notify("New message  /  11:48 PM")
            if self.message_sound:
                self.message_sound.play()
        elif collected:
            self.notify("Evidence added to Journal")

    def board_key(self, key):
        if key in (keys.TAB, keys.ESCAPE):
            self.mode = Mode.APARTMENT
            return
        elif key in (keys.UP, keys.DOWN):
            step = 1 if key == keys.DOWN else -1
            self.claim_index = (self.claim_index + step) % len(self.content["claims"])
        elif key in (keys.LEFT, keys.RIGHT):
            step = 1 if key == keys.RIGHT else -1
            self.evidence_index = (self.evidence_index + step) % len(self.story.evidence)
        elif key in (pg.K_1, pg.K_2, pg.K_3):
            self.verdict = self.VERDICTS[key - pg.K_1]
        elif key == keys.RETURN:
            if self.verdict is None:
                self.feedback = "Select a verdict with 1, 2, or 3."
                return
            evidence_id = list(self.story.evidence)[self.evidence_index]
            correct, self.feedback = self.story.verify(self.claim_index, evidence_id, self.verdict)
            if correct:
                self.solved.add(self.claim_index)
                if len(self.solved) == len(self.content["claims"]):
                    self.feedback = f"{self.feedback} All claims checked."
            return
        self.feedback = ""
