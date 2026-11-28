"""Opt-in Chapter VII previews with campaign and profile files under .dev."""

import argparse

from game.finale import ENDING_IDS, OFFER, EndingProfile
from game.saves import SaveSlot
from game.story import ROOT
from tools.revelation_play import checkpoint, run_preview


PREVIEWS = ("chapter7-start", "perfect-apartment", "final-decision",
            *(f"ending-{ending}" for ending in ENDING_IDS), "credits", "memories")


def prepare(scene, root=ROOT):
    if scene not in PREVIEWS:
        raise ValueError("Unknown Chapter VII preview")
    state = checkpoint("phase6-complete")
    state.update(chapter=7, area="sunlit", position=[324, 260])
    if scene != "chapter7-start":
        state["explored"] = ["perfect_opening"]
    if scene not in ("chapter7-start", "perfect-apartment"):
        state["evidence"].append(OFFER)
        state["position"] = [193, 151]
    slot = SaveSlot(root / ".dev" / f"phase7-{scene}.json")
    slot.write(state)
    if scene.startswith("ending-") or scene == "memories":
        ending = scene.removeprefix("ending-") if scene != "memories" else "truth"
        EndingProfile(slot.path).record(ending, state)
    return slot


def initialize(game, scene):
    from game.session import Mode

    if scene.startswith("ending-"):
        game.start_ending(scene.removeprefix("ending-"))
    elif scene == "credits":
        game.mode = Mode.CREDITS
        game.scene_time = 0.0
        game.set_rain(quiet=True)
    elif scene == "memories" and game.answered:
        game.mode = Mode.MEMORIES
        game.memory_index = 0
    else:
        game.load_game()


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
    run_preview(slot, lambda game: initialize(game, args.scene))


if __name__ == "__main__":
    main()
