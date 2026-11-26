# ARCHITECTURE

This describes the Phase 1 implementation. Launch and verification commands are in [README.md](README.md). The next change is tracked in [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md).

## Project layout

| File or directory | Current responsibility |
| --- | --- |
| `main.py` | Pygame Zero entry point. Creates one `Game` lazily and forwards drawing, delta-time updates, and key and mouse events. Sets the title, icon, and window dimensions. |
| `settings.py` | Title, 1280 × 720 window size, 640 × 360 world canvas size, and shared palette. |
| `game/session.py` | `Game` owns modes, menu selection, the apartment and prologue instances, input routing, notifications, audio, and Truth Board selection and feedback. |
| `game/apartment.py` | Player and Lula movement, collision footprints, proximity checks, sprite selection, and compositing. |
| `game/story.py` | Loads project-local JSON. `Prologue` advances dialogue, records collected evidence, exposes objectives and gates, and validates claims. |
| `game/interface.py` | Renders menus, HUD, dialogue, pause, journal, and Truth Board. Owns layout, UI font choices, and a bounded rendered-text cache. |
| `game/fonts.py` | Loads bundled font files by path, probes rendering, and caches font objects by filename and size. Missing or corrupt files use Pygame's built-in default. |
| `game/art.py` | Generates apartment surfaces, furniture, lighting, rain, and sprite fallbacks. Loads replaceable PNG sheets. |
| `data/apartment.json` | Logical floor rectangle, player spawn, furniture kinds and collision rectangles, interaction points and markers, and Lula's waypoint loop. |
| `data/prologue.json` | Dialogue as speaker/text pairs, evidence as ID-keyed label/description pairs, and claim definitions with expected evidence ID, verdict, and reason. |
| `images/`, `sounds/`, `fonts/`, `music/` | Runtime assets and license notices. The music directory is reserved and currently empty. |
| `tools/build_assets.py` | Generates the Phase 1 sprite PNGs, icon, and two WAV files. |
| `tests/test_vertical_slice.py` | Five `unittest` cases using SDL dummy video/audio by default. Covers prologue, Truth Board, movement, collision, Lula, exit, and both font regressions. |
| `requirements.txt`, `.venv/`, `.gitignore` | Pinned direct dependencies, local environment, and generated-file exclusions. |

## States and data flow

1. Pygame Zero sets up the window and forwards its normal callbacks to `Game`. The session loads the map and story JSON and builds the reusable apartment and UI resources once.
2. `MENU` offers New Game and Exit. New Game resets the room and board state, constructs `Prologue`, and enters `APARTMENT` with the arrival dialogue. Exit posts a Pygame quit event.
3. In `APARTMENT`, input updates movement with normalized vectors and a bounded time step. Axis-wise checks test the player's foot rectangle against the floor and furniture boxes. Lula follows authored waypoints with waits. E selects the closest interactable within range. During dialogue, Enter advances lines and movement is suspended.
4. Finishing an evidence-bearing dialogue adds its evidence ID once and updates the objective. When the laptop, portrait, and Saizo text are collected, the second phone conversation becomes available. Finishing it completes the prologue and unlocks the board. The journal and board read the same in-memory evidence collection.
5. `JOURNAL`, `BOARD`, and `PAUSE` are modal views over the apartment. They suspend movement and return to `APARTMENT` when closed. Dialogue is internal story state within `APARTMENT`. On the board, the session converts the current evidence selection to an ID and sends it, the claim index, and the verdict to `Prologue.verify`. A correct evidence/verdict pair records the claim as checked.
6. The renderer draws the apartment and UI as separate layers. See the graphics pipeline below.

## Graphics pipeline

1. At apartment initialization, `game/art.py` produces the background shell, furniture layers, and light map as reusable surfaces. It loads the character sheets through `load_sheet`, applies `convert_alpha()`, and slices each sheet into fixed-size cells. For a missing PNG, the same cell grid is generated from the procedural character art.
2. Each world frame draws the shell and rain clipped to the window, then restores the window trim. Furniture and character layers are sorted by floor depth. A furniture layer uses the bottom of its footprint, and characters use their rounded world-anchor y-coordinate. The renderer blends the light map additively within the room and then draws interaction markers.
3. World art is composed at **640 × 360** and scaled with unfiltered `pygame.transform.scale` to **1280 × 720**. Each logical pixel maps to a 2 × 2 display block. The main menu instead uses a prepared crop of the apartment, resized for its backdrop, with its own animated rain. HUD, menus, text, and modal overlays are drawn directly at window resolution. Font and rendered-text caches are independent of world art.
4. Movement, proximity, collision, facing, and walk time are independent of sprite pixels. Rs has a fixed logical foot rectangle. Lula follows a non-solid waypoint route. Gameplay supplies a world position and animation state, and the renderer subtracts the sprite's fixed anchor offset from its frame origin. Replacing either PNG with the same grid, alpha, and anchor preserves gameplay. See [ASSET_MANIFEST.md](ASSET_MANIFEST.md) for exact dimensions, timing, and collision coordinates.

The apartment uses hand-placed procedural artwork and a static light map. It has no general tile-map editor pipeline, dynamic actor shadows, or extended character animation sets. The menu crop has a different scaling ratio from the in-game 2× view.

## Dependencies and extension boundaries

- Python 3.13.9, Pygame Zero 1.2.1, Pygame 2.6.1, and SDL 2.28.4 were verified on Windows. Pygame Zero brings in NumPy transitively. The gameplay code uses no network services or LLM inference.
- Pygame Zero owns the event loop and game callbacks. Pygame provides surfaces, drawing, vectors, collision, font rendering, and low-level utilities inside that loop. Keep the current entry point when extending the game.
- Resolve assets relative to the project. Use the bundled fonts through `game/fonts.py`. Preserve the missing/corrupt-file fallback and keep font lookups independent of Windows font enumeration.
- Chapter routing, cross-chapter state, and save persistence have yet to be implemented. The current `Prologue` model and session are in-memory. Design additions around actual chapter requirements while keeping the verified prologue playable.
