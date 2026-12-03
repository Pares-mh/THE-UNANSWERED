from enum import Enum, auto
from math import isfinite

import pygame as pg
from pgzero.constants import keys

from game import art
from game.apartment import Apartment, Room
from game.audio import Audio, VOLUME_KEYS
from game.chapter_art import InvestigationRoom
from game.comparison import PhoneComparison, PhotoComparison, restricted_room_image
from game.finale import DECISION_GUIDE, DECISION_HELP, ENDING_IDS, OFFER, Decision, EndingProfile, ending_row
from game import finale
from game.finale_art import FinaleArt, SunlitApartment
from game.guidance import (
    Difficulty, Guide, chapter_four_guide, chapter_three_guide, chapter_two_guide, deduction_explanation,
    deduction_guide, investigation_guide, missing_deduction_record,
)
from game.interface import Interface
from game.memory import MemoryComparison
from game.navigation import Routes, TUTORIAL_STEPS, chapter_tasks, required_stop
from game.night_apartment import NightApartment
from game.revelation import DOORS, IdentityTest, Reconstruction, Revelation, next_step
from game.room317 import AccessPuzzle, CircuitPuzzle, DiagnosticViewer
from game.saves import SaveError, SaveSlot
from game.story import ChapterFour, ChapterOne, ChapterThree, ChapterTwo, Prologue, load_content


class Mode(Enum):
    MENU = auto()
    NEW_GAME_CONFIRM = auto()
    APARTMENT = auto()
    PAUSE = auto()
    JOURNAL = auto()
    BOARD = auto()
    MORNING = auto()
    TIMELINE = auto()
    CHAPTER_COMPLETE = auto()
    HINT = auto()
    DIFFICULTY = auto()
    CHAPTER_TWO_TITLE = auto()
    COMPARISON = auto()
    CORRECTION = auto()
    OBJECTIVES = auto()
    TUTORIAL = auto()
    CHAPTER_THREE_TITLE = auto()
    ECHO_SCENE = auto()
    CHAPTER_FOUR_TITLE = auto()
    DIAGNOSTICS = auto()
    WING_BLACKOUT = auto()
    REVELATION_TITLE = auto()
    FINALE_TITLE = auto()
    DECISION = auto()
    ENDINGS = auto()
    ENDING_SCENE = auto()
    CREDITS = auto()
    MEMORIES = auto()
    AUDIO = auto()


FINALE_VIEWS = (Mode.DECISION, Mode.ENDINGS, Mode.ENDING_SCENE, Mode.CREDITS, Mode.MEMORIES)


