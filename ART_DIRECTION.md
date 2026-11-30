# ART DIRECTION

## Production exports

The release uses the midnight, steel, slate, amber and crimson palette across source-generated room shells, dialogue frames and menu art. Dr. Voss reads as a broader charcoal silhouette with glasses. Mira uses a teal jacket, a visible badge and tied hair. Related rooms share fixed planes and authored silhouettes, with warmer glass in the perfect apartment and crimson conduits around the restricted wing. Cinematic stills reframe existing room and actor artwork. Camera framing, typography and color carry the visual polish alongside the prior procedural furniture, photo puzzle and live effects. [Exact runtime assets](ASSET_MANIFEST.md)

THE UNANSWERED · Phase 8 production brief · 1280 × 720 at 60 FPS

Use a restrained cinematic pixel-art treatment. Read the room through its largest shapes first, then its props. Build atmosphere with selective detail, shallow lighting gradients and believable shadows. Keep puzzle evidence, doors, and interactable objects legible in both difficulty modes. The [asset manifest](ASSET_MANIFEST.md) defines the current loaders and authored collision geometry.

## Character and world treatment

- Preserve Rs's dark, untidy silhouette and side-swept hair. Use posture and the direction of his gaze for tension. Draw Lula's dark tabby coat, white chest and white lower face. Give Echo a warmer brown mixed-tabby palette and distinct face markings. Match paw anchors between the two cats. Use recognizable silhouettes for the humanoids and retain their current coat color distinctions as a starting point.
- Treat the apartment as one continuous space across night, morning, memory and the idealized version. Keep the desk, phone, photograph and south threshold recognizable. Use cool moonlight and a small pool of desk light in the earlier chapters. Give the perfect apartment broader honey-colored sunlight and quieter contrast.
- Use cold rain and layered campus silhouettes outdoors. Separate solid planters and furniture from walkable texture. Make the restricted corridor and Room 317 feel related through conduit lines, a restrained red accent and equipment with distinct silhouettes. Keep VERITAS's control room subdued, with emphasis on the recording lamp and console.
- Build the corrupted rooms from the same geometry and visual landmarks as their counterparts. Make repetition and absence carry the disturbance. Use short shifts or single clipped details. Reserve bright highlights for scene focus and preserve the legibility of markers and text.
- For ending art, preserve the visual relationship across each approved still pair. Make the two ideal apartment stills close in framing. Give the return to the original apartment physical warmth with a more limited light source. Keep the verification display austere and the reset room recognizable from the opening.

## Layer and export conventions

- Author world art on a **640 × 360** logical canvas. Deliver opaque flat shells for the current loaders, with layered source groups for structure, ground, opaque foreground props, soft shadows, light, and weather or screen effects. Export isolated sample prop or light layers as 640 × 360 RGBA proofs with origin (0, 0). The current renderers build those layers procedurally. Future imports can replace them with matching depth and placement.
- Use a stable camera angle and one logical pixel grid. Keep props on the authored footprint and ground-contact point, including when a shadow or upper silhouette extends beyond it. Export actors as RGBA sheets with padding only inside each cell. Save unscaled, untrimmed sheets using the exact filenames in the manifest.
- Check composition in a 1280 × 720 capture with current HUD, routes, dialogue and the existing font stack. Keep bright detail away from persistent text. Retain visible differences between hovered, focused, selected, success, error, and disabled states. Combine color with outlines, text, or glyph shapes.

## Interface and cinematic production specs

