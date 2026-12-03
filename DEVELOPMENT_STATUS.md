# DEVELOPMENT STATUS

**Last updated** · 2026-12-04 (Asia/Shanghai)

**Current phase** · Windows x64 prerelease `v1.0.0-rc.1`.

## Difficulty balance playtest · 2026-12-04

- Story Mode keeps gold markers and route dots and adds **Find evidence [R]** on the Truth Board. The shortcut selects an already collected record and leaves the verdict to the player. Detective Mode keeps manual evidence selection and offers specific directions through **More help**.
- All 44 Windows regressions passed using isolated profiles. The full campaign test exercised the Story Mode evidence shortcut and manual Detective Mode deductions through all chapters and endings. The extracted build in `dist/windows-x64-difficulty/` passed Windows launch, close/resume, F5, ending unlock and credits.
- Next manual check: have a first-time player try the Chapter I lab in both modes and compare how often they need hints. Classroom listening and second-PC compatibility remain pending.

## Classroom demonstration checkpoint · 2026-12-04

- The existing desktop shortcut targets the verified standalone build in `dist/windows-x64-resume/`. The standalone executable and archived copy match. ZIP SHA-256 is `2DBF2297D5470AB435ED9AE5A92CAE1EC212B5D1798FC6DB8B3EA87670D1E191`.
- All 44 regressions passed on Windows, including the complete campaign and all four endings in both difficulty modes. The extracted ZIP passed relaunch and Continue with an isolated profile, F5, keyboard and mouse controls, the Room 317 transition, credits, and fullscreen focus and restore.
- The optional local recording decoded for the title and reunion excerpts. The distribution contains the original score and excludes the private recording, player profiles, and developer tools.
- Next manual check: listen to the opening cue at the classroom volume. Manual normal-slot save/load, remaining personal ending playthroughs, and second-PC compatibility remain pending.

## Spoiler-free title and resume · 2026-12-04

- The title always reads THE UNANSWERED. Endings and Memories stay off the menu until the current campaign reaches the credits. A confirmed New Game starts a fresh checkpoint and preserves prior unlocks and settings.
- A normal window close, Exit, or return to the title from Pause saves the campaign position, completed progress and current conversation. Unfinished puzzle attempts can be reopened in the room. Continue is selected by default when a readable checkpoint is present.
- All 44 Windows regression tests passed. The extracted `dist/windows-x64-resume/` package passed close-and-relaunch testing with an isolated profile, including position recovery after moving without F5. The production profile matched its pre-test hashes.
- Next manual check: close the game mid-chapter and choose Continue on the owner's laptop. Classroom listening, remaining personal ending playthroughs and second-PC compatibility remain pending.

## Local release playtest · 2026-12-04

- The Truth Board flags claims that need evidence. The Chapter I confession claim directs the player to Dr. Voss when the transcript is missing. Long evidence titles fit beside the evidence navigation controls.
- All 43 Windows regression tests passed. The full campaign test walked the prologue and Chapters I–VII in Story and Detective modes, drew interactions and transitions, solved the required puzzles, and reached the credits for all four endings in each mode. Tests used isolated profiles.
- The standalone build and ZIP are in `dist/windows-x64-final-playtest/`. The extracted ZIP passed native launch, Continue and F5, ending unlock and credits, Room 317 Diagnostic Files through the Chapter V checkpoint, and borderless fullscreen focus and restore. ZIP integrity and the exclusion of private profile files and the local music override were verified. The Windows profile and all 105 files under the source save directory matched their pre-test hashes. The GitHub prerelease remains at the previous checkpoint.
- Next manual check: resume the existing campaign, verify the transcript prompt in the lab, then use F5 and relaunch via Continue. Listening to the local demonstration cues, personal playthroughs of the remaining ending routes, and second-PC compatibility remain pending.

## Local demonstration soundtrack · 2026-12-04

- The optional local recording now supplies a 21.8-second title excerpt and a quiet 9.5-second reunion cue when the player sits with Echo. The normal score resumes after each cue, and the full ending track still carries into its credits.
- Players can edit cue timing, duration and volume in a separate profile-local `soundtrack/excerpts.json`. The two cues play once per launch. The package uses the original music when the override is absent.
- The standalone build is under `dist/windows-x64-classroom-soundtrack/`. Classroom listening review remains pending.
- All 42 tests passed. The personal recording completed its title excerpt and returned to the stock menu score on the Windows mixer. The packaged build passed isolated fullscreen and focus testing. Existing save and ending profile hashes match, and the desktop shortcut points to the classroom build.

