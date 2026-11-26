from enum import Enum, auto
from math import isfinite

import pygame as pg
from pgzero.constants import keys
from pgzero.loaders import sounds

from game.apartment import Apartment
from game.chapter_art import InvestigationRoom
from game.interface import Interface
from game.saves import SaveError, SaveSlot
from game.story import ChapterOne, Prologue, load_content


class Mode(Enum):
    MENU = auto()
    APARTMENT = auto()
    PAUSE = auto()
    JOURNAL = auto()
    BOARD = auto()
    MORNING = auto()
    TIMELINE = auto()
    CHAPTER_COMPLETE = auto()


class Game:
    VERDICTS = ("Verified", "Contradicted", "Insufficient Evidence")

    EXIT = {"id": "morning", "label": "Continue to morning", "point": (324, 308), "icon": (324, 311)}

    def __init__(self, save_path=None):
        self.apartment = Apartment(load_content("apartment"))
        self.interface = Interface(self.apartment)
        self.content = load_content("prologue")
        self.chapter_content = load_content("chapter_one")
        self.room_content = load_content("chapter_rooms")
        self.rooms = {"apartment": self.apartment}
        self.slot = SaveSlot(save_path)
        self.menu_notice = ""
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
        self.reset_session(Prologue(self.content), "apartment", set())

    def reset_session(self, story, area, solved):
        self.story = story
        self.area = area
        self.world = self.room(area)
        self.mode = Mode.APARTMENT
        self.notice = ""
        self.notice_time = 0.0
        self.claim_index = 0
        self.evidence_index = 0
        self.verdict = None
        self.solved = solved
        self.feedback = ""
        self.journal_page = 0

    def room(self, area):
        if area not in self.rooms:
            self.rooms[area] = InvestigationRoom(area, self.room_content[area], self.apartment.rs)
        return self.rooms[area]

    @property
    def objective(self):
        if self.area == "apartment":
            return self.story.objective
        return self.story.objective(self.area, self.solved)

    def nearby(self):
        extra = (self.EXIT,) if self.area == "apartment" and self.story.complete else ()
        return self.world.nearby(extra)

    def update(self, dt, keyboard):
        dt = min(dt, 0.05)
        if self.mode in (Mode.MENU, Mode.APARTMENT, Mode.MORNING):
            self.elapsed += dt
        if self.mode == Mode.MORNING:
            self.morning_time += dt
            if self.morning_time >= 3.4:
                self.start_chapter()
        if self.mode != Mode.APARTMENT:
            return
        self.notice_time = max(0.0, self.notice_time - dt)
        if self.story.dialogue:
            return
        direction = pg.Vector2(
            int(keyboard.d or keyboard.right) - int(keyboard.a or keyboard.left),
            int(keyboard.s or keyboard.down) - int(keyboard.w or keyboard.up),
        )
        self.world.move(direction, dt)
        if self.area == "apartment":
            self.apartment.update_lula(dt)

    def draw(self, surface):
        if self.mode == Mode.MENU:
            self.interface.menu(surface, self.elapsed, self.selection, self.menu_notice)
            return
        nearby = self.nearby() if self.mode == Mode.APARTMENT and not self.story.dialogue else None
        marked = self.marked_objects()
        self.world.draw(surface, self.elapsed, marked, nearby)
        if self.mode == Mode.MORNING:
            self.interface.morning(surface, self.morning_time)
            return
        if self.area == "apartment":
            location = "RS'S APARTMENT"
            time = "11:48 PM" if self.story.unknown_pending or self.story.board_available else "11:46 PM"
            if self.story.complete:
                art_point = (self.EXIT["icon"][0] * 2, (self.EXIT["icon"][1] - 22) * 2)
                self.interface.exit_marker(surface, art_point, nearby is self.EXIT)
        else:
            location = self.world.room["label"]
            time = self.world.room["time"]
        self.interface.hud(surface, location, time, self.objective, nearby,
                           self.notice if self.notice_time > 0 else "")
        if self.mode == Mode.PAUSE:
            self.interface.pause(surface, self.selection)
        elif self.mode == Mode.JOURNAL:
            self.interface.journal(surface, self.story, self.objective, self.journal_page)
        elif self.mode == Mode.BOARD:
            self.interface.board(surface, self.story, self.claim_index, self.evidence_index,
                                 self.verdict, self.solved, self.feedback)
        elif self.mode == Mode.TIMELINE:
            self.interface.timeline(surface, self.timeline_cards, self.timeline_index, self.feedback)
        elif self.mode == Mode.CHAPTER_COMPLETE:
            self.interface.chapter_complete(surface, self.notice)
        elif self.story.dialogue:
            self.interface.dialogue(surface, *self.story.current_line)

    def marked_objects(self):
        collected = self.story.evidence
        if self.area == "campus":
            return ("lab_door", "saizo_campus", "directory")
        if self.area == "lab":
            return tuple(target for target, evidence in self.story.awards.items() if evidence not in collected) + (
                "timeline" if "reconstruction" not in collected else "casefile", "campus_door")
        marked = []
        if "notes" not in collected:
            marked.append("laptop")
        if "portrait" not in collected:
            marked.append("photo")
        if "saizo_text" not in collected or self.story.unknown_pending:
            marked.append("phone")
        return marked

    def menu_action(self):
        if self.mode == Mode.MENU:
            if self.selection == 0:
                self.new_game()
            elif self.selection == 1:
                self.quit()
            else:
                self.load_game()
            return
        if self.selection == 0:
            self.mode = Mode.APARTMENT
        elif self.selection == 1:
            self.mode = Mode.MENU
            self.selection = 0
            self.menu_notice = ""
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
        if key == keys.F5 and self.mode in (Mode.APARTMENT, Mode.PAUSE) and not self.story.dialogue:
            self.save_game(announce=True)
            return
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
            elif key in (keys.LEFT, keys.RIGHT):
                pages = max(1, (len(self.story.evidence) + self.interface.JOURNAL_ROWS - 1)
                            // self.interface.JOURNAL_ROWS)
                step = 1 if key == keys.RIGHT else -1
                self.journal_page = (self.journal_page + step) % pages
            return
        if self.mode == Mode.BOARD:
            self.board_key(key)
            return
        if self.mode == Mode.MORNING:
            if key == keys.RETURN:
                self.start_chapter()
            return
        if self.mode == Mode.TIMELINE:
            self.timeline_key(key)
            return
        if self.mode == Mode.CHAPTER_COMPLETE:
            if key in (keys.RETURN, keys.ESCAPE):
                self.mode = Mode.APARTMENT
            return

        if key == keys.ESCAPE:
            self.mode = Mode.PAUSE
            self.selection = 0
        elif self.story.dialogue:
            if key == keys.RETURN:
                self.advance_dialogue()
        elif key == keys.E:
            nearby = self.nearby()
            if nearby:
                self.interact(nearby["id"])
        elif key == keys.J:
            self.journal_page = 0
            self.mode = Mode.JOURNAL
        elif key == keys.TAB:
            if self.story.board_available:
                self.mode = Mode.BOARD
            else:
                self.notify("The Truth Board opens after the new message.")

    def advance_dialogue(self):
        in_prologue = self.area == "apartment"
        waiting_before = in_prologue and self.story.unknown_pending
        collected = self.story.advance()
        if collected == "unknown_text":
            self.notify("Prologue complete")
        elif in_prologue and self.story.unknown_pending and not waiting_before:
            self.notify("New message  /  11:48 PM")
            if self.message_sound:
                self.message_sound.play()
        elif collected:
            self.notify("Evidence added to Journal")
            if not in_prologue:
                self.save_game()

    def board_key(self, key):
        if key in (keys.TAB, keys.ESCAPE):
            self.mode = Mode.APARTMENT
            return
        elif key in (keys.UP, keys.DOWN):
            step = 1 if key == keys.DOWN else -1
            self.claim_index = (self.claim_index + step) % len(self.story.claims)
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
                is_new = self.claim_index not in self.solved
                self.solved.add(self.claim_index)
                if len(self.solved) == len(self.story.claims):
                    self.feedback = f"{self.feedback} All claims checked."
                if self.area != "apartment" and is_new:
                    self.save_game()
            return
        self.feedback = ""

    def interact(self, target):
        if target == "morning":
            self.morning_time = 0.0
            self.mode = Mode.MORNING
        elif self.area == "apartment":
            self.story.interact(target)
        elif target == "lab_door":
            self.travel("lab")
        elif target == "campus_door":
            self.travel("campus")
        elif target == "timeline":
            if self.story.timeline_available:
                self.timeline_cards = list(self.chapter_content["timeline"])
                if "reconstruction" in self.story.evidence:
                    self.timeline_cards.sort(key=lambda card: card["order"])
                self.timeline_index = 0
                self.feedback = ""
                self.mode = Mode.TIMELINE
            else:
                self.notify("Bring the audit, transcript, and shift sheet to this workstation.")
        elif target == "casefile":
            if self.story.ready_to_file(self.solved):
                self.story.complete = True
                self.notify("Incident file saved.")
                self.save_game()
                self.mode = Mode.CHAPTER_COMPLETE
            else:
                self.notify("Finish the timeline and check all four Chapter I claims first.")
        else:
            self.story.start(target)

    def start_chapter(self):
        chapter = ChapterOne(self.chapter_content, self.story)
        self.reset_session(chapter, "campus", self.solved)
        self.world.reset()
        self.claim_index = len(chapter.practice_claims)
        if self.message_sound:
            self.message_sound.play()

    def travel(self, area):
        self.area = area
        self.world = self.room(area)
        self.world.reset()
        if area == "campus":
            self.world.position.update(320, 171)
        self.save_game()

    def timeline_key(self, key):
        if key == keys.ESCAPE:
            self.mode = Mode.APARTMENT
            return
        if key == keys.RETURN:
            if self.story.check_timeline(self.timeline_cards):
                if self.story.collect("reconstruction"):
                    self.save_game()
                self.feedback = "Timeline verified and recorded in your journal."
            else:
                self.feedback = "Compare the printed times and put the earliest record first."
            return
        if key in (keys.UP, keys.DOWN, keys.LEFT, keys.RIGHT):
            step = -1 if key in (keys.UP, keys.LEFT) else 1
            target = self.timeline_index + step
            if 0 <= target < len(self.timeline_cards):
                if key in (keys.LEFT, keys.RIGHT):
                    current = self.timeline_index
                    self.timeline_cards[current], self.timeline_cards[target] = (
                        self.timeline_cards[target], self.timeline_cards[current])
                self.timeline_index = target
                self.feedback = ""

    def save_game(self, announce=False):
        try:
            self.slot.write({
                "area": self.area,
                "position": list(self.world.position),
                "evidence": list(self.story.evidence),
                "solved": sorted(self.solved),
                "complete": self.area != "apartment" and self.story.complete,
            })
        except OSError:
            self.notify("Could not write the save. Press F5 to retry.")
        else:
            if announce:
                self.notify("Progress saved.")

    def load_game(self):
        try:
            story, area, solved, position = self.restore(self.slot.read())
        except SaveError as error:
            self.menu_notice = str(error)
            return
        self.reset_session(story, area, solved)
        self.world.reset()
        self.world.position = position
        if area != "apartment":
            self.claim_index = len(story.practice_claims)
        self.notify("Progress loaded.")

    def restore(self, state):
        area, evidence, solved, complete, position = (
            state.get(field) for field in ("area", "evidence", "solved", "complete", "position")
        )
        if not isinstance(area, str) or area not in ("apartment", *self.room_content):
            raise SaveError("The saved location is invalid.")
        if (not isinstance(evidence, list) or any(type(item) is not str for item in evidence)
                or len(set(evidence)) != len(evidence)
                or not isinstance(solved, list) or any(type(index) is not int for index in solved)
                or type(complete) is not bool):
            raise SaveError("The saved investigation is invalid.")
        prologue = Prologue(self.content)
        for item in evidence:
            if item in self.content["evidence"]:
                prologue.collect(item)
        if prologue.board_available and not prologue.complete:
            raise SaveError("The saved prologue is incomplete.")
        story = prologue
        if area != "apartment":
            if not prologue.complete or "voss_message" not in evidence:
                raise SaveError("The chapter opening is missing from this save.")
            story = ChapterOne(self.chapter_content, prologue)
            for item in evidence:
                if item in self.chapter_content["evidence"]:
                    story.collect(item)
            if ("reconstruction" in story.evidence and not story.timeline_available
                    or complete and not story.ready_to_file(set(solved))):
                raise SaveError("The saved chapter is incomplete.")
            story.complete = complete
        if (set(evidence) != story.evidence.keys()
                or any(not 0 <= index < len(story.claims) or
                       story.claims[index]["evidence"] not in story.evidence for index in solved)
                or solved and not story.board_available or complete and area == "apartment"):
            raise SaveError("The saved evidence or Truth Board progress is invalid.")
        story.dialogue = None
        world = self.room(area)
        if (isinstance(position, list) and len(position) == 2 and
                all(type(value) in (float, int) and -1000 <= value <= 1000 and isfinite(value)
                    for value in position)):
            point = pg.Vector2(position)
            if world.can_stand(point):
                return story, area, set(solved), point
        return story, area, set(solved), pg.Vector2(world.room["start"])
