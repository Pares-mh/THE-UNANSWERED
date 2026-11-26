import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_content(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8-sig"))


class Prologue:
    def __init__(self, story):
        self.story = story
        self.evidence = {}
        self.dialogue = None
        self.line = 0
        self.start("arrival")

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
        return "Prologue complete. Press Tab to open the Truth Board."

    def start(self, key):
        self.dialogue = key
        self.line = 0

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

    @property
    def current_line(self):
        return self.story["dialogue"][self.dialogue][self.line]

    def advance(self):
        self.line += 1
        if self.line < len(self.story["dialogue"][self.dialogue]):
            return None

        evidence_id = {
            "laptop": "notes", "photo": "portrait",
            "saizo": "saizo_text", "unknown": "unknown_text",
        }.get(self.dialogue)
        self.dialogue = None
        if evidence_id and evidence_id not in self.evidence:
            self.evidence[evidence_id] = self.story["evidence"][evidence_id]
            return evidence_id
        return None

    def verify(self, claim_index, evidence_id, verdict):
        claim = self.story["claims"][claim_index]
        if evidence_id != claim["evidence"] or evidence_id not in self.evidence:
            return False, "Choose the piece of evidence that addresses this claim."
        if verdict != claim["verdict"]:
            return False, "Read the linked evidence and reconsider what it establishes."
        return True, claim["reason"]
