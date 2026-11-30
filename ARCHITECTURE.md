# ARCHITECTURE

This describes the apartment prologue, Chapters I–VII, and the ending galleries. [Launch and verification commands](README.md) · [Development status](DEVELOPMENT_STATUS.md)

## Project layout

| File or directory | Current responsibility |
| --- | --- |
| `main.py` | Pygame Zero entry point. Creates one `Game` lazily and forwards drawing, delta-time updates, and key and mouse events. Sets the title, icon, and window dimensions. |
| `settings.py` | Title, 1280 × 720 window size, 640 × 360 world canvas size, and shared palette. |
| `game/session.py` | `Game` owns mode, active location, input, audio, progression, overlays, and save snapshots. |
| `game/apartment.py` | `Room` provides shared movement, collision, proximity, sprite selection, and compositing. `Apartment` adds the prologue art and Lula's route. |
| `game/story.py` | Loads local JSON, advances dialogue, validates claims, and defines evidence gates through Chapter IV. |
| `game/interface.py` | Renders menus, HUD, dialogue, pause, journal, and Truth Board. Owns layout, UI font choices, and a bounded rendered-text cache. |
| `game/assets.py` | Validates PNG bytes, dimensions and sprite alpha. Caches decoded assets and failed lookups. |
| `game/audio.py` | Owns offline ambience, two music voices, one-shot effects, independent buses and slot-scoped mixer preferences. |
| `game/fonts.py` | Loads bundled font files by path, probes rendering, and caches font objects by filename and size. Missing or corrupt files use Pygame's built-in default. |
| `game/art.py` | Generates apartment surfaces, furniture, lighting, rain, and sprite fallbacks. Loads replaceable PNG sheets. |
| `game/chapter_art.py` | Caches courtyard and lab scenery, prop layers, and NPC sprites. Animates rain, equipment lights, and the archive monitor. |
| `game/comparison.py` | Owns the two comparison puzzle drafts, hitboxes, validation, and cached photograph imagery. |
| `game/memory.py` | Owns the memory reader's inputs, draft, source validation, and guidance. |
| `game/room317.py` | Owns the access pairing, reciprocal-port circuit, and authored diagnostic file viewer. |
| `game/revelation.py` | Owns Chapter V–VI evidence gates, next steps, the live console test, and final reconstruction validation. |
| `game/finale.py`, `game/finale_art.py` | Own the final choice panel, ending profile, cinematics, credits, galleries, and cached final chapter artwork. |
| `game/night_apartment.py` | Extends the apartment with cached nighttime art, replaceable Echo frames, and Lula's guide route. |
| `game/guidance.py` | Derives objectives and hints from location, collected evidence, and completed deductions. |
| `game/navigation.py` | Selects the next required interaction, builds cached collision-aware route fields, and defines the chapter and tutorial checklists. |
| `game/saves.py` | Reads a versioned local JSON slot and atomically replaces it after successful writes. |
| `data/apartment.json` | Logical floor rectangle, player spawn, furniture kinds and collision rectangles, interaction points and markers, and Lula's waypoint loop. |
| `data/prologue.json` | Dialogue as speaker/text pairs, evidence as ID-keyed label/description pairs, and claim definitions with expected evidence ID, verdict, and reason. |
| `data/chapter_rooms.json`, `data/chapter_one.json` | Courtyard and lab geometry, objects, NPC positions, dialogue awards, evidence, timeline cards, and Chapter I claims. |
| `data/chapter_two.json` | Chapter II dialogue, phone records, evidence, and four claims. |
| `data/chapter_three.json` | Chapter III interaction anchors, Lula waypoints, dialogue, evidence, comparison records, and claims. |
| `data/chapter_four.json`, `data/chapter_four_rooms.json` | Chapter IV dialogue, evidence, records, claims, doors, and room geometry. |
| `data/chapter_five.json`, `data/chapter_six.json`, `data/revelation_rooms.json` | Chapter V–VI dialogue, claims, five reconstruction pairs, and signed interaction anchors. |
| `data/chapter_seven.json` | Final apartment anchors, dialogue, case review, decisions, ending beats, and fictional memories. |
| `images/`, `sounds/`, `fonts/`, `music/` | Runtime room, character, interface and cinematic art, sound effects, fonts, and looped score. |
| `tools/build_assets.py` | Generates the Phase 1 sprite PNGs, icon, and two WAV files. |
| `tools/revelation_play.py` | Opt-in launcher that seeds nine previews under `.dev/` with independent progress and guidance paths. |
| `tools/finale_play.py` | Opt-in launcher for nine Chapter VII previews with independent campaign, preference, and ending files. |
| `tools/asset_preview.py` | Opt-in asset browser with pose and room geometry overlays. Uses isolated audio preferences. |
| `tests/test_vertical_slice.py` | Five `unittest` cases using SDL dummy video/audio by default. Covers prologue, Truth Board, movement, collision, Lula, exit, and both font regressions. |
| `tests/test_chapter_one.py` | Five cases covering Chapter I, guidance and difficulty, prologue and corrupted saves, and a failed atomic replacement. |
| `tests/test_chapter_two.py` | Tests full Chapter II completion in both modes from a legacy save, plus rejection of impossible progression. |
| `tests/test_chapter_three.py` | Exercises Chapter II-to-III save entry, the investigation in both modes, and isolated checkpoint handling. |
| `tests/test_revelation.py` | Covers legacy Chapter IV handoff, full routes in both modes, evidence gates, reconstruction, preview slots, and save retry. |
| `tests/test_finale.py` | Plays the full campaign from New Game to credits, exercises all endings, and checks profile persistence, previews, and save failure recovery. |
| `requirements.txt`, `.venv/`, `.gitignore` | Pinned direct dependencies, local environment, and generated-file exclusions. |

