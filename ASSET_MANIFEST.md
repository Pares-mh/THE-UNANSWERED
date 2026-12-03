# ASSET MANIFEST

This manifest describes the Phase 8 runtime and its external asset contracts. [Art direction](ART_DIRECTION.md) · [Production checklist](ASSET_PRODUCTION_CHECKLIST.md)

**Approved** marks owner-supplied artwork. **Production** marks the new project-generated PNGs and audio used in the release build. **Drop-in** describes exact external paths. Procedural runtime visuals remain the fallback. The original rain, message and sunlight cues are carried forward.

## Character sheet contract

Paths are relative to the project root. In both grids, columns left to right are **idle, walk A, walk B**.

| Character | Exact PNG path | Frame · sheet | Rows top to bottom · total | Anchor from frame top left | Current use and status |
| --- | --- | --- | --- | --- | --- |
| Rs | `images/rs.png` | 24 × 33 · 72 × 132 | Down, left, right, up · 12 | (12, 30) | Approved Phase 8B batch 1. Four-direction idle and walk. Reused for the original Rs and reset scenes. |
| Lula | `images/lula.png` | 28 × 18 · 84 × 36 | Left, right · 6 | (14, 15) | Approved Phase 8B batch 1. Standing idle and walk on authored routes. |
| Echo | `images/echo.png` | 28 × 18 · 84 × 36 | Left, right · 6 | (14, 15) | Approved Phase 8B batch 2. The night apartment uses the left standing idle and the existing opacity transition. |
| Saizo | `images/npc_saizo.png` | 24 × 33 · 72 × 132 | Down, left, right, up · 12 | (12, 30) | Approved Phase 8B batch 2. Down idle in rooms and left idle in the procedural Memories illustration. |
| Dr. Voss | `images/npc_dr_voss.png` | 24 × 33 · 72 × 132 | Down, left, right, up · 12 | (12, 30) | Production. Broad charcoal suit, gray hair and glasses. Down idle in the lab. |
| Mira | `images/npc_mira.png` | 24 × 33 · 72 × 132 | Down, left, right, up · 12 | (12, 30) | Production. Teal tailored jacket, badge and tied hair. Down idle in the lab and courtyard. |

- `saizo`, `dr_voss`, and `mira` are the only registered humanoid NPC sprite IDs. Other speakers use dialogue, stills, or existing art. A future world NPC would use `images/npc_<id>.png` and the humanoid grid once its ID and art fallback are registered and placed in a room.
- Deliver 8-bit-per-channel **RGBA PNG**, with alpha 0 outside the silhouette. Partial alpha is supported. Use untrimmed cells with zero gutters, margins, and extrusion. Align feet or paws at the stated anchor across all directions. The scene scales 640 × 360 to 1280 × 720 at **2× unfiltered**. Most prop and actor depth follows the ground-contact Y coordinate.
- The game selects idle at rest and alternates walk A/B using `int(walk_time * 7) % 2`, about 143 ms per frame. Talking, petting, feeding, and cinematics use existing frames or scene effects. Dedicated emote, idle-loop, and other animation clips need a renderer extension.
- The loader validates the PNG signature, decoded dimensions and alpha channel before slicing each sheet. Missing, malformed, incorrectly sized or opaque sheets use procedural sprites. Decoded surfaces and failed lookups are cached. Restart after replacing an asset.
- Only Rs collides. At world anchor `(x, y)`, his feet use `(round(x)−6, round(y)−5, 12, 6)`. The entire rectangle must fit within the room floor and avoid each solid footprint. Lula, Echo, and NPCs are non-solid. `E` uses the nearest eligible authored anchor within 34 logical pixels. Sprite alpha has no effect on collision, interaction range, or route finding.

## Cinematic title backdrop

`images/menu_cinematic.png` is a 1280 × 720 RGB illustration of a rain-soaked research building. It was generated with ImageGen from an original prompt and adjusted for the title overlay. The earlier logical-resolution menu backdrop remains available when the cinematic image is absent. Live logos, menu options, and rain are drawn by the game.

## Environment artwork and loading

