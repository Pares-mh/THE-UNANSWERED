"""Fictional access, electrical routing, and file navigation for Room 317."""

from collections import deque

import pygame as pg
from pgzero.constants import keys

from game.guidance import Guide
from settings import AMBER, MUTED, PAPER, STEEL


class AccessPuzzle:
    choices = (("Day Inventory", "Night Maintenance", "Incident Copy"),
               ("East Circle", "West Triangle", "North Square"))
    expected = [1, 1]
    issue = "Access paired correctly. The Room 317 door is unlocked."
    explanation = "Read the current handoff. It identifies an active slip and its matching station marker."
    solution = "Choose Night Maintenance and West Triangle, then select Check Answer."

    def __init__(self, evidence, done=False):
        self.evidence = evidence
        self.done = done
        self.selected = self.expected.copy() if done else [None, None]
        self.row = self.column = 0

    @property
    def guide(self):
        if self.done:
            return Guide("The door is unlocked.", "Continue, then use the Room 317 door.", "The labeled door is above and to the left.")
        return Guide("Match the active slip to the station marker.", "Read the Night Maintenance handoff on this screen.",
                     "A record counts if it is current. Archived slips may describe the same door without applying tonight.")

    @staticmethod
    def box(row, column):
        return pg.Rect(188 + column * 300, 348 + row * 83, 279, 37)

    def key(self, key):
        if key in (keys.UP, keys.DOWN):
            self.row = 1 - self.row
        elif key in (keys.LEFT, keys.RIGHT):
            self.column = (self.column + (1 if key == keys.RIGHT else -1)) % 3
        elif key == keys.SPACE and not self.done:
            self.selected[self.row] = self.column
        elif pg.K_1 <= key <= pg.K_3 and not self.done:
            self.column = key - pg.K_1
            self.selected[self.row] = self.column
        else:
            return False
        return True

    def click(self, point):
        for row, choices in enumerate(self.choices):
            for column, _ in enumerate(choices):
                if self.box(row, column).collidepoint(point):
                    self.row, self.column = row, column
                    if not self.done:
                        self.selected[row] = column
                    return True
        return False

    def check(self):
        if None in self.selected:
            return False, "Choose a slip and a station marker."
        if self.selected != self.expected:
            return False, "That pairing does not match the current handoff."
        return True, self.issue

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Pair the Access Records", "")
        ui.text(surface, "Choose the slip and station marker named in the collected handoff.", 188, 195, "body", AMBER)
        ui.panel(surface, pg.Rect(188, 237, 902, 72))
        ui.text(surface, self.evidence[0], 201, 242, "button")
        ui.wrap(surface, self.evidence[1], 201, 271, 875, "small", MUTED, 18)
        for row, items in enumerate(self.choices):
            ui.text(surface, ("SLIP", "STATION MARKER")[row], 188, 325 + row * 83, "mono", MUTED)
            for column, label in enumerate(items):
                option(ui, surface, self.box(row, column), f"{column + 1}  {label}",
                       self.selected[row] == column, (self.row, self.column) == (row, column))
        ui.wrap(surface, self.issue if self.done else feedback, 188, 493, 900, "small", AMBER, 19)
        ui.text(surface, "Arrows  Focus     Space, 1–3 or click  Select     Enter  Check     H  Hint     Esc  Close",
                188, 555, "small", MUTED)


def option(ui, surface, box, label, selected, focused):
    pg.draw.rect(surface, "#483b28" if selected else STEEL, box)
    pg.draw.rect(surface, AMBER if selected else "#586774", box, 2 if selected else 1)
    if focused:
        pg.draw.rect(surface, "#bfd5dd", box.inflate(-6, -6), 1)
    ui.text(surface, label, *box.center, "small", PAPER, "center")