## States and data flow

1. Pygame Zero sets up the window and forwards its normal callbacks to `Game`. The session loads the map and story JSON and builds the reusable apartment and UI resources once.
2. `MENU` offers New Game, Continue, Difficulty, and Exit. New Game resets the room and board state, constructs `Prologue`, and enters `APARTMENT` with the arrival dialogue. Exit posts a Pygame quit event.
3. In `APARTMENT`, input updates movement with normalized vectors and a bounded time step. Axis-wise checks test the player's foot rectangle against the floor and furniture boxes. Lula follows authored waypoints with waits. E selects the closest interactable within range. During dialogue, Enter advances lines and movement is suspended.
4. Finishing an evidence-bearing dialogue adds its evidence ID once and updates the objective. When the laptop, portrait, and Saizo text are collected, the second phone conversation becomes available. Finishing it completes the prologue and unlocks the board. The journal and board read the same in-memory evidence collection.
5. The completed prologue adds an exit interaction. The morning title card advances to the courtyard and the phone summons. `APARTMENT` is the existing exploration mode and covers all three locations. `Game.area` selects the active room. Lab and courtyard doors reset Rs at their arrival points.
6. Journal, board, pause, and timeline overlays suspend movement. Dialogue runs inside exploration. The board sends a claim index, evidence ID, and verdict to the investigation model. The timeline validates four fixed records by chronological rank. Chapter I completion requires the timeline and all four Chapter I deductions, followed by reviewing the incident file. Prologue practice deductions remain available.
7. Chapter I saves after key milestones and doors. F5 writes during exploration or pause between dialogues. Continue reads `.saves/progress.json`, reconstructs evidence from its IDs, and validates location, deductions, and completion gates. The save persists Rs's position with a collision-safe entrance fallback. Modal selection, drafts, and transient animation are recreated on load.
8. The Chapter I completion screen or M opens Saizo's private message and starts Chapter II. Chapter II extends the existing investigation and retains the earlier claim indices. New claims appear in sequence once their evidence exists.
9. The phone puzzle verifies a pair of conflicting entries and the player's conclusion. The photograph puzzle compares matching room regions against the survey and installation metadata. Solving each unlocks the next evidence source. Correctly checking the narrator's claim starts the correction scene. The final message requires all four Chapter II deductions and the correction.
10. The version 1 save accepts optional Chapter II fields. Older saves keep their original meaning. The loader validates the evidence order and correction state, and resumes an interrupted correction from its saved deduction.
11. Completed Chapter II exposes the south courtyard gate from the room data. Arrival reuses the apartment world under a distinct `home` save location. Earlier completed Chapter II saves can use the gate and retain evidence, deductions, and preferences. Objectives, tutorial state, and solution confirmation do not change any evidence gate.
12. Chapter III starts from the `home` completion screen and uses the `night` area. Its evidence unlocks the window sighting, the card, and the final message in order. Version 1 saves with `chapter: 3` carry the feeding flag and validate Chapter III evidence in addition to earlier completion. Earlier claim indices stay stable. The local launcher uses a distinct save path under `.dev/` for each preset.
13. Chapter IV starts from the Chapter III completion screen. Its night variant areas retain the original day layouts and have their own doors and anchors. The terminal requires a powered circuit, and the warning requires its three evidence entries and four checked claims. A saved warning resumes the blackout or following dialogue until Chapter IV completes.
14. The circuit checks reachability through reciprocal ports and the source and terminal edges. The diagnostic screen selects local authored records by folder number. It has no command-input path.
15. Chapter V starts from Chapter IV Complete. Three recurrence rooms reuse authored collision geometry. Two checked observations unlock the archive, then a live console input provides a receipt for the final Chapter V claim. Submitting the investigation log checkpoints the chapter.
16. Chapter VI starts in the control room. Reconstruction displays ten previously collected journal entries as five pairs. Each pair has one supported conclusion. The comparison draft survives closing the interface during the session. The solved result alone is checkpointed.
17. Saves keep version 1 and append chapter values 5–7. The reader reconstructs earlier evidence and claim indices before checking location, evidence, and progression dependencies. The Chapter VI completion record unlocks the Chapter VII apartment.
18. Hearing the offer checkpoints the final decision. The panel displays relevant records already in the journal. A verified reconstruction is required to enter Chapter VII. Players still choose what to submit. A confirmed incomplete report omits the conclusion from that submission, and an unsupported accusation submits a claim the records cannot verify. Earlier evidence and deductions are preserved by every branch.
19. Confirmation writes the ending ID and a decision snapshot atomically into the campaign path's sibling `*.endings.json` profile. Gallery replays read that profile. Returning to the final decision from the gallery leaves the current campaign slot available to New Game and Continue.

