"""Chapter II comparison puzzles and their shared UI inputs."""

import pygame as pg
from pgzero.constants import keys

from game import art
from game.fonts import load_font
from game.guidance import Guide
from settings import AMBER, MUTED, PAPER, STEEL


class PhoneComparison:
    players = ("rs", "saizo")
    answers = (
        "The matching time proves Rs's copy is correct.",
        "The copies conflict. Either copy could still be inaccurate.",
        "Saizo's recollection proves his copy is correct.",
    )
    issue = "Phone comparison recorded in your journal."

    def __init__(self, messages, done=False):
        self.messages = messages
        self.column = self.row = 0
        mismatch, = (i for i, row in enumerate(messages) if row["rs"] != row["saizo"])
        self.mismatch = mismatch
        self.selected = [mismatch, mismatch] if done else [None, None]
        self.answer = 1 if done else None
        self.done = done

    @staticmethod
    def card(column, row):
        return pg.Rect(188 + column * 458, 247 + row * 58, 444, 53)

    @staticmethod
    def answer_box(index):
        return pg.Rect(188, 452 + 27 * index, 904, 25)

    def key(self, key):
        if key in (keys.LEFT, keys.RIGHT):
            self.column = 1 - self.column
        elif key in (keys.UP, keys.DOWN):
            self.row = (self.row + (1 if key == keys.DOWN else -1)) % len(self.messages)
        elif key == keys.SPACE:
            self.pick()
        elif key in (pg.K_1, pg.K_2, pg.K_3) and not self.done:
            self.answer = key - pg.K_1
        else:
            return False
        return True

    def pick(self):
        if not self.done:
            self.selected[self.column] = None if self.selected[self.column] == self.row else self.row

    def click(self, point):
        for column in range(2):
            for row in range(len(self.messages)):
                if self.card(column, row).collidepoint(point):
                    self.column, self.row = column, row
                    self.pick()
                    return True
        for index in range(len(self.answers)):
            if not self.done and self.answer_box(index).collidepoint(point):
                self.answer = index
                return True
        return False

    def check(self):
        if self.selected != [self.mismatch] * 2:
            return False, "Link the conflicting entry on each phone."
        if self.answer != 1:
            return False, "Choose what the two linked entries establish."
        return True, self.issue

    @property
    def explanation(self):
        if self.selected != [self.mismatch] * 2:
            return "Compare entries with the same sender and minute. Focus on a difference in the wording."
        return "Matching account labels and times align the copies. They cannot verify either copy's contents."

    @property
    def guide(self):
        if self.done:
            return Guide("The comparison is recorded.", "The two copies conflict.", "Continue to meet Mira.")
        if self.selected != [self.mismatch] * 2:
            return Guide("Look for the same exchange on both phones.", "Compare Rs's outgoing messages.",
                         "Sender and time establish which entries correspond. Different wording establishes the conflict.")
        return Guide("Decide what the paired lines establish.", "The time and account labels match on both devices.",
                     "A discrepancy alone cannot tell you which copy reflects the original wording.")

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Compare Phone Records", "")
        ui.text(surface, "Select one conflicting message on each phone. What can you conclude?", 188, 191, "body", AMBER)
        for column, owner in enumerate(("RS'S PHONE", "SAIZO'S PHONE")):
            x = 188 + column * 458
            device = pg.Rect(x - 5, 216, 454, 210)
            pg.draw.rect(surface, "#0b1119", device.move(0, 3), border_radius=10)
            pg.draw.rect(surface, "#14202b", device, border_radius=10)
            pg.draw.rect(surface, "#546777", device, 1, border_radius=10)
            pg.draw.rect(surface, "#526574", (device.centerx - 20, 224, 40, 2), border_radius=1)
            ui.text(surface, owner, x + 7, 224, "mono", MUTED)
            for row, message in enumerate(self.messages):
                box = self.card(column, row)
                selected = self.selected[column] == row
                focused = self.column == column and self.row == row
                pg.draw.rect(surface, STEEL if selected else "#151e28", box)
                pg.draw.rect(surface, AMBER if selected else "#b8d0d5" if focused else "#364554", box, 2 if selected else 1)
                ui.text(surface, f"{message['time']}   /   {message['account']}", box.x + 12, box.y + 4, "mono", MUTED)
                if selected:
                    ui.text(surface, "LINKED", box.right - 10, box.y + 4, "mono", AMBER, "topright")
                if focused:
                    pg.draw.rect(surface, "#b8d0d5", box.inflate(-6, -6), 1)
                ui.wrap(surface, message[self.players[column]], box.x + 12, box.y + 23, box.width - 24,
                        "small", PAPER, 16)
        for index, answer in enumerate(self.answers):
            box = self.answer_box(index)
            pg.draw.rect(surface, "#364554", box, 1)
            if index == self.answer:
                pg.draw.rect(surface, STEEL, box)
                pg.draw.rect(surface, AMBER, box, 1)
            ui.text(surface, f"{index + 1}  {answer}", box.x + 9, box.y + 2, "small")
        ui.text(surface, self.issue if self.done else feedback, 188, 537, "small", AMBER)
        ui.text(surface, "Arrows  Focus     Space/click  Link     1–3/click  Deduction     Q  Ask Saizo     H  Hint",
                188, 559, "small", MUTED)


