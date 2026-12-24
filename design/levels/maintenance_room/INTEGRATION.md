# Maintenance room on approved art (2026-12-24)

Level `maintenance_room` (engine key `maintenance`, order 6.2), branch `feature/maintenance-room-art`. **Integrated and tested; the author's in-engine review is pending.**
Approval of the eleven sources (author, 2026-12-24) is not approval of this staging.

- Generator: `tools/layout_maintenance_room.py` (room and cinematics; `--art` rewrites the derived overlays in `art/rooms/maintenance_room/`).
- Sprites: `art/requests/maintenance_room_2026_12_24.board_atlas.json`, built with `python tools/build_board_atlas.py build <file>`.
- Sources: `art/source/maintenance_room_2026_12_24/` (byte-identical, `PROVENANCE.json`). Handoff text: [handoff/README.md](handoff/README.md). The six reference images were not registered.
- Play it: title menu → Tests → "Maintenance room (Evan)", or finish the hospital escape.

## What did not change
Dialogue text (13 files), trigger ids, labels, conditions, objectives, checkpoints, telekinesis targets and the hand-over to `emera_drone_bay`.
The old room was compared trigger by trigger with the generated one before it was replaced. One flag is new: `mr_clothes_given`, set when Rose hands over the clothes.

## Beats
| Trigger | Cinematics | Staging |
|---|---|---|
| Talk to Alex | `cine_mr_argument` | Pacing with his integrated walk, anxious and arguing poses |
| Draw 1, 2, 3 | `cine_mr_draw_1..3` | Seated strokes; the sheet and a close-up advance blank, layout, detail, complete. The third is startled by the rattle |
| (runs on) | `cine_mr_discovery` | Lash and shelf rattle, second demonstration with the grasp, palm wisp, Evan's failed reach without any effect |
| Hold and release U | `cine_mr_first_reach` | The star while U is held, then tendril, rattle, shock |
| Parts | gameplay | Reach pose, tether from hand to part, embers |
| Talk to Alex | `cine_mr_cabinet` | Palm wisp, string of shadow, the cabinet tips and lands, Evan's headache |
| Phone | `cine_mr_privacy`, `cine_mr_voicemail` | Alex covers his ears; off-hook plate and cord only while the receiver is in Evan's hand |
| Talk to Alex | `cine_mr_future` | Wisp in his palm on "now I can be something" |
| Window | `cine_mr_land`, `cine_mr_rose` | Clouds part to the coast, Rose carries, presents, beckons; the clothes change hands during a short fade |

Every beat can be skipped; the flags are the same. Reloads return to the last checkpoint, as before.

## Registration
| Item | Value |
|---|---|
| Plate | 5 plate px per engine px, uniform. Floor line at plate y 590. Follow camera at zoom 3.542 shows about two thirds of the plate |
| Window | Both strips scaled .541 and placed by their own moon on the plate's moon (1118, 266); masked to the three panes, so frame and mullions stay the plate's. Bright clouds are toned down up to 24% to sit with the plate |
| Evan's boards | The drawing board is drawn 1.10 times larger than the other two; corrected with one factor for the whole board |
| Alex | Drawn facing right; flipped horizontally when he faces left (author, 2026-12-24), so his tattoos swap arms there. He also stands and talks in the approved pose (`idle_sheet`) |
| Evan's tendril to the left | Mirrored kit frame, rooted at the drawn fingertips. Evan has no asymmetric marks |
| Cord | Beads of the approved cord laid along a hanging curve (two shapes: at the ear, returning) |
| Chair, parts, bin | Existing art: `chair_hoodie_plain`, engineering gear, bearing and coupling, `component_bin` |

## Engine changes
- Room fields `first_magick`, `hero_idle`, `hero_outfit_filter`, `hero_outfit_until` (`design/rules/content-format.md`). They replace the code-drawn star, coastline and hard-coded release script.
- Smooth composites follow a prop's fade.
- `lighting.soft_edges` (`engine/shared/lightfx.js`): removes the pale fringe that tinting leaves on soft edges and smoke. Opt-in, used only here,
  because it makes each tint slower to build; other rooms are unchanged.

## Cost
Level art decodes to about 82 MB: Evan, Alex and Rose poses 32, the existing engineering kit 31 (used for three parts), props and effects 9, plate 6, the rest 4. Alex's existing hospital sheet adds 25 (cached).
The plate has 5 px per engine px and is shown at 7.1 at default render scale, so it is enlarged about 1.4 times (2 times in the closest shot). Characters are denser than the screen needs at normal zoom.

## Remaining defects
1. **Evan has no solo hospital walk.** Walking still shows his street sprite, muted. Standing uses an approved hospital pose, so the outfit changes when he starts or stops. Needs an 8-frame walk and a neutral stand in hospital clothes.
2. **The parts bin is an 11 x 8 px sprite** and looks blocky here. Kept for now (author, 2026-12-24).
3. Alex's walk is the older hospital sheet (density 4), slightly softer than the new poses.
4. Dialogue portraits show street clothes.
5. No audio (the engine has no audio bus); the rattle, crash and hook sounds are logged cues.

## Author decisions (2026-12-24)
- Keep the existing parts bin for now.
- Left-facing Alex: flip the approved right-facing poses horizontally. No new left-facing art.
- The clothes change hands during a short fade, as staged. No handover art is needed.

## Tests
`tests/regression/maintenance_room.js` (whole scene, prop states, reload, skip, abort) and `tests/regression/hospital_escape.js` (gates in order, from the hospital to the bay).