## Local optional ending soundtrack · 2026-12-04

- The Beautiful Lie and its credits can share a local soundtrack file under the player profile. The mixer fades out previous music before fading in the override, carries playback into the credits, and uses the existing volume controls. Missing or unreadable local files fall back to the original score.
- The Windows build and ZIP are under `dist/windows-x64-personal-soundtrack/`. Only the local player profile stores the optional track.
- All 41 regression tests passed on Windows. The supplied MP3 decoded directly, and isolated playback testing kept one music channel active through the credits. The existing desktop shortcut targets the tested build. Campaign and ending profile hashes match their pre-install values. Owner listening remains pending.

## Local detailed environment preview · 2026-12-03

- The detailed treatment now covers all 13 unique environment plates and their shared rooms. The laptop and phone have close-up views, and the lab, access corridor, Room 317 and control room use new detailed art. The base layouts, evidence interactions and approved character sprites retain their existing files.
- All 40 Windows regression tests passed. The asset preview checked the rooms and cut-ins, and the extracted ZIP cleared Diagnostic Files, the Room 317 blackout and the Chapter V checkpoint. The native prologue capture benchmark ran at 61 FPS.
- The standalone preview is under `dist/windows-x64-detailed-environments/`. Owner visual review is pending.

## Local courtyard artwork preview · 2026-12-03

- Updated the playable daytime university courtyard with a more detailed background based on its existing map. The doors, planters, shelter, lamps and directory retain their authored interaction and collision coordinates. Daytime rain is lighter and stays within the scene.
- All 40 regression tests passed, including comparisons of collision geometry, interaction points and route guidance with the detailed backdrop. Captured the courtyard with the player, objective and HUD at native 1280 × 720.
- The standalone preview is under `dist/windows-x64-courtyard-preview/`. Owner visual review of the courtyard remains pending.

## Local borderless and cinematic preview · 2026-12-03

- F11, Alt+Enter and the title-screen button now use a borderless desktop window. The display keeps its resolution while the game stays open behind other apps. Returning to windowed mode restores the previous window size.
- Added a realistic rain-soaked research building for the title screen and cached directional floor shadows for apartment and research-room furniture. The world still uses the approved pixel-art characters. The fullscreen option works with both menu backdrops.
- All 40 regression tests passed on native Windows. An isolated package test entered 1536 × 864 borderless mode, switched focus to a separate window without minimizing, then restored the 1280 × 720 game window. The standalone preview is under `dist/windows-x64-cinematic-preview/`. Owner feedback on art direction and listening remains pending.

## Local presentation preview · 2026-12-03

- Added native fullscreen via F11, Alt+Enter, and the title-screen button. The resizable window fits smaller laptop displays. The game keeps its 16:9 canvas and maps mouse input to the scaled picture.
- Updated lighting, surface detail, wet courtyard reflections, the title backdrop, and matching stills. The approved character sprites, level layouts, and campaign data retain their existing files.
- Replaced the nine background loops with an original 24-second mystery score per scene. Keys, echo and shifting chords sit above quieter rain. Audio sliders and the normal Windows save location carry over.
- All 40 regression tests passed on Windows. The asset preview checked all six character sheets, all room backgrounds and stills, and audio decoding. Audio measurements verified non-clipping tracks and score levels above rain. In-person listening and owner approval remain pending.
- The packaged game switched from a 1280 × 720 window to native 1600 × 900 fullscreen. A mouse click correctly adjusted the audio slider, and F11 returned to the original window size. Testing used an isolated Windows profile.
- Preview package is under `dist/windows-x64-presentation-preview/`.

## v1.0.0-rc.1 · 2026-11-30

- Md Pares Mahmud personally played the standalone Windows game through the final credits. The owner reported reaching the credits. The ending selected was unspecified.
- All 39 regression tests passed. The executable extracted from the release ZIP passed Diagnostic Files, the blackout, and the Chapter V title and checkpoint on native Windows with a Windows-only PATH and an isolated save profile. Its bytes match the executable used for owner testing. The standalone application bundles its runtime.
- The release ZIP and SHA-256 sidecar are under `dist/windows-x64-room317-fix/`. ZIP integrity, runtime asset bytes and bundled notices passed verification. The package contains player-facing runtime files, credits and licenses.
- The 43 existing local campaign, preference, ending and QA JSON files retained their hashes during release verification.
- Pending manual checks include normal-slot save/load, audio listening, other ending routes, and compatibility on a second Windows PC. All four ending routes passed automated testing.

