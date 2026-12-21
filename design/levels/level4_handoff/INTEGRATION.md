# Level 4 Sneaking Out handoff: integration record (2026-11-29, scene + traversal pass)

Status: Darcy's room, upstairs hallway, fire escape and night alley built on the existing camera/lighting; the novel-based
scene sequence plays end to end; skate traversal is a prototype for author review. Alex's bedroom (approved first pass,
`design/levels/level4_bedroom/INTEGRATION.md`) keeps its geometry and dressing; it gained the night view, the hallway door,
Darcy's interruption and the scene triggers. Not done by design: electronics repair, skate scoring/tricks/grinds,
supernatural abilities, the Evan meeting (temporary end marker).

## Where things are
| What | Path | Edited? |
|---|---|---|
| 17 approved/candidate boards + `source_manifest.json` (SHA-256 verified, byte-identical) | `art/source/level4/` | Never |
| 3 reference-only boards (noncanonical; never imported) | `art/reference/level4_reference_only/` | Never |
| Handoff docs (README, LEVEL4_DESIGN, SCENE_AND_STATE_PLAN, ASSET_EXTRACTION, INTEGRATION_TESTS) | `design/levels/level4_handoff/` | Reference |
| Crop map (361 pieces) | `art/requests/level4_extraction.json` | Master |
| Library: `full/` crops, `world/` sprites, `library.json`, `preview_world.png` | `art/sheets/level4/` | Generated (`tools/cut_library_pieces.py`) |
| Engine atlas (264 world sprites, `im: 3`, engine `HL4`) | `art/atlases/prototype/level4_kit_atlas.png` + `level4_kit.json` | Generated |
| Darcy sheet manifest / atlas / review strip | `art/requests/darcy_sheet.json` -> `art/atlases/prototype/darcy_atlas.png` (+ `atlas_meta.json` `darcy`), `art/sheets/darcy/` | Master / generated (`tools/cut_character_sheet.py`) |
| Alex candidate assessment | `art/sheets/level4/alex_candidates/` (`report.json`, `compare.png`, `alex_l4_candidates.png`) | Generated (`tools/assess_alex_candidates.py`) |
| Rooms | `content/levels/level4_sneaking_out/level4_sneaking_out.level.json` (layout tools: `tools/layout_alex_bedroom.py` bedroom, `tools/layout_level4.py` the rest; both merge, neither rewrites the other's rooms) | Master |
| Dialogue (from the accepted draft) | `content/levels/level4_sneaking_out/dialogue/l4_*.dialogue.json` | Master (re-convert from `design/dialogues/level4_sneaking_out_dialogue.md`) |
| Darcy | `content/npcs/darcy.npc.json`, `design/characters/darcy.md` | Master |
| Tests | `tests/regression/level4.js` (bedroom, 17) + `tests/regression/level4_scene.js` (whole level + skate model, 70) | Yes |

## Art library
Generic, room-independent ids; character/story placement lives in level data. Extends the Haven residential interior
kit (Darcy shell/furniture/decor, hallway modules/props) and starts the nighttime alley kit (fire escape, dumpsters,
alley tiles, clutter, signs, skate obstacles). Scale groups keep each board's pieces consistent (walls 100, doors 82,
Alex 66). Extraction additions to the tool: `matte: none` (tiles, skyline), `knockout: cool` (day window glass keyed out,
so the room's night exterior shows through), `derive: lid_fold`, per-piece `tol`, `squash` (rugs/runners at the floor angle).
- Night windows: `dwindow_night`, `dwindow_night_open`, `dwindow_blinds_partial` are the approved frames with the
  daylight glass removed; the night view is a separate `exterior: night` layer with the `haven_night_skyline` crop.
  Daylight variants are library-only.
- Dumpster: `dumpster_closed` / `dumpster_open` / `dumpster_collapsed_crushed` / `dumpster_lid_folded` share one canvas
  and base. Story uses `dumpster_lid_folded` (derived: closed body unchanged, lid folded in; matches the manuscript's
  lid-only collapse). The generated crushed body is kept as an alternate.
- Story portrait: `conant_father_photo` (hallway_props top-left). Family photo variants, the dog photo and the tabletop
  father-and-child frame are cut library-only and tagged `lore_review` (not placed). Also `lore_review`: `wall_art_halo`,
  `book_ornate`, `photo_friends_framed`.
- Library-only (deferred mechanics): ramps, rails, destructible states, decals.
- Not cut (manifest `skipped`): scene references, palettes, labels, key-frame thumbnails, baked-glow lighting panels,
  foreground silhouettes painted over sky, `hallway_portrait_variants.png`, `hallway_composition_reference.png`,
  `darcy_night_reference.png`, the fire-escape board's duplicate father photos.
- Known art notes: `ext_wall_lamp` keeps a baked warm halo; dark-board crops may keep a 1 px dark fringe in places.

## Characters
- Darcy: 35 frames normalised from `darcy_character.png` (idle 4, talk 6, walk 8, fold 4, spray 5, dresses 8 = 2 lead-in +
  6 holding two dresses). 70 engine px standing (Alex 66), 112 px cells, feet x56 y108 like `alex_atlas`. Named
  animations in `atlas_meta.json` (`idle`, `talk`, `walk`, `fold`, `spray`, `dresses`, `dresses_talk`).
- Alex: live `alex_atlas.png` unchanged and used for everything. Candidate boards assessed frame by frame:
  | Row | Visible/labelled | Verdict |
  |---|---|---|
  | spray, phone | 6/6, 6/6 | Normalised (66 px, same anchor) into a review-only candidate atlas. Hoodie on (matches the live atlas, not the novel's T-shirt). Not wired. |
  | hoodie equip | 8/8 | Rejected: T-shirt base differs from the live atlas; garment merges with the body |
  | window exit | 8/8 | Rejected: window baked in; wardrobe changes mid-action |
  | ladder | 8/8 | Rejected: ladder baked in and overlapping; no clean pivot -> scripted descent with live poses |
  | bedroom seated / rise / open window | (cells joined) | Rejected: furniture composited into every frame; sash differs from the approved window |
  | escape storyboard | - | Reference only (order and counts wrong, different dumpster, portrait look-back) |

## Rooms (engine px; Alex 66)
| Room | Size | Camera | Lighting |
|---|---|---|---|
| `alex_bedroom` | unchanged (192, wall 100, depth 72) | fixed 3x | unchanged; window view now night |
| `upstairs_hallway` | 320, wall 100, depth 46 | fixed 3x (fits the 320 px view) | warm ambient `#6a5e58`, two Deco sconces, bar glow from the stairwell |
| `darcy_bedroom` | 192, wall 100, depth 72 (same shell) | fixed 3x | bright indoor `#b8a690` + ceiling fixture, faint cool window |
| `fire_escape` | 320, facade 205, depth 60; landing 80 up | fixed 2x | cool night ambient, wall lamp, Alex's window spill |
| `alley_residential` / `alley_service` / `opening_street` | 960 / 1280 / 960 logical px (1408 / 1877 / 1408 engine), wall 150, depth 96 | follow 2x in all three | night ambient, wall lamps; cyan magitek accent (service); street opens onto the skyline |

Hallway: Alex's door, sconces, father photo above the console, Darcy's door, stairwell portal (visual; bark only), runner.
Darcy's room: floral bed under the night window, nightstand, one bookshelf (uneven stacks), free-standing mirror, rug, chair,
plant, Haven poster and blossom print; central floor clear; door open, Alex talks from the threshold.
Fire escape: deck art, back rail (behind) and front rails (in front of the actor); structure is colliders (`landing` 146 high since 2026-12-17,
`rail_front`/`rail_left`/`rail_right` 300 high) so the only way down is the ladder beat.

## Scene sequence (flags in `content/flags.json`)
1. Stereo (E) -> diagnosis dialogue -> `l4_stereo_inspected`, goal "Open the window. Grab the bodyspray."
2. Window (E) `l4_bedroom_window_open`; bodyspray (E) -> Darcy appears in the open doorway (`l4_darcy_at_door`, spray then
   folded-arms animation) -> interruption dialogue (3 branch points; canonical route B, D) -> `l4_darcy_interrupt_complete`,
   Darcy relocates to her room.
3. Phone beat follows automatically: Evan's text (`l4_evan_message_read`) -> hallway door unlocks; goal hoodie + board.
4. Hoodie (chair) `l4_hoodie_collected`, board `l4_board_collected` (flags only: the board is innate, no items).
5. Hallway: optional father photograph (exact line, no flag, no gate), optional stairwell bark.
6. Darcy's doorway dialogue (canonical route G) -> `l4_darcy_cover_discussed`; she never explicitly agrees.
7. Window (E) -> scripted exit to the landing (`l4_bedroom_escaped`). Ladder (E) -> scripted descent, drop, lid folds
   (`l4_dumpster_collapsed`, exactly once), Alex masked inside, recovery, climb out, lines, wrapper on the ground,
   `l4_dumpster_sequence_complete`, checkpoint.
8. Alley segments: intro bark, optional phone off (`l4_phone_off`), board on (`l4_skate_started`), ride bark, quiet-stretch guilt beat
   (coast to a stop, face home with the live idle pose, "Yeah. This'll be different.", resume; `l4_guilt_scene_complete`,
   checkpoint), temporary end marker.
No damage, items, marks, powers or combat anywhere in the level.

## Engine additions (opt-in; every earlier level renders and plays identically: baseline unchanged)
`level4_kit_atlas` (im 3); NPC sheets with named animations (`NSH`, `npcSheetFrame`); NPC/prop presence conditions; prop
`elev`; room `style`, `disabled`, `colliders`, `skate`; background `rows` and `exterior: night`; effects `script`, `npc_anim`,
`objective`, `board`; hero rim mask (`hide_below`); single-frame poses; level `end` text. Rules:
`design/rules/content-format.md` ("Level 4 additions").

## Night ride and skateboard model (2026-11-29, second pass; design/rules/skateboard-movement.md)
Three segments per `design/levels/level4_sneaking_out.md` ("Nighttime ride"), replacing the single test alley
(`night_alley`). Obstacles sit at the doc's logical x anchors and lanes (rear .2 / middle .5 / front .8 of the walkable
depth); colliders are separate from art and identical at any zoom. Edge exits between segments use `keep_motion`, so the
ride carries through.
- A residential (learn): bag 280 mid (h10), pallet 480 rear (h9), box 660 mid (h12), dumpster 820 rear (h40, steer-around).
  Launch zone 0-200: B mounts; an assist mounts the board at x 190 if the player hasn't.
- B service (flow): crate 240 mid (h16), tipped can 430 front (h12), dumpster 610 rear (h44), box cluster 800 mid (h12,
  34 wide: clears at run speed and up; slower riders bypass), barrier 1000 front (h20). Ride bark at entry.
- C opening street: bin 240 rear (h20), curb 400 mid (h6), clear 520-960; guilt beat zone 560-760 (fires only when grounded),
  end marker at 930.

Engine model (skate rooms only; the on-foot game, the old board toggle and every earlier level are unchanged):
hold toward facing = push cycle (kick phase accelerates, push frames follow the cycle); release = coast (constant +
proportional drag); opposite input = brake (`ollie5` crouch pose), then turn round once slow; up/down = depth steering
whose limit grows with speed; air = momentum kept, 35% steering; board ollie has its own launch speed; exact per-step
ballistics (same arc at any frame rate); horizontal movement sub-stepped at 3 px (no tunnelling); hits: slow = stop at the
edge, medium = short stumble on the board, hard = wipe-out off the board (no HP), B remounts once grounded and recovered.

Playtest values (room `skate`, JSON px; not locked): push_accel 600, push_period .5 s, push_kick .55, max_speed 330,
coast_drag 34 + drag_k .1/s, brake 640, turn_speed 25, steer 70 + .35·v (max 150), steer_resp 10/s, air_steer .35,
air_drag .05/s, ollie_v 360, bump 90, wipe 250, stumble .3 s, wipe .7 s.

Measured (engine px; `tests/regression/level4_scene.js`, 30/60/144 fps):
| Quantity | Value |
|---|---|
| Run speed R (on foot) | 213 px/s |
| Board top speed (held push) | 315-319 px/s = 1.48-1.50 R, reached in ~1.0-1.1 s |
| Coast from top to stop | 6.4 s, ~915 px |
| Brake from top to stop | 0.49-0.53 s, ~82 px (both facings) |
| Depth steering | 70 px/s at rest, 149 px/s at speed |
| Ollie held | apex 34.0-34.1 px, airtime 0.37 s, ~117-130 px at top speed |
| Ollie tapped (60 ms) | apex 27-30 px, airtime 0.30-0.35 s |
Tuning changes from the first prototype: the board initially reused the on-foot jump (apex 77 px: dumpsters were
jumpable), so the board got its own ollie; jump height varied 68-75 px with frame rate, so skate rooms integrate exactly;
push power raised so the cap lands near 1.5 R; edge exits widened; the guilt trigger became a 200 px grounded zone (an
ollie could carry Alex over a 20 px trigger).

## Tests
`python tests/regression/harness.py run` -> OK (baseline 94 values unchanged; v4 92/92; Level 3 69/69; camera 27/27;
lighting 22/22; Level 4 bedroom 17/17; Level 4 scene 70/70). `python tools/validate.py` -> OK; `tests/validator/test_v4_rules.py` -> OK.

## Deviations and judgement calls
- Dialogue follows the accepted repo draft (`design/dialogues/level4_sneaking_out_dialogue.md`), which contains the novel
  lines on its canonical routes; the handoff allowed a single default exchange.
- Evan's text starts right after Darcy leaves (beep, then the message) instead of a separate phone interaction.
- The opening is in the live hoodie atlas (no T-shirt Alex frames exist); hoodie pickup changes the chair only.
- Look-back uses the live idle frame facing home; ladder/drop/recovery use live frames (jump/hurt/land/interact).
- Hallway is fixed 3x instead of 2x: at 320 px it fits the 3x view, matching both bedrooms.
- Sounds (bar music, crash) not added: the prototype has no audio system.

## Open for the author
Skate values and segment geometry (playtest numbers above); obstacle readability (the dark trash bag is hard to see on the pavement); camera lookahead; Evan meeting scene and dialogue; Alex special animations
(clean T-shirt spray/phone, ladder without baked rungs, full-body look-back, shoe kick); whether to wire the spray/phone
candidates; `lore_review` art; decorative portrait variants.