All playable areas support a `<area>_detailed_backdrop.png` at 640 × 360 RGB. The base room filenames follow the table below. Morning return and Chapter IV apartment share the base apartment, Chapter III uses `apartment_night`, and the perfect apartment uses `sunlit_apartment`. The detailed ImageGen edits use exact room plates as input. The brief keeps existing object placement and calls for timber, woven fabric and practical lamplight in the apartment, damp stone and glass outdoors, and worn steel, cables and equipment in the labs. The renderer falls back to the original backdrop and prop layers. Detailed interiors reuse the authored furniture silhouettes for occlusion while keeping the dynamic actors, monitor states and puzzle markers separate.

`dialogue_laptop_detail.png`, `dialogue_phone_detail.png`, and `dialogue_opening_notification.png` are 640 × 360 close-ups of the illustrated bedroom. The phone comparison still uses its existing source records and hitboxes.

All 13 room shells ship as **640 × 360 opaque RGB PNGs** at logical resolution. Missing, invalid, or wrong-size backdrops get the procedural shell. The external layers carry walls, windows, floors and fixed architectural detail. Moving characters, light pulses, signs and UI are drawn live. Lab and apartment furniture have separate depth-sorted runtime layers. The courtyard shell includes its buildings, planters, shelter, and lamps.

Rectangles below are `(x, y, width, height)`. Points are logical pixels and identify existing gameplay targets.

| Environment | Walkable floor | External background support | Composition and fixed features |
| --- | --- | --- | --- |
| Apartment, morning return, night investigation, and Chapter IV apartment | (43, 104, 554, 214) | `images/apartment_backdrop.png` for base, morning return and Chapter IV. `images/apartment_night_backdrop.png` for Chapter III. | Keep exterior glass at (296, 53, 112, 43), desk, door threshold at the south center, and table phone readable. Furniture and actors sort by depth. Window rain, trim and additive lighting remain runtime layers. Chapter III adds moonlight, bowls, card and Echo effects. [Base map](data/apartment.json) · [Night objects](data/chapter_three.json) |
| University courtyard, day and night | (16, 88, 608, 240) | `images/campus_backdrop.png`, `images/campus_night_backdrop.png` | Draw building faces, paving, reflective ground, planters, shelter and lamps in the shell. Keep lab approach (320, 149) and south gate (320, 319) open. NPCs, rain and the eligible gate overlay render separately. [Day map](data/chapter_rooms.json) · [Night objects](data/chapter_four_rooms.json) |
| Research laboratory, day and night | (45, 105, 550, 223) | `images/lab_backdrop.png`, `images/lab_night_backdrop.png` | Reserve courtyard exit (319, 322), the audit terminal area (145, 161), and the night restricted exit (433, 121). Night backdrop must include the doorway in its shell. The runtime draws furniture, people, rack indicators, monitor overlays, and lighting over external shells. [Day map](data/chapter_rooms.json) · [Night objects](data/chapter_four_rooms.json) |
| Restricted corridor | (45, 105, 550, 223) | `images/restricted_backdrop.png` | Keep north Room 317 entrance (320, 116), access console (392, 143) and south return (319, 322). The shell carries the door and conduit treatment. Racks and worktops draw separately. [Map](data/chapter_four_rooms.json) |
| Room 317 | (45, 105, 550, 223) | `images/room317_backdrop.png` | Keep diagnostic terminal (167, 165), circuit (506, 227), south exit (319, 322) and rack silhouettes readable during the blackout. The shell carries wall screens and conduits. Monitor effects, furniture and blackout fade are runtime layers. [Map](data/chapter_four_rooms.json) |
| Corrupted university and Room 317 recurrence | Courtyard (16, 88, 608, 240). Lab and Room 317 (45, 105, 550, 223). | `images/campus_glitch_backdrop.png`, `images/lab_glitch_backdrop.png`, `images/loop317_backdrop.png` | Match the original rooms and preserve inherited collision. Omit the courtyard directory. Leave the clock overlay at (249, 109, 59, 19) and the subtle glitch sample at (85, 75, 184, 6) clear of critical baked details. Keep the rack speaker visible near the (383, 179) interaction and lab entry (320, 149). [Maps](data/revelation_rooms.json) |
| VERITAS control room | (45, 105, 550, 223) | `images/control_backdrop.png` | Keep the recording wall framed around the 112 × 34 feed at (264, 56). Keep the approaches to (320, 171) and (472, 223) open. Rack, terminal and table are foreground props. [Map](data/revelation_rooms.json) |
| Perfect apartment | (43, 104, 554, 214) | `images/sunlit_apartment_backdrop.png` | Same apartment layout, with clear golden sunlight and no baked actor art. Preserve console (193, 151), phone (239, 244), Saizo (406, 157), and Echo (363, 237). Furniture and actors draw before additive sunlight. [Objects](data/chapter_seven.json) |