class PhotoComparison:
    issue = "Survey discrepancies recorded in your journal."
    regions = (
        ("Room plaque", (11, 14, 46, 22), "Plate reads R-204.", "Plate reads R-240."),
        ("Wall display", (70, 13, 60, 30), "Log dates installation to 06:20 AM.", "Display visible in the 11:52 PM photo."),
        ("Server rack", (144, 22, 67, 51), "Rack bolted to far-right wall.", "Rack standing away from wall."),
        ("Floor vent", (13, 71, 53, 18), "Vent against the left wall.", "Vent against the left wall."),
        ("Workstation seat", (86, 72, 46, 23), "Seat tucked under bench.", "Seat tucked under bench."),
    )
    mismatches = frozenset(index for index, (_, _, reference, suspect) in enumerate(regions)
                           if reference != suspect)

    def __init__(self, done=False):
        self.focus = 0
        self.selected = set(self.mismatches) if done else set()
        self.done = done

    @staticmethod
    def frame(column):
        return pg.Rect(188 + column * 458, 239, 448, 200)

    def region_box(self, column, index):
        x, y, w, h = self.regions[index][1]
        frame = self.frame(column)
        return pg.Rect(frame.x + x * 2, frame.y + y * 2, w * 2, h * 2)

    def key(self, key):
        if key in (keys.LEFT, keys.UP, keys.RIGHT, keys.DOWN):
            self.focus = (self.focus + (1 if key in (keys.RIGHT, keys.DOWN) else -1)) % len(self.regions)
        elif key == keys.SPACE:
            self.pick()
        else:
            return False
        return True

    def pick(self):
        if not self.done:
            self.selected.symmetric_difference_update({self.focus})

    def click(self, point):
        for column in range(2):
            for index in range(len(self.regions)):
                if self.region_box(column, index).collidepoint(point):
                    self.focus = index
                    self.pick()
                    return True
        return False

    def check(self):
        if self.selected != self.mismatches:
            return False, "Recheck the selected fixtures against the signed survey and installation log."
        return True, self.issue

    @property
    def explanation(self):
        if self.selected - self.mismatches:
            return "Some marked fixtures match the reference. Keep only details that conflict with the documentation."
        return "Compare layout and installation dates as well as the written room identifier."

    @property
    def guide(self):
        if self.done:
            return Guide("The comparison is recorded.", "The photo's attribution remains unresolved.",
                         "Continue, then look for the archive workstation in the lab.")
        return Guide("Compare fixtures in the two images.",
                     "Read the signed survey and installation log below the two images.",
                     "Use the signed survey for room identity and layout. Use the installation log to test which equipment existed.")

    def draw(self, ui, surface, feedback, images):
        ui.overlay(surface, "Examine the Photograph", "")
        ui.text(surface, "Mark every fixture that conflicts with the documented room.", 188, 191, "body", AMBER)
        for column, heading in enumerate(("SIGNED R-204 SURVEY  /  06:00 PM", "RESTRICTED PHOTO  /  11:52 PM")):
            frame = self.frame(column)
            ui.text(surface, heading, frame.x, 216, "mono", MUTED)
            surface.blit(images[column], frame)
            pg.draw.rect(surface, "#526271", frame, 1)
            for index, (name, _, _, _) in enumerate(self.regions):
                box = self.region_box(column, index)
                active = index == self.focus
                color = AMBER if index in self.selected else "#b8d0d5" if active else "#668392"
                pg.draw.rect(surface, color, box, 2 if active else 1)
                if active and index in self.selected:
                    pg.draw.rect(surface, "#b8d0d5", box.inflate(-6, -6), 1)
                ui.text(surface, f"{index + 1}" + (" +" if index in self.selected else ""),
                        box.x + 3, box.y + 2, "mono", color)
        name, _, reference, suspect = self.regions[self.focus]
        ui.text(surface, name, 188, 449, "button", AMBER)
        ui.text(surface, f"{len(self.selected)} marked", 1092, 454, "mono", MUTED, "topright")
        ui.text(surface, f"Reference · {reference}", 188, 481, "small")
        ui.text(surface, f"Photo · {suspect}", 646, 481, "small")
        ui.text(surface, "The signed survey predates the photo. The installation log dates the display.", 188, 509,
                "small", MUTED)
        ui.text(surface, self.issue if self.done else feedback, 188, 534, "small", AMBER)
        ui.text(surface, "Arrows  Focus     Space or click  Mark     Enter  Check     H  Hint", 188, 559, "small", MUTED)


