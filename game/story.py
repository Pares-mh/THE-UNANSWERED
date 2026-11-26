import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_content(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8-sig"))


class Investigation:
    def __init__(self, story, opening, awards):
        self.story = story
        self.awards = awards
        self.evidence = {}
        self.start(opening)

    @property
    def claims(self):
        return self.story["claims"]

    def start(self, key):
        self.dialogue = key
        self.line = 0

    @property
    def current_line(self):
        return self.story["dialogue"][self.dialogue][self.line]

    def collect(self, evidence_id):
        if evidence_id and evidence_id not in self.evidence:
            self.evidence[evidence_id] = self.story["evidence"][evidence_id]
            return evidence_id
        return None

    def advance(self):
        self.line += 1
        if self.line < len(self.story["dialogue"][self.dialogue]):
            return None
        evidence_id = self.awards.get(self.dialogue)
        self.dialogue = None
        return self.collect(evidence_id)

    def verify(self, claim_index, evidence_id, verdict):
        claim = self.claims[claim_index]
        if evidence_id != claim["evidence"] or evidence_id not in self.evidence:
            return False, "Choose the piece of evidence that addresses this claim."
        if verdict != claim["verdict"]:
            return False, "Read the linked evidence and reconsider what it establishes."
        return True, claim["reason"]


class Prologue(Investigation):
    def __init__(self, story):
        super().__init__(story, "arrival", {
            "laptop": "notes", "photo": "portrait",
            "saizo": "saizo_text", "unknown": "unknown_text",
        })

    @property
    def complete(self):
        return {"notes", "portrait", "saizo_text", "unknown_text"} <= self.evidence.keys()

    @property
    def board_available(self):
        return "unknown_text" in self.evidence

    @property
    def unknown_pending(self):
        return {"notes", "portrait", "saizo_text"} <= self.evidence.keys() and not self.board_available

    @property
    def objective(self):
        if "saizo_text" not in self.evidence:
            return "Read Saizo's message on the coffee table."
        if "notes" not in self.evidence or "portrait" not in self.evidence:
            return "Look over the laptop and Echo's photograph at the desk."
        if not self.board_available:
            return "Check the new notification on your phone."
        return "Prologue complete. Use the exit at the foot of the room to continue."

    def interact(self, target):
        if target == "phone":
            if "saizo_text" not in self.evidence:
                target = "saizo"
            elif self.board_available:
                target = "phone_revisit"
            elif self.unknown_pending:
                target = "unknown"
            else:
                target = "saizo"
        self.start(target)


class ChapterOne(Investigation):
    RECORDS = {"security_audit", "transcript", "shift_sheet"}

    def __init__(self, story, prologue):
        super().__init__(story, "summons", story["awards"])
        self.evidence.update(prologue.evidence)
        self.practice_claims = prologue.claims
        self.complete = False

    @property
    def claims(self):
        return self.practice_claims + self.story["claims"]

    @property
    def board_available(self):
        return True

    @property
    def chapter_claims(self):
        return set(range(len(self.practice_claims), len(self.claims)))

    @property
    def timeline_available(self):
        return self.RECORDS <= self.evidence.keys()

    def check_timeline(self, order):
        return [card["order"] for card in order] == list(range(len(self.story["timeline"])))

    def ready_to_file(self, solved):
        return "reconstruction" in self.evidence and self.chapter_claims <= solved

    def objective(self, area, solved):
        if self.complete:
            return "Chapter I complete. Explore the lab or courtyard."
        if area == "campus":
            return "Cross the courtyard and enter the research wing."
        if not self.timeline_available:
            return "Collect the terminal audit, Voss's transcript, and Mira's shift sheet."
        if "reconstruction" not in self.evidence:
            return "Reconstruct the timeline at the lower-left workstation."
        if not self.ready_to_file(solved):
            return "Use Tab to check the four Chapter I claims on the Truth Board."
        return "Review the incident file on the briefing table to close the chapter."
