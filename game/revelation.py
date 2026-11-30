"""Chapter V and VI progression and interactive evidence review."""

import pygame as pg
from pgzero.constants import keys

from game.guidance import Guide
from game.story import ChapterFour, Investigation
from settings import AMBER, MUTED, PAPER


class Revelation(ChapterFour):
    ROUTE_V = ("replay_trace", "clock_trace", "sender_cache", "live_binding", "fifth_log")

    def __init__(self, fourth, content):
        self.chapter_end = fourth.chapter_end
        self.practice_claims = fourth.practice_claims
        self.chapter_one_claims = fourth.chapter_one_claims
        self.content, self.third_content = fourth.content, fourth.third_content
        self.earlier_claims, self.previous_claims = fourth.earlier_claims, fourth.previous_claims
        self.fourth_content, self.fifth_content = fourth.fourth_content, content
        self.complete, self.corrected = fourth.complete, fourth.corrected
        self.second_complete, self.fed_lula = fourth.second_complete, fourth.fed_lula
        self.met_saizo, self.access_open = fourth.met_saizo, fourth.access_open
        self.disappeared, self.fourth_complete = fourth.disappeared, fourth.fourth_complete
        self.prior_claims = fourth.claims
        self.chapter = 5
        Investigation.__init__(self, fourth.story, "loop_opening", fourth.awards)
        self.merge(content)
        self.evidence.update(fourth.evidence)

    def merge(self, content):
        self.story = {**self.story, "dialogue": self.story["dialogue"] | content["dialogue"],
                      "evidence": self.story["evidence"] | content["evidence"]}
        self.awards = self.awards | content["awards"]

    def enter_control(self, content):
        self.merge(content)
        self.chapter = 6
        self.start("control_opening")

    def enter_finale(self, content):
        self.merge(content)
        self.chapter = 7
        self.start("perfect_opening")

    @property
    def claims(self):
        return self.prior_claims + [claim for claim in self.fifth_content["claims"] if claim["evidence"] in self.evidence]

    @property
    def fifth_claims(self):
        first = len(self.prior_claims)
        return set(range(first, first + len(self.fifth_content["claims"])))

    def cache_unlocked(self, solved):
        first = len(self.prior_claims)
        return {"replay_trace", "clock_trace"} <= self.evidence.keys() and {first, first + 1} <= solved

    @property
    def chapter_complete(self):
        return ("fifth_log" if self.chapter == 5 else "final_reconstruction") in self.evidence

    def can_reconstruct(self, steps):
        return all(set(step["records"]) <= self.evidence.keys() for step in steps)

    def valid_revelation(self, solved, area, steps):
        known = self.evidence.keys()
        contiguous = all(previous in known for previous, current in zip(self.ROUTE_V, self.ROUTE_V[1:])
                         if current in known)
        return (self.fourth_complete and contiguous
                and (area == "loop317" or "replay_trace" in known)
                and (area not in ("lab_glitch", "control", "sunlit") or "clock_trace" in known)
                and ("sender_cache" not in known or self.cache_unlocked(solved))
                and ("fifth_log" not in known or self.fifth_claims <= solved)
                and (self.chapter == 5 or "fifth_log" in known)
                and ("final_reconstruction" not in known or self.can_reconstruct(steps))
                and (self.chapter != 7 or self.chapter_complete))


DOORS = {
    "loop_exit": ("campus_glitch", (320, 282)),
    "loop_entry": ("loop317", (319, 297)),
    "loop_lab": ("lab_glitch", (319, 299)),
    "loop_campus": ("campus_glitch", (320, 167)),
}


def tasks(story, solved):
    known = story.evidence
    if story.chapter == 6:
        return "Chapter VI", (
            ("Play the recording at the control room console", "original_record" in known),
            ("Connect five pairs of evidence at the reconstruction table", story.chapter_complete),
        )
    return "Chapter V", (
        ("Check the rack speaker and observe the courtyard clock", "clock_trace" in known),
        ("Challenge both narrator claims on the Truth Board", story.cache_unlocked(solved)),
        ("Read the message cache in the research lab", "sender_cache" in known),
        ("Run the live test and verify its receipt on the Truth Board", story.fifth_claims <= solved),
        ("Submit the log at the research lab briefing table", story.chapter_complete),
    )