### Solid footprint reference

Unlisted visual accents and cinematic stills have no collision. Each tuple is a solid rectangle. Night and corrupted variants inherit their base footprint sets.

| Base map | Solid footprints |
| --- | --- |
| Apartment | Desk (107,104,172,34), shelf (355,104,49,33), bed (458,114,111,98), sofa (61,166,48,91), table (158,203,84,37), nightstand (550,227,31,27), plant (63,120,22,21). |
| Courtyard | Buildings (16,88,176,50), (211,88,218,49), (455,88,169,55). Planters (102,196,120,48), (415,183,129,52). Shelter (54,267,117,18). Lamps (233,146,6,6), (395,146,6,6), (255,279,6,6), (383,279,6,6). |
| Lab | Terminal (89,114,112,38), bench (254,114,128,39), racks (471,104,32,73), (517,104,32,73), (563,104,32,73), workstation (90,225,129,40), chairs (145,270,20,18), (479,282,20,18), briefing table (402,239,142,39). |
| Restricted corridor | Racks (75,104,32,74), (123,104,32,74), (488,104,32,74), (536,104,32,74), bench (78,237,138,36), workstation (448,231,122,39). |
| Room 317 | Terminal (107,117,123,38), racks (440,106,32,75), (491,106,32,75), (542,106,32,75), bench (449,240,125,37), workstation (87,235,124,38), chair (144,277,20,18). |
| Control room | Racks (73,105,32,75), (124,105,32,75), (488,105,32,75), (539,105,32,75), terminal (249,116,143,41), briefing table (405,236,143,38). |

## Endings, dialogue, and interface assets

**Seven cinematic backgrounds for four endings.** Each uses a **640 × 360 opaque PNG**, displayed unfiltered at **1280 × 720**. These are complete stills, including any actors and environmental accents. A replacement bypasses the corresponding procedural still, including the built-in phone glow in the notification still. The runtime still draws labels, subtitles, UI, fades and the farewell dissolve. Keep story-critical details above logical y=220 and the top 31 px clear for the scene header. Keep the composition legible under the ending overlay at display rectangle (151, 92, 978, 536). Keep files text-free apart from approved diegetic graphics.

| Ending | Current drop-in PNGs in sequence |
| --- | --- |
| The Truth | `images/finale_ideal.png` → `images/finale_original.png` |
| The Beautiful Lie | `images/finale_ideal.png` → `images/finale_loop.png` |
| The Cost of Ambition | `images/finale_recognition.png` → `images/finale_verification.png` |
| The Unanswered | `images/finale_verification.png` → `images/finale_reset.png` → `images/finale_notification.png` |

