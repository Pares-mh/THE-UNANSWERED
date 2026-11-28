"""Opt-in Phase 6 development previews with independent save slots."""

import argparse
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from game.revelation import Revelation
from game.saves import SaveSlot
from game.story import load_content


PREVIEWS = {
    "chapter5-start": (5, "loop317", (319, 222), 0, 0),
    "chapter5-courtyard": (5, "campus_glitch", (320, 282), 1, 0),
    "chapter5-contradictions": (5, "campus_glitch", (276, 181), 2, 0),
    "chapter5-sender": (5, "lab_glitch", (145, 164), 2, 2),
    "chapter5-identity": (5, "lab_glitch", (322, 167), 3, 2),
    "chapter6-control": (6, "control", (319, 284), 5, 3),
    "chapter6-recording": (6, "control", (320, 171), 5, 3),
    "chapter6-reconstruction": (6, "control", (472, 223), 6, 3),
    "phase6-complete": (6, "control", (472, 223), 7, 3),
}


def legacy_checkpoint():
    prologue = load_content("prologue")
    names = ("chapter_one", "chapter_two", "chapter_three", "chapter_four")
    chapters = [load_content(name) for name in names]
    end = sum(len(chapter["claims"]) for chapter in (prologue, *chapters))
    return {"chapter": 4, "area": "room317", "position": [319, 222], "complete": True,
            "evidence": [item for chapter in (prologue, *chapters) for item in chapter["evidence"]],
            "solved": list(range(len(prologue["claims"]), end)), "corrected": True,
            "second_complete": True, "fed_lula": True, "met_saizo": True, "access_open": True,
            "disappeared": True, "fourth_complete": True}


def checkpoint(scene):
    chapter, area, position, records, claims = PREVIEWS[scene]
    state = legacy_checkpoint()
    route = (*Revelation.ROUTE_V, "original_record", "final_reconstruction")
    state["evidence"].extend(route[:records])
    first = state["solved"][-1] + 1
    state["solved"].extend(range(first, first + claims))
    state.update(chapter=chapter, area=area, position=list(position))
    return state


def prepare(scene, root=ROOT):
    slot = SaveSlot(root / ".dev" / f"{scene}.json")
    slot.write(checkpoint(scene))
    return slot


def run_preview(slot, initialize=None):
    from game.session import Game

    original_init = Game.__init__

    def use_preview_slot(self):
        original_init(self, save_path=slot.path)
        if initialize:
            initialize(self)

    Game.__init__ = use_preview_slot
    sys.argv[:] = [str(ROOT / "main.py")]
    try:
        runpy.run_path(str(ROOT / "main.py"), run_name="__main__")
    finally:
        Game.__init__ = original_init


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enable", action="store_true", help="explicitly enable developer mode")
    parser.add_argument("--scene", choices=PREVIEWS, required=True)
    parser.add_argument("--prepare-only", action="store_true", help="write the isolated fixture and exit")
    args = parser.parse_args()
    if not args.enable:
        parser.error("developer mode is disabled by default; pass --enable")
    slot = prepare(args.scene)
    if args.prepare_only:
        print(f"Prepared isolated fixture: {slot.path.name}")
        return

    run_preview(slot)


if __name__ == "__main__":
    main()