class Game:
    VERDICTS = ("Verified", "Contradicted", "Insufficient Evidence")

    EXIT = {"id": "morning", "label": "Continue to morning", "sign": "APARTMENT EXIT",
            "point": (324, 308), "icon": (324, 311)}
    WING_DOORS = {
        "night_depart": ("campus_night", None),
        "night_home_gate": ("iv_home", (324, 282)),
        "night_lab_door": ("lab_night", None),
        "night_campus": ("campus_night", (320, 171)),
        "iv_corridor": ("restricted", None),
        "iv_lab": ("lab_night", (433, 149)),
        "door317": ("room317", None),
        "iv_restricted": ("restricted", (320, 145)),
    }

    def __init__(self, save_path=None):
        self.apartment = Apartment(load_content("apartment"))
        self.interface = Interface(self.apartment)
        self.content = load_content("prologue")
        self.chapter_content = load_content("chapter_one")
        self.second_content = load_content("chapter_two")
        self.third_content = load_content("chapter_three")
        self.fourth_content = load_content("chapter_four")
        self.fourth_rooms = load_content("chapter_four_rooms")
        self.fifth_content = load_content("chapter_five")
        self.sixth_content = load_content("chapter_six")
        self.seventh_content = load_content("chapter_seven")
        self.revelation_rooms = load_content("revelation_rooms")
        self.photo_images = None
        self.room_content = load_content("chapter_rooms")
        self.rooms = {"apartment": self.apartment, "home": self.apartment}
        self.routes = Routes()
        self.route_visible = True
        self.tutorial_status = "offer"
        self.tutorial_events = set()
        self.slot = SaveSlot(save_path)
        self.ending_profile = EndingProfile(self.slot.path)
        try:
            saved_campaign = self.slot.read()
        except SaveError:
            saved_campaign = {}
        self.ending_seen = self.campaign_has_ending(saved_campaign)
        self.finale_revisit = False
        self.ending_id = None
        self._finale_art = None
        self.preferences = SaveSlot(self.slot.path.with_suffix(".guidance.json"))
        try:
            self.difficulty = Difficulty(self.preferences.read().get("difficulty"))
        except (SaveError, ValueError):
            self.difficulty = Difficulty.STORY
        self.menu_notice = ""
        self.mode = Mode.MENU
        self.selection = 2 if saved_campaign else 0
        self.elapsed = 0.0
        self.story = None
        self.pointer = (-1, -1)
        self.audio = Audio(art.ROOT, self.slot.path.with_suffix(".audio.json"))
        self.audio.set_ambience(rain=1.0)
        self.step_distance = 0.0

    def new_game(self):
        self.finale_revisit = False
        self.ending_seen = False
        self.apartment.reset()
        self.explored = set()
        self.tutorial_status = "offer"
        self.tutorial_events.clear()
        self.reset_session(Prologue(self.content), "apartment", set())
        self.save_game(resume=True)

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
        self.explanation = ""
        self.journal_page = 0
        self.checkpoint_saved = None
        self.reconstruction = None
        self.reunion_music = False
        self.step_distance = 0.0
        self.set_rain()

    def room(self, area):
        if area not in self.rooms:
            if area == "night":
                room = {**self.apartment.room, "objects": self.third_content["objects"],
                        "lula_route": self.third_content["lula_route"]}
                self.rooms[area] = NightApartment(room)
            elif area == "iv_home":
                self.rooms[area] = Apartment({**self.apartment.room, **self.fourth_rooms[area]})
            elif area == "sunlit":
                room = {**self.apartment.room, "objects": self.seventh_content["objects"],
                        "lula_route": [[329, 236], [311, 231], [315, 265], [353, 265], [354, 246]],
                        "label": "RS'S APARTMENT", "time": "08:00 AM"}
                self.rooms[area] = SunlitApartment(room)
            elif area in self.revelation_rooms:
                room = self.revelation_rooms[area]
                base = room.get("base")
                source = self.room_content.get(base, self.fourth_rooms.get(base, {}))
                self.rooms[area] = InvestigationRoom(area, {**source, **room, "time": "03:17 AM"},
                                                      self.apartment.rs)
            elif area in self.fourth_rooms:
                source = self.room_content.get(area.removesuffix("_night"), {})
                self.rooms[area] = InvestigationRoom(area, {**source, **self.fourth_rooms[area], "time": "NIGHT"},
                                                      self.apartment.rs)
            else:
                self.rooms[area] = InvestigationRoom(area, self.room_content[area], self.apartment.rs)
        return self.rooms[area]

    @property
    def guide(self):
        if self.in_finale:
            return self.finale_step[1]
        if self.in_revelation:
            return self.revelation_step[1]
        if self.in_chapter_four:
            return chapter_four_guide(self.area, self.story, self.solved, self.wing_target)
        if self.in_chapter_three:
            return chapter_three_guide(self.story, self.solved, self.night_target)
        if self.in_chapter_two:
            return chapter_two_guide(self.area, self.story, self.solved)
        if self.area != "apartment" and self.story.complete:
            return Guide("Press M to read Saizo's message.", "Saizo has asked to speak in private.",
                         "Press M to open the message. The lab door leads back to the courtyard.")
        return investigation_guide(self.area, self.story, self.solved, self.explored)

    @property
    def objective(self):
        return self.guide.objective

    def nearby(self):
        if self.area == "home":
            return None
        if self.in_finale:
            return self.world.nearby()
        if self.area == "iv_home":
            return Room.nearby(self.world)
        if self.area == "apartment":
            return self.world.nearby((self.EXIT,) if self.story.complete else ())
        if self.area == "night":
            self.sync_night()
            item = self.world.nearby()
            if item and item["id"] == "feed_lula" and self.story.fed_lula:
                return {**item, "label": "Check Lula's bowl"}
            return item
        item = self.world.nearby(hidden=self.hidden_objects)
        if self.in_chapter_two and item:
            target = item["id"]
            evidence = self.story.evidence
            if target == "saizo_campus" and "saizo_account" in evidence:
                return {**item, "label": "Compare phone records"}
            if target == "mira_private" and "restricted_photo" in evidence:
                return {**item, "label": "Examine the photograph"}
            if target == "bench" and "photo_findings" in evidence:
                return {**item, "label": "Inspect the archive workstation"}
        return item

    @property
    def in_chapter_two(self):
        return isinstance(self.story, ChapterTwo)

    @property
    def in_chapter_three(self):
        return isinstance(self.story, ChapterThree)

    @property
    def in_chapter_four(self):
        return isinstance(self.story, ChapterFour)

    @property
    def in_revelation(self):
        return isinstance(self.story, Revelation)

    @property
    def in_finale(self):
        return self.in_revelation and self.story.chapter == 7

    @property
    def finale_step(self):
        return finale.next_step(self.story)

    @property
    def answered(self):
        return "truth" in self.ending_profile.unlocked

    def campaign_has_ending(self, state):
        if "ending_seen" in state:
            return state["ending_seen"] is True
        # Older campaigns kept ending unlocks only in the separate profile.
        evidence = state.get("evidence")
        return (bool(self.ending_profile.unlocked) and state.get("chapter") == 7
                and isinstance(evidence, list) and OFFER in evidence)

    @property
    def show_gallery(self):
        return self.ending_seen and bool(self.ending_profile.unlocked)

    @property
    def finale_art(self):
        if self._finale_art is None:
            self._finale_art = FinaleArt(self.apartment, self.room("sunlit"))
        return self._finale_art

    @property
    def revelation_step(self):
        return next_step(self.area, self.story, self.solved)

    @property
    def wing_target(self):
        story = self.story
        evidence = story.evidence
        if story.fourth_complete:
            return None
        if self.area == "iv_home":
            return "night_depart"
        if self.area == "campus_night":
            return "night_lab_door" if story.met_saizo else "meet317"
        if self.area == "lab_night":
            return "iv_corridor" if "service_notice" in evidence else "service_notice"
        if self.area == "restricted":
            if "service_notice" not in evidence:
                return "iv_lab"
            return "door317" if story.access_open else "access317"
        if "power317" not in evidence:
            return "circuit317"
        if not story.TERMINAL_EVIDENCE <= evidence.keys() or story.ready_for_warning(self.solved):
            return "diagnostics"
        return None

    @property
    def night_target(self):
        evidence = self.story.evidence
        if not self.story.fed_lula:
            return "feed_lula"
        for target, item in (("echo_bowl", "bowl_observation"), ("echo_window", "echo_sighting"),
                             ("memory_card", "memory_card"), ("memory_reader", "memory_comparison")):
            if item not in evidence:
                return target
        if self.story.ready_for_message(self.solved) and not self.story.third_complete:
            return "memory_message"
        return None

    def sync_night(self):
        world = self.world
        evidence = self.story.evidence
        visible = {"feed_lula", "echo_bowl"}
        target = self.night_target
        if target in ("echo_window", "memory_card", "memory_message"):
            visible.add(target)
        if "memory_card" in evidence:
            visible.add("memory_reader")
        world.visible_objects = visible
        world.fed = self.story.fed_lula
        world.guiding = "echo_sighting" in evidence
        world.echo_alpha = 255 if "echo_window" in visible else 0
        world.distortion = False
        if self.mode == Mode.ECHO_SCENE:
            if self.echo_arriving:
                world.echo_alpha = min(255, round(self.scene_time * 275))
            else:
                world.echo_alpha = max(0, round(255 * (1 - self.scene_time / 0.82)))
                world.distortion = 0.18 <= self.scene_time <= 0.48

    def set_rain(self, quiet=False):
        if self.mode == Mode.MENU:
            rain = 0.75
        elif self.mode in (Mode.ENDING_SCENE, Mode.CREDITS, Mode.FINALE_TITLE):
            rain = 0.0
        elif self.in_revelation or self.mode == Mode.REVELATION_TITLE:
            rain = 0.34 if self.area == "campus_glitch" and not quiet else 0.0
        elif quiet:
            rain = 0.06 if self.in_chapter_four else 0.24
        else:
            rain = {"room317": 0.32, "restricted": 0.48, "night": 0.65}.get(self.area, 1.0)
        sunlight = 0.21 if self.in_finale and not quiet and self.mode == Mode.APARTMENT else 0.0
        self.audio.set_ambience(rain, sunlight)

    def soundtrack(self):
        mode = self.mode
        if mode == Mode.AUDIO:
            mode = self.audio_return
        if mode == Mode.DIFFICULTY:
            mode = self.difficulty_return
        if mode == Mode.NEW_GAME_CONFIRM:
            mode = Mode.MENU
        if mode == Mode.ENDING_SCENE:
            return None if self.ending_complete else f"ending_{self.ending_scene}"
        if mode in (Mode.MENU, Mode.ENDINGS, Mode.CREDITS, Mode.MEMORIES):
            return mode.name.lower()
        if mode in (Mode.ECHO_SCENE, Mode.CORRECTION, Mode.WING_BLACKOUT, Mode.FINALE_TITLE,
                    Mode.CHAPTER_THREE_TITLE, Mode.CHAPTER_FOUR_TITLE, Mode.REVELATION_TITLE):
            return None
        return self.area

    @property
    def hidden_objects(self):
        hidden = []
        if not self.in_chapter_two or "phone_comparison" not in self.story.evidence:
            hidden.append("mira_private")
        if not self.in_chapter_two or not self.story.second_complete:
            hidden.append("home_gate")
        if self.in_chapter_four and (self.story.disappeared or
                                     self.mode == Mode.WING_BLACKOUT and self.scene_time >= 1.35):
            hidden.extend(("meet317", "corridor_saizo", "room_saizo"))
        return hidden

    @property
    def tutorial_step(self):
        if self.tutorial_status != "active":
            return None
        seen = self.tutorial_events | self.story.evidence.keys()
        return next((text for item, text in TUTORIAL_STEPS if item not in seen), "Tutorial complete.")

    def tutorial_event(self, event):
        if self.tutorial_status == "active":
            self.tutorial_events.add(event)

    def navigation(self, surface):
        objects = [] if self.area == "home" else [
            item for item in self.world.room["objects"] if item["id"] not in self.hidden_objects]
        if self.area == "night":
            objects = [item for item in objects if item["id"] in self.world.visible_objects]
        if self.area == "apartment" and self.story.complete:
            objects.append(self.EXIT)
        stop = required_stop(self) if self.difficulty == Difficulty.STORY else None
        target = next((item for item in objects if item["id"] == stop), None)
        if target and target["id"] == "bench" and self.in_chapter_two:
            target = {**target, "sign": "ARCHIVE WORKSTATION"}
            objects = [target if item["id"] == "bench" else item for item in objects]
        route = self.routes.path(self.world, target["point"]) if target and self.route_visible else ()
        self.interface.navigation(surface, self.world.position, objects, target, route)

    def update(self, dt, keyboard):
        dt = min(dt, 0.05)
        beautiful_lie = self.ending_id == "beautiful" and self.mode in (Mode.ENDING_SCENE, Mode.CREDITS)
        scene = self.soundtrack()
        excerpt = "menu_excerpt" if scene == "menu" else None
        if (self.mode == Mode.APARTMENT and self.in_finale and self.reunion_music
                and self.story.dialogue in (None, "perfect_echo")):
            excerpt = "reunion_excerpt"
        self.audio.set_music(scene, beautiful_lie=beautiful_lie, excerpt=excerpt)
        self.audio.update(dt)
        if self.mode in (Mode.ENDING_SCENE, Mode.CREDITS):
            self.scene_time += dt
            return
        if self.mode in (Mode.MENU, Mode.APARTMENT, Mode.MORNING, Mode.ECHO_SCENE, Mode.WING_BLACKOUT):
            self.elapsed += dt
        if self.mode == Mode.MORNING:
            self.morning_time += dt
            if self.morning_time >= 3.4:
                self.start_chapter()
        if self.mode in (Mode.CHAPTER_TWO_TITLE, Mode.CHAPTER_THREE_TITLE, Mode.CHAPTER_FOUR_TITLE, Mode.REVELATION_TITLE,
                         Mode.CORRECTION, Mode.ECHO_SCENE, Mode.WING_BLACKOUT, Mode.FINALE_TITLE):
            self.scene_time += dt
            duration = {Mode.CHAPTER_TWO_TITLE: 2.0, Mode.CHAPTER_THREE_TITLE: 2.25,
                        Mode.CHAPTER_FOUR_TITLE: 2.25, Mode.REVELATION_TITLE: 2.25, Mode.WING_BLACKOUT: 2.0,
                        Mode.FINALE_TITLE: 2.25,
                        Mode.CORRECTION: 3.2, Mode.ECHO_SCENE: 1.35 if getattr(self, "echo_arriving", False) else 0.90}
            if self.scene_time >= duration[self.mode]:
                self.finish_scene()
            return
        if self.mode != Mode.APARTMENT:
            return
        self.notice_time = max(0.0, self.notice_time - dt)
        if self.story.dialogue:
            return
        direction = pg.Vector2(
            int(keyboard.d or keyboard.right) - int(keyboard.a or keyboard.left),
            int(keyboard.s or keyboard.down) - int(keyboard.w or keyboard.up),
        )
        before = self.world.position
        self.world.move(direction, dt)
        if self.world.position != before:
            self.tutorial_event("move")
            self.step_distance += self.world.position.distance_to(before)
            if self.step_distance >= 22:
                self.step_distance -= 22
                self.audio.effect("footstep", 0.45)
        if self.area in ("apartment", "home", "iv_home", "sunlit"):
            self.world.update_lula(dt)
        elif self.area == "night":
            self.sync_night()
            self.world.update_lula(dt)

    def draw(self, surface):
        if self.mode == Mode.NEW_GAME_CONFIRM:
            self.interface.menu(surface, self.elapsed, 0, "")
            self.interface.confirm_new_game(surface, self.selection)
            return
        if (self.mode == Mode.MENU or (self.mode == Mode.DIFFICULTY and self.difficulty_return == Mode.MENU)
                or (self.mode == Mode.AUDIO and self.audio_return == Mode.MENU)):
            self.interface.menu(surface, self.elapsed, self.selection, self.menu_notice,
                                self.show_gallery, self.show_gallery and self.answered)
            if self.mode == Mode.DIFFICULTY:
                self.draw_difficulty(surface)
            elif self.mode == Mode.AUDIO:
                self.draw_audio(surface)
            return
        if self.mode in FINALE_VIEWS and self.mode != Mode.DECISION:
            self.draw_finale(surface)
            return
        nearby = self.nearby() if self.mode == Mode.APARTMENT and not self.story.dialogue else None
        marked = self.marked_objects()
        if self.area == "night":
            self.sync_night()
        if self.area in ("apartment", "home", "night", "iv_home", "sunlit"):
            self.world.draw(surface, self.elapsed, marked, nearby)
        else:
            archive = self.in_chapter_two and "photo_findings" in self.story.evidence
            self.world.draw(surface, self.elapsed, marked, nearby, self.hidden_objects, archive=archive,
                            diagnostic_power="power317" in self.story.evidence,
                            recording=self.story.dialogue == "original_record" and self.story.line < 3)
        if self.mode == Mode.MORNING:
            self.interface.morning(surface, self.morning_time)
            return
        if self.mode == Mode.CHAPTER_TWO_TITLE:
            self.interface.chapter_card(surface, self.scene_time, "CHAPTER II", "Someone Is Lying", "LATER THAT MORNING")
            return
        if self.mode == Mode.CHAPTER_THREE_TITLE:
            self.interface.chapter_card(surface, self.scene_time, "CHAPTER III", "The Cat That Shouldn't Exist", "THAT NIGHT")
            return
        if self.mode == Mode.CHAPTER_FOUR_TITLE:
            self.interface.chapter_card(surface, self.scene_time, "CHAPTER IV", "Room 317", "LATER THAT NIGHT")
            return
        if self.mode == Mode.REVELATION_TITLE:
            chapter, title = ("CHAPTER VI", "The Real Question") if self.in_revelation else (
                "CHAPTER V", "The Seventeenth Version")
            self.interface.chapter_card(surface, self.scene_time, chapter, title, "03:17 AM")
            return
        if self.mode == Mode.FINALE_TITLE:
            self.interface.chapter_card(surface, self.scene_time, "CHAPTER VII", "Everything You Ever Wanted", "08:00 AM")
            return
        if self.mode == Mode.WING_BLACKOUT:
            self.interface.wing_blackout(surface, self.scene_time)
            return
        if self.mode == Mode.CORRECTION:
            self.interface.correction(surface, self.scene_time)
            return
        if self.area == "apartment":
            location = "RS'S APARTMENT"
            time = "11:48 PM" if self.story.unknown_pending or self.story.board_available else "11:46 PM"
        elif self.area == "home":
            location, time = "RS'S APARTMENT", "MORNING"
        elif self.area in ("night", "iv_home"):
            location, time = "RS'S APARTMENT", "THAT NIGHT"
        else:
            location = self.world.room["label"]
            time = self.world.room["time"]
            if self.area == "campus_glitch":
                time = f"03:17:{int(self.elapsed) % 3:02d} AM"
            elif self.in_chapter_two and self.area == "lab":
                slipped = self.elapsed % 11 > 10.3 and not self.story.corrected
                time = "08:05 AM" if slipped else "08:06 AM"
        if self.mode == Mode.APARTMENT and self.story.dialogue:
            illustration = self.interface.dialogue_art(self.story.dialogue)
            if illustration is not None:
                surface.blit(illustration, (0, 0))
        guide = self.guide
        if self.mode == Mode.APARTMENT and not self.story.dialogue:
            self.navigation(surface)
        show_tutorial = self.area == "apartment" or self.tutorial_status == "active"
        self.interface.hud(surface, location, time, guide.objective, nearby,
                           self.notice if self.notice_time > 0 else "", show_tutorial, self.tutorial_step)
        if self.mode == Mode.PAUSE:
            self.interface.pause(surface, self.selection)
        elif self.mode == Mode.DIFFICULTY:
            self.draw_difficulty(surface)
        elif self.mode == Mode.AUDIO:
            self.draw_audio(surface)
        elif self.mode == Mode.HINT:
            self.interface.hint(surface, self.hints, self.hint_index, self.pointer, self.hint_extra,
                                self.hint_confirmation, self.puzzle_actions)
        elif self.mode == Mode.OBJECTIVES:
            self.interface.objectives(surface, *chapter_tasks(self), guide, self.route_visible,
                                      self.puzzle_actions, self.pointer)
        elif self.mode == Mode.TUTORIAL:
            self.interface.tutorial(surface, self.tutorial_step, self.puzzle_actions, self.pointer)
        elif self.mode == Mode.JOURNAL:
            self.interface.journal(surface, self.story, guide, self.journal_page, chapter_tasks(self)[1])
        elif self.mode == Mode.BOARD:
            feedback = self.feedback or self.current_claim_next_step()
            if not feedback and self.board_done:
                feedback = self.board_completion
            self.interface.board(surface, self.story, self.claim_index, self.evidence_index,
                                 self.verdict, self.solved, feedback, self.board_done, self.difficulty == Difficulty.STORY)
            self.interface.puzzle_controls(surface, self.puzzle_actions, self.pointer)
        elif self.mode == Mode.TIMELINE:
            feedback = ("Timeline complete. The reconstruction is in your journal."
                        if self.timeline_done else self.feedback)
            self.interface.timeline(surface, self.timeline_cards, self.timeline_index, feedback)
            self.interface.puzzle_controls(surface, self.puzzle_actions, self.pointer)
        elif self.mode == Mode.CHAPTER_COMPLETE:
            self.interface.chapter_complete(surface, *chapter_tasks(self), self.checkpoint_saved, self.area == "home")
            caption = ("Find the Apartment Exit" if self.in_chapter_two and self.area in ("lab", "campus")
                       else "Continue to Next Chapter")
            self.interface.puzzle_controls(surface, self.puzzle_actions, self.pointer, {"Continue": caption})
        elif self.mode == Mode.COMPARISON:
            if isinstance(self.comparison, PhotoComparison):
                self.comparison.draw(self.interface, surface, self.feedback, self.photo_images)
            else:
                self.comparison.draw(self.interface, surface, self.feedback)
            captions = {"Earlier": "Prev pair", "Later": "Next pair"} if isinstance(
                self.comparison, Reconstruction) else None
            self.interface.puzzle_controls(surface, self.puzzle_actions, self.pointer, captions)
        elif self.mode == Mode.DIAGNOSTICS:
            self.diagnostics.draw(self.interface, surface, self.feedback)
            self.interface.puzzle_controls(surface, self.puzzle_actions, self.pointer)
        elif self.mode == Mode.DECISION:
            self.draw_finale(surface)
        elif self.story.dialogue:
            self.interface.dialogue(surface, *self.story.current_line)

    def marked_objects(self):
        if self.difficulty == Difficulty.DETECTIVE or self.area == "home":
            return ()
        collected = self.story.evidence
        if self.in_finale:
            return tuple(key for key in (*[item["id"] for item in self.world.room["objects"]], "perfect_lula")
                         if key not in self.explored)
        if self.in_revelation:
            return tuple(item["id"] for item in self.world.room["objects"]
                         if item["id"] not in self.explored and item["id"] not in collected)
        if self.in_chapter_four:
            return tuple(item["id"] for item in self.world.room["objects"] if
                         item["id"] not in self.explored and item["id"] not in self.hidden_objects)
        if self.in_chapter_three:
            return ("night_lula",) if "night_lula" not in self.explored else ()
        visited = self.explored.copy()
        if self.area == "apartment":
            if "notes" in collected:
                visited.add("laptop")
            if "portrait" in collected:
                visited.add("photo")
            if "saizo_text" in collected and not self.story.unknown_pending:
                visited.add("phone")
            if self.story.unknown_pending:
                visited.discard("phone")
        if self.area == "lab":
            visited.update(target for target, item in self.story.awards.items() if item in collected)
            if not self.story.timeline_available or self.timeline_done:
                visited.add("timeline")
            if not self.story.ready_to_file(self.solved) or self.story.complete:
                visited.add("casefile")
            if self.in_chapter_two and "photo_findings" in collected and "archive_provenance" not in collected:
                visited.discard("bench")
        if self.in_chapter_two and self.area == "campus":
            if "phone_comparison" not in collected:
                visited.discard("saizo_campus")
            if "restricted_photo" in collected and "photo_findings" not in collected:
                visited.discard("mira_private")
        marked = [item["id"] for item in self.world.room["objects"]
                  if item["id"] not in visited and item["id"] not in self.hidden_objects]
        if self.area == "apartment" and "lula" not in visited:
            marked.append("lula")
        return marked

    def draw_difficulty(self, surface):
        self.interface.difficulty(surface, self.difficulty, self.selection, self.difficulty_notice)

    def draw_audio(self, surface):
        self.interface.audio_settings(surface, self.audio, self.audio_index, self.audio_notice)

    def close_audio(self):
        self.mode = self.audio_return

    def change_volume(self, value):
        saved = self.audio.set_volume(VOLUME_KEYS[self.audio_index], value)
        self.audio_notice = "" if saved else "Volume changed for this session. The preference could not be saved."

    def audio_key(self, key):
        if key in (keys.ESCAPE, keys.RETURN):
            self.close_audio()
        elif key in (keys.UP, keys.DOWN):
            self.audio_index = (self.audio_index + (1 if key == keys.DOWN else -1)) % len(VOLUME_KEYS)
        elif key in (keys.LEFT, keys.RIGHT):
            level = self.audio.volumes[VOLUME_KEYS[self.audio_index]]
            self.change_volume(level + (0.05 if key == keys.RIGHT else -0.05))

    def audio_click(self, point):
        if self.interface.audio_back.collidepoint(point):
            self.close_audio()
            return
        for index, box in enumerate(self.interface.volume_sliders):
            if box.collidepoint(point):
                self.audio_index = index
                self.change_volume((point[0] - box.x) / (box.width - 1))
                return

    def draw_finale(self, surface):
        ui = self.interface
        captions = {}
        if self.mode == Mode.DECISION:
            self.decision.draw(ui, surface)
            captions = {"Submit choice": "Confirm submission", "Continue": "Review choice",
                        "Close": "Back" if self.decision.confirming else "Close"}
        elif self.mode == Mode.ENDINGS:
            surface.blit(ui.menu_background, (0, 0))
            finale.draw_gallery(ui, surface, self.seventh_content, self.ending_profile, self.ending_index,
                                self.gallery_notice)
            captions = {"Close": "Main Menu"}
        elif self.mode == Mode.MEMORIES:
            surface.blit(ui.menu_background, (0, 0))
            person = self.seventh_content["memories"][self.memory_index][0]
            finale.draw_memories(ui, surface, self.seventh_content, self.finale_art.memory(person), self.memory_index)
            captions = {"Close": "Main Menu", "Earlier": "Previous", "Later": "Next"}
        elif self.mode == Mode.ENDING_SCENE:
            phase = self.seventh_content["endings"][self.ending_id]
            beats = phase["beats"]
            scene = self.ending_scene
            dissolve = (self.finale_art.scene("ideal") if scene == "original" and 0 < self.ending_beat < len(beats)
                        and beats[self.ending_beat - 1][0] == "ideal" else None)
            finale.draw_ending(ui, surface, self.finale_art.scene(scene), phase, FinaleArt.LABELS[scene],
                               self.ending_beat, self.scene_time, ui.fade, dissolve)
            captions = {"Continue": "Credits" if self.ending_complete else "Next", "Skip scene": "Skip cinematic",
                        "Replay scene": "Replay"}
        else:
            finale.draw_credits(ui, surface, ui.menu_background)
            ui.fade.set_alpha(round(120 * max(0, 1 - self.scene_time)))
            surface.blit(ui.fade, (0, 0))
            captions = {"Close": "Main Menu"}
        ui.puzzle_controls(surface, self.puzzle_actions, self.pointer, captions)

    def show_main_menu(self):
        self.mode = Mode.MENU
        self.selection = 2 if self.slot.path.is_file() else 0
        self.menu_notice = ""
        self.set_rain()

    def show_endings(self):
        self.mode = Mode.ENDINGS
        self.ending_index = 0
        self.gallery_notice = ""

    def open_decision(self):
        self.decision = Decision(self.seventh_content, self.story.evidence)
        self.mode = Mode.DECISION

    def return_to_decision(self):
        checkpoint = self.ending_profile.checkpoint
        items = checkpoint.get("evidence") if checkpoint else None
        if checkpoint and checkpoint.get("chapter") == 7 and isinstance(items, list) and OFFER in items:
            if self.load_game(checkpoint):
                return
        self.gallery_notice = "The final decision checkpoint is unavailable."

    def submit_decision(self):
        if not self.in_finale or OFFER not in self.story.evidence or not self.decision.confirming:
            return
        ending = self.decision.choice_id
        try:
            self.ending_profile.record(ending, self.campaign_state())
        except OSError:
            self.decision.notice = "The ending could not be saved. You can retry or go back."
            return
        self.start_ending(ending)

    @property
    def ending_complete(self):
        return self.ending_beat >= len(self.seventh_content["endings"][self.ending_id]["beats"])

    @property
    def ending_scene(self):
        beats = self.seventh_content["endings"][self.ending_id]["beats"]
        return beats[min(self.ending_beat, len(beats) - 1)][0]

    def start_ending(self, ending):
        if ending not in self.ending_profile.unlocked:
            return
        if self.mode != Mode.ENDING_SCENE:
            self.ending_from_campaign = self.mode == Mode.DECISION and not self.finale_revisit
        self.ending_id = ending
        self.ending_beat = 0
        self.mode = Mode.ENDING_SCENE
        self.scene_time = 0.0
        self.set_rain(quiet=True)
        if self.ending_scene == "ideal":
            self.audio.set_ambience(sunlight=0.17)

    def advance_ending(self, skip=False):
        if self.ending_complete:
            if self.ending_from_campaign and not self.ending_seen:
                self.ending_seen = True
                self.save_game()
            self.mode = Mode.CREDITS
            self.scene_time = 0.0
            self.set_rain(quiet=True)
            return
        previous = self.ending_scene
        beats = self.seventh_content["endings"][self.ending_id]["beats"]
        self.ending_beat = len(beats) if skip else self.ending_beat + 1
        if skip or self.ending_scene != previous:
            self.scene_time = 0.0
            self.set_rain(quiet=True)
            if not self.ending_complete:
                if self.ending_scene == "loop":
                    self.audio.set_ambience(sunlight=0.13)
                if self.ending_scene in ("reset", "notification"):
                    self.audio.set_ambience(rain=0.38)
                if self.ending_scene == "notification":
                    self.audio.effect("message")

    def click_finale(self, point):
        if self.mode == Mode.DECISION and not self.decision.confirming:
            for index in range(len(ENDING_IDS)):
                if self.decision.row(index).collidepoint(point):
                    self.decision.selected = index
                    break
        elif self.mode == Mode.ENDINGS:
            for index, ending in enumerate(ENDING_IDS):
                if ending_row(index).collidepoint(point):
                    self.ending_index = index
                    self.start_ending(ending)
                    break

    def finale_key(self, key):
        if key == keys.ESCAPE:
            if self.mode == Mode.ENDING_SCENE:
                self.puzzle_action("Skip scene" if not self.ending_complete else "Continue")
            else:
                self.puzzle_action("Close")
        elif self.mode == Mode.DECISION:
            if key == keys.RETURN:
                self.puzzle_action("Submit choice" if self.decision.confirming else "Continue")
            elif key == keys.H:
                self.open_hint()
            elif not self.decision.confirming:
                if key in (keys.LEFT, keys.RIGHT):
                    step = 1 if key == keys.RIGHT else -1
                    self.decision.record_index = (self.decision.record_index + step) % len(self.decision.records)
                elif key in (keys.UP, keys.DOWN):
                    step = 1 if key == keys.DOWN else -1
                    self.decision.selected = (self.decision.selected + step) % len(ENDING_IDS)
                elif pg.K_1 <= key <= pg.K_4:
                    self.decision.selected = key - pg.K_1
        elif self.mode == Mode.ENDINGS:
            if key in (keys.UP, keys.DOWN):
                self.ending_index = (self.ending_index + (1 if key == keys.DOWN else -1)) % len(ENDING_IDS)
            elif key in (keys.RETURN, keys.SPACE):
                self.start_ending(ENDING_IDS[self.ending_index])
            elif key == keys.R:
                self.return_to_decision()
        elif self.mode == Mode.MEMORIES and key in (keys.LEFT, keys.RIGHT):
            self.puzzle_action("Later" if key == keys.RIGHT else "Earlier")
        elif self.mode == Mode.ENDING_SCENE and key in (keys.RETURN, keys.SPACE):
            self.advance_ending()
        elif self.mode == Mode.CREDITS and key == keys.RETURN:
            self.show_endings()

    def menu_action(self):
        self.audio.effect("interface", 0.45)
        if self.mode == Mode.NEW_GAME_CONFIRM:
            if self.selection == 1:
                self.new_game()
            else:
                self.show_main_menu()
            return
        if self.mode == Mode.DIFFICULTY:
            if self.selection == 2:
                self.mode = self.difficulty_return
                self.selection = 3
            else:
                self.difficulty = tuple(Difficulty)[self.selection]
                try:
                    self.preferences.write({"difficulty": self.difficulty.value})
                    self.difficulty_notice = f"{self.difficulty.value} selected."
                except OSError:
                    self.difficulty_notice = "Difficulty changed for this session. The preference could not be saved."
            return
        if self.mode in (Mode.MENU, Mode.PAUSE) and self.selection == len(self.buttons) - 1:
            self.audio_return = self.mode
            self.audio_index = 0
            self.audio_notice = "" if self.audio.available else "No audio device. Settings can still be saved."
            self.mode = Mode.AUDIO
            return
        if self.selection == 3:
            self.difficulty_return = self.mode
            self.mode = Mode.DIFFICULTY
            self.selection = tuple(Difficulty).index(self.difficulty)
            self.difficulty_notice = ""
            return
        if self.mode == Mode.MENU:
            if self.selection == 0:
                if self.slot.path.is_file():
                    self.mode = Mode.NEW_GAME_CONFIRM
                else:
                    self.new_game()
            elif self.selection == 1:
                self.quit()
            elif self.selection == 2:
                self.load_game()
            elif self.selection == 4 and self.show_gallery:
                self.show_endings()
            elif self.selection == 5 and self.show_gallery and self.answered:
                self.memory_index = 0
                self.mode = Mode.MEMORIES
            return
        if self.selection == 0:
            self.mode = Mode.APARTMENT
        elif self.selection == 1:
            if self.save_on_exit():
                self.show_main_menu()
        else:
            if self.save_on_exit():
                self.show_main_menu()
                self.quit()

    @staticmethod
    def quit():
        pg.event.post(pg.event.Event(pg.QUIT))

    @property
    def buttons(self):
        if self.mode == Mode.MENU:
            return self.interface.menu_choices(self.show_gallery, self.show_gallery and self.answered)
        if self.mode == Mode.NEW_GAME_CONFIRM:
            return self.interface.new_game_buttons
        if self.mode == Mode.PAUSE:
            return self.interface.pause_buttons
        if self.mode == Mode.DIFFICULTY:
            return self.interface.difficulty_buttons
        return ()

    def mouse_move(self, point):
        self.pointer = point
        if self.mode == Mode.ENDINGS:
            for index in range(len(ENDING_IDS)):
                if ending_row(index).collidepoint(point):
                    self.ending_index = index
                    break
        for index, box in enumerate(self.buttons):
            if box.collidepoint(point):
                self.selection = index
                break

    def click(self, point):
        self.pointer = point
        if self.mode == Mode.AUDIO:
            self.audio_click(point)
            return
        for action, enabled in self.puzzle_actions.items():
            if enabled and self.interface.action_boxes[action].collidepoint(point):
                self.puzzle_action(action)
                return
        if self.mode in FINALE_VIEWS:
            self.click_finale(point)
            return
        if (self.mode == Mode.APARTMENT and self.in_finale and self.story.dialogue
                and pg.Rect(83, 471, 1114, 172).collidepoint(point)):
            self.advance_dialogue()
            return
        if self.mode in (Mode.APARTMENT, Mode.JOURNAL) and not self.story.dialogue:
            box = self.interface.objectives_box if self.mode == Mode.APARTMENT else self.interface.journal_tasks
            if box.collidepoint(point):
                self.open_objectives()
                return
            if (self.mode == Mode.APARTMENT and self.interface.tutorial_box.collidepoint(point)
                    and (self.area == "apartment" or self.tutorial_status == "active")):
                self.mode = Mode.TUTORIAL
                return
        if self.mode == Mode.COMPARISON and self.comparison.click(point):
            self.clear_feedback()
            return
        if self.mode == Mode.DIAGNOSTICS and self.diagnostics.click(point):
            self.open_diagnostic_file()
            return
        if self.mode == Mode.BOARD:
            self.board_click(point)
            return
        if self.mode == Mode.TIMELINE:
            for index in range(len(self.timeline_cards)):
                if self.interface.timeline_row(index).collidepoint(point):
                    self.timeline_index = index
                    self.feedback = ""
                    return
        for index, box in enumerate(self.buttons):
            if box.collidepoint(point):
                self.selection = index
                self.menu_action()
                break

    def notify(self, message):
        self.notice = message
        self.notice_time = 4.0

    def key_down(self, key):
        if self.mode == Mode.AUDIO:
            self.audio_key(key)
            return
        if self.mode in FINALE_VIEWS:
            self.finale_key(key)
            return
        if key == keys.F5 and self.mode in (Mode.APARTMENT, Mode.PAUSE) and not self.story.dialogue:
            previous = self.tutorial_events.copy()
            self.tutorial_event("save")
            saved = self.save_game(announce=True)
            if not saved:
                self.tutorial_events = previous
            if self.in_revelation and self.story.chapter_complete:
                self.checkpoint_saved = saved
            return
        if self.buttons:
            if key == keys.ESCAPE and self.mode == Mode.NEW_GAME_CONFIRM:
                self.show_main_menu()
            elif key in (keys.UP, keys.W) or (self.mode == Mode.NEW_GAME_CONFIRM and key == keys.LEFT):
                self.selection = (self.selection - 1) % len(self.buttons)
            elif key in (keys.DOWN, keys.S) or (self.mode == Mode.NEW_GAME_CONFIRM and key == keys.RIGHT):
                self.selection = (self.selection + 1) % len(self.buttons)
            elif key in (keys.RETURN, keys.SPACE):
                self.menu_action()
            elif key == keys.ESCAPE and self.mode == Mode.PAUSE:
                self.mode = Mode.APARTMENT
            elif key == keys.ESCAPE and self.mode == Mode.DIFFICULTY:
                self.selection = 2
                self.menu_action()
            return

        if self.mode == Mode.HINT:
            if key == keys.ESCAPE:
                self.puzzle_action("Close")
            elif key in (keys.H, keys.RETURN):
                if self.hint_confirmation:
                    if key == keys.RETURN:
                        self.puzzle_action("Reveal answer")
                else:
                    for action in ("Next hint", "More help", "Show answer"):
                        if self.puzzle_actions.get(action):
                            self.puzzle_action(action)
                            break
            return
        if key == keys.H and self.mode in (Mode.APARTMENT, Mode.JOURNAL, Mode.TIMELINE, Mode.BOARD,
                                          Mode.COMPARISON, Mode.OBJECTIVES, Mode.DIAGNOSTICS):
            self.open_hint()
            return
        if self.mode == Mode.OBJECTIVES:
            if key in (keys.ESCAPE, keys.O):
                self.puzzle_action("Close")
            elif key == keys.G:
                self.puzzle_action("Toggle route")
            return
        if self.mode == Mode.TUTORIAL:
            if key in (keys.ESCAPE, keys.T):
                self.puzzle_action("Close")
            elif key == keys.RETURN:
                self.puzzle_action("Start tutorial")
            elif key == keys.S:
                self.puzzle_action("Skip tutorial")
            return
        if key == keys.O and self.mode in (Mode.APARTMENT, Mode.JOURNAL) and not self.story.dialogue:
            self.open_objectives()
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
        if self.mode == Mode.COMPARISON:
            self.comparison_key(key)
            return
        if self.mode == Mode.DIAGNOSTICS:
            if key == keys.ESCAPE:
                self.mode = Mode.APARTMENT
            elif key == keys.RETURN:
                self.continue_diagnostics()
            elif key == keys.X:
                self.feedback = "Choose a folder or conversation entry to read it."
            elif self.diagnostics.move(key):
                self.open_diagnostic_file()
            return
        if self.mode in (Mode.CHAPTER_TWO_TITLE, Mode.CHAPTER_THREE_TITLE, Mode.CHAPTER_FOUR_TITLE, Mode.REVELATION_TITLE,
                         Mode.CORRECTION, Mode.ECHO_SCENE, Mode.WING_BLACKOUT, Mode.FINALE_TITLE):
            if key in (keys.RETURN, keys.ESCAPE):
                self.finish_scene()
            return
        if self.mode == Mode.CHAPTER_COMPLETE:
            if key == keys.ESCAPE or key == keys.RETURN and self.puzzle_actions["Continue"]:
                self.puzzle_action("Continue" if key == keys.RETURN else "Close")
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
            self.tutorial_event("journal")
        elif key == keys.T and (self.area == "apartment" or self.tutorial_status == "active"):
            self.mode = Mode.TUTORIAL
        elif key == keys.M and self.area != "apartment" and self.story.complete:
            self.read_chapter_message()
        elif key == keys.TAB:
            if self.story.board_available:
                self.feedback = ""
                self.explanation = ""
                self.mode = Mode.BOARD
                self.tutorial_event("board")
            else:
                self.notify("The Truth Board opens after the new message.")

    def advance_dialogue(self):
        in_prologue = self.area == "apartment"
        waiting_before = in_prologue and self.story.unknown_pending
        dialogue = self.story.dialogue
        collected = self.story.advance()
        target = {"saizo": "phone", "unknown": "phone", "phone_revisit": "phone"}.get(dialogue, dialogue)
        first_visit = (not self.story.dialogue and target not in self.explored
                       and (target in ("lula", "night_lula") or
                            any(item["id"] == target for item in self.world.room["objects"])))
        if first_visit:
            self.explored.add(target)
        if dialogue == "archive" and collected:
            self.explored.add("bench")
        if collected == "unknown_text":
            self.notify("Prologue complete")
        elif in_prologue and self.story.unknown_pending and not waiting_before:
            self.notify("New message  /  11:48 PM")
            self.audio.effect("message")
        elif collected:
            self.notify("Evidence added to Journal")
        if self.in_finale and not self.story.dialogue:
            if target in ("perfect_lula", "perfect_opening"):
                self.explored.add(target)
            if collected or first_visit or target in ("perfect_lula", "perfect_opening"):
                self.save_game()
            if dialogue == "offer":
                self.open_decision()
        elif self.in_revelation and not self.story.dialogue:
            if collected in ("clock_trace", "replay_trace"):
                self.select_fifth_claim()
            if collected == "fifth_log":
                self.mode = Mode.CHAPTER_COMPLETE
                self.checkpoint_saved = self.save_game()
            elif collected or first_visit:
                self.save_game()
        elif self.in_chapter_four and not self.story.dialogue:
            self.finish_wing_dialogue(dialogue, collected, first_visit)
        elif self.in_chapter_three and not self.story.dialogue:
            self.finish_night_dialogue(dialogue, collected, first_visit)
        elif not in_prologue and (collected or first_visit):
            self.save_game()
        if self.in_chapter_two and not self.story.dialogue:
            if dialogue == "private_request":
                self.save_game()
            elif dialogue == "saizo_private":
                self.open_comparison("phone_comparison")
            elif dialogue == "saizo_question":
                self.mode = Mode.COMPARISON
            elif dialogue == "mira_private":
                self.open_comparison("photo_findings")
            elif dialogue == "archive":
                self.claim_index = self.story.narrator_claim
            elif dialogue == "last_message":
                self.story.second_complete = True
                self.notify("Chapter II complete")
                self.checkpoint_saved = self.save_game()
                self.mode = Mode.CHAPTER_COMPLETE

    def finish_night_dialogue(self, dialogue, collected, first_visit):
        if dialogue == "feed_lula":
            self.story.fed_lula = True
            self.world.cat_facing = "left"
        if collected and collected != "directory_reference":
            self.select_third_claim()
        if dialogue == "echo_bowl" and collected:
            self.start_echo_scene(arriving=True)
        elif dialogue == "echo_window" and collected:
            self.start_echo_scene(arriving=False)
        elif dialogue == "memory_final" and self.story.third_complete:
            self.notify("Chapter III complete")
            self.mode = Mode.CHAPTER_COMPLETE
            self.checkpoint_saved = self.save_game()
            return
        if collected or first_visit or dialogue in ("feed_lula", "home_night"):
            self.save_game()

    def select_third_claim(self):
        available = self.story.third_claims.intersection(range(len(self.story.claims)))
        if available:
            self.claim_index = min(available - self.solved, default=min(available))

    def select_fourth_claim(self):
        available = self.story.fourth_claims.intersection(range(len(self.story.claims)))
        if available:
            self.claim_index = min(available - self.solved, default=min(available))

    def select_fifth_claim(self):
        available = self.story.fifth_claims.intersection(range(len(self.story.claims)))
        if available:
            self.claim_index = min(available - self.solved, default=max(available))

    def finish_wing_dialogue(self, dialogue, collected, first_visit):
        if dialogue == "meet317":
            self.story.met_saizo = True
        if dialogue == "saizo_missing":
            self.story.fourth_complete = True
            self.mode = Mode.CHAPTER_COMPLETE
            self.checkpoint_saved = self.save_game()
        elif collected or first_visit or dialogue in ("call_saizo", "meet317"):
            self.save_game()

    def current_claim_next_step(self):
        if self.claim_index not in self.solved and self.story.claims[self.claim_index]["evidence"] not in self.story.evidence:
            if self.difficulty == Difficulty.STORY:
                return missing_deduction_record(self.story, self.claim_index)
            return "This claim needs more evidence. Close the board and check the objective, or press H for help."
        return ""

    def find_board_evidence(self):
        if self.difficulty != Difficulty.STORY or self.claim_index in self.solved:
            return None
        evidence_id = self.story.claims[self.claim_index]["evidence"]
        if evidence_id in self.story.evidence:
            return list(self.story.evidence).index(evidence_id)
        return None

    def board_key(self, key):
        if key in (keys.TAB, keys.ESCAPE):
            self.mode = Mode.APARTMENT
            return
        elif key == keys.X:
            self.feedback = (self.current_claim_next_step() or self.explanation or
                             "Link a collected record and decide whether it supports, conflicts with, or leaves the claim unclear.")
            return
        elif key in (keys.UP, keys.DOWN):
            step = 1 if key == keys.DOWN else -1
            self.claim_index = (self.claim_index + step) % len(self.story.claims)
        elif key in (keys.LEFT, keys.RIGHT):
            step = 1 if key == keys.RIGHT else -1
            self.evidence_index = (self.evidence_index + step) % len(self.story.evidence)
        elif key == keys.R:
            index = self.find_board_evidence()
            if index is None:
                return
            self.evidence_index = index
        elif key in (pg.K_1, pg.K_2, pg.K_3):
            self.verdict = self.VERDICTS[key - pg.K_1]
        elif key == keys.RETURN:
            self.explanation = ""
            self.feedback = self.current_claim_next_step()
            if self.feedback:
                return
            if self.verdict is None:
                self.audio.effect("puzzle_error")
                self.feedback = "Select a verdict with 1, 2, or 3."
                return
            evidence_id = list(self.story.evidence)[self.evidence_index]
            correct, self.feedback = self.story.verify(self.claim_index, evidence_id, self.verdict)
            self.audio.effect("puzzle_success" if correct else "puzzle_error")
            if correct:
                is_new = self.claim_index not in self.solved
                self.solved.add(self.claim_index)
                if self.area != "apartment" and is_new:
                    self.save_game()
                if self.in_revelation and is_new and self.claim_index in self.story.fifth_claims:
                    if self.story.fifth_claims <= self.solved:
                        self.notify("Identity verified. The investigation log is ready.")
                    elif self.story.cache_unlocked(self.solved):
                        self.notify("Message cache unlocked in the research lab.")
                elif self.in_chapter_four and is_new and self.story.ready_for_warning(self.solved):
                    self.notify("A new warning entry is available on the diagnostic terminal.")
                elif self.in_chapter_three and not self.in_chapter_four and is_new and self.story.ready_for_message(self.solved):
                    self.notify("New message. Check the phone on the coffee table.")
                    self.audio.effect("message", 0.65 * 0.36)
                if self.in_chapter_two and self.claim_index == self.story.narrator_claim and not self.story.corrected:
                    self.start_correction()
            else:
                self.explanation = deduction_explanation(self.story, self.claim_index, evidence_id, self.verdict)
            return
        self.clear_feedback()

    def clear_feedback(self):
        self.feedback = self.explanation = ""

    def board_click(self, point):
        first = self.interface.first_board_row(self.story, self.claim_index)
        for row in range(min(3, len(self.story.claims))):
            if self.interface.board_row(row).collidepoint(point):
                self.claim_index = first + row
                self.clear_feedback()
                return
        for index, box in enumerate(self.interface.verdict_boxes):
            if box.collidepoint(point):
                self.board_key(pg.K_1 + index)
                return

    @property
    def board_done(self):
        if self.in_revelation:
            active_claims = self.story.fifth_claims & set(range(len(self.story.claims)))
            return bool(active_claims) and active_claims <= self.solved
        if self.in_chapter_four:
            return self.story.ready_for_warning(self.solved)
        if self.in_chapter_three:
            return self.story.ready_for_message(self.solved)
        if self.in_chapter_two:
            return self.story.ready_to_end(self.solved)
        required = range(len(self.story.claims)) if self.area == "apartment" else self.story.chapter_claims
        return self.solved.issuperset(required)

    @property
    def board_completion(self):
        if self.in_revelation:
            return "Available claims checked. Close the board and follow the current objective."
        if self.in_chapter_four:
            return ("Chapter IV deductions complete. Read the warning at the diagnostic terminal."
                    if not self.story.fourth_complete else "Chapter IV deductions complete.")
        if self.in_chapter_three:
            return ("Chapter III deductions complete. The anonymous message is in your journal."
                    if self.story.third_complete else
                    "Chapter III deductions complete. Read the anonymous message on the coffee table.")
        if self.in_chapter_two:
            if self.story.second_complete:
                return "Chapter II deductions complete. Return to the apartment."
            return "Chapter II deductions complete. Continue to read the new message."
        if self.area == "apartment":
            return "Practice complete. Continue to the apartment exit when ready."
        return ("Chapter I deductions complete. " +
                ("Review the incident file at the briefing table." if not self.story.complete
                 else "The incident file is closed."))

    @property
    def timeline_done(self):
        return "reconstruction" in self.story.evidence

    @property
    def puzzle_actions(self):
        if self.mode == Mode.DECISION:
            return ({"Submit choice": True, "Close": True} if self.decision.confirming else
                    {"Next record": True, "Hint": True, "Continue": True, "Close": True})
        if self.mode == Mode.ENDINGS:
            return {"Decision checkpoint": self.ending_profile.checkpoint is not None, "Close": True}
        if self.mode == Mode.ENDING_SCENE:
            return {"Replay scene": True, "Continue": True} if self.ending_complete else {
                "Skip scene": True, "Continue": True}
        if self.mode == Mode.CREDITS:
            return {"Endings": True, "Close": True}
        if self.mode == Mode.MEMORIES:
            return {"Earlier": True, "Later": True, "Close": True}
        if self.mode == Mode.BOARD:
            actions = {"Check": True, "Explain": True, "Hint": True, "Prev evidence": True, "Next evidence": True,
                       "Continue": self.board_done, "Close": True}
            if self.find_board_evidence() is not None:
                actions["Find evidence [R]"] = True
            return actions
        if self.mode == Mode.TIMELINE:
            return {"Check": not self.timeline_done, "Explain": True, "Hint": True,
                    "Earlier": not self.timeline_done, "Later": not self.timeline_done,
                    "Continue": self.timeline_done, "Close": True}
        if self.mode == Mode.COMPARISON:
            actions = {"Check": not self.comparison.done, "Explain": True, "Hint": True,
                       "Continue": self.comparison.done, "Close": True}
            if isinstance(self.comparison, PhoneComparison):
                actions["Ask Saizo"] = True
            if isinstance(self.comparison, CircuitPuzzle):
                actions["Reset"] = not self.comparison.done
            if isinstance(self.comparison, Reconstruction):
                actions.update(Earlier=True, Later=True)
            return actions
        if self.mode == Mode.DIAGNOSTICS:
            return {"Explain": True, "Hint": True,
                    "Continue": self.diagnostics.selected == 19 and not self.story.disappeared, "Close": True}
        if self.mode == Mode.CHAPTER_COMPLETE:
            return {"Continue": True, "Close": True}
        if self.mode == Mode.HINT:
            if self.hint_confirmation:
                return {"Reveal answer": True, "Close": True}
            if self.hint_extra:
                return {"Close": True}
            if self.hint_index + 1 < len(self.hints):
                return {"Next hint": True, "Close": True}
            if self.hint_more:
                return {"More help": True, "Close": True}
            if self.hint_solution:
                return {"Show answer": True, "Close": True}
            return {"Next hint": False, "Close": True}
        if self.mode == Mode.OBJECTIVES:
            return {"Hint": True, "Toggle route": self.difficulty == Difficulty.STORY, "Close": True}
        if self.mode == Mode.TUTORIAL:
            return {"Start tutorial": self.tutorial_status != "active", "Skip tutorial": True, "Close": True}
        return {}

    def puzzle_action(self, action):
        if self.mode in FINALE_VIEWS and action != "Hint":
            if self.puzzle_actions.get(action):
                self.finale_action(action)
            return
        if action == "Next hint":
            self.hint_index = min(self.hint_index + 1, len(self.hints) - 1)
        elif action == "More help":
            self.hints += (self.hint_more,)
            self.hint_more = None
            self.hint_index += 1
        elif action == "Show answer":
            self.hint_confirmation = True
        elif action == "Reveal answer":
            self.hint_extra = self.hint_solution
            self.hint_confirmation = False
        elif action == "Hint":
            self.open_hint()
        elif action == "Toggle route":
            if self.difficulty == Difficulty.STORY:
                self.route_visible = not self.route_visible
        elif action in ("Start tutorial", "Skip tutorial"):
            self.tutorial_status = "active" if action == "Start tutorial" else "skipped"
            self.mode = Mode.APARTMENT
        elif action == "Check":
            self.key_down(keys.RETURN)
        elif action == "Explain":
            self.key_down(keys.X)
        elif action in ("Reset", "Find evidence [R]"):
            self.key_down(keys.R)
        elif action == "Ask Saizo":
            self.mode = Mode.APARTMENT
            self.story.start("saizo_question")
        elif action in ("Prev evidence", "Next evidence", "Earlier", "Later"):
            self.key_down(keys.LEFT if action in ("Prev evidence", "Earlier") else keys.RIGHT)
        elif action == "Continue" and self.mode == Mode.DIAGNOSTICS:
            self.continue_diagnostics()
        elif (action in ("Continue", "Close") and self.mode == Mode.COMPARISON
              and isinstance(self.comparison, Reconstruction) and self.comparison.done):
            self.mode = Mode.CHAPTER_COMPLETE
        elif action == "Continue" and (
                self.mode == Mode.CHAPTER_COMPLETE or self.mode == Mode.BOARD and self.in_chapter_two):
            if self.mode == Mode.CHAPTER_COMPLETE and self.in_chapter_three:
                self.read_chapter_message()
                return
            if self.mode == Mode.CHAPTER_COMPLETE and self.area == "home":
                self.start_chapter_three()
                return
            self.mode = Mode.APARTMENT
            if self.in_revelation:
                return
            if self.in_chapter_four:
                if not self.story.fourth_complete:
                    self.notify("Open the terminal to read the new warning.")
                return
            if self.in_chapter_three:
                if not self.story.third_complete:
                    self.notify("New message. Check the phone on the coffee table.")
                return
            if not self.in_chapter_two or not self.story.second_complete:
                self.read_chapter_message()
        else:
            if self.mode == Mode.HINT:
                self.mode = self.hint_return
            elif self.mode == Mode.OBJECTIVES:
                self.mode = self.objectives_return
            else:
                self.mode = Mode.APARTMENT

    def finale_action(self, action):
        if self.mode == Mode.DECISION:
            if action == "Continue":
                self.decision.confirming = True
            elif action == "Submit choice":
                self.submit_decision()
            elif action == "Next record":
                self.finale_key(keys.RIGHT)
            elif self.decision.confirming:
                self.decision.confirming = False
                self.decision.notice = ""
            else:
                self.mode = Mode.APARTMENT
        elif self.mode == Mode.ENDING_SCENE:
            if action == "Replay scene":
                self.start_ending(self.ending_id)
            else:
                self.advance_ending(skip=action == "Skip scene")
        elif action == "Decision checkpoint":
            self.return_to_decision()
        elif action == "Endings":
            self.show_endings()
        elif action in ("Earlier", "Later"):
            step = 1 if action == "Later" else -1
            self.memory_index = (self.memory_index + step) % len(self.seventh_content["memories"])
        else:
            self.show_main_menu()

    def open_objectives(self):
        self.objectives_return = self.mode
        self.mode = Mode.OBJECTIVES

    def open_hint(self):
        self.tutorial_event("hint")
        self.hint_solution = self.solution_text()
        self.hint_confirmation = False
        self.hint_extra = ""
        if self.story.dialogue:
            guide = Guide("Finish reading the current exchange.",
                          "Advance each line with Enter to return to your investigation.",
                          "The journal will update automatically after the exchange if you collect new evidence.")
        elif self.mode == Mode.BOARD:
            guide = deduction_guide(self.story, self.claim_index, self.solved)
        elif self.mode == Mode.COMPARISON:
            guide = self.comparison.guide
        elif self.mode == Mode.DECISION:
            guide = DECISION_GUIDE
        elif self.mode == Mode.DIAGNOSTICS:
            guide = self.diagnostics.guide
        elif self.mode == Mode.TIMELINE:
            guide = (Guide("The timeline is complete.", "The reconstruction is now in the journal.",
                           "Choose Continue to return to the lab, then open the Truth Board with Tab.")
                     if self.timeline_done else
                     Guide("Arrange the records from earliest to latest.",
                           "Select a card, then move it with Earlier or Later, or with Left or Right.",
                           "Compare the printed hours and minutes. A later observation cannot come before an earlier one."))
        else:
            guide = self.guide
        self.hints = tuple(guide) if self.difficulty == Difficulty.STORY else tuple(guide[:2])
        self.hint_more = guide.hint if self.difficulty == Difficulty.DETECTIVE else None
        if self.difficulty == Difficulty.DETECTIVE and self.mode == Mode.BOARD and self.claim_index not in self.solved:
            if self.hint_solution:
                self.hints = (guide.objective, "Look for a record about the exact event or detail stated in the claim.")
            else:
                self.hints = (guide.objective, "The journal lists what you can investigate now. You can also try another claim.")
                self.hint_more = guide.detail
        self.hint_index = 0
        self.hint_return = self.mode
        self.mode = Mode.HINT

    def solution_text(self):
        if self.mode == Mode.DECISION:
            return DECISION_HELP
        if self.mode == Mode.BOARD and self.claim_index not in self.solved:
            claim = self.story.claims[self.claim_index]
            evidence = self.story.evidence.get(claim["evidence"])
            if evidence:
                return f"Link {evidence[0]}, select {claim['verdict']}, then choose Check Answer."
        if self.mode == Mode.TIMELINE and not self.timeline_done:
            order = sorted(self.timeline_cards, key=lambda card: card["order"])
            return "Order the cards " + ", ".join(card["time"] for card in order) + "."
        if self.mode == Mode.COMPARISON and not self.comparison.done:
            if isinstance(self.comparison, (MemoryComparison, AccessPuzzle, CircuitPuzzle, Reconstruction, IdentityTest)):
                return self.comparison.solution
            if isinstance(self.comparison, PhoneComparison):
                time = self.comparison.messages[self.comparison.mismatch]["time"]
                return f"Link the {time} message on each phone and choose answer 2."
            names = [self.comparison.regions[i][0] for i in sorted(self.comparison.mismatches)]
            return "Mark " + ", ".join(names[:-1]) + " and " + names[-1] + "."
        return ""

    def interact(self, target):
        if self.in_finale:
            if target == "offer" and OFFER in self.story.evidence:
                self.open_decision()
            elif target in self.seventh_content["dialogue"]:
                self.story.start(target)
                if target == "perfect_echo":
                    self.reunion_music = True
        elif self.in_revelation:
            self.interact_revelation(target)
        elif self.in_chapter_four:
            self.interact_wing(target)
        elif self.in_chapter_three:
            self.interact_night(target)
        elif target == "morning":
            self.audio.effect("door", 0.55)
            self.morning_time = 0.0
            self.mode = Mode.MORNING
        elif self.area == "apartment":
            self.story.interact(target)
        elif target == "lab_door":
            self.explored.add(target)
            self.travel("lab")
        elif target == "campus_door":
            self.explored.add(target)
            self.travel("campus")
        elif target == "home_gate" and self.in_chapter_two and self.story.second_complete:
            self.explored.add(target)
            self.travel("home")
            self.mode = Mode.CHAPTER_COMPLETE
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
            if self.in_chapter_two:
                self.notify("The Chapter I incident file is already closed.")
            elif self.story.ready_to_file(self.solved):
                self.story.complete = True
                self.notify("Incident file saved.")
                self.checkpoint_saved = self.save_game()
                self.mode = Mode.CHAPTER_COMPLETE
            else:
                self.notify("Finish the timeline and check all four Chapter I claims first.")
        elif self.in_chapter_two and target == "saizo_campus":
            if "saizo_account" in self.story.evidence:
                self.open_comparison("phone_comparison")
            else:
                self.story.start("saizo_private")
        elif self.in_chapter_two and target == "mira_private":
            if "restricted_photo" in self.story.evidence:
                self.open_comparison("photo_findings")
            else:
                self.story.start("mira_private")
        elif self.in_chapter_two and target == "bench" and "photo_findings" in self.story.evidence:
            if "archive_provenance" in self.story.evidence:
                self.notify("The archive provenance review is in your journal.")
            else:
                self.story.start("archive")
        else:
            self.story.start(target)

    def interact_night(self, target):
        if target == "night_lula":
            self.story.start(target)
        elif target not in self.world.visible_objects:
            return
        elif target == "feed_lula" and self.story.fed_lula:
            self.notify("Lula has eaten. He's staying close.")
        elif target == "echo_bowl":
            if not self.story.fed_lula:
                self.notify("Start with Lula's bowl, just to the left.")
            elif "bowl_observation" in self.story.evidence:
                self.notify("Echo's bowl is still empty. The observation is in your journal.")
            else:
                self.story.start(target)
        elif target == "memory_reader":
            self.open_comparison("memory_comparison")
        elif target == "memory_message":
            self.read_chapter_message()
        else:
            self.story.start(target)

    def interact_revelation(self, target):
        evidence = self.story.evidence
        blocked = {
            "loop_exit": ("replay_trace" in evidence, "Check the rack speaker before leaving Room 317."),
            "loop_lab": ("clock_trace" in evidence, "Observe the courtyard clock left of this door first."),
            "sender_cache": (self.story.cache_unlocked(self.solved),
                             "Check both narrator claims on the Truth Board to unlock this cache."),
            "live_binding": ("sender_cache" in evidence, "Read the preserved message cache at the upper-left desk."),
            "fifth_log": (self.story.fifth_claims <= self.solved,
                          "Run the live test and verify the receipt on the Truth Board first."),
            "final_reconstruction": (self.story.can_reconstruct(self.sixth_content["reconstruction"]),
                                     "Play the recording at the north console to complete the evidence set."),
        }
        allowed, reason = blocked.get(target, (True, ""))
        if not allowed:
            self.notify(reason)
        elif target in DOORS:
            area, position = DOORS[target]
            self.explored.add(target)
            self.travel(area, position)
            self.set_rain()
        elif target in ("live_binding", "final_reconstruction"):
            self.open_comparison(target)
        elif target == "fifth_log" and self.story.chapter_complete:
            self.mode = Mode.CHAPTER_COMPLETE
        elif target in self.story.awards:
            self.story.start(target)

    def interact_wing(self, target):
        evidence = self.story.evidence
        if target in self.WING_DOORS:
            if target == "night_lab_door" and not self.story.met_saizo:
                self.notify("Meet Saizo by the shelter first.")
                return
            if target == "door317" and not self.story.access_open:
                self.notify("Pair the access records at the panel to the right.")
                return
            area, position = self.WING_DOORS[target]
            self.audio.effect("door", 0.55)
            self.step_distance = 0
            self.explored.add(target)
            self.area, self.world = area, self.room(area)
            self.world.reset()
            if position is not None:
                self.world.position.update(position)
            self.set_rain()
            self.save_game()
        elif target == "access317":
            if "service_notice" in evidence:
                self.open_comparison(target)
            else:
                self.notify("The active handoff is on the lab briefing table.")
        elif target == "circuit317":
            self.open_comparison("power317")
        elif target == "diagnostics":
            if "power317" in evidence:
                self.diagnostics = DiagnosticViewer(self.fourth_content, self.story.ready_for_warning(self.solved))
                self.clear_feedback()
                self.mode = Mode.DIAGNOSTICS
            else:
                self.notify("Restore power at the circuit panel on the right.")
        else:
            self.story.start(target)

    def open_diagnostic_file(self):
        self.clear_feedback()
        award = self.diagnostics.awards.get(self.diagnostics.selected)
        if self.story.collect(award):
            self.feedback = "Evidence added to Journal."
            self.select_fourth_claim()
            self.save_game()

    def continue_diagnostics(self):
        if self.diagnostics.selected == 19 and not self.story.disappeared:
            self.story.collect("warning317")
            self.start_wing_blackout()
            self.save_game()

    def start_wing_blackout(self):
        self.mode = Mode.WING_BLACKOUT
        self.scene_time = 0.0
        self.set_rain(quiet=True)

    def start_chapter(self):
        chapter = ChapterOne(self.chapter_content, self.story)
        self.reset_session(chapter, "campus", self.solved)
        self.world.reset()
        self.claim_index = len(chapter.practice_claims)
        self.audio.effect("message")

    def read_chapter_message(self):
        if self.in_finale:
            if OFFER in self.story.evidence:
                self.open_decision()
            else:
                self.notify("Speak with VERITAS at the desk console first.")
            return
        if self.in_revelation:
            if self.story.chapter_complete:
                if self.story.chapter == 5:
                    self.start_revelation()
                else:
                    self.mode = Mode.FINALE_TITLE
                    self.scene_time = 0.0
                    self.set_rain(quiet=True)
            return
        if self.in_chapter_four:
            if self.story.fourth_complete:
                self.start_revelation()
            return
        if self.in_chapter_three:
            if self.story.third_complete:
                self.mode = Mode.CHAPTER_FOUR_TITLE
                self.scene_time = 0.0
                self.set_rain(quiet=True)
                return
            if not self.story.third_complete and self.story.ready_for_message(self.solved):
                self.story.start("memory_final")
        elif self.area == "home":
            self.start_chapter_three()
        elif not self.in_chapter_two:
            self.mode = Mode.CHAPTER_TWO_TITLE
            self.scene_time = 0.0
            self.audio.effect("message")
        elif not self.story.second_complete and self.story.ready_to_end(self.solved):
            self.story.start("last_message")

    def start_revelation(self):
        self.mode = Mode.REVELATION_TITLE
        self.scene_time = 0.0
        self.set_rain(quiet=True)

    def finish_scene(self):
        if self.mode == Mode.FINALE_TITLE:
            self.story.enter_finale(self.seventh_content)
            self.reset_session(self.story, "sunlit", self.solved)
            self.select_fifth_claim()
            self.world.reset()
            self.save_game()
        elif self.mode == Mode.REVELATION_TITLE:
            if self.in_revelation:
                self.story.enter_control(self.sixth_content)
                self.reset_session(self.story, "control", self.solved)
                self.select_fifth_claim()
            else:
                self.reset_session(Revelation(self.story, self.fifth_content), "loop317", self.solved)
                self.select_fourth_claim()
            self.world.reset()
            self.save_game()
        elif self.mode == Mode.CHAPTER_FOUR_TITLE:
            self.reset_session(ChapterFour(self.story, self.fourth_content), "iv_home", self.solved)
            self.world.reset()
        elif self.mode == Mode.WING_BLACKOUT:
            self.story.disappeared = True
            self.mode = Mode.APARTMENT
            self.set_rain()
            self.story.start("saizo_missing")
            self.save_game()
        elif self.mode == Mode.CHAPTER_THREE_TITLE:
            story = ChapterThree(self.story, self.third_content)
            self.reset_session(story, "night", self.solved)
            self.world.reset()
        elif self.mode == Mode.ECHO_SCENE:
            self.mode = Mode.APARTMENT
            self.set_rain()
            if not self.echo_arriving:
                self.notify("Lula is heading toward the desk.")
        elif self.mode == Mode.CHAPTER_TWO_TITLE:
            self.story = ChapterTwo(self.story, self.second_content)
            self.mode = Mode.APARTMENT
        else:
            self.story.corrected = True
            self.mode = Mode.BOARD
            self.feedback = "Correction accepted. Previous explanation withdrawn."
            self.save_game()

    def start_chapter_three(self):
        self.mode = Mode.CHAPTER_THREE_TITLE
        self.scene_time = 0.0
        self.set_rain(quiet=True)

    def start_echo_scene(self, arriving):
        self.mode = Mode.ECHO_SCENE
        self.echo_arriving = arriving
        self.scene_time = 0.0
        self.set_rain(quiet=True)

    def start_correction(self):
        self.mode = Mode.CORRECTION
        self.scene_time = 0.0
        self.audio.effect("message", 0.65 * 0.3)

    def open_comparison(self, evidence):
        self.comparison_evidence = evidence
        done = evidence in self.story.evidence
        if evidence == "phone_comparison":
            self.comparison = PhoneComparison(self.second_content["phone"], done)
        elif evidence == "memory_comparison":
            self.comparison = MemoryComparison(self.third_content["records"], done)
        elif evidence == "access317":
            self.comparison = AccessPuzzle(self.story.evidence["service_notice"], self.story.access_open)
        elif evidence == "power317":
            self.comparison = CircuitPuzzle(done)
        elif evidence == "live_binding":
            self.comparison = IdentityTest(done)
        elif evidence == "final_reconstruction":
            if self.reconstruction is None:
                self.reconstruction = Reconstruction(self.sixth_content["reconstruction"], self.story.evidence, done)
            self.comparison = self.reconstruction
        else:
            self.comparison = PhotoComparison(done)
            if self.photo_images is None:
                rs = self.apartment.rs["right"][0]
                self.photo_images = tuple(restricted_room_image(suspect, rs) for suspect in (False, True))
        self.clear_feedback()
        self.mode = Mode.COMPARISON

    def comparison_key(self, key):
        if key == keys.ESCAPE or (key == keys.RETURN and self.comparison.done):
            self.puzzle_action("Close" if key == keys.ESCAPE else "Continue")
        elif key == keys.X:
            self.feedback = self.explanation or (
                "Compare both copies for a conflict before choosing what the records prove."
                if isinstance(self.comparison, PhoneComparison) else
                self.comparison.explanation if isinstance(
                    self.comparison, (MemoryComparison, AccessPuzzle, CircuitPuzzle, IdentityTest, Reconstruction)) else
                "Mark a fixture only if the photograph conflicts with the signed reference and its metadata.")
        elif key == keys.Q and isinstance(self.comparison, PhoneComparison):
            self.puzzle_action("Ask Saizo")
        elif key == keys.RETURN:
            correct, self.feedback = self.comparison.check()
            self.audio.effect("puzzle_success" if correct else "puzzle_error")
            if correct:
                self.comparison.done = True
                self.explanation = ""
                if self.comparison_evidence == "access317":
                    self.story.access_open = True
                else:
                    self.story.collect(self.comparison_evidence)
                if self.in_revelation:
                    self.select_fifth_claim()
                elif self.in_chapter_four:
                    self.select_fourth_claim()
                elif self.in_chapter_three:
                    self.select_third_claim()
                else:
                    self.claim_index = self.story.chapter_end
                self.notify(self.comparison.issue)
                saved = self.save_game()
                if isinstance(self.comparison, Reconstruction):
                    self.checkpoint_saved = saved
            else:
                self.explanation = self.comparison.explanation
        elif self.comparison.key(key):
            self.clear_feedback()

    def travel(self, area, position=None):
        self.audio.effect("door", 0.55)
        self.step_distance = 0
        self.area = area
        self.world = self.room(area)
        self.world.reset()
        if position or area == "campus":
            self.world.position.update(position or (320, 171))
        self.checkpoint_saved = self.save_game()

    def timeline_key(self, key):
        if key == keys.ESCAPE:
            self.mode = Mode.APARTMENT
            return
        if key == keys.X:
            inversion = next(((left["time"], right["time"]) for left, right in
                              zip(self.timeline_cards, self.timeline_cards[1:]) if left["order"] > right["order"]), None)
            self.feedback = (f"{inversion[0]} is later than {inversion[1]}. Put the earlier time first."
                             if inversion else "The earliest time is first, and the later records follow in order.")
            return
        if self.timeline_done:
            if key == keys.RETURN:
                self.puzzle_action("Continue")
            return
        if key == keys.RETURN:
            if self.story.check_timeline(self.timeline_cards):
                self.audio.effect("puzzle_success")
                if self.story.collect("reconstruction"):
                    self.save_game()
            else:
                self.audio.effect("puzzle_error")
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

    def campaign_state(self):
        state = {
            "area": self.area,
            "position": list(self.world.position),
            "evidence": list(self.story.evidence),
            "solved": sorted(self.solved),
            "explored": sorted(self.explored),
            "complete": self.area != "apartment" and self.story.complete,
            "ending_seen": self.ending_seen,
        }
        if self.tutorial_status != "offer":
            state["tutorial"] = {"status": self.tutorial_status, "events": sorted(self.tutorial_events)}
        if self.in_chapter_two:
            state.update(chapter=2, corrected=self.story.corrected, second_complete=self.story.second_complete)
        if self.in_chapter_three:
            state.update(chapter=3, fed_lula=self.story.fed_lula)
        if self.in_chapter_four:
            state.update(chapter=4, met_saizo=self.story.met_saizo, access_open=self.story.access_open,
                         disappeared=self.story.disappeared, fourth_complete=self.story.fourth_complete)
        if self.in_revelation:
            state["chapter"] = self.story.chapter
        return state

    def save_on_exit(self):
        if (self.story is None or self.finale_revisit
                or self.mode in (Mode.MENU, Mode.NEW_GAME_CONFIRM, Mode.ENDINGS, Mode.MEMORIES,
                                 Mode.ENDING_SCENE, Mode.CREDITS)
                or self.mode == Mode.AUDIO and self.audio_return == Mode.MENU
                or self.mode == Mode.DIFFICULTY and self.difficulty_return == Mode.MENU):
            return True
        return self.save_game(resume=True)

    def save_game(self, announce=False, resume=False):
        if self.finale_revisit:
            if announce:
                self.notify("Final decision checkpoint available from Endings.")
            return True
        state = self.campaign_state()
        if resume and self.story.dialogue:
            state["resume_dialogue"] = [self.story.dialogue, self.story.line]
        try:
            if resume:
                self.restore(state)
            self.slot.write(state)
        except (OSError, SaveError):
            self.notify("Could not write the save. Press F5 to retry.")
            return False
        else:
            if announce:
                self.notify("Progress saved.")
            return True

    def load_game(self, checkpoint=None):
        try:
            state = self.slot.read() if checkpoint is None else checkpoint
            story, area, solved, position = self.restore(state)
        except SaveError as error:
            self.menu_notice = str(error)
            return False
        self.finale_revisit = checkpoint is not None
        if not self.finale_revisit:
            self.ending_seen = self.campaign_has_ending(state)
        self.reset_session(story, area, solved)
        self.tutorial_status = "offer"
        self.tutorial_events = set()
        tutorial = state.get("tutorial")
        if isinstance(tutorial, dict):
            status = tutorial.get("status")
            if status in ("active", "skipped"):
                self.tutorial_status = status
            events = tutorial.get("events")
            if isinstance(events, list):
                self.tutorial_events = {event for event in events if isinstance(event, str)}
            if "save" in self.tutorial_events:
                self.tutorial_event("continue")
        explored = state.get("explored", [])
        self.explored = {target for target in explored if isinstance(target, str)} if isinstance(explored, list) else set()
        if area == "lab" or (area == "campus" and story.RECORDS & story.evidence.keys()):
            self.explored.add("lab_door")
        self.world.reset()
        self.world.position = position
        if area != "apartment":
            self.claim_index = len(story.practice_claims)
        if self.in_revelation:
            self.select_fourth_claim()
            self.select_fifth_claim()
        elif self.in_chapter_four:
            self.select_fourth_claim()
        elif self.in_chapter_three:
            self.select_third_claim()
        elif self.in_chapter_two and len(story.claims) > story.chapter_end:
            self.claim_index = min(story.second_claims & set(range(len(story.claims))) - solved,
                                   default=story.chapter_end)
        self.notify("Progress loaded.")
        if self.in_finale:
            if OFFER in story.evidence:
                self.open_decision()
            elif "perfect_opening" not in self.explored:
                story.start("perfect_opening")
        elif self.in_revelation:
            if story.chapter_complete:
                self.checkpoint_saved = True
                self.mode = Mode.CHAPTER_COMPLETE
            elif story.chapter == 5 and "replay_trace" not in story.evidence:
                story.start("loop_opening")
            elif story.chapter == 6 and "original_record" not in story.evidence:
                story.start("control_opening")
        elif self.in_chapter_four:
            if story.fourth_complete:
                self.checkpoint_saved = True
                self.mode = Mode.CHAPTER_COMPLETE
            elif story.disappeared:
                story.start("saizo_missing")
            elif "warning317" in story.evidence:
                self.start_wing_blackout()
        elif self.in_chapter_two and story.narrator_claim in solved and not story.corrected:
            self.claim_index = story.narrator_claim
            self.start_correction()
        elif self.area == "home" or (self.in_chapter_three and story.third_complete):
            self.checkpoint_saved = True
            self.mode = Mode.CHAPTER_COMPLETE
        if self.mode == Mode.APARTMENT and (dialogue := self.saved_dialogue(story, state)):
            story.start(dialogue[0])
            story.line = dialogue[1]
        return True

    @staticmethod
    def saved_dialogue(story, state):
        saved = state.get("resume_dialogue")
        if isinstance(saved, list) and len(saved) == 2:
            key, line = saved
            if (isinstance(key, str) and key in story.story["dialogue"]
                    and type(line) is int and 0 <= line < len(story.story["dialogue"][key])):
                return key, line
        return None

    def restore(self, state):
        area, evidence, solved, complete, position = (
            state.get(field) for field in ("area", "evidence", "solved", "complete", "position")
        )
        if not isinstance(area, str) or area not in (
                "apartment", "home", "night", "sunlit", *self.room_content, *self.fourth_rooms, *self.revelation_rooms):
            raise SaveError("The saved location is invalid.")
        if (not isinstance(evidence, list) or any(type(item) is not str for item in evidence)
                or len(set(evidence)) != len(evidence)
                or not isinstance(solved, list) or any(type(index) is not int for index in solved)
                or type(complete) is not bool):
            raise SaveError("The saved investigation is invalid.")
        chapter = state.get("chapter", 1)
        if (type(chapter) is not int or chapter not in range(1, 8) or (chapter >= 2 and not complete)
                or (chapter == 3) != (area == "night") or (chapter == 4) != (area in self.fourth_rooms)
                or (chapter == 5) != (area in self.revelation_rooms and area != "control")
                or (chapter == 6) != (area == "control") or (chapter == 7) != (area == "sunlit")):
            raise SaveError("The saved chapter marker is invalid.")
        prologue = Prologue(self.content)
        for item in evidence:
            if item in self.content["evidence"]:
                prologue.collect(item)
        if prologue.board_available and not prologue.complete:
            raise SaveError("The saved prologue is incomplete.")
        story = prologue
        if area != "apartment":
            if not prologue.complete:
                raise SaveError("The chapter opening is missing from this save.")
            story = ChapterOne(self.chapter_content, prologue)
            if ("voss_message" not in evidence and
                    (chapter != 1 or area != "campus" or not self.saved_dialogue(story, state)
                     or state["resume_dialogue"][0] != "summons")):
                raise SaveError("The chapter opening is missing from this save.")
            for item in evidence:
                if item in self.chapter_content["evidence"]:
                    story.collect(item)
            if ("reconstruction" in story.evidence and not story.timeline_available
                    or complete and not story.ready_to_file(set(solved))):
                raise SaveError("The saved chapter is incomplete.")
            story.complete = complete
            if chapter >= 2:
                story = ChapterTwo(story, self.second_content)
                for item in evidence:
                    if item in self.second_content["evidence"]:
                        story.collect(item)
                story.corrected = state.get("corrected", False)
                story.second_complete = state.get("second_complete", False)
                if (type(story.corrected) is not bool or type(story.second_complete) is not bool
                        or not story.valid_progress(set(solved))):
                    raise SaveError("The saved Chapter II progression is invalid.")
            if chapter >= 3:
                story = ChapterThree(story, self.third_content)
                for item in evidence:
                    if item in self.third_content["evidence"]:
                        story.collect(item)
                story.fed_lula = state.get("fed_lula", False)
                if type(story.fed_lula) is not bool or not story.valid_memory_progress(set(solved)):
                    raise SaveError("The saved Chapter III progression is invalid.")
            if chapter >= 4:
                story = ChapterFour(story, self.fourth_content)
                for item in evidence:
                    if item in self.fourth_content["evidence"]:
                        story.collect(item)
                for flag in ("met_saizo", "access_open", "disappeared", "fourth_complete"):
                    value = state.get(flag, False)
                    if type(value) is not bool:
                        raise SaveError("The saved Chapter IV progression flag is invalid.")
                    setattr(story, flag, value)
                if not story.valid_wing_progress(set(solved), area):
                    raise SaveError("The saved Chapter IV progression is invalid.")
            if chapter >= 5:
                story = Revelation(story, self.fifth_content)
                for item in evidence:
                    if item in self.fifth_content["evidence"]:
                        story.collect(item)
                if chapter >= 6:
                    story.enter_control(self.sixth_content)
                    for item in evidence:
                        if item in self.sixth_content["evidence"]:
                            story.collect(item)
                if chapter == 7:
                    story.enter_finale(self.seventh_content)
                    for item in evidence:
                        if item in self.seventh_content["evidence"]:
                            story.collect(item)
                if not story.valid_revelation(set(solved), area, self.sixth_content["reconstruction"]):
                    raise SaveError("The saved Chapter V–VII progression is invalid.")
        if area == "home" and (not isinstance(story, ChapterTwo) or not story.second_complete):
            raise SaveError("The apartment return requires a completed Chapter II.")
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
