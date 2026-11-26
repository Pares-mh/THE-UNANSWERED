# DEVELOPMENT STATUS

**Last updated** · 2026-11-26 (Asia/Shanghai)

**Current phase** · Phase 2 finalized. Chapter I is the playable campaign endpoint.

## Phase 2 checkpoint · 2026-11-26

- Md Pares Mahmud personally played through Chapter I and reached the **Chapter I Complete** state. He approved the `phase-2-verified` checkpoint for the private GitHub repository.
- Final verification on the Windows project `.venv` used Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4. All ten regression tests passed with dummy and native Windows video, including complete runs in both difficulty modes. Compilation and `pip check` passed.
- The native 1280 × 720 `main.py` smoke run exercised hint progression, mouse Close, changing difficulty from pause, and resuming the same dialogue.
- Automated save/load coverage passed. A manual save, exit, and Continue check on the demo laptop and audio listening QA both remain pending.

## Chapter I guidance refinement · 2026-11-26

- H offers progressive guidance in exploration, the journal, and both puzzles. Journal objectives track missing records and checked claims. Story Mode marks unexplored interactions. Detective Mode uses nearby prompts and shorter hint sequences.
- Difficulty can be changed at the title screen or from pause, with its preference stored separately from campaign progress. Completed interactions persist across save/load. Older saves can still load.
- The timeline and Truth Board show completion and offer clickable Check, Continue, and Close. Explain is optional after an incorrect deduction. Both modes use the existing puzzle rules and completion gates.
- All ten regression tests passed with SDL dummy and native Windows video, including full Chapter I runs in both modes, a live difficulty change, progressive hints, puzzle exits and completion, and save/load. The native 1280 × 720 `main.py` smoke run exercised H, hint progression and close, pause difficulty selection, and resume using injected events. Audio listening remains pending.

## Phase 2 · The Missing Experiment

- Finishing the prologue opens the apartment exit. A morning transition leads to Dr. Voss's summons and the rainy courtyard. Saizo is by the shelter. The central research wing and lab door support travel in both directions.
- The lab has Dr. Voss, Mira, a terminal with the 03:17 AM audit, an apparent confession, and Mira's documentary shift record. A four-record timeline and four new Truth Board claims test what the records establish. The incident file closes Chapter I once those checks pass.
- Chapter I checkpoints and F5 share one local save. Continue restores location, evidence, solved claims, and completion. Missing or malformed saves return a status message. Invalid saved positions fall back to the room entrance.

## Initial Phase 2 verification · 2026-11-26

- Windows project `.venv` with Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4. Compilation, dependency checks, and all eight tests passed. The full suite passed with both SDL dummy video and native Windows video. Coverage includes the five original regressions, playable transition and navigation, collision, NPC and terminal interaction, rejected and accepted deductions, completion, and save recovery.
- The normal `main.py` entry point opened at 1280 × 720 through the native Windows SDL driver. Injected mouse and keyboard events reached the apartment and advanced dialogue through the Pygame Zero event loop. The window then exited cleanly. Visually inspected native captures of the courtyard, lab, and timeline.
- Native 60 FPS-paced movement runs measured 240 frames per location after 20 warm-up frames. The courtyard averaged 61.1 FPS and the lab 60.7 FPS. Mean and 95th-percentile update, draw, and display-flip costs were 1.61 and 2.04 ms outdoors and 1.48 and 2.08 ms in the lab.
- Current campus, lab, and NPC visuals are temporary procedural art.

## Phase 1 · Playable

- Independent workspace with its own `.venv`. Verified on Windows with Python 3.13.9, Pygame Zero 1.2.1, and Pygame 2.6.1.
- Animated title screen, keyboard and mouse menus, and pause with Resume, Main Menu, and Exit.
- Top-down apartment with four-direction movement, normalized diagonal speed, furniture and wall collisions, contextual interactions, window rain, and warm desk lighting.
- Laptop notes, Echo's photograph, Lula's idle/walk route and pet interaction, Saizo's opening conversation, and the unknown sender's 11:48 PM message.
- Four collectible evidence entries, a journal, a prologue completion state, and three Truth Board practice claims with deterministic feedback.
- Local, replaceable pixel-art sprite sheets and synthesized ambience and notification audio.

