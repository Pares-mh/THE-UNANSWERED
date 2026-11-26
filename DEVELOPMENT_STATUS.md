# DEVELOPMENT STATUS

**Last updated** · 2026-11-26 (Asia/Shanghai)

**Current phase** · Phase 1 apartment prologue verified. Ready for Phase 2 when the owner authorizes it.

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

The repository handoff on 2026-11-26 changed documentation and Git setup only. The recorded Phase 1 runtime verification above is the latest gameplay check. Listening QA remains pending.

## Incomplete features

The playable build ends after the apartment prologue. Progress lasts for the current session. Rs and Lula use temporary art. Echo appears in the framed portrait. Chapters I–VII, later locations, investigation puzzles beyond the practice Truth Board, persistent saves, the four endings, and the Memories gallery remain incomplete.

## Exact next development task

When the owner authorizes Phase 2, build the first playable Chapter I research-lab slice. Add a transition from a completed prologue into the lab, introduce the disappearance of PROJECT VERITAS from the university GPU server, and make the **03:17 AM** security record collectible as journal evidence. Add a small timeline reconstruction from documented events with deterministic feedback. The record should implicate Rs while leaving personal access unverified. Use [STORY_BIBLE.md](STORY_BIBLE.md) for the reveal order. Keep the prologue and its Truth Board playable, then exercise both the existing prologue and the new lab path before recording results.
