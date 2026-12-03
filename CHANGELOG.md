# CHANGELOG

## 2026-12-04 · Difficulty balance

- Added a Story Mode Truth Board shortcut that selects the relevant collected evidence. Players still decide the verdict.
- Kept Detective Mode deductions self-directed and made specific missing-record directions available through More help.

## 2026-12-04 · Classroom demonstration checkpoint

- Verified the standalone demo build and desktop shortcut. The package checks covered close-and-resume, Room 317, credits, and fullscreen focus and restore.

## 2026-12-04 · Spoiler-free title and resume

- Kept the original title and hid the ending galleries until the current campaign reaches the credits. Previous unlocks carry forward.
- Added resume saves for normal window close, Exit, and returning to the main menu from Pause. Continue restores the saved position and conversation when available.

## 2026-12-04 · Local release playtest

- Marked Truth Board claims with missing evidence and added directions for finding the missing lab records. Resized long evidence labels to keep the navigation controls clear.
- Expanded full-campaign regression coverage to render chapter transitions and puzzles and verify all four endings in both difficulties.

## 2026-12-04 · Local demonstration soundtrack

- Added configurable excerpts at the title screen and the Chapter VII reunion. The existing ending override still plays its full track through the credits. The original soundtrack and distribution assets are unchanged.

## 2026-12-04 · Local optional ending soundtrack

- Added a profile-local music override for The Beautiful Lie and its credits. The transition keeps one music track audible at a time and uses the existing Music and Master levels. The original score remains the fallback.

## 2026-12-03 · Local detailed environment preview

- Extended detailed artwork to every playable room, with realistic laptop and phone close-ups, room lighting variants, and newly illustrated research equipment in the lab and Room 317.
- Preserved existing furniture depth, interaction targets, puzzle states and character sprites.

## 2026-12-03 · Local courtyard artwork preview

- Gave the playable daytime courtyard more detailed brick, glass, planting and wet pavement. Adjusted daytime rain and retained the authored map and routes.

## 2026-12-03 · Local borderless and cinematic preview

- Fullscreen now uses a borderless desktop window so switching focus leaves the game open.
- Added a realistic rainy-campus title backdrop and directional floor shadows in playable indoor areas.

## 2026-12-03 · Local presentation preview

- Added native fullscreen and resizable windowed play with aspect-ratio-preserving scaling and translated pointer input.
- Refreshed room lighting, floor textures, wet pavement, the title composition and matching cinematic stills.
- Added more audible 24-second mystery cues for nine scenes and lowered the rain level.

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

## 2026-11-26 · Chapter I · The Missing Experiment

- Added the morning transition, Voss's summons, the rainy courtyard, the research lab, and in-person conversations with Saizo, Dr. Voss, and Mira.
- Added the 03:17 AM audit, documentary evidence, a four-record timeline, four Truth Board deductions, and an incident-file completion step.
- Added a versioned offline save slot, automatic Chapter I checkpoints, F5, and Continue. Expanded the journal for additional evidence.
- Verified eight tests with dummy and native Windows video. Checked the native entry point and measured frame pacing in the courtyard and lab. Audio listening remains pending.

## 2026-11-26 · Investigation guidance

- Added progressive H hints and journal objectives driven by evidence and deduction progress. Story Mode highlights unexplored interactions. Detective Mode offers shorter hints and nearby prompts.
- Added live difficulty switching, clickable puzzle actions, explicit completion feedback, and optional explanations for rejected deductions.
- Verified full Chapter I completion in both modes, save/load, and native Windows hint and difficulty controls. The existing story and validation rules apply in both modes.

## 2026-11-26 · Phase 2 verified

- Recorded Md Pares Mahmud's successful personal playthrough to **Chapter I Complete** and his approval to publish the checkpoint to the private repository.
- Re-ran all ten regression tests with dummy and native Windows video, checked compilation and dependencies, and verified the native hint and difficulty controls.
- Tagged the verified build `phase-2-verified`. Manual save/load and audio listening QA remain pending.

## 2026-11-28 · Chapter II · Someone Is Lying

- Added Saizo's private message and courtyard conversation, a side-by-side phone puzzle, and Mira's photograph and survey comparison.
- Added the archive workstation, five evidence entries, four deductions, the narrator correction, and a final message pointing Rs home.
- Added mouse selection for timeline cards and Truth Board evidence and verdicts. Preserved both difficulty modes, earlier evidence and deductions, and compatibility with Phase 2 saves.
- Passed all 12 regression tests with dummy and native Windows video. Verified the legacy-save Chapter II entry in the native game loop and measured both comparison views and the lab at roughly 60 FPS.

