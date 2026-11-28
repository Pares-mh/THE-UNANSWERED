"""Interactive classification of the three memory-card records."""

import pygame as pg
from pgzero.constants import keys

from game.guidance import Guide
from settings import AMBER, MUTED, PAPER, STEEL


class MemoryComparison:
    choices = ("Past memory", "Tonight", "Rebuilt entry")
    issue = "Memory comparison findings added to your journal."

    def __init__(self, records, done=False):
        self.records = records
        self.row = self.column = 0
        self.expected = [record["category"] for record in records]
        self.selected = self.expected.copy() if done else [None] * len(records)
        self.done = done

    @staticmethod
    def box(row, column):
        return pg.Rect(689 + 134 * column, 260 + 88 * row, 123, 31)

    def key(self, key):
        if key in (keys.UP, keys.DOWN):
            self.row = (self.row + (1 if key == keys.DOWN else -1)) % len(self.records)
        elif key in (keys.LEFT, keys.RIGHT):
            self.column = (self.column + (1 if key == keys.RIGHT else -1)) % len(self.choices)
        elif key == keys.SPACE and not self.done:
            self.selected[self.row] = self.column
        elif pg.K_1 <= key <= pg.K_3 and not self.done:
            self.column = key - pg.K_1
            self.selected[self.row] = self.column
        else:
            return False
        return True

    def click(self, point):
        for row in range(len(self.records)):
            for column in range(len(self.choices)):
                if self.box(row, column).collidepoint(point):
                    self.row, self.column = row, column
                    if not self.done:
                        self.selected[row] = column
                    return True
        return False

    def check(self):
        if None in self.selected:
            return False, "Choose a source for all three records before checking."
        if len(set(self.selected)) != len(self.choices):
            return False, "Use each source once. Each record has a different origin."
        if self.selected != self.expected:
            return False, "At least one source is misplaced. Check each label against what the entry describes."
        return True, self.issue

    @property
    def explanation(self):
        return ("Use the dates to separate earlier notes from observations made tonight. "
                "An entry that combines details from both needs a different label.")

    @property
    def guide(self):
        if self.done:
            return Guide("The findings are recorded.", "The combined entry cannot verify tonight's events on its own.",
                         "Choose Continue, then check the Chapter III claims on the Truth Board.")
        return Guide("Identify the source of each record.", "Read the dates and source labels beneath the record titles.",
                     "Look for the same folded paw and feeding detail in different records. One entry borrows both.")

    @property
    def solution(self):
        return " / ".join(f"{record['label']}: {self.choices[index]}" for record, index in zip(self.records, self.expected))

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Compare the Memory Records", "")
        ui.text(surface, "Give each record a different source. Use its date and the details it contains.", 188, 194,
                "body", AMBER)
        for row, record in enumerate(self.records):
            y = 231 + 88 * row
            pg.draw.rect(surface, STEEL if row == self.row else "#151e28", (188, y, 904, 85))
            ui.text(surface, record["label"], 201, y + 3, "button", PAPER)
            ui.text(surface, record["source"], 201, y + 28, "small", MUTED)
            ui.wrap(surface, record["detail"], 201, y + 48, 466, "small", PAPER, 16)
            for index, label in enumerate(self.choices):
                box = self.box(row, index)
                chosen = self.selected[row] == index
                focus = self.row == row and self.column == index
                pg.draw.rect(surface, "#483b28" if chosen else "#101720", box)
                pg.draw.rect(surface, AMBER if chosen else "#596a78", box, 2 if chosen else 1)
                if focus:
                    pg.draw.rect(surface, "#c4d9df", box.inflate(-6, -6), 1)
                ui.text(surface, f"{index + 1} {label}", *box.center, "small", PAPER, "center")
                if chosen:
                    ui.text(surface, "SELECTED", box.centerx, box.bottom + 4, "mono", AMBER, "midtop")
        ui.wrap(surface, self.issue if self.done else feedback, 188, 502, 894, "small", AMBER, 20)
        ui.text(surface, "Arrows  Focus     Space, 1–3 or click  Select     Enter  Check     H  Hint     Esc  Close",
                188, 556, "small", MUTED)
