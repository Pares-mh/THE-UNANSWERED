"""Player guidance derived from the current investigation."""

from enum import Enum
from typing import NamedTuple


class Difficulty(Enum):
    STORY = "Story Mode"
    DETECTIVE = "Detective Mode"


class Guide(NamedTuple):
    objective: str
    detail: str
    hint: str


LAB_RECORDS = {
    "security_audit": ("Read the security audit", "Use the terminal on the upper-left desk."),
    "transcript": ("Get the transcript from Dr. Voss", "Dr. Voss is to the right of the lab's central aisle."),
    "shift_sheet": ("Get the shift sheet from Mira", "Mira stands between the two workstations on the left."),
}


def investigation_guide(area, story, solved, explored):
    evidence = story.evidence
    if area == "apartment":
        if "saizo_text" not in evidence:
            return Guide("Read Saizo's message.", "Check the phone on the coffee table.",
                         "Approach the table from the right, then press E at the phone.")
        if "notes" not in evidence:
            detail = "Check the laptop at the desk." if "portrait" in evidence else "Inspect the laptop and photograph at the desk."
            return Guide("Review the desk.", detail,
                         "Walk to the open side of the upper-left desk. The laptop is to the right of the photograph.")
        if "portrait" not in evidence:
            return Guide("Inspect Echo's photograph.", "The framed photograph is at the desk.",
                         "Stand near the left end of the desk and press E when the photograph prompt appears.")
        if story.unknown_pending:
            return Guide("Read the new phone notification.", "Return to the coffee table.",
                         "Approach the phone from the right and press E. Read to the end to add the message to the journal.")
        return Guide("Continue to morning.", "Use the exit at the foot of the room. Tab opens optional Truth Board practice.",
                     "Walk down the middle of the room toward the threshold and press E at the exit.")
    if story.complete:
        return Guide("Chapter I complete.", "The incident file is closed. You can still review evidence.",
                     "Press J for the journal or Tab to revisit your deductions.")
    if area == "campus":
        detail = ("You can speak to Saizo at the shelter on your way."
                  if "saizo_campus" not in explored else "Follow the courtyard path to the central building.")
        return Guide("Enter the research wing.", detail,
                     "Head north along the wide path and press E at the illuminated double doors.")
    missing = [record for record in LAB_RECORDS if record not in evidence]
    if missing:
        title, hint = LAB_RECORDS[missing[0]]
        remaining = "  /  ".join(LAB_RECORDS[record][0] for record in missing)
        return Guide(f"Collect lab records ({len(LAB_RECORDS) - len(missing)}/{len(LAB_RECORDS)}).",
                     f"Remaining: {remaining}.", f"{title}. {hint}")
    if "reconstruction" not in evidence:
        return Guide("Reconstruct the timeline.", "All three lab records are collected. Use the timeline workstation.",
                     "Go to the lower-left workstation. Open it with E and compare the times printed on the records.")
    if not story.ready_to_file(solved):
        checked = len(story.chapter_claims & solved)
        return Guide(f"Check Chapter I claims ({checked}/{len(story.chapter_claims)}).",
                     "Open the Truth Board with Tab. Earlier practice claims are optional.",
                     "Use Up and Down to find open Chapter I claims. Link an evidence entry before choosing a verdict.")
    return Guide("Review the incident file.", "The timeline and Chapter I deductions are complete.",
                 "At the lower-right briefing table, press E when the incident file prompt appears.")


def deduction_guide(story, index, solved):
    if index in solved:
        return Guide("This claim is checked.", "Use Up or Down to look for an open claim.",
                     "Choose Continue once the required claims are checked. Close returns you to the room at any time.")
    evidence = story.evidence.get(story.claims[index]["evidence"])
    if evidence is None:
        return Guide("Gather more evidence for this claim.", "Review the journal objective for a task you can do now.",
                     "Close the board to investigate. You can check other claims while you gather records.")
    return Guide("Consider the exact wording of the claim.",
                 "Ask whether the record supports the statement, rules it out, or leaves it open.",
                 f"Try reading {evidence[0]} closely. Separate what the record observes from what someone says it means.")


def deduction_explanation(story, index, evidence_id, verdict):
    claim = story.claims[index]
    if claim["evidence"] not in story.evidence:
        return "The collected evidence does not address this claim closely enough. Check the journal for your current investigation task."
    if evidence_id != claim["evidence"]:
        label = story.evidence[evidence_id][0]
        return f"{label} does not address the specific assertion in this claim. Look for a record that covers its subject."
    return {
        "Verified": "Verification needs direct support for the whole claim. Ask which part of the statement the record actually establishes.",
        "Contradicted": "A contradiction needs a conflicting observation. Missing confirmation alone leaves a claim open.",
        "Insufficient Evidence": "A record can settle a narrowly worded claim. Check whether an explicit detail supports or conflicts with the statement.",
    }[verdict]