## 2026-11-28 · Navigation and puzzle accessibility

- Connected the signed south courtyard gate to the Chapter II apartment return and a saved end-of-build screen.
- Added a chapter checklist, objective markers, optional route dots, shared puzzle controls, and confirmed solution hints.
- Added an optional prologue tutorial and an isolated local developer preview launcher.

## 2026-11-28 · Phase 3 verified

- Recorded Md Pares Mahmud's successful manual apartment-return test from the isolated Chapter II completion checkpoint and his approval to push the verified milestone to the private repository.
- Passed all 13 regression tests with dummy and native Windows video. Syntax and dependency checks passed.
- Tagged the build `phase-3-verified`. Manual normal-slot save/load and audio listening QA remain pending.

## 2026-11-28 · Chapter III · The Cat That Shouldn't Exist

- Added the nighttime apartment, Lula's care interactions and guided search, two labeled bowls, and Echo's window appearance.
- Added the memory card, a three-record comparison, five evidence entries, four Truth Board deductions, and the chapter's final message and checkpoint.
- Kept old checkpoints loadable and added five isolated developer presets. Both cats use replaceable PNG sheets with procedural fallbacks.
- Passed all 16 tests with dummy and native Windows video. Verified the Chapter II handoff and Echo's scene through the native game loop.

## 2026-11-28 · Phase 4 verified

- Recorded Md Pares Mahmud's successful Chapter III playthrough, with all five objectives complete and the saved-checkpoint confirmation visible.
- Re-ran all 16 tests with dummy and native Windows video. Tagged the approved private checkpoint `phase-4-verified`.
- Manual normal-slot save/load and audio listening QA remain pending.

## 2026-11-28 · Chapter IV · Room 317

- Added the nighttime campus and lab, restricted corridor, and Room 317. The new areas reuse the existing navigation and support replacement backdrops.
- Added an evidence-based access panel, a resettable circuit puzzle, and a local diagnostic file browser with seventeen subject folders.
- Added six evidence entries, four deductions, an interruptible blackout, and a checkpoint at Chapter IV completion. Added eight isolated developer presets.
- Verified 20 regressions with dummy and native Windows video. Exercised the Chapter III handoff and Room 317 door in the native game loop.

## 2026-11-28 · Phase 5 verified

- Recorded Md Pares Mahmud's successful Chapter IV playthrough and approval to push to the private repository.
- Re-ran all 20 tests with dummy and native Windows video. Tagged the approved checkpoint `phase-5-verified`.
- Manual normal-slot save/load and audio listening QA remain pending.

## 2026-11-28 · Chapters V and VI · The Final Revelation

- Continued from Room 317 into three recurrence areas with a looping 03:17 clock, observable contradictions, and evidence-led Truth Board deductions.
- Added a live console test, the VERITAS control room, a recorded scene, and a five-part reconstruction with ten journal records available in the puzzle.
- Added automatic Chapter V and VI checkpoints, version 1 save compatibility, and nine isolated developer previews. The playable campaign ends at Chapter VI Complete.
- Passed 25 regression tests with dummy and native Windows video. Verified the Chapter IV handoff and Chapter VI reconstruction in the native game loop. Owner playthrough, manual normal-slot save/load, and audio listening remain pending.

## 2026-11-28 · Phase 6 verified

- Recorded Md Pares Mahmud's report that he played Phase 6 and found the investigation complex. Chapter VI completion remains unconfirmed in the owner's playthrough.
- Re-ran all 25 regression tests with dummy and native Windows video. Both difficulty modes reached Chapter VI Complete in automated coverage. Preserved existing normal and developer saves.
- Marked the approved private checkpoint `phase-6-verified`. Manual normal-slot save/load and audio listening QA remain pending.

## 2026-11-28 · Chapter VII · Everything You Ever Wanted

- Added the sunlit apartment, VERITAS's offer, and the final submission with an embedded case review and explicit confirmation.
- Added all four canonical endings, skippable cinematics, ownership and asset credits, and the persistent Endings gallery. The final decision is replayable independently of the active campaign.
- Added a reward with an alternate menu title and four fictional illustrated memories, plus nine isolated developer previews and replaceable artwork.
- Passed 30 regression tests with dummy and native Windows video. Verified New Game through credits and every ending through the normal submission flow. Manual owner gameplay, normal-slot save/load, and audio listening remain pending.

## 2026-11-28 · Phase 7 verified by automated testing

- Re-ran 30 regressions on `009e83f` with dummy and native Windows video. The continuous campaign test reached credits from New Game and exercised all four ending routes.
- Preserved all 38 existing campaign and developer saves, guidance preferences, and ending profiles.
- The owner approved the private `phase-7-verified` checkpoint on automated results. Personal playtesting, manual normal-slot save/load, and audio listening QA remain pending.

