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
| Alex | Own drawings for both directions (supplement below). He also stands and talks in the approved pose (`idle_sheet`) |
| Evan's tendril to the left | Mirrored kit frame, rooted at the drawn fingertips. Evan has no asymmetric marks |
| Cord | Beads of the approved cord laid along a hanging curve (two shapes: at the ear, returning) |
| Chair, parts | Existing art: `chair_hoodie_plain`, engineering gear, bearing and coupling |

## Engine changes
- Room fields `first_magick`, `hero_outfit_until` (and `hero_idle`, `hero_outfit_filter`, no longer used here) (`design/rules/content-format.md`). They replace the code-drawn star, coastline and hard-coded release script.
- Smooth composites follow a prop's fade.
- `lighting.soft_edges` (`engine/shared/lightfx.js`): removes the pale fringe that tinting leaves on soft edges and smoke. Opt-in, used only here,
  because it makes each tint slower to build; other rooms are unchanged.

## Cost
Level art decodes to about 82 MB: Evan, Alex and Rose poses 32, the existing engineering kit 31 (used for three parts), props and effects 9, plate 6, the rest 4. Alex's existing hospital sheet adds 25 (cached).
The plate has 5 px per engine px and is shown at 7.1 at default render scale, so it is enlarged about 1.4 times (2 times in the closest shot). Characters are denser than the screen needs at normal zoom.

## Supplement (2026-12-24): MR-05 to MR-08
Source `art/source/maintenance_room_supplement_2026_12_24/` (six boards, byte-identical, `PROVENANCE.json`); handoff text in
[handoff_supplement/](handoff_supplement/README.md); before and after: [review_supplement.webp](review_supplement.webp). Dialogue, flags, objectives,
checkpoints and mechanics are unchanged.

| Item | What was done |
|---|---|
| MR-05 Evan | Cast `evan_hospital_walk_cast` (neutral stand, 8 frames, density 6). Room `hero_sprite: "evan_hospital_walk"` here until `mr_clothes_given`, and in the hospital subject room. All eight frames in the board's order: contact, down, passing, up, twice. 91.6 engine px per loop against about 80 drawn, the same rate as his street walk. The neutral stand also replaces the hand-on-chest pose while he listens |
| MR-07 Alex | **Board 02 frames 1-5 and ONLY frame 6 of board 03.** Board 02 frame 6 is never drawn. Cast field `left` names the drawing shown when he faces left, so every existing `face` step works. Observe: resting and Evan's first reach. Excited: as the tendril lands. Surprised and talk: the lines after it. Anxious: when he turns away from the argument. `reach_left` is registered, but no beat has him reaching left |
| Board 03's halo | The revision has a glow painted into colour and alpha. Its body matches board 02's frame 6 within one pixel, so the cut takes only the **edge** of board 02 (`alpha_from`); every visible pixel is board 03's |
| MR-08 portraits | 24 cells, one crop size, keys as in the manifest, prefix `hospital_`. Evan's follow his costume. Alex's follow the clothes his NPC wears (`portraits.from_npc`). Both return to the street faces at the wardrobe flag |
| MR-06 tray | `mr_parts_bin`, 36 engine px wide (the old one was 15), same place. `mr_parts_bin_lip` is the front wall of the same drawing. Parts rest between the two on raised slots (`elev` on the slot prop) and come back there after a reload |

No line in this scene names an expression, so only the two neutral portraits appear; the other 22 are ready for lines that ask for them.
Memory: about +11 MB decoded (six Alex cells 5.6, Evan's nine 5.5), plus 5.5 once he has walked left.

## Remaining defects
1. **Rose's portrait shows her red street coat** while her sprite wears the lab coat. No approved replacement exists.
2. Alex's walk is the older hospital sheet (density 4), slightly softer than the new poses, and is still mirrored when he walks left.
3. Evan's walk board has 5.8 px per engine px and the room shows 7.1, so he is slightly softer walking than in the key poses.
4. Portrait cells are 112 x 132 px for everyone and are enlarged at the default render scale.
5. No audio (the engine has no audio bus); the rattle, crash and hook sounds are logged cues.

## Author decisions (2026-12-24)
- ~~Keep the existing parts bin for now.~~ Replaced the same day by the approved tray (supplement).
- ~~Left-facing Alex: flip the approved right-facing poses.~~ Replaced the same day by his own left-facing drawings (supplement).
- The clothes change hands during a short fade, as staged. No handover art is needed.

## Tests
`tests/regression/maintenance_room.js` (whole scene, prop states, reload, skip, abort) and `tests/regression/hospital_escape.js` (gates in order, from the hospital to the bay).