def next_step(area, story, solved):
    known = story.evidence
    if story.chapter_complete:
        if story.chapter == 5:
            return None, Guide("Chapter V complete. Press M to enter the control room.",
                               "Your evidence and checked claims carry over.",
                               "Use Continue to Next Chapter on the completion screen or press M here.")
        return None, Guide("Chapter VI complete. Press M to continue to Chapter VII.",
                           "The investigation reconstruction is in the journal.",
                           "Continue from the completion screen or press M here.")
    if story.chapter == 6:
        if "original_record" not in known:
            return "original_record", Guide("Play the recording at the north console.",
                                            "Go to the console marked RECORDING PLAYER and press E.",
                                            "Read the recording to the end to file it in your journal.")
        return "final_reconstruction", Guide("Press E at the reconstruction table below the right-hand racks.",
                                             "Press E at RECONSTRUCTION TABLE below the right-hand racks.",
                                             "Read each pair of records and pick what both can support.")
    if area == "loop317":
        if "replay_trace" not in known:
            return "replay_trace", Guide("Check the rack speaker where Saizo was standing.",
                                         "Walk to RACK SPEAKER near the upper-right racks and press E.",
                                         "Watch for anything that changes when Rs calls out.")
        return "loop_exit", Guide("Leave Room 317 through the south courtyard exit.",
                                  "Use the door labeled COURTYARD at the bottom of the room.",
                                  "The courtyard clock is beside the research lab entrance.")
    if area == "campus_glitch" and "clock_trace" not in known:
        return "clock_trace", Guide("Observe the clock left of the research lab door.",
                                     "Go north to COURTYARD CLOCK and press E.",
                                     "Watch the seconds long enough to see whether the display keeps advancing.")
    if not story.cache_unlocked(solved):
        return None, Guide("Press Tab and check both narrator claims on the Truth Board.",
                           "Use the rack speaker observation and the courtyard clock record.",
                           "Test whether the observations conflict with the narrator's descriptions.")
    if area == "campus_glitch":
        return "loop_lab", Guide("Enter the research lab through the north courtyard door.",
                                 "Press E at RESEARCH LAB, above the central walkway.",
                                 "Your next station is inside the research lab.")
    if "sender_cache" not in known:
        return "sender_cache", Guide("Read the message cache at the upper-left desk.",
                                     "Press E at MESSAGE CACHE and read the full export.",
                                     "Compare its receipt times with the anonymous messages you collected.")
    if "live_binding" not in known:
        return "live_binding", Guide("Run the live identity test at the center bench.",
                                     "Press E at LIVE SESSION TEST and submit a symbol of your choice.",
                                     "A response to a new input can tie the test to whoever is here now.")
    if not story.fifth_claims <= solved:
        return None, Guide("Press Tab and verify the current subject's identity.",
                           "Link the Live response receipt to the new identity claim.",
                           "Check whether the receipt binds the running subject and the input you just submitted.")
    return "fifth_log", Guide("File the investigation log at the lower-right table.",
                               "Press E at INVESTIGATION LOG and finish reading to save the chapter.",
                               "The log records established findings and leaves Saizo's fate open.")


def draw_choice(ui, surface, box, label, focus, selected):
    pg.draw.rect(surface, "#483b28" if selected else "#18232f", box)
    pg.draw.rect(surface, AMBER if selected else "#596a78", box, 2 if selected else 1)
    if focus:
        pg.draw.rect(surface, "#c4d9df", box.inflate(-6, -6), 1)
    ui.text(surface, label, box.left + 14, box.centery, "small", PAPER, "midleft")
    if selected:
        ui.text(surface, "SELECTED", box.right - 14, box.centery, "mono", AMBER, "midright")


class IdentityTest:
    choices = ("Circle", "Triangle", "Square")
    issue = "Live response receipt added to your journal."
    explanation = "A new symbol can distinguish a live response from a copied folder entry. Any symbol works."
    solution = "Select any symbol and choose Check Answer to send it to the live-input channel."
    guide = Guide("Send a symbol to the console.", "Choose any symbol and use Check Answer to submit it.", explanation)

    def __init__(self, done):
        self.done = done
        self.focus = 0
        self.selected = None

    @staticmethod
    def box(index):
        return pg.Rect(188 + 303 * index, 299, 294, 48)

    def key(self, key):
        if key in (keys.LEFT, keys.RIGHT):
            self.focus = (self.focus + (1 if key == keys.RIGHT else -1)) % len(self.choices)
        elif key == keys.SPACE:
            return self.choose(self.focus)
        elif pg.K_1 <= key <= pg.K_3:
            return self.choose(key - pg.K_1)
        else:
            return False
        return True

    def choose(self, index):
        if self.done:
            return False
        self.focus = self.selected = index
        return True

    def click(self, point):
        for index in range(len(self.choices)):
            if self.box(index).collidepoint(point):
                return self.choose(index)
        return False

    def check(self):
        if self.selected is None:
            return False, "Choose a symbol first."
        return True, self.issue

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Live Identity Test", "")
        ui.wrap(surface, "Choose any symbol and send it with Check Answer. Compare the live receipt with your input.",
                188, 195, 900, "body")
        for index, label in enumerate(self.choices):
            draw_choice(ui, surface, self.box(index), f"{index + 1}   {label}",
                        self.focus == index and not self.done, self.selected == index)
        if self.done:
            receipt = (f"Live reply: {self.choices[self.selected]}  ·  Session: RS-017" if self.selected is not None else
                       "Live receipt on file  ·  Session: RS-017")
            ui.text(surface, receipt, 188, 395, "body", PAPER)
        ui.wrap(surface, feedback or (self.issue if self.done else ""), 188, 503, 904, "small", AMBER, 21)
        ui.text(surface, "Left / Right  Focus     Space, 1–3 or click  Select     Enter  Check     H  Hint     Esc  Close",
                188, 555, "small", MUTED)