- **Memories.** `images/memory_rs.png`, `images/memory_lula.png`, `images/memory_echo.png`, and `images/memory_saizo.png` are **332 × 192 opaque PNGs**. Each is displayed at **498 × 288** at display (188, 241). This viewer uses 1.5× scaling. Captions are rendered separately. Use fictional illustrations and preserve the distinction between archived memories and live scenes.
- **Dialogue.** Normal dialogue uses display panel (83, 471, 1114, 172). Optional **96 × 96 RGBA** portraits use `portrait_rs.png`, `portrait_original_rs.png`, `portrait_saizo.png`, `portrait_dr_voss.png`, `portrait_mira.png`, `portrait_lula.png` and `portrait_echo.png` under `images/`. A displayed portrait reserves 117 px on the left. Speakers without a valid mapped portrait retain the full-width text layout. Optional **640 × 360 RGB** cut-ins are `dialogue_echo_window.png` and `dialogue_veritas_offer.png`. The **112 × 34** `original_rs_recording.png` preserves optional alpha. Echo's desk photograph remains part of the desk prop.
- **Chapter cinematics.** Optional **640 × 360 RGB** stills use `images/cinematic_chapter_i.png` through `images/cinematic_chapter_vii.png` with lowercase Roman numerals. The live title overlay remains readable with a veil. The corresponding procedural transitions remain fallbacks.
- **Main menu and logo.** `images/menu_background.png` is **640 × 360 RGB**. Optional `images/logo_unanswered.png` and `images/logo_answered.png` are **320 × 90 RGBA**, displayed at 2× at display (66, 174). The menu retains procedural rain, controls and text fallback for either missing wordmark. The fallback backdrop uses the apartment crop and dark gradient.
- **Window icon.** `images/icon.png` is a **32 × 32 RGBA** PNG validated before Pygame Zero loads it. An unreadable or invalid-size image leaves Pygame Zero's default icon active. `images/windows.ico` wraps the same image for the executable.
- **Opening notification.** `images/dialogue_opening_notification.png` is a **640 × 360 RGB** crop of the phone scene. It appears when the player reads the unknown sender's message.
- **Puzzles and HUD.** Current panels, controls, markers, evidence cards and circuit graphics are procedural at display resolution, with no external UI atlas. The Chapter II photo comparison uses two **224 × 100** rendered views shown at **448 × 200**, with fixed inspection regions. Phase 8 deliverable sizes and layout constraints are in [Art direction](ART_DIRECTION.md#puzzle-art-and-state-design).

## Audio and provenance

| Runtime audio path | Inspected file | Current use |
| --- | --- | --- |
| `sounds/rain.wav` | 5.0 s, 110,250 frames | Infinite rain ambience. One channel starts with the game and scene changes adjust gain or mute it. |
| `sounds/message.wav` | 0.5 s, 11,025 frames | One-shot message and correction cue. |
| `sounds/sunlight.wav` | 8.0 s, 176,400 frames | Infinite ambient tone in the perfect apartment and some ending beats. Stops or restarts when switching scene audio. |

- All cues and score stems are original synthesis in **22,050 Hz, mono, 16-bit PCM WAV**. The runtime tries `.wav`, `.ogg`, `.oga` in `sounds/` and `.ogg`, `.oga`, `.wav` in `music/`. Use Vorbis for Ogg containers. Music is decoded to mixer sounds with a bounded cache so two tracks can overlap.
- Optional effects are `sounds/footstep.wav`, `sounds/door.wav`, `sounds/interface.wav`, `sounds/puzzle_success.wav`, and `sounds/puzzle_error.wav`, or their Vorbis equivalents. They trigger on actual movement distance, successful area transitions, menu activation, and puzzle feedback. Missing and unreadable files are silent.
- Nine original 24-second scores layer soft keys, echo and shifting chords. Tracks cover the menu, apartment, campus, lab, Room 317, corrupted campus, control room, sunlit apartment and credits. Related rooms and ending scenes can share motifs. Music and ambience use **0.65-second linear ramps**. Rain sits lower in the mix to give the score room.
- **Audio** in the title and pause menus exposes independent **Master**, **Music**, and **Sound effects** controls. The effects bus includes ambience. Values default to 100% and persist to `<slot>.audio.json` beside the save. A missing audio device leaves controls and the game usable. The preview writes only `.dev/asset-preview.audio.json` when its sliders change. Listening QA remains pending.
- The owner supplied and approved the Rs, Lula, Echo, and Saizo PNGs for game integration on 2026-11-30. The installed files match the supplied bytes. The icon, procedural fallbacks, and three WAVs are project-generated. [The asset builder](tools/build_assets.py) overwrites `rs.png`, `lula.png`, `icon.png`, and **all three WAV files** when regenerating placeholders.
- The new art and audio are original assets produced for Md Pares Mahmud's project. They use the project's procedural drawing/synthesis and already approved sprites. No outside stock graphics or music were added. Rebuild new assets with `python -m tools.produce_art` and `python -m tools.produce_audio`. The new art generator leaves all four owner-supplied PNG bytes intact.
- Bundled fonts are Libre Caslon Text by Impallari Type, Barlow Regular and SemiBold by The Barlow Project Authors, and IBM Plex Mono by IBM Corp. Preserve the SIL OFL 1.1 notices and record every new asset's creator, source, license, attribution and redistribution terms. [Libre Caslon Text license](fonts/OFL-LibreCaslonText.txt) · [Barlow license](fonts/OFL-Barlow.txt) · [IBM Plex Mono license](fonts/OFL-IBMPlexMono.txt)