## Verification

- Checkpoint verification on 2026-11-26 used the existing Windows `.venv` with Python 3.13.9, Pygame 2.6.1, and SDL 2.28.4. Compilation, `pip check`, and all five regression tests passed. They cover the prologue and Truth Board, movement and collision, exit, startup with the font lookup error simulated, and cached fallback for missing or corrupt fonts. The runtime audit found no system-font lookup.
- A native SDL playthrough at 1280 × 720 used mouse and keyboard events through the normal Pygame Zero loop. It completed the opening dialogue, petting Lula, Saizo's text, the laptop and portrait, the 11:48 PM message and all four evidence entries, the journal, all three Truth Board claims, pause and resume, return to menu, and exit. The run also forced system font lookups to raise the originally reported `TypeError`.
- Temporary external RGBA sprite sheets loaded and rendered for both Rs and Lula with correct frames, transparency, anchors, and the same collision footprint. The procedural fallback also rendered when the PNG files were absent. The shipped artwork was preserved.
- During the font-fix session, the normal `.\.venv\Scripts\python.exe main.py` command opened a native window and exited cleanly. The menu, apartment, and Truth Board were visually checked during that session's smoke test.
- The original Phase 1 performance run averaged 60.7 FPS over 200 apartment frames.

## Windows startup fix

All UI fonts now load directly through a single cached loader. The bundled faces preserve serif titles and dialogue, sans-serif controls, and monospaced labels. Missing or corrupt files use `pygame.font.Font(None, size)`. The fonts and their SIL Open Font License notices are included in `fonts/`. [Libre Caslon Text](https://github.com/impallari/Libre-Caslon-Text) · [Barlow](https://github.com/google/fonts/tree/main/ofl/barlow) · [IBM Plex Mono](https://github.com/google/fonts/tree/main/ofl/ibmplexmono)

**Bug status** · Fixed. The owner confirmed that Phase 1 launches on the Windows laptop that reported the original crash and that they visually inspected the apartment. No open runtime bugs are recorded.

## Visual limitations for art polishing

- Rs and Lula use temporary pixel art with a single idle frame and two walk frames per direction. Rs has four facing directions. Lula has left and right only. Echo appears solely as the small procedural framed portrait.
- Apartment furniture and décor are procedural and arranged for one room. Lighting uses a static light map, and rain is confined to the window. Final character art, additional animation, and broader environmental variation remain for the art-polishing phase. The [graphics architecture](ARCHITECTURE.md#graphics-pipeline) and [sprite contract](ASSET_MANIFEST.md#character-sheet-contract) record the replacement boundaries.
- Listening QA remains pending. Replacement PNGs must decode and match their documented grid. The procedural sprite fallback covers missing files.

## Phase 1 checkpoint

The verified Phase 1 baseline uses branch `main` and tag `phase-1-verified`. Its GitHub repository is private. The spoiler-bearing `STORY_BIBLE.md` and `GAME_DESIGN.md` remain in the local workspace, outside Git history. [GitHub repository](https://github.com/Pares-mh/THE-UNANSWERED)

The Phase 1 repository handoff on 2026-11-26 covered documentation and Git setup. Listening QA remains pending.

## Incomplete features

The playable build ends after Chapter I. Later chapters and locations, final art, the four endings, and the Memories gallery remain incomplete.

## Exact next development task

On the demo laptop, collect the three lab records, press F5, exit the game, relaunch, and choose Continue. Verify that Rs returns to the lab with all three records in the journal and that the timeline is the current objective.
