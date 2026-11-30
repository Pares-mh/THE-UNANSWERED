# ASSET PRODUCTION CHECKLIST

Ordered by dependency and effect on the playable campaign. [Technical contracts](ASSET_MANIFEST.md) · [Art direction](ART_DIRECTION.md)

## Phase 8B character batches

- [x] Batch 1 · Rs and Lula integrated and checked in the apartment.
- [x] Batch 2 · Echo and Saizo integrated. Native captures, developer-preview frames, and all 37 regressions verified.
- [x] Partial handover · Rechecked the approved bytes for all four sheets and reran all 37 regressions.
- [ ] Owner in-game review of Batch 2, including Echo's standing idle in the Chapter III window scene.
- [x] Dr. Voss and Mira production sheets are integrated. Developer preview exercised all 60 frames across the six characters.

## Accelerated audiovisual production

- [x] Fourteen native preview paths for the thirteen external shells and shared apartment variants, with collision and interaction data sourced from the existing maps.
- [x] Both wordmarks, menu art, PNG and ICO icons, seven portraits, three dialogue illustrations, the recording, seven chapter stills, seven ending stills, and four Memories stills.
- [x] Nine original score loops and five original effects. Rain, message and sunlight remain in use. Mixer decoding, silent fallback, and settings are covered automatically.
- [ ] Owner listening pass across quiet scenes, crossfades and puzzle feedback.
- [ ] Owner full campaign visual pass. Optional redesigned photo art, bespoke full-frame story illustration, and additional animation clips remain future work.

| Priority | Produce | Acceptance checkpoint |
| --- | --- | --- |
| P0 · Establish the look | One exact-grid Rs, Lula and Echo sheet set. One layered apartment study with day/night lighting. One night courtyard drop-in sample to check outdoor sight lines. | Feet and paws align across frames. Desk, phone, door, actors, signposts and routes read in a 1280 × 720 capture. The night shell uses the actual map. |
| P1 · Core character and room coverage | Finish Rs, Lula, Echo, Saizo, Dr. Voss and Mira sheets. Produce the apartment variants, courtyard and lab variants, restricted corridor, Room 317, three recurrence rooms, control room and perfect apartment. | Supply the approved layer groups, exact sheet dimensions and complete room shells. Validate each drop-in shell against the collision and interaction overlays. Match all solid footprints, object anchors and light clearances. |
| P1 · Readable investigation UI | Plan the menu backdrop, both wordmarks, runtime icon, dialogue portraits, UI atlas, and the matched photo comparison pair. Produce native-resolution puzzle proofs for timeline, Truth Board, phone, photos, memory, access, circuit, diagnostics, identity and reconstruction. | Verify focus, selected, disabled, success and error contrast. Check hitboxes, subtitle placement, text fit, evidence discrepancies and both difficulty modes. |
| P2 · Story moments and replay galleries | Produce the control-room recording overlay, planned dialogue stills, seven ending backgrounds, and four fictional Memories illustrations. | Confirm consistent framing across the farewell dissolve and reset pair. Verify all current titles, timestamps, captions, skip, replay and gallery views fit over the exported images. |
| P2 · Core audio | Replace rain, message and sunlight with tested loops and cues. Produce footstep, phone, door, puzzle, verification and interface sounds plus additional room tone. | Clean loop seams, no clipping, controlled loudness, clear confirmation feedback and intentional silence. Record the source and final runtime format for each file. |
| P3 · Cinematic mix and future icon | Compose score and ending motifs, prepare scene transitions, listening test matrix and multi-size ICO deliverable for later packaging. | Confirm playback, crossfades and the independent volume buses with the developer preview, then listen in context. Inspect 16 px and 32 px icon output and retain the tested 32 × 32 PNG for the current window. |

## Integration and sign-off

1. Keep masters outside the runtime asset folders. Export a single batch at a time into a test copy and restart the [asset preview](README.md#phase-8a-asset-preview). File stems, extension and alpha must match the manifest. Use the asset builder only when intentionally regenerating the temporary files it owns.
2. Place current drop-in files at their documented paths. For planned assets, add only a presentation or audio loader and preserve existing fallbacks. Retain floor geometry, furniture footprints, interaction points, puzzle hitboxes, evidence, saves and story transitions.
3. Compare native 1280 × 720 captures before and after each batch. Check actors from all directions, floor contact, important doors, objective markers, focus outlines, collision and text contrast. Run the campaign regression suite after any asset integration change.
4. Record creator, source, usage rights and credits. Mark an asset **final** after export checks and its required visual or listening review. Track rejected, placeholder and deferred assets separately.

The production generator, asset preview and native QA capture script reproduce the shipped presentation and its checks.
