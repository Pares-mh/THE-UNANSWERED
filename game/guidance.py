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


def missing_deduction_record(story, index):
    evidence_id = story.claims[index]["evidence"]
    if evidence_id in story.evidence:
        return ""
    if evidence_id in LAB_RECORDS:
        task, location = LAB_RECORDS[evidence_id]
        return f"Close the board and investigate. {task}. {location}"
    if evidence_id == "reconstruction":
        return "Close the board. Collect the lab records, then use the lower-left timeline workstation."
    return "Close the board and follow the current objective to gather more evidence."


def deduction_guide(story, index, solved):
    if index in solved:
        return Guide("This claim is checked.", "Use Up or Down to look for an open claim.",
                     "Choose Continue once the required claims are checked. Close returns you to the room at any time.")
    evidence = story.evidence.get(story.claims[index]["evidence"])
    if evidence is None:
        return Guide("Gather more evidence for this claim.", missing_deduction_record(story, index),
                     "Close the board to investigate. You can check other claims while you gather records.")
    return Guide("Consider the exact wording of the claim.",
                 f"Look for {evidence[0]} among your collected records.",
                 f"Try reading {evidence[0]} closely. Separate what the record observes from what someone says it means.")


def chapter_two_guide(area, story, solved):
    evidence = story.evidence
    if story.second_complete:
        if area == "home":
            return Guide("You are home · Press M to begin Chapter III.", "Continue to the next chapter from the completion screen.",
                         "Press M in the apartment when you're ready. Your earlier evidence and checked claims carry over.")
        if area == "lab":
            return Guide("Return to the apartment via the courtyard.",
                         "Use the COURTYARD door at the bottom of the lab, then cross the courtyard south.",
                         "Follow the wide central path to the APARTMENT sign at the bottom. Press E at each doorway.")
        return Guide("Return to the apartment through the south gate.",
                     "Follow the wide path to the APARTMENT sign at the bottom of the courtyard.",
                     "Go south of the courtyard directory and press E at the gate, between the two lamps.")
    if "phone_comparison" not in evidence:
        if area == "lab":
            return Guide("Meet Saizo in the courtyard.", "Leave the lab for the courtyard shelter.",
                         "The lab exit is at the bottom. Saizo is by the shelter southwest of the central path.")
        if "saizo_account" in evidence:
            return Guide("Compare the two phone records.", "Ask Saizo to reopen both copies of the exchange.",
                         "Press E at Saizo. Look for the same sender and time on both phones.")
        return Guide("Speak privately with Saizo.", "Find him by the courtyard shelter.",
                     "Follow the courtyard's center path south, then head left to the shelter.")
    if "photo_findings" not in evidence:
        if area == "lab":
            return Guide("Meet Mira in the courtyard.", "She is waiting away from the main lab entrance.",
                         "Leave the lab and follow the path along the courtyard's east side.")
        if "restricted_photo" in evidence:
            return Guide("Compare the photograph to the signed survey.", "Ask Mira to reopen the comparison.",
                         "Press E beside Mira and compare the room fixtures and their metadata.")
        return Guide("Speak privately with Mira.", "She is waiting near the east planter.",
                     "Follow the east path past the planter. Mira is on the path below it.")
    if "archive_provenance" not in evidence:
        return Guide("Inspect the archive workstation.", "Return to the research lab and check the equipment bench.",
                     "The archive is open on the upper-middle workstation, between the audit terminal and racks.")
    if not story.ready_to_end(solved):
        return Guide(f"Check Chapter II claims ({len(story.second_claims & solved)}/{len(story.second_claims)}).",
                     "Use the collected accounts and provenance entries to check what the records establish.",
                     "Open the Truth Board with Tab. The last claim is the narrator's statement about the archive.")
    return Guide("Read the new message.", "Use M, or Continue on the completed Truth Board.",
                 "Read the message to the end to finish Chapter II.")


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

def chapter_three_guide(story, solved, target):
    if story.third_complete:
        return Guide("Chapter III complete.", "The directory reference is in your journal. This build ends at the apartment.",
                     "Press J to review what you found. The reference will be useful in the next chapter.")
    if target == "feed_lula":
        return Guide("Feed Lula at the bowl marked LULA.", "The two bowls are on the lower-right floor.",
                     "Walk to the left bowl near Lula and press E to feed him.")
    if target == "echo_bowl":
        return Guide("Inspect the empty bowl marked ECHO.", "The second bowl is just to the right of Lula's.",
                     "Walk right and press E when the ECHO prompt appears.")
    if target == "echo_window":
        return Guide("Approach Echo by the window.", "Walk up the open aisle between the desk and the shelf.",
                     "Stop below the center window. Press E when the Observe Echo prompt appears.")
    if target == "memory_card":
        return Guide("Follow Lula to the desk.", "Lula is heading left from the window toward the underside of the desk.",
                     "Stand in front of the laptop desk and press E at the spot marked UNDER THE DESK.")
    if target == "memory_reader":
        return Guide("Open the card in the desk reader.", "The reader is just left of where you found the card.",
                     "Press E at DESK READER. Compare each entry's date, source, and details.")
    if target == "memory_message":
        return Guide("Read the anonymous message on the phone.", "The phone is on the coffee table.",
                     "Approach the coffee table from the right. Press E at the phone, or M to read the message.")
    count = len(story.third_claims & solved)
    return Guide(f"Check Chapter III claims ({count}/{len(story.third_claims)}).",
                 "Use Tab to open the Truth Board. Compare what each record supports with the wording of the claim.",
                 "The four new claims are at the end of the board. Link the relevant evidence before selecting a verdict.")

def chapter_four_guide(area, story, solved, target):
    if story.fourth_complete:
        return Guide("Chapter IV complete.", "Saizo is missing. Your deductions are saved.",
                     "This build ends here. Review the journal or Truth Board before leaving.")
    stops = {
        "night_depart": ("Leave for the courtyard.", "Use the apartment exit at the bottom of the room."),
        "meet317": ("Meet Saizo by the courtyard shelter.", "The shelter is left of the central path."),
        "night_lab_door": ("Enter the research lab.", "Follow the central path north to the lit entrance."),
        "service_notice": ("Read the night handoff.", "The notice is on the briefing table at the lower right."),
        "iv_corridor": ("Enter the restricted corridor.", "Use the upper-right door beside the server racks."),
        "iv_lab": ("Return to the lab for the handoff.", "Use the exit at the bottom of the corridor."),
        "access317": ("Pair the access records.", "Use the panel to the right of Room 317."),
        "door317": ("Enter Room 317.", "The door is above the middle of the corridor."),
        "circuit317": ("Restore power to the terminal.", "The circuit panel is at the right-hand bench."),
    }
    if target in stops:
        objective, detail = stops[target]
        return Guide(objective, detail, "Walk to the labeled interaction. Press E when its prompt appears.")
    if target == "diagnostics":
        if story.ready_for_warning(solved):
            return Guide("Read the terminal's new warning.", "Open the diagnostic terminal on the upper-left desk.",
                         "Choose the self-reference warning below the folders, then use Continue.")
        return Guide("Collect the three diagnostic records.", "Read RS-016, RS-017, and the Saizo conversation file.",
                     "Use the file buttons or arrow keys. Opening the entries records them in the journal.")
    count = len(story.fourth_claims & solved)
    return Guide(f"Check Chapter IV claims ({count}/{len(story.fourth_claims)}).",
                 "Open the Truth Board with Tab and link records to the new claims.",
                 "Compare what the terminal labels show with what they establish about the people in the room.")