## Room 317 release fix · 2026-11-30

- Owner testing reached the Chapter IV completion checkpoint. The Chapter V title renderer tried to read `chapter` from a `ChapterFour` object before the story transition finished. Rendering now uses the same story-type check as the transition.
- The added regression reproduces the fault through Diagnostic Files, the blackout, and the first frame of the Chapter V title. All **39 tests** passed with native Windows video and SDL dummy audio. The executable extracted from the corrected ZIP also passed the sequence and saved a Chapter V checkpoint in an isolated profile.
- The corrected build is under `dist/windows-x64-room317-fix/`. The existing release-testing checkpoint remains usable and the next owner check starts from Chapter IV Complete.

## Accelerated production · Stage B

- Verified on 2026-11-30 with Windows 11, Python 3.13.9, Pygame 2.6.1 and Pygame Zero 1.2.1. The full regression suite passed **38 tests** after adding save migration coverage. The suite covers New Game through credits, all four ending routes, both difficulty modes, puzzles, automatic checkpoints, title unlock, gallery replay, Memories, and isolated developer slots. Existing progress now prompts for confirmation before starting over.
- Native source rendering at 1280 × 720 measured **60.9 FPS** with the 60 FPS cap. Frame work had a 2.4 ms p95 in the prologue. Across the room variants, render and present had a 1.6 ms p95. Captures are under `.dev/release-qa/screenshots/`.
- The Windows package smoke test used a fresh ZIP extraction, a different working directory, a Windows-only PATH, and isolated app data. It exercised keyboard and mouse, unavailable-audio startup, persistent audio settings, New Game, Continue, F5, ending unlock, and the credits flow. The archive passed CRC and runtime asset byte checks. All 41 pre-existing project save, profile and preference files retained their hashes.
- Stage A is local commit `a6f2da5`. Stage B is the Windows release candidate checkpoint on local `main`. The ZIP and one-folder executable are under `dist/windows-x64/`. Distribution omits development scripts, test fixtures, confidential planning documents, personal references and backups. [Player guide](PLAYER_GUIDE.md) · [Demonstration guide](DEMONSTRATION.md)
- Owner full playtesting, normal-slot manual save/load, audio listening and Echo pose review remain pending. The standalone build has been tested on this Windows system. Testing on another Windows PC and code signing remain pending. The production art uses layered room and sprite compositions for the stills. The photo comparison and some foreground effects remain procedural.

## Accelerated production · Stage A

- The four approved PNGs retain their hashes. Dr. Voss and Mira complete the six-character cast. External shell art covers all 13 rooms and preserves live foreground layering, authored collisions and navigation.
- Added menu and title art, portraits, dialogue illustrations, the control-room feed, chapter and ending stills, Memories images, and the app icon. Shared styling improves legibility across menus and puzzles. Chapter V now receives its own title card, and the reconstruction tells players how to advance and check the evidence pairs.
- Added nine synth score loops and five effects. Rain, message and sunlight are retained. Shared tracks retain continuity across related scenes. Personal listening QA remains pending.
- Native Windows verification exercises all 60 sprite frames, all preview room and still groups, and mixer decoding. All 37 campaign and infrastructure regressions passed at the audiovisual milestone. Captures are under `.dev/release-qa/screenshots/`.

## Phase 8B partial handoff

- Artwork commit `5923a9c` contains all four approved PNGs. The handover checkpoint on `main` covers both batches. The owner authorized a private backup of `main`. `phase-8a-verified` remains the prior milestone. Reserve the final Phase 8B tag until all six character sheets have been integrated and tested.
- Re-ran all 37 regressions on 2026-11-30 with native Windows video and SDL dummy audio. Verified the approved PNG hashes, RGBA grids, frame alignment and runtime loading. All 41 existing local files for saves, settings, guidance, ending profiles and isolated QA retained their hashes.
- Reviewed tracked paths and history for credentials, original photographs, private backups and confidential story documents. Personal gameplay, manual normal-slot save/load and audio listening QA remain pending. Owner visual review of Echo's standing idle is also pending.

## Phase 8B batch 2 · 2026-11-30