class Reconstruction:
    issue = "Reconstruction complete. All five evidence links are in the journal."

    def __init__(self, steps, evidence, done):
        self.steps, self.evidence, self.done = steps, evidence, done
        self.page = self.focus = 0
        self.selected = [step["answer"] if done else None for step in steps]

    @property
    def step(self):
        return self.steps[self.page]

    @staticmethod
    def box(index):
        return pg.Rect(188, 377 + 39 * index, 904, 36)

    def key(self, key):
        if key in (keys.LEFT, keys.RIGHT):
            self.page = (self.page + (1 if key == keys.RIGHT else -1)) % len(self.steps)
            self.focus = self.selected[self.page] if self.selected[self.page] is not None else 0
        elif key in (keys.UP, keys.DOWN):
            self.focus = (self.focus + (1 if key == keys.DOWN else -1)) % len(self.step["options"])
        elif key == keys.SPACE:
            return self.choose(self.focus)
        elif pg.K_1 <= key <= pg.K_3:
            return self.choose(key - pg.K_1)
        else:
            return False
        return True

    def choose(self, index):
        if self.done:
            return False
        self.focus = self.selected[self.page] = index
        return True

    def click(self, point):
        for index in range(len(self.step["options"])):
            if self.box(index).collidepoint(point):
                return self.choose(index)
        return False

    def check(self):
        for index, (choice, step) in enumerate(zip(self.selected, self.steps)):
            if choice != step["answer"]:
                self.page = index
                self.focus = 0 if choice is None else choice
                if choice is None:
                    return False, f"Choose a conclusion for pair {index + 1}, then move to the next pair."
                return False, f"Pair {index + 1} isn't supported by both records. Choose Explain to see what fits."
        return True, self.issue

    @property
    def explanation(self):
        return self.step["reason"]

    @property
    def guide(self):
        labels = [self.evidence[item][0] for item in self.step["records"]]
        return Guide("Choose what both records support.", f"Review {labels[0]} and {labels[1]}.",
                     self.explanation)

    @property
    def solution(self):
        answer = self.step["answer"]
        return f"For link {self.page + 1}, choose {answer + 1}. {self.step['options'][answer]}"

    def draw(self, ui, surface, feedback):
        ui.overlay(surface, "Reconstruct the Investigation", "")
        ui.text(surface, "Read the two cards. Pick one conclusion, then choose Next pair. Check all five when ready.",
                188, 192, "body", PAPER)
        filled = sum(choice is not None for choice in self.selected)
        ui.text(surface, f"{self.page + 1}/{len(self.steps)}  ·  {self.step['title']}", 188, 227, "button", AMBER)
        ui.text(surface, f"{filled}/{len(self.steps)} CHOSEN", 1090, 228, "mono", MUTED, "topright")
        for index, item in enumerate(self.step["records"]):
            label, detail = self.evidence[item]
            x = 188 + 456 * index
            ui.panel(surface, pg.Rect(x, 258, 449, 108))
            ui.text(surface, label, x + 12, 265, "button", PAPER)
            ui.wrap(surface, detail, x + 12, 291, 424, "small", MUTED, 16)
        for index, option in enumerate(self.step["options"]):
            draw_choice(ui, surface, self.box(index), f"{index + 1}   {option}",
                        self.focus == index, self.selected[self.page] == index)
        ui.wrap(surface, feedback or (self.issue if self.done else ""), 188, 505, 904, "small", AMBER, 20)
        ui.text(surface, "Left / Right  Change pair     Up / Down  Focus     Space, 1–3 or click  Select     H  Hint     Esc  Close",
                188, 554, "small", MUTED)