class CircuitPuzzle:
    ports = ((1, 2), (1, 3), (2, 3), (0, 3), (0, 1, 2), (0, 1), (0, 1), (1, 3), (0, 3))
    initial = (1, 1, 2, 3, 2, 2, 1, 0, 1)
    vectors = ((0, -1), (1, 0), (0, 1), (-1, 0))
    issue = "Power reached the diagnostic terminal."
    explanation = "A connector passes power only when the next tile has a connector facing back. Follow the illuminated line."
    solution = ("Top row from left: right/down, left/right, left/down. Middle left: left/up. "
                "Middle right: up/right. Other tiles can stay as they are.")

    def __init__(self, done=False):
        self.done = done
        self.focus = 3
        self.turns = [0] * len(self.ports) if done else list(self.initial)

    def edges(self, index):
        return {(direction + self.turns[index]) % 4 for direction in self.ports[index]}

    def powered(self):
        if 3 not in self.edges(3):
            return set(), False
        powered = {3}
        queue = deque([3])
        while queue:
            here = queue.popleft()
            for direction in self.edges(here):
                dx, dy = self.vectors[direction]
                x, y = here % 3 + dx, here // 3 + dy
                if 0 <= x < 3 and 0 <= y < 3:
                    neighbor = y * 3 + x
                    if neighbor not in powered and (direction + 2) % 4 in self.edges(neighbor):
                        powered.add(neighbor)
                        queue.append(neighbor)
        return powered, 5 in powered and 1 in self.edges(5)

    @property
    def guide(self):
        if self.done:
            return Guide("The terminal has power.", "Continue, then cross to the terminal.", "The terminal is on the upper-left desk.")
        return Guide("Connect the source to the terminal.", "Start at the left edge of the middle-left tile.",
                     "Follow matching ports. The top row is one way to carry the live line around the center tile.")

    @staticmethod
    def box(index):
        return pg.Rect(504 + 84 * (index % 3), 238 + 84 * (index // 3), 74, 74)

    def rotate(self, index):
        if not self.done:
            self.turns[index] = (self.turns[index] + 1) % 4

    def reset(self):
        if not self.done:
            self.turns = list(self.initial)
            self.focus = 3

    def key(self, key):
        if key in (keys.UP, keys.DOWN, keys.LEFT, keys.RIGHT):
            dx, dy = dict(zip((keys.UP, keys.RIGHT, keys.DOWN, keys.LEFT), self.vectors))[key]
            self.focus = ((self.focus // 3 + dy) % 3) * 3 + (self.focus % 3 + dx) % 3
        elif key == keys.SPACE:
            self.rotate(self.focus)
        elif key == keys.R:
            self.reset()
        else:
            return False
        return True

    def click(self, point):
        for index in range(len(self.ports)):
            if self.box(index).collidepoint(point):
                self.focus = index
                self.rotate(index)
                return True
        return False

    def check(self):
        return (True, self.issue) if self.powered()[1] else (False, "Power has not reached the terminal. Match the facing connectors.")

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Restore the Terminal Circuit", "")
        ui.text(surface, "Rotate tiles until a continuous line connects the source to the terminal.", 188, 195, "body", AMBER)
        powered, delivered = self.powered()
        for index in range(len(self.ports)):
            box = self.box(index)
            color = "#f0c474" if index in powered else "#7892a0"
            pg.draw.rect(surface, STEEL if index == self.focus else "#18242e", box)
            pg.draw.rect(surface, "#bcd5d8" if index == self.focus else "#415663", box, 2 if index == self.focus else 1)
            for direction in self.edges(index):
                dx, dy = self.vectors[direction]
                end = (box.centerx + dx * 37, box.centery + dy * 37)
                pg.draw.line(surface, color, box.center, end, 5)
            pg.draw.circle(surface, color, box.center, 6)
            if index % 3 < 2 and 1 in self.edges(index) and 3 in self.edges(index + 1) and index in powered:
                pg.draw.line(surface, color, (box.right, box.centery), (box.right + 10, box.centery), 5)
            if index < 6 and 2 in self.edges(index) and 0 in self.edges(index + 3) and index in powered:
                pg.draw.line(surface, color, (box.centerx, box.bottom), (box.centerx, box.bottom + 10), 5)
        middle = self.box(3).centery
        pg.draw.line(surface, AMBER, (441, middle), (503, middle), 5)
        pg.draw.line(surface, AMBER if delivered else "#586c78", (746, middle), (807, middle), 5)
        ui.text(surface, "POWER SOURCE", 425, middle, "mono", AMBER, "midright")
        ui.text(surface, "TERMINAL", 823, middle, "mono", AMBER if delivered else MUTED, "midleft")
        ui.text(surface, "LIVE" if delivered else "OFFLINE", 823, middle + 25, "small", MUTED)
        ui.wrap(surface, self.issue if self.done else feedback, 188, 506, 904, "small", AMBER, 20)
        ui.text(surface, "Arrows  Focus     Space or click  Rotate     R  Reset     Enter  Check     H  Hint",
                188, 554, "small", MUTED)


class DiagnosticViewer:
    """Read-only fictional files. Entries always come from local story data."""

    awards = {16: "unfinished016", 17: "subject_index", 18: "saizo_records"}

    def __init__(self, content, warning):
        self.content = content
        self.warning = warning
        self.selected = 1

    @property
    def items(self):
        return range(1, 20 if self.warning else 19)

    @staticmethod
    def box(number):
        if number >= 18:
            return pg.Rect(188, 445 + 43 * (number - 18), 306, 35)
        index = number - 1
        return pg.Rect(188 + 104 * (index % 3), 217 + 37 * (index // 3), 98, 32)

    def move(self, key):
        if key in (keys.UP, keys.DOWN, keys.LEFT, keys.RIGHT):
            step = {keys.UP: -3, keys.DOWN: 3, keys.LEFT: -1, keys.RIGHT: 1}[key]
            self.selected = (self.selected - 1 + step) % len(self.items) + 1
            return True
        return False

    def click(self, point):
        for index in self.items:
            if self.box(index).collidepoint(point):
                self.selected = index
                return True
        return False

    @property
    def guide(self):
        if self.warning:
            return Guide("Open the self-reference warning.", "Select the warning entry below the folder index.",
                         "Read the warning, then choose Continue.")
        return Guide("Browse the subject folders and the conversation file.",
                     "Open RS-016, RS-017 and the conversation file to record evidence.",
                     "Use the folders for their labels and notes. Link the recorded facts on the Truth Board.")

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Diagnostic Files", "")
        for index in self.items:
            label = f"RS-{index:03}" if index < 18 else ("Saizo conversation file" if index == 18 else "Self-reference warning")
            option(ui, surface, self.box(index), label, self.selected == index, False)
        ui.panel(surface, pg.Rect(523, 217, 570, 315))
        if self.selected == 19:
            title, *content = self.content["warning"]
        elif self.selected == 18:
            title, *content = self.content["saizo_file"]
        else:
            title = f"RS-{self.selected:03} · SUBJECT RECORD"
            content = self.content["records"].get(str(self.selected),
                                                  ("Directory entry", "Only the folder header is available."))
        ui.wrap(surface, title, 548, 240, 518, "heading", AMBER, 34)
        top = 323
        for line in content:
            top = ui.wrap(surface, line, 548, top, 505, "body", PAPER, 27) + 13
        ui.text(surface, feedback, 188, 544, "small", AMBER)
        ui.text(surface, "Arrows/click  Browse     Enter  Continue     H  Hint     Esc  Close",
                538, 550, "small", MUTED)
