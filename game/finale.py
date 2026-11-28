"""Final choices, independent ending unlocks, and finale presentation."""

import pygame as pg

from game.guidance import Guide
from game.saves import SaveError, SaveSlot
from settings import AMBER, INK, MUTED, PAPER


ENDING_IDS = ("truth", "beautiful", "ambition", "unanswered")
OFFER = "final_offer"
DECISION_GUIDE = Guide(
    "Choose what to submit and whether to stay.",
    "Review the existing case records on this screen. The verified report is already prepared.",
    "An incomplete report leaves out your conclusion. An accusation needs evidence that identifies the person responsible.",
)
DECISION_HELP = ("To submit the evidence-based conclusion and leave the simulation, select "
                 "Submit the verified report and leave, then read and confirm your choice.")


class EndingProfile:
    def __init__(self, campaign_path):
        self.slot = SaveSlot(campaign_path.with_suffix(".endings.json"))
        self.unlocked, self.checkpoint = self.read()

    def read(self):
        try:
            data = self.slot.read()
        except SaveError:
            return set(), None
        entries = data.get("unlocked")
        unlocked = {key for key in ENDING_IDS if isinstance(entries, list) and key in entries}
        checkpoint = data.get("checkpoint")
        return unlocked, checkpoint if isinstance(checkpoint, dict) else None

    def record(self, ending, checkpoint):
        latest, _ = self.read()
        unlocked = self.unlocked | latest | {ending}
        self.slot.write({"unlocked": [key for key in ENDING_IDS if key in unlocked], "checkpoint": checkpoint})
        self.unlocked, self.checkpoint = unlocked, checkpoint


def next_step(story):
    if OFFER in story.evidence:
        return "offer", Guide("Press M or use the console to make your final choice.",
                             "You can keep exploring the apartment before submitting anything.",
                             "Review your previous evidence directly on the decision screen.")
    return "offer", Guide("Explore the apartment or speak to VERITAS at the desk.",
                         "Use E at the VERITAS CONSOLE near the upper-left desk.",
                         "The messages and conversations are optional. The console presents the offer.")


def tasks(story):
    offered = OFFER in story.evidence
    return "Chapter VII", (("Hear the offer at the VERITAS console", offered),
                           ("Review the report and choose what to submit", False))


class Decision:
    def __init__(self, content, evidence):
        self.choices = content["choices"]
        self.evidence = evidence
        self.records = tuple((question, key) for question, key in content["review"] if key in evidence)
        self.selected = self.record_index = 0
        self.confirming = False
        self.notice = ""

    @property
    def choice_id(self):
        return ENDING_IDS[self.selected]

    @staticmethod
    def row(index):
        return pg.Rect(188, 235 + index * 69, 475, 50)

    def draw(self, ui, surface):
        if self.confirming:
            ui.overlay(surface, "Confirm Final Submission", "")
            label, description = self.choices[self.choice_id]
            ui.text(surface, label, 188, 224, "heading", AMBER)
            ui.wrap(surface, description, 188, 287, 825, "body")
            ui.wrap(surface, "Confirm to play this outcome. You can return to this choice from Endings.",
                    188, 390, 825, "body", MUTED)
            ui.wrap(surface, self.notice, 188, 516, 825, "small", AMBER)
            return
        ui.overlay(surface, "Final Submission", "")
        ui.text(surface, "Your verified report is ready. Review the case records and choose what to submit.",
                188, 193, "small", MUTED)
        for index, ending in enumerate(ENDING_IDS):
            label = self.choices[ending][0]
            ui.button(surface, self.row(index), f"{index + 1}   {label}", self.selected == index)
        review = pg.Rect(693, 235, 399, 256)
        ui.panel(surface, review)
        question, record_id = self.records[self.record_index]
        label, detail = self.evidence[record_id]
        ui.text(surface, f"CASE RECORD {self.record_index + 1}/{len(self.records)}", 709, 249, "mono", AMBER)
        y = ui.wrap(surface, question, 709, 280, 365, "button", PAPER, 25)
        y = ui.wrap(surface, label, 709, y + 10, 365, "small", AMBER, 20)
        ui.wrap(surface, detail, 709, y + 3, 365, "small", PAPER, 21)
        ui.text(surface, "Up / Down  Choose    Left / Right  Review records    Enter  Review choice    H  Hint    Esc  Close",
                188, 547, "small", MUTED)


