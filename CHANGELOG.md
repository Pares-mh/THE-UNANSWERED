# CHANGELOG

Entries are in chronological order. Dates use the project owner's local time.

## 2026-11-26 · Phase 1 vertical slice

- Established the independent Python virtual environment and Pygame Zero entry point.
- Shipped the animated menu, apartment exploration and collision, four-direction Rs, Lula's route and petting, dialogue and the phone sequence, journal, pause menu, completion state, and three practice Truth Board claims.
- Added generated pixel-art sprites, procedural lighting and rain, and synthesized ambience and notification audio. The original short native Windows apartment run averaged 60.7 FPS over 200 frames.

## 2026-11-26 · Windows font initialization fix

- Replaced UI system-font lookup with cached direct loading of bundled fonts. Included the license notices and added Pygame's built-in fallback for missing or corrupt files.
- Added regressions for the reported Windows lookup error and cached fallback. Verified native Windows launch and New Game, including a smoke run with system font lookup forced to raise the reported error.

## 2026-11-26 · Repository handoff

- Established permanent project rules, the canonical story bible, architecture notes, and the asset manifest. Expanded the existing design, setup, and development status documents.
- Reverified the five regression tests, the runtime font audit, and native Windows startup through the menu and into the apartment with the reported font error simulated. This session changed documentation only.

## 2026-11-26 · Project ownership and GitHub guidelines

- Recorded the owner's GitHub account and added permanent guidance for authorized commits, attribution and disclosures, public documentation, confidential materials, and publication approval.

## 2026-11-26 · Phase 1 verification and checkpoint

- Recorded the owner's successful Windows laptop launch and visual inspection. Passed all five regressions and a native playthrough of the complete prologue and Truth Board with the original font error simulated.
- Verified external PNG replacement and missing-file fallbacks for Rs and Lula. Documented the graphics pipeline, current and planned sprite contracts, collision, and remaining visual limitations.
- Established the local `phase-1-verified` checkpoint. Confidential story documents were retained in the workspace. Phase 2 awaits owner authorization.
- Created the owner's private GitHub repository for the Phase 1 checkpoint. Clarified access to the local campaign documents in the README.
