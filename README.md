# THE UNANSWERED

**Not every answer is the truth.**

A top-down psychological mystery by Md Pares Mahmud (2023521460120). Play the apartment prologue and all seven chapters through the credits.

## Launch on Windows

For the standalone Windows x64 release, extract the entire ZIP and open **THE UNANSWERED.exe**. See the [player guide](PLAYER_GUIDE.md) for setup, controls and save migration. The [demonstration guide](DEMONSTRATION.md) covers the university presentation.

### Source build

Open a PowerShell terminal in the project root and run:

```powershell
.\.venv\Scripts\python.exe main.py
```

The project environment is already set up in this workspace. For a fresh copy, use Python 3.13 and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The game runs offline after setup. The window is 1280 × 720.

### Build the standalone distribution

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\package_windows.ps1
```

The build produces a one-folder application and ZIP under `dist/windows-x64/`. Use `-ReleaseDirectory` to keep consecutive builds side by side. The [third-party notices](THIRD_PARTY_NOTICES.md) ship with the distribution.

## Environment and dependencies

The verified Windows setup uses Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4. [requirements.txt](requirements.txt) pins the two direct Python dependencies. Pip installs NumPy through Pygame Zero. The project includes its runtime game assets, fonts, and font license notices, so setup is the only step that may need downloads.

## Controls

| Input | Action |
| --- | --- |
| WASD or arrow keys | Move |
| E | Interact with the nearby object or pet Lula |
| Enter | Continue dialogue, select a menu option, or check a claim |
| J | Open or close the journal |
| H | Open a hint, then press again for more detail |
| O | Open the current objective and chapter checklist |
| T | Open the optional apartment tutorial |
| M | Open the next chapter message when the journal prompts you |
| Tab | Open or close the Truth Board after the unknown message |
| Esc | Close an overlay or pause and resume |
| Mouse or Up/Down | Select a menu option |
| Truth Board arrows | Up/Down selects the claim. Left/Right selects the evidence. |
| Truth Board 1, 2, 3 | Choose Verified, Contradicted, or Insufficient Evidence |
| Journal Left/Right | Change page |
| Timeline Up/Down and Left/Right | Select a record, then move it earlier or later |
| F5 | Save progress during exploration or from pause between dialogues |

## Play Chapter I

1. Read the phone on the coffee table, examine the laptop and Echo's photograph, then read the 11:48 PM message. Tab opens the prologue's three practice claims. At the foot of the apartment, press E at the exit to continue to morning.
2. Read the summons with Enter. Talk to Saizo near the shelter and take the central courtyard steps to the illuminated research wing.
3. Read the lab's security audit, talk to Dr. Voss and Mira, and open the timeline at the lower-left workstation. Arrange the records from earliest to latest and press Enter to check.
4. Use Tab to check the four Chapter I claims. Review the incident file on the briefing table to finish.

Chapter I saves after the summons, room changes, new evidence, new correct deductions, and completion. Choose **Continue** on the title screen to restore the single local slot. Saves use `.saves/progress.json` and omit dialogue and puzzle drafts. F5 can also save the prologue.

## Play Chapter II

1. Choose **Continue** on the Chapter I completion screen. From a completed Chapter I save, press M. After reading the message, leave the lab and meet Saizo at the courtyard shelter.
2. Compare the phones, then speak to Mira near the east planter. Inspect the photograph and survey with the mouse or arrow keys and Space. H offers a hint in either puzzle.
3. Return to the lab workstation, collect its records, and check the four Chapter II claims on the Truth Board. Continue after the deductions to read the final message.
4. Leave the lab for the courtyard and follow the central path south to the **APARTMENT** sign. Press E at the gate. Arrival saves your progress and opens the Chapter II completion screen.

In Story Mode, follow the golden marker for the next required location. Open **Objective / Hints** and use **G** or the Route button there to toggle route dots. Each puzzle has an Explain and Hint button. You can request and confirm an exact answer after the regular hints.

## Play Chapter III

Choose **Continue to Next Chapter** on the apartment completion screen, or press **M** after closing it. Feed Lula at the labeled bowl, inspect Echo's bowl, and follow the journal to the window and the desk. Classify the three memory records, check the four Truth Board claims, and read the anonymous message at the coffee table.

## Play Chapter IV

Continue from Chapter III Complete, make the call, then meet Saizo by the courtyard shelter. Read the night handoff at the lab briefing table. Follow the restricted corridor to the access panel and restore power inside Room 317. Browse the terminal files, check the four Chapter IV claims, and return to the terminal warning to finish.

## Play Chapters V and VI

Choose **Continue to Next Chapter** from Chapter IV Complete, or press M after closing its completion screen. Follow the labeled stations and the journal checklist. Chapter VI's reconstruction shows the original journal records next to each pair of choices. Continue from its completion screen to Chapter VII.

## Final submission and Endings

Explore the apartment or speak to VERITAS at the signed desk console. The submission panel brings earlier records into view. Select a choice, review its consequences, and confirm. The **Endings** menu replays discovered outcomes and opens your final decision checkpoint after you discover one. Starting a new campaign preserves your Ending gallery and its decision checkpoint.

## Phase 6 developer previews

Run one command from the project root in PowerShell, then choose **Continue** on the title screen. Each launch seeds its own preview slot in `.dev/`. Use **E** at the named station or **Tab** at the narrator checkpoint.

```powershell
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter5-start
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter5-courtyard
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter5-contradictions
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter5-sender
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter5-identity
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter6-control
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter6-recording
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene chapter6-reconstruction
.\.venv\Scripts\python.exe -m tools.revelation_play --enable --scene phase6-complete
```

## Phase 7 developer previews

Run one command in PowerShell from the project root. These previews open directly and use separate campaign, difficulty, and ending profile files under `.dev/`.

```powershell
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene chapter7-start
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene perfect-apartment
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene final-decision
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene ending-truth
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene ending-beautiful
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene ending-ambition
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene ending-unanswered
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene credits
.\.venv\Scripts\python.exe -m tools.finale_play --enable --scene memories
```

## Phase 8A asset preview

Run these commands in PowerShell from the project root.

```powershell
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --list
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --category characters --item rs --overlays
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --category rooms --item lab --overlays
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --category audio --item rain
```

Use the tabs or Tab to change category, and Up/Down or the on-screen buttons to browse. For characters, Left/Right changes direction and Space cycles idle, walk frames, and the walk loop. A, C, and I toggle anchors, colliders, and interaction points. In Audio, Space plays the item, S stops playback, and 1–3 with Left/Right changes volume. Sliders also accept clicks. Preview preferences write only to `.dev/asset-preview.audio.json`.

The normal title and pause menus have independent Master, Music, and Sound effects sliders under **Audio**. [Asset contracts](ASSET_MANIFEST.md)

## Project layout

- `main.py` provides the Pygame Zero hooks. `game/` handles the session, apartment, visuals, UI, and story rules.
- `data/apartment.json` stores the room layout, collision footprints, and Lula's route. `data/prologue.json` stores dialogue, evidence, and claim rules.
- `images/rs.png` and `images/lula.png` are replaceable sprite sheets. Sprite columns are idle, walk A, and walk B. Rs uses 24 × 33 px cells with rows facing down, left, right, and up. Lula uses 28 × 18 px cells with rows facing left and right.
- `tools/build_assets.py` builds the shipped placeholder sheets, icon, and sounds. Run `python -m tools.build_assets` from the project environment to regenerate the placeholders. The generator overwrites the corresponding assets, so keep replacement artwork separately before running it.

## Testing

Run these commands from the project root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m compileall -q main.py settings.py game tools tests
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

For a native smoke check, launch `main.py` using the command above. Confirm the main menu renders and New Game opens the apartment and shows the opening dialogue. The automated tests use SDL dummy video and audio by default. See [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) for the recorded results.

## Project handoff

Start with the development status and project instructions. The architecture notes cover code and data flow, the asset manifest lists formats and credits, and the changelog records development history. [Development status](DEVELOPMENT_STATUS.md) · [Project instructions](AGENTS.md) · [Architecture](ARCHITECTURE.md) · [Asset manifest](ASSET_MANIFEST.md) · [Changelog](CHANGELOG.md)

The owner keeps `GAME_DESIGN.md` and `STORY_BIBLE.md` in the local workspace. Both contain campaign spoilers.