def ending_row(index):
    return pg.Rect(188, 231 + 66 * index, 571, 48)


def draw_gallery(ui, surface, content, profile, selected, notice):
    ui.overlay(surface, "Endings", "")
    ui.text(surface, f"{len(profile.unlocked)} of {len(ENDING_IDS)} discovered.", 188, 191, "body", MUTED)
    for index, ending in enumerate(ENDING_IDS):
        label = content["endings"][ending]["title"] if ending in profile.unlocked else "Undiscovered ending"
        ui.button(surface, ending_row(index), f"{index + 1}   {label}", selected == index)
    ui.wrap(surface, "Select a discovered ending to replay its cinematic. Your gallery persists when you start a new campaign.",
            795, 239, 298, "body", MUTED, 28)
    ui.text(surface, notice, 188, 535, "small", AMBER)


def draw_memories(ui, surface, content, image, index):
    person, title, text = content["memories"][index]
    ui.overlay(surface, "Memories", "")
    ui.text(surface, f"FICTIONAL ARCHIVE  /  {index + 1} OF {len(content['memories'])}", 188, 194, "mono", AMBER)
    surface.blit(image, (188, 241))
    ui.text(surface, person, 716, 247, "heading", AMBER)
    ui.wrap(surface, title, 716, 300, 360, "heading", PAPER, 35)
    ui.wrap(surface, text, 716, 370, 360, "body", MUTED, 28)


def draw_ending(ui, surface, scene, phase, title, index, played_for, shade, previous=None):
    surface.blit(scene, (0, 0))
    if previous is not None and played_for < 1.4:
        previous.set_alpha(round(255 * (1 - played_for / 1.4)))
        surface.blit(previous, (0, 0))
        previous.set_alpha(None)
    elif previous is None:
        shade.set_alpha(round(175 * max(0, 1 - played_for / 0.7)))
        surface.blit(shade, (0, 0))
    if index < len(phase["beats"]):
        _, speaker, line = phase["beats"][index]
        pg.draw.rect(surface, INK, (0, 0, 1280, 62))
        ui.text(surface, title[0], 87, 25, "mono", AMBER)
        ui.text(surface, title[1], 1193, 25, "mono", MUTED, "topright")
        ui.panel(surface, pg.Rect(83, 440, 1114, 126))
        x = ui.speaker_art(surface, speaker, 455)
        ui.text(surface, speaker, x, 458, "mono", AMBER)
        ui.wrap(surface, line, x, 490, 1154 - x, "body", PAPER, 27)
    else:
        ui.overlay(surface, phase["title"], "")
        ui.wrap(surface, phase["message"], 188, 267, 886, "heading", PAPER, 40)
        ui.text(surface, "ENDING DISCOVERED", 188, 216, "mono", AMBER)


def draw_credits(ui, surface, background):
    surface.blit(background, (0, 0))
    ui.overlay(surface, "THE UNANSWERED", "")
    ui.text(surface, "PROJECT OWNER AND DEVELOPER", 188, 217, "mono", AMBER)
    ui.text(surface, "Md Pares Mahmud", 188, 250, "heading", PAPER)
    ui.text(surface, "TECHNOLOGY", 188, 328, "mono", AMBER)
    ui.text(surface, "Python · Pygame Zero · Pygame", 188, 359, "body", PAPER)
    ui.text(surface, "TYPEFACES · SIL OPEN FONT LICENSE 1.1", 188, 421, "mono", AMBER)
    ui.text(surface, "Libre Caslon Text by Impallari Type · Barlow by The Barlow Project Authors",
            188, 452, "body", PAPER)
    ui.text(surface, "IBM Plex Mono by IBM Corp.", 188, 482, "body", PAPER)