## 2026-11-28 · Phase 8 asset preparation

- Audited the current sprite, environment, cinematic, interface and audio contracts. Recorded which exports work as direct replacements and which require a presentation or audio hook.
- Added an art direction brief and prioritized production checklist. Validated existing image and audio dimensions and rendered the current room and gallery views in a documentation smoke check.

## 2026-11-28 · Phase 8A asset integration

- Added validated and cached optional backgrounds, wordmarks, portraits and illustrations. Existing assets and procedural fallbacks remain available.
- Added optional scene music and effects, smooth mixer transitions, and independent persistent volume settings in the title and pause menus.
- Added the isolated asset viewer with pose controls, validation status, geometry overlays and audio audition.
- Passed 37 regressions with dummy and native Windows video. Verified the native game with audio unavailable and checked native preview performance. Existing campaign saves and ending unlocks were preserved.

## 2026-11-28 · Phase 8A verified by automated testing

- Re-ran all 37 regression tests on `b127903` with SDL dummy and native Windows video. Compilation and dependency checks passed. The owner approved the private `phase-8a-verified` checkpoint on these automated results.
- Preserved all existing local save and profile data. Recorded the completed campaign, asset contracts, preview commands, and owner-supplied character direction for Phase 8B.
- Personal gameplay, manual normal-slot save/load, and audio listening QA remain pending. Phase 8B is the next development task.

## 2026-11-30 · Phase 8B character artwork batch 1

- Integrated the owner-approved Rs and Lula sheets with the existing grid, anchors and 2× rendering. Backed up the previous PNGs and preserved the procedural fallbacks.
- Reviewed all 18 frames in the native asset preview and captured both characters at rest and walking in the apartment. All 37 existing regressions passed with native Windows video. Existing saves and ending profiles were preserved.

## 2026-11-30 · Phase 8B character artwork batch 2

- Integrated the owner-approved Echo and Saizo PNGs. Retained the Rs and Lula files, procedural fallbacks, collision geometry, and existing 2× rendering.
- Reviewed all 18 Batch 2 frames in the native asset preview. Captured Saizo in the courtyard and Echo at the Chapter III window and during the fade. Documented the standing idle pose against the scene description.
- Passed all 37 regressions with native Windows video. Preserved all pre-existing local saves and ending profiles and checkpointed both approved batches locally.

## 2026-11-30 · Phase 8B partial handover

- Reverified the four approved sprite sheets from `5923a9c` and passed all 37 regression tests with native Windows video and SDL dummy audio.
- Preserved the hashes of all 41 existing local save, settings, guidance, ending profile and isolated QA files. Recorded Dr. Voss and Mira as the remaining character sheets before the final Phase 8B milestone.
- Personal gameplay, manual normal-slot save/load, audio listening and owner review of Echo's standing idle remain pending.

## 2026-11-30 · Accelerated audiovisual production

- Added Dr. Voss and Mira, 13 external room shells, original menu and icon art, portraits, dialogue and chapter stills, ending artwork, and Memories images. The approved Rs, Lula, Echo, and Saizo sheets keep their verified bytes.
- Added nine scene score loops and five short effects. Preserved mixer buses and rain, message and sunlight cues.
- Polished shared panels and controls, corrected the Chapter V title, and clarified Chapter VI reconstruction navigation and feedback. Native preview covered all 60 sprite frames and all 37 regressions passed.

## 2026-11-30 · Windows x64 release candidate

- Added a PyInstaller one-folder build and ZIP with a Windows icon, player guide and runtime license notices.
- Added persistent Windows app-data saves and opt-in migration by copying the legacy save folder beside the executable. Existing destination files take priority. Starting a new campaign now asks for confirmation when a save exists.
- Passed 38 regression tests and the native smoke test from a relocated ZIP extraction. The suite covers all four endings and full campaign progression. Recorded the personal testing and listening checks that are still pending.

## 2026-11-30 · Room 317 release fix

- Fixed the title-card crash after Chapter IV by avoiding a chapter-number lookup on the outgoing story object.
- Added a rendering regression for the Diagnostic Files sequence. Passed all 39 tests and verified that the rebuilt Windows package renders the Chapter V title and writes its checkpoint.

## 2026-11-30 · v1.0.0-rc.1

- Prepared the corrected Windows x64 ZIP and SHA-256 sidecar for the private GitHub prerelease. Verified the ZIP and reran all 39 regression tests.
- Recorded the owner's personal standalone playthrough through the final credits. Manual save/load, audio listening, other ending routes, and second-PC compatibility still await verification.