Phase 8A implements the room shell, menu, wordmark, portrait, and illustration hooks below. Supply artwork using the export grid. The [asset manifest](ASSET_MANIFEST.md#endings-dialogue-and-interface-assets) lists the current runtime paths and fallbacks.

| Deliverable | Production export | Current composition constraints |
| --- | --- | --- |
| Base room shells | `images/apartment_backdrop.png`, `images/apartment_night_backdrop.png`, `images/campus_backdrop.png`, `images/lab_backdrop.png`, each **640 × 360 RGB** | Drop-in. Use the existing maps and keep dynamic furniture out of the apartment and lab shells. Keep static courtyard fixtures in the courtyard shell. |
| Main menu | `images/menu_background.png`, **640 × 360 RGB**, intended for 2× to 1280 × 720 | Motif on the right. Keep the left title, menu columns and bottom credits legible. Preserve quiet detail behind display (66, 174)–(760, 404) and (73, 431)–(589, 623). Separate animated rain from the flat export. |
| Title wordmarks | `images/logo_unanswered.png`, `images/logo_answered.png`, each **320 × 90 RGBA**, intended for 2× to 640 × 180 | Match transparent bounds and baseline in both versions. Target display placement (66, 174). The unlocked title still follows the existing ending profile. |
| Dialogue portraits | `images/portrait_rs.png`, `images/portrait_original_rs.png`, `images/portrait_saizo.png`, `images/portrait_dr_voss.png`, `images/portrait_mira.png`, `images/portrait_lula.png`, and `images/portrait_echo.png`, each **96 × 96 RGBA** | One neutral head-and-shoulders or pet portrait per file, shown at native size when the speaker is mapped. Provide clear eye direction and a consistent baseline. The speaker, dialogue, and Continue prompt are live text. |
| Dialogue illustrations | `images/dialogue_echo_window.png` and `images/dialogue_veritas_offer.png`, each **640 × 360 RGB** | Full-screen stills. Keep important action within logical x=42–598 and y=32–219 so it also works with the existing bottom dialogue panel. Leave story text and effects to the renderer. Use the current 112 × 34 drop-in recording feed for the control-room speaker. |
| Chapter cinematics | `images/cinematic_chapter_i.png` through `images/cinematic_chapter_vii.png`, each **640 × 360 RGB** | The 2× image sits under the title and dark veil. Reserve display y=265–410 for live text. |
| Ending illustration sets | Seven **640 × 360 RGB** stills under the existing `images/finale_*.png` paths | Four ending sequences share the ideal and verification compositions. Current renderer adds text, fades and the final overlay. Optional unique title-card art would require its own hook. |
| Memories gallery | Four **332 × 192 RGB** stills under the existing `images/memory_*.png` paths | Check at the current 498 × 288 display size. Use illustrations of fictional memories. Keep archival text outside the artwork. |
| Window and application icons | In-game `images/icon.png`, **32 × 32 RGBA**. Future Windows `images/the_unanswered.ico` with **16, 24, 32, 48, 64, 128 and 256 px** square 32-bit entries | Make the icon legible at 16 px and use the same silhouette in PNG and ICO. Only the PNG is currently read. Reserve ICO integration for packaging. |

### Puzzle art and state design

Puzzles and menus are composed at **1280 × 720**. Use the existing gameplay rectangles as overlays on the art proofs. Runtime numbers, times, titles, evidence excerpts and focus indicators remain separate from the graphics.

| View | Current asset reference |
| --- | --- |
| Shared modal and dialogue | Modal (151, 92, 978, 536), normal dialogue (83, 471, 1114, 172), ending subtitles (83, 440, 1114, 126). Rectangles use display pixels. Common puzzle actions occupy the row at y=582 with a height of 34 px. |
| Timeline and Truth Board | Four timeline cards of **904 × 56**, and up to three board claim rows of **908 × 52**. Keep identity labels and time markers readable in selected and unselected states. |
| Phone and photo comparisons | Phone message cards **444 × 53** with separate reply columns. Planned exports `images/puzzle_room_survey.png` and `images/puzzle_room_photo.png` are **224 × 100 RGB** each, displayed at 2×. Keep plaque (11,14,46,22), display (70,13,60,30), rack (144,22,67,51), vent (13,71,53,18), and seat (86,72,46,23) within their shared logical hit regions. Preserve the three authored discrepancies and leave the other two regions consistent. |
| Memory, access, circuit and diagnostics | Memory answer chips **123 × 31**. Access answer chips **279 × 37**. Circuit tiles **74 × 74**, spaced every 84 px in a 3 × 3 grid. Diagnostic folder tiles **98 × 32**, with a **570 × 315** detail panel. Use distinct powered, unpowered and keyboard-focus graphics. Keep the connectivity rules in code. |
| Live identity, reconstruction and final decision | Identity choice **294 × 48**, reconstruction evidence panels **449 × 108** with choice rows **904 × 36**, and final-decision option **475 × 50** with case review **399 × 256**. Give all text adequate contrast and keep confirmation distinct from initial selection. |

For a shared UI skin, deliver planned `images/puzzle_ui.png` as a **512 × 512 RGBA** atlas with a coordinate key. Use untrimmed **32 × 32** cells for interaction and focus glyphs, and **96 × 96** tiles with **12 px** borders for nine-slice frames. Include a native-resolution proof for each view. Atlas application requires a UI renderer hook. The proof files do not become full-screen interactive art.

## Audio production direction

- Preserve silence around major reveals. Let room tone, rain, paper, and equipment carry atmosphere before music enters. Keep the existing message motif short and recognizable. Differentiate the softer interaction sounds from confirmation and rejection feedback.
- Record or synthesize original sounds. Deliver **48 kHz, 24-bit PCM WAV** source masters. Use the current **22,050 Hz mono 16-bit PCM WAV** contract for tested drop-ins under `sounds/`. Prepare future stereo ambient and score exports as loop-safe **Ogg Vorbis** for codec and mixer testing. Keep separate source groups for ambience, score, UI, and incidental effects.
- Mark loop start and end samples and supply tails separately where needed. Test the **0.65-second** ambience ramps and scene score crossfades on speakers and headphones. Use loop-length stereo Vorbis tracks for the two-channel music mixer. Phase 8A uses decoded loops. Streamed score and stem support remain future work.

Each source delivery includes author, creation or license source, allowed redistribution, and required credit. Personal reference photos stay outside the asset package unless the owner approves inclusion.