def restricted_room_image(suspect, rs):
    """Render the same room from a fixed viewpoint with three fixture changes."""
    frame = pg.Surface((224, 100)).convert()
    art.rect(frame, "#1c2733", 0, 0, 224, 100)
    art.rect(frame, "#344956", 9, 8, 207, 55)
    for y in range(12, 64, 6):
        art.line(frame, "#2e414e", (9, y), (215, y))
    art.polygon(frame, "#2b3a46", [(9, 62), (216, 62), (224, 100), (0, 100)])
    for y in (67, 76, 89):
        art.line(frame, "#43505a", (0, y), (223, y))
    for x in range(0, 224, 25):
        art.line(frame, "#384956", (x, 63), (int(x * 1.14) - 15, 100))
    art.rect(frame, "#202e3c", 19, 32, 32, 37)
    art.rect(frame, "#475b66", 21, 33, 27, 33)
    art.rect(frame, "#263d4a", 25, 35, 18, 11)
    art.rect(frame, "#a69164", 42, 55, 3, 2)
    art.rect(frame, "#202b34", 15, 19, 41, 16)
    label = load_font("IBMPlexMono-Regular.ttf", 10).render("R-240" if suspect else "R-204", False, "#f0cd91")
    frame.blit(label, label.get_rect(center=(35, 27)))
    art.rect(frame, "#526270", 70, 48, 63, 5)
    art.rect(frame, "#3c4d57", 70, 53, 63, 12)
    art.rect(frame, "#222f3a", 74, 65, 5, 11)
    art.rect(frame, "#222f3a", 123, 65, 5, 11)
    if suspect:
        art.rect(frame, "#192934", 80, 16, 42, 23)
        art.rect(frame, "#6a8284", 82, 18, 38, 18)
        art.rect(frame, "#2f5865", 84, 20, 34, 14)
        for y in (22, 25, 28):
            art.line(frame, "#99ccbe", (88, y), (104 + y % 5, y))
    else:
        art.rect(frame, "#3d4e59", 99, 26, 6, 5)
    rack = 148 if suspect else 182
    art.rect(frame, "#172330", rack, 28, 23, 43)
    art.rect(frame, "#4e636f", rack + 2, 28, 20, 4)
    for y in range(34, 65, 7):
        art.rect(frame, "#344651", rack + 3, y, 16, 5)
        art.rect(frame, "#81aa97", rack + 15, y + 1, 2, 1)
    art.rect(frame, "#1a2832", 21, 75, 27, 9)
    for x in range(23, 48, 3):
        art.line(frame, "#566671", (x, 76), (x, 82))
    art.ellipse(frame, "#25343f", (89, 83, 30, 10))
    art.rect(frame, "#526471", 96, 76, 16, 9)
    art.rect(frame, "#364454", 96, 83, 16, 6)
    if suspect:
        frame.blit(pg.transform.scale(rs, (18, 25)), (134, 73))
    return pg.transform.scale(frame, PhotoComparison.frame(0).size)