- Installed the owner-approved Echo and Saizo PNGs byte-for-byte. Verified both RGBA grids, all 18 frames, facing, transparency, and ground-contact alignment in the native asset preview. The approved Rs and Lula files retained their original hashes.
- Ran the native Windows courtyard and Chapter III apartment in isolated developer slots. Verified Saizo's normal conversation and Echo's partial fade, disappearance, and evidence award. Echo's standing idle does not depict the seated, folded-paw pose described by the Chapter III dialogue. The approved sheet and existing dialogue were preserved.
- All 37 existing regressions passed with native Windows video and SDL dummy audio. All 39 pre-existing save and profile files retained their hashes. The Batch 2 targets previously used procedural fallbacks. The local backup records their absence and holds copies of the approved Batch 1 sheets.
- The local checkpoint includes both approved batches and their documentation, so it reproduces the tested build. Personal gameplay, manual normal-slot save/load and audio listening QA remain pending.

## Phase 8B batch 1 · 2026-11-30

- Installed the owner-approved Rs and Lula sprite sheets byte-for-byte. Verified exact RGBA dimensions, the 12- and 6-frame grids, transparency, facing order and ground-contact rows. The native developer preview displayed every supplied frame with the existing anchor overlays. Lula's approved sheets show a standing idle pose where the temporary art curled up.
- The native Windows prologue ran through the normal entry point with an isolated slot. Reviewed 1280 × 720 captures showing both characters at rest and walking. All 37 existing regressions passed with native Windows video and SDL dummy audio. Personal gameplay, manual normal-slot save/load and audio listening QA remain pending.
- Saved the previous PNGs in the ignored `.dev/phase8b-batch1/backup/` folder and the captures in its parent. All 39 pre-existing save and profile files were preserved. Rendering code, gameplay, and collision geometry are unchanged.

## Phase 8A session handoff

- **Verified checkpoint** · `phase-8a-verified` on `main`. Implementation commit `b127903` is the tested baseline. The tag resolves to the documentation handover commit. The preceding private checkpoint `phase-7-verified` resolves to `dbf700a`.
- **Playable campaign** · Prologue, Chapters I–VII, and credits. The four canonical endings are The Truth, The Beautiful Lie, The Cost of Ambition, and The Unanswered. Ending and Memories unlocks and the final decision checkpoint persist independently of the campaign save.
- **Verification on 2026-11-28** · All 37 regression tests passed with SDL dummy and native Windows video. Compilation and dependency checks passed. The owner authorized the private checkpoint on automated results. Personal gameplay, manual normal-slot save/load, and audio listening QA remain pending.
- **Local data** · All 39 pre-existing JSON files for saves, guidance, ending profiles and isolated QA preferences were preserved by hash. The tracked history contains generated sprites and a window icon. The review found no credential pattern matches, tracked personal photos, or confidential story documents.
- **Asset integration** · Validated, cached PNG loading with procedural fallback. External room shells, portraits, menu art, wordmarks and illustrations are supported. Music and ambience use 0.65-second transitions. Optional effects and independent persistent Master, Music, and Sound effects settings are available. [Runtime contracts](ASSET_MANIFEST.md)

| Completed phase | Scope |
| --- | --- |
| 1 | Windows prototype, apartment prologue, font fallback and base systems. |
| 2 | Chapter I, The Missing Experiment, with timeline, evidence and guidance. |
| 3 | Chapter II, Someone Is Lying, and accessibility, route, objective and developer-preview improvements. |
| 4 | Chapter III, The Cat That Shouldn't Exist. |
| 5 | Chapter IV, Room 317. |
| 6 | Chapters V and VI, The Seventeenth Version and The Real Question. |
| 7 | Chapter VII, Everything You Ever Wanted, the four endings, credits and persistent galleries. |
| 8 preparation and 8A | Asset audit, production specifications, external artwork and audio infrastructure, and isolated asset preview. |

### Phase 8B character art handoff

| Character | Direction from the owner |
| --- | --- |
| Rs | Based on the owner's current appearance, with black hair, a mustache and a trimmed beard. |
| Saizo | Based on the owner's clean-shaven, longer-haired appearance. Saizo is also the owner's real-life nickname. |
| Lula | Dark gray-brown tabby, white chest and muzzle, golden-green eyes and a distinctive brown muzzle marking. |
| Echo | Warm brown-gray tabby with distinctive facial markings and ear shape. |
| Dr. Voss and Mira | Original fictional character designs. |