## Graphics pipeline

1. At apartment initialization, `game/art.py` produces the background shell, furniture layers, and light map as reusable surfaces. It loads the character sheets through `load_sheet`, applies `convert_alpha()`, and slices each sheet into fixed-size cells. For a missing PNG, the same cell grid is generated from the procedural character art.
2. Each world frame draws the shell and rain clipped to the window, then restores the window trim. Furniture and character layers are sorted by floor depth. A furniture layer uses the bottom of its footprint, and characters use their rounded world-anchor y-coordinate. The renderer blends the light map additively within the room and then draws interaction markers.
3. World art is composed at **640 × 360** and scaled with unfiltered `pygame.transform.scale` to **1280 × 720**. Each logical pixel maps to a 2 × 2 display block. The main menu instead uses a prepared crop of the apartment, resized for its backdrop, with its own animated rain. HUD, menus, text, and modal overlays are drawn directly at window resolution. Font and rendered-text caches are independent of world art.
4. Movement, proximity, collision, facing, and walk time are independent of sprite pixels. Rs has a fixed logical foot rectangle. Lula follows a non-solid waypoint route. Gameplay supplies a world position and animation state, and the renderer subtracts the sprite's fixed anchor offset from its frame origin. Replacing either PNG with the same grid, alpha, and anchor preserves gameplay. See [ASSET_MANIFEST.md](ASSET_MANIFEST.md) for exact dimensions, timing, and collision coordinates.

The apartment uses hand-placed procedural artwork and a static light map. It has no general tile-map editor pipeline, dynamic actor shadows, or extended character animation sets. The menu crop has a different scaling ratio from the in-game 2× view.

The courtyard and lab use the same 640 × 360 canvas, player sheet, depth ordering, and interaction radius as the apartment. The room caches tile patterns, architecture, furniture, lighting, and NPC sprites at first visit. Rain and equipment status lights update during exploration.

External room shells replace the visual base only. Room geometry still comes from the original map records. The shared asset loader also serves dialogue portraits, menu art, cinematic images and Memories art. Missing or invalid files take the same procedural or text fallback path as an absent file.

The mixer derives an optional track from the current scene. It crossfades two looping music channels and ramps independent rain and sunlight channels over 0.65 seconds. The Master bus scales both Music and Sound effects. A sibling `*.audio.json` stores user settings. Developer previews derive their own paths and do not run campaign input or save logic.

## Dependencies and extension boundaries

The Windows release uses a PyInstaller one-folder bundle. Runtime resources resolve from the application files. Source builds still use the project-local `.saves/`. A frozen build uses `%LOCALAPPDATA%\THE UNANSWERED\` and can import adjacent legacy campaign, guidance, audio and ending files into empty destinations. Explicit slot paths bypass automatic migration and keep tests and developer previews isolated. The spec bundles runtime data and dependencies. Packaging adds the player guide and license notices. [Build command](README.md#build-the-standalone-distribution)

- Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4 were verified on Windows. Pygame Zero brings in NumPy transitively. The gameplay code uses no network services or LLM inference.
- Pygame Zero owns the event loop and game callbacks. Pygame provides surfaces, drawing, vectors, collision, font rendering, and low-level utilities inside that loop. Keep the current entry point when extending the game.
- Resolve assets relative to the project. Use the bundled fonts through `game/fonts.py`. Preserve the missing/corrupt-file fallback and keep font lookups independent of Windows font enumeration.
- Chapter VII is the current campaign endpoint. Changes to persisted identifiers or save structure need a compatible reader or a save version update.
