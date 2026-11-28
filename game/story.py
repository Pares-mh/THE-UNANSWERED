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
        self.chapter_end = len(self.practice_claims) + len(story["claims"])
        self.complete = False

    @property
    def claims(self):
        return self.practice_claims + self.story["claims"]

    @property
    def board_available(self):
        return True

    @property
    def chapter_claims(self):
        return set(range(len(self.practice_claims), self.chapter_end))

    @property
    def timeline_available(self):
        return self.RECORDS <= self.evidence.keys()

    def check_timeline(self, order):
        return [card["order"] for card in order] == list(range(len(self.story["timeline"])))

    def ready_to_file(self, solved):
        return "reconstruction" in self.evidence and self.chapter_claims <= solved


class ChapterTwo(ChapterOne):
    ROUTE = ("saizo_account", "phone_comparison", "restricted_photo", "photo_findings", "archive_provenance")

    def __init__(self, first, content):
        self.chapter_end = first.chapter_end
        self.practice_claims = first.practice_claims
        self.chapter_one_claims = first.claims
        self.content = content
        combined = {
            **first.story,
            "dialogue": first.story["dialogue"] | content["dialogue"],
            "evidence": first.story["evidence"] | content["evidence"],
        }
        Investigation.__init__(self, combined, "private_request", first.awards | content["awards"])
        self.evidence.update(first.evidence)
        self.complete = first.complete
        self.corrected = False
        self.second_complete = False

    @property
    def claims(self):
        claims = self.chapter_one_claims.copy()
        for claim in self.content["claims"]:
            if claim["evidence"] not in self.evidence:
                break
            claims.append(claim)
        return claims

    @property
    def second_claims(self):
        return set(range(self.chapter_end, self.narrator_claim + 1))

    @property
    def narrator_claim(self):
        return self.chapter_end + len(self.content["claims"]) - 1

    def ready_to_end(self, solved):
        return self.corrected and self.second_claims <= solved

    def valid_progress(self, solved):
        keys = self.evidence.keys()
        contiguous = all(previous in keys for previous, current in zip(self.ROUTE, self.ROUTE[1:]) if current in keys)
        return (contiguous and (not self.corrected or self.narrator_claim in solved)
                and (not self.second_complete or self.ready_to_end(solved)))


class ChapterThree(ChapterTwo):
    MEMORY_ROUTE = ("bowl_observation", "echo_sighting", "memory_card", "memory_comparison", "directory_reference")

    def __init__(self, second, content):
        self.chapter_end = second.chapter_end
        self.practice_claims = second.practice_claims
        self.chapter_one_claims = second.chapter_one_claims
        self.content = second.content
        self.third_content = content
        self.earlier_claims = second.claims
        combined = {
            **second.story,
            "dialogue": second.story["dialogue"] | content["dialogue"],
            "evidence": second.story["evidence"] | content["evidence"],
        }
        Investigation.__init__(self, combined, "home_night", second.awards | content["awards"])
        self.evidence.update(second.evidence)
        self.complete = second.complete
        self.corrected = second.corrected
        self.second_complete = second.second_complete
        self.fed_lula = False

    @property
    def claims(self):
        claims = self.earlier_claims.copy()
        for claim in self.third_content["claims"]:
            if claim["evidence"] not in self.evidence:
                break
            claims.append(claim)
        return claims

    @property
    def third_claims(self):
        start = len(self.earlier_claims)
        return set(range(start, start + len(self.third_content["claims"])))

    @property
    def third_complete(self):
        return "directory_reference" in self.evidence

    def ready_for_message(self, solved):
        return "memory_comparison" in self.evidence and self.third_claims <= solved

    def valid_memory_progress(self, solved):
        evidence = self.evidence.keys()
        contiguous = all(previous in evidence for previous, current in zip(self.MEMORY_ROUTE, self.MEMORY_ROUTE[1:])
                         if current in evidence)
        return (self.second_complete and self.valid_progress(solved) and contiguous
                and ("bowl_observation" not in evidence or self.fed_lula)
                and (not self.third_complete or self.ready_for_message(solved)))