Reference photographs were provided in a separate ChatGPT conversation. Their availability in this workspace is unconfirmed. Keep original personal photographs outside the tracked repository.

| PNG paths | Frame and grid | Direction rows, top to bottom | Anchor |
| --- | --- | --- | --- |
| `images/rs.png`, `images/npc_saizo.png`, `images/npc_dr_voss.png`, `images/npc_mira.png` | 24 × 33 px frames. 72 × 132 px sheet, 12 frames. | Down, left, right, up | (12, 30) |
| `images/lula.png`, `images/echo.png` | 28 × 18 px frames. 84 × 36 px sheet, 6 frames. | Left, right | (14, 15) |

Use untrimmed 8-bit RGBA PNGs with alpha 0 outside the silhouette and zero gutters. Columns are idle, walk A, walk B. The world uses unfiltered 2× rendering. Preserve the foot and paw anchors. [Full sprite contract](ASSET_MANIFEST.md#character-sheet-contract)

Run from the project root in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --list
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --category characters --item rs --overlays
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --category rooms --item lab --overlays
.\.venv\Scripts\python.exe -m tools.asset_preview --enable --category audio --item rain
```

## Phase 8A infrastructure · 2026-11-28

- Added validated, cached room shells, menu art, wordmarks, portraits and scene illustrations. Existing procedural art, sprite grids, map geometry, floor collision and puzzle inputs remain in place. No production artwork or sound has been added.
- Added optional scene score and sound effects, 0.65-second music and ambience ramps, and independent persistent Master, Music and Sound effects settings. Rain, message and sunlight remain the shipped audio.
- Added an isolated asset preview for every room, character direction and pose, portrait, logo, illustration, ending and Memories image, and audio item. Overlay controls show anchors, collision and interaction positions. The preview writes only its own audio preferences when adjusted. All 38 existing save, guidance and ending-profile files were preserved.
- Passed all 37 regressions with SDL dummy and native Windows video, including all 30 existing tests and seven tests for fallback, geometry, mixer behavior, settings and preview isolation. Native `main.py` reached New Game and saved isolated audio settings with an unavailable audio driver. The native preview opened the room overlays and played rain through the dummy mixer.
- Benchmarked 150 frames per view at 1280 × 720 after warm-up. Apartment averaged 60.7 FPS, the external lab 60.3 FPS, and the preview with overlays 60.7 FPS. Personal playtesting, manual normal-slot save/load, and audio listening QA remain pending. Production assets and Windows packaging await later phases.

## Phase 8 asset audit · 2026-11-28

- Documented exact sprite sheets, room footprints, external artwork paths, interface dimensions, and audio behavior in the [asset manifest](ASSET_MANIFEST.md). The [art direction](ART_DIRECTION.md) and [production checklist](ASSET_PRODUCTION_CHECKLIST.md) identify proposed exports and the renderer hooks they would need.
- A read-only SDL dummy smoke check rendered 15 room entries, seven cinematic backgrounds and four Memories views. It checked all three shipped PNG dimensions, decoded all three WAV files, and validated documentation links. Personal playtesting, manual normal-slot save/load, and audio listening QA remain pending.
- This preparation updated documentation only. Production artwork, runtime integration, and Windows packaging remain pending.

## Phase 7 checkpoint · 2026-11-28

- Reviewed implementation commit `009e83f` and confirmed that the private repository's previous `main` and `phase-6-verified` tag resolve to `77a9a9c`.
- Re-ran all 30 regressions on the implementation checkpoint with SDL dummy and native Windows video. The full campaign test started at New Game, reached credits, and exercised all four confirmed ending choices from the saved in-game decision. Syntax and dependency checks passed.
- All 38 existing save, guidance, and ending profile files retained their original hashes. The tracked history review found no credential pattern matches. Confidential story documents, personal photographs, and save data remain outside tracked history.
- Md Pares Mahmud approved finalizing and pushing `phase-7-verified` to his private GitHub repository based on automated verification. Personal playtesting, manual normal-slot save/load, and audio listening QA remain pending.

## Phase 7 · Everything You Ever Wanted · 2026-11-28

- Chapter VII continues from Chapter VI Complete into the optional interactions of the sunlit apartment and VERITAS's offer. The final submission includes a four-record case review, progressive hints, and an explicit confirmation for every choice.
- All four canonical outcomes are reachable from the same in-game checkpoint. Players can replay found endings and return to the saved decision through Endings. Unlocks survive New Game. The canonical evidence-based outcome unlocks the alternate menu title and the fictional Memories gallery.
- Passed all 30 regression tests with SDL dummy and native Windows video using Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4. The continuous automated run went from New Game through credits and exercised all four outcomes without loading a seeded chapter. The suite also covered both difficulty modes, existing saves, confirmation and cancellation, retry after a failed write, replay, and all nine preview profiles.
- Scripted native `main.py` verification exercised the Chapter VI handoff, walking to the console, and hearing the offer. The native preview exercised submission, credits, Endings, the alternate menu title, and Memories through keyboard and mouse events. At 1280 × 720, 180 measured frames per view averaged 61.1 FPS in the apartment and decision panel, 60.7 in the ending cinematic, and 60.9 in credits and Memories. The decision panel's 95th-percentile frame work was 5.27 ms before frame pacing.
- The [README](README.md#phase-7-developer-previews) lists all nine isolated previews. Owner playtesting, manual normal-slot save/load and listening QA remain pending. Final artwork and Windows packaging are deferred.

## Phase 6 checkpoint · 2026-11-28

- Reviewed implementation checkpoint `73ae5c4`. Confirmed that the previous remote `main` and the `phase-5-verified` tag resolve to `3c35ce3`.
- Md Pares Mahmud reported personally playing Phase 6 and finding the investigation complex. The scope of his playthrough and whether he reached Chapter VI Complete are unconfirmed. He authorized pushing the verified build to his private repository.
- Re-ran all 25 regressions with SDL dummy and native Windows video. Both runs and the dependency check passed. The automated suite completed Chapters V and VI in both difficulty modes, including the Chapter VI checkpoint.
- Confirmed all existing normal and developer save files retained their original hashes. The tracked history contains project attribution and the university ID already recorded in the project files. Confidential story documents, personal photographs, and saves remain outside tracked history.
- Manual normal-slot save/load and audio listening QA remain pending.

## Phase 6 · The Final Revelation · 2026-11-28

- Chapter V continues from the Chapter IV checkpoint into the recurrence rooms. Two observable contradictions unlock a preserved message archive. A live console input produces evidence for a third Truth Board deduction and the Chapter V checkpoint.
- Chapter VI opens the VERITAS control room. Players view a recording and connect ten existing evidence entries across five reconstruction pairs. Chapter VI Complete shows the checklist and checkpoint result. This checkpoint prepares Chapter VII.
- Story and Detective modes use the same progression and validation. Signed stations, Story Mode routes, objectives, progressive hints, exact-answer confirmation, and mouse and keyboard puzzle controls carry over. Version 1 saves preserve earlier evidence and claim indices.
- Added nine opt-in developer previews with independent progress and guidance slots. The command list is in the [README](README.md#phase-6-developer-previews).
- Passed 25 regression tests with SDL dummy and native Windows video using Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4. Syntax and dependency checks passed. Coverage includes both modes, Phase 5 save entry, collision-aware routes, evidence gates, exact hint confirmation, completion save retry, replacement art, and preview isolation.
- Native `main.py` continued from an isolated Chapter IV checkpoint. The native preview completed and saved the reconstruction through keyboard and mouse events. At 1280 × 720, 180 measured frames per view averaged 60.8 FPS in the courtyard, 60.3 in the live test, 61.0 during the recording, and 60.3 in reconstruction. The reconstruction's 95th-percentile frame work was 5.78 ms before pacing.
- Owner confirmation of Chapter VI completion, manual normal-slot save/load, and audio listening QA remain pending.

## Phase 5 checkpoint · 2026-11-28

- Md Pares Mahmud personally played through Chapter IV, **Room 317**, and reached the chapter completion state. He approved pushing the `phase-5-verified` checkpoint to the private GitHub repository.
- Re-ran all 20 regression tests from gameplay checkpoint `e46b040` with dummy and native Windows video. Both runs and the dependency check passed.
- Manual normal-slot save/load and audio listening QA remain pending.

## Phase 5 · Room 317 · 2026-11-28

- Chapter IV begins from the Chapter III completion screen. Rs calls Saizo and meets him in the night courtyard. The lab handoff leads to the restricted corridor and Room 317.
- The access panel matches a current slip to its station marker. The resettable circuit validates facing connectors from the power source to the terminal. The terminal browses seventeen fictional folders and local conversation files.
- Six evidence entries and four deductions lead to the self-reference warning, the blackout, and the saved Chapter IV ending. The save restores interrupted blackout or dialogue stages. Version 1 saves preserve earlier evidence and claim indices.
- All 20 tests passed with dummy and native Windows video in the existing project `.venv` using Python 3.13.9, Pygame 2.6.1, and SDL 2.28.4. Coverage includes both difficulty modes, earlier chapters, puzzle retries, routes, replacement backdrops, save validation, and developer slot isolation.
- A direct native 1280 × 720 `main.py` run continued from a copied Chapter III save into the Chapter IV call. A native developer launch entered Room 317 through its door. All eight isolated developer presets restored. A paced sample of 120 frames per view averaged 61.2 FPS in Room 317, 60.4 in the circuit, and 60.4 in the terminal.
- Normal-slot manual save/load and audio listening QA remain pending.

## Phase 4 checkpoint · 2026-11-28

- Md Pares Mahmud personally reached **Chapter III Complete**, saw all five objectives marked **DONE**, and saw the game's saved-checkpoint confirmation. He approved pushing the `phase-4-verified` milestone to the private GitHub repository.
- Re-ran all 16 regression tests from gameplay checkpoint `f7f24c9` with dummy and native Windows video. Both runs and the dependency check passed.
- Manual normal-slot save/load and audio listening QA remain pending. The completion confirmation records a successful save during play. Reloading that save through the normal slot remains a separate manual check.

## Phase 4 · The Cat That Shouldn't Exist · 2026-11-28

- Continue from the Chapter II apartment checkpoint or press M after dismissing its completion screen. Earlier saves, evidence, deductions, and difficulty still load.
- The nighttime apartment adds Lula's care interactions, labeled bowls, a two-part window sighting, and a collision-safe route for Lula to the hidden memory card.
- The desk reader compares three sources. Four Truth Board claims and the final phone message complete the chapter. The message gives a directory reference. The referenced room is outside this build's playable layout.
- Chapter III uses the current save version and checkpoints after feeding, observations, puzzle completion, deductions, and the final message. An interrupted appearance can resume at the window. Unsubmitted puzzle picks are cleared on reload.
- The local developer launcher has five isolated Chapter III presets. Its fixture saves are stored in ignored `.dev/`. Manual normal-slot save/load and audio listening QA remain pending.
- All 16 tests passed with dummy and native Windows video using Python 3.13.9, Pygame 2.6.1, and SDL 2.28.4. Tests cover the full chapter in both modes, retries and exact-hint confirmation, collision along Lula's route, older saves, isolated checkpoints, and replacement cat sheets.
- A direct native 1280 × 720 `main.py` run continued from a copied Chapter II completion save. A separate native run through the developer launcher approached Echo, played the observation and fade, and reached Lula's next objective. All five developer presets loaded.
- At 1280 × 720, 180 measured frames per view averaged 60.9 FPS at the window and 60.7 FPS in the memory comparison. Mean update, draw, and flip times were 1.94 ms and 5.19 ms. The chapter uses temporary artwork pending owner-supplied sprite replacements.

## Phase 3 checkpoint · 2026-11-28

- Md Pares Mahmud manually loaded the isolated Chapter II completion checkpoint, followed the courtyard exit, and reached Rs's apartment. He approved pushing the `phase-3-verified` checkpoint to the private GitHub repository.
- All 13 regression tests passed with dummy and native Windows video using the Windows project `.venv`, with Python 3.13.9, Pygame 2.6.1, and SDL 2.28.4. Syntax and dependency checks passed.
- The manual exit test used developer mode. Manual save/load with the normal campaign slot and audio listening QA remain pending. Normal and developer saves are local and excluded from Git.

## Navigation and accessibility · 2026-11-28

- Completed Chapter II saves can now return home. The old courtyard map had no apartment interaction. The new gate is at the south end of the central path, past the directory and between the lamps. It unlocks after the final message and saves the apartment arrival.
- Signs and contextual prompts work in both modes. Story Mode adds golden required destinations, optional blue markers, and directional arrows with toggleable collision-aware route dots. **Objective / Hints** and the journal's progress button show the current instruction and chapter checklist.
- All four puzzles have keyboard and mouse input, explicit selection and focus indicators, and Check Answer, Explain, Hint, Close, and Continue. Optional exact answers require confirmation and leave the player to submit the solution.
- The apartment tutorial uses live actions and can be skipped. Chapter completion panels show checklist and save status. The apartment arrival screen makes the end of the current build explicit.
- The developer launcher is local to ignored `.dev/`, requires explicit opt-in, and uses an isolated fixture save. The ordinary game has no developer controls.
- All 13 regression tests passed with dummy and native Windows video in the existing Windows `.venv`. Native `main.py` at 1280 × 720 loaded an older completed Chapter II checkpoint, opened objectives and hints, then walked to the gate and saved the apartment ending. Manual save/load on the owner's laptop and audio listening QA remain pending.

## Phase 3 · Someone Is Lying

- Continue from the Chapter I completion screen or press M from a completed Chapter I save. Read Saizo's private message and return to the courtyard shelter.
- Compare matching phone timestamps and account labels, speak privately with Mira, and check three visual discrepancies against the signed room survey and installation log. The archive workstation opens after the photograph comparison.
- The chapter adds five evidence entries, four deductions, an archive correction, and a final message directing Rs home. Both comparison puzzles support keyboard and mouse controls, progressive hints, optional explanations, and retries.
- Version 1 saves keep their original behavior. Chapter II saves add optional progression fields and can recover an interrupted correction. Manual save/load on the demo laptop and audio listening QA remain pending.
- Verification on 2026-11-28 used the Windows project `.venv` with Python 3.13.9, Pygame 2.6.1, and SDL 2.28.4. All 12 tests passed with dummy and native Windows video. Coverage includes both full Chapter II runs, earlier chapters, legacy saves, retry and close flows, evidence gates, and reloading during and after Chapter II. Compilation and `pip check` passed.
- The native 1280 × 720 `main.py` run used injected input to Continue from a Phase 2 save and open Chapter II and its hint overlay. Visually checked the comparison and correction screens. In 60 FPS-paced runs of 200 measured frames per view, the phone puzzle averaged 60.4 FPS, the photograph 60.6 FPS, and the lab with dialogue 60.7 FPS. Mean update, draw, and display flip costs were 4.21 ms, 2.73 ms, and 2.03 ms respectively.
- Checkpoints restore completed evidence and deductions. Unsubmitted puzzle selections are session-only. The chapter ends with the objective to return home.

## Phase 3 handoff · 2026-11-28

- Confirmed that local and private GitHub `main` and the `phase-2-verified` tag resolve to `909a317`. No Phase 2 Git tasks remain.
- Re-ran all ten regression tests in the Windows project `.venv` with SDL dummy video and audio. All passed. The owner's successful Chapter I playthrough and the native Windows check are recorded below.
- Manual QA remains open for audio listening and for saving after collecting the three lab records, exiting, and using Continue to restore the records and timeline objective.
- This handoff preceded the Phase 3 implementation. The canonical Chapter II account in `STORY_BIBLE.md` governs the reveal order.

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

## Phase 1 visual baseline

- Rs and Lula use temporary pixel art with a single idle frame and two walk frames per direction. Rs has four facing directions. Lula has left and right only. Echo appears solely as the small procedural framed portrait.
- Apartment furniture and décor are procedural and arranged for one room. Lighting uses a static light map, and rain is confined to the window. Final character art, additional animation, and broader environmental variation remain for the art-polishing phase. The [graphics architecture](ARCHITECTURE.md#graphics-pipeline) and [sprite contract](ASSET_MANIFEST.md#character-sheet-contract) record the replacement boundaries.
- Listening QA remains pending. Replacement PNGs must decode and match their documented grid. The procedural sprite fallback covers missing files.

## Phase 1 checkpoint

The verified Phase 1 baseline uses branch `main` and tag `phase-1-verified`. Its GitHub repository is private. The spoiler-bearing `STORY_BIBLE.md` and `GAME_DESIGN.md` remain in the local workspace, outside Git history. [GitHub repository](https://github.com/Pares-mh/THE-UNANSWERED)

The Phase 1 repository handoff on 2026-11-26 covered documentation and Git setup. Listening QA remains pending.

## Incomplete features

The playable campaign includes all seven chapters, four endings, credits, and the Memories gallery. Final artwork, remaining audio polish, and Windows packaging are pending.

## Exact next development task

**Next release QA task.** Have the owner rehearse the classroom demo from the desktop shortcut and check the title excerpt and reunion cue at classroom volume. Normal-slot save/load, other ending routes and second-PC compatibility remain open.
