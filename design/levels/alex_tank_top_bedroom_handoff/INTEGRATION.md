# Alex bedroom clothing correction: integration record (2026-12-17)

Handoff: `art/source/alex_tank_top_bedroom_2026-12-17/HANDOFF_README.md` (five approved sheets; provenance in
`PROVENANCE.json`). Task record: `design/handoffs/alex_tank_top_bedroom.handoff.json` / `.completion.json`.
Out of scope and untouched: the ladder descent and the alley transition.

## Baseline (main 39e9885)
- The handoff's reference atlas is byte-identical to `art/atlases/prototype/alex_tank_top_atlas.png` (not duplicated).
- The dark short-sleeved tee starts at row 9 col 2 (`stereo0`) and covers `stereo0-5`, `aerosol0-5`, `bodyspray0-5` and
  `dress0-3` (`dress4-5` already show the hoodie). Everything before `stereo0` is the tank top.
- Bedroom beats (`content/levels/level4_sneaking_out`, room `alex_bedroom`): `stereo_diagnose` (pose `stereo`, seated at
  the desk chair), `spray_interrupt` (pose `bodyspray`), `take_hoodie` (pose `dress`, then `l4_hoodie_collected` switches
  `player.appearance` to the hoodie). `aerosol` is packed but no script plays it.
- There is no beer, seated-dialogue or radio beat in the bedroom; the room's radio object is the Bayze stereo (variable
  capacitor tuner) on the desk. No beat was added.
- Found while recording the baseline: the tank-top sheet is lazy-loaded and the loading screen did not wait for it, so the
  default hoodie sheet could show for a moment on level start or reload.

## Processing (`tools/build_alex_illustrated.py`, manifest `art/requests/alex_illustrated.json`)
Sources stay byte-identical; every frame is cut from its 512 px source cell (8 px inset, no clipping found).

| sheet | manifest id | matte | scale (source to atlas) | anchor |
|---|---|---|---|---|
| A seated dialogue | `tank_top_bedroom_seated` | `black`: near-zero backing flooded from the border; linework never keyed | 0.6513: A6 upright seated = 49.5 logical (the approved seated stereo height) | planted feet |
| B drink and gesture | `tank_top_bedroom_drink` | `checker`: figure core = inside the dark outline, the rest unmixed against the local backing | 0.5460: standing B1/B4 = 66 logical | planted feet |
| C put on hoodie | `tank_top_bedroom_dress` | `alpha`, ramp 14-236 (body alpha was ~252, haze 1-12) | 0.5489: standing C1/C6 | planted feet |
| D Sword bodyspray | `tank_top_bedroom_bodyspray` | `checker` + mist colour, closing 4, mist alpha smoothed 1.6 px, no speck removal | 0.5438: standing D1/D6 | planted feet |
| E cross-legged interaction | `tank_top_bedroom_floor_interact` | `alpha`, ramp 14-236 | 0.4524: head matched to A (E1 = 39.7 logical) | crossed feet |
| E on the desk chair | `tank_top_bedroom_chair_interact` | same crops | same scale | crossed feet, lifted 15 logical (chair seat) |

Foot line within 1 atlas px (0.25 logical) inside every animation; dressing keeps 166 px headroom. Density 4, 448 px
cells, lossless PNG, same as the rest of the atlas. Edges were reviewed on light, dark and green grounds; the spray
reads as a soft light haze.

## Frame mapping
`alex_tank_top` (3584 x 5376, unchanged): only these 18 cells changed (pixel comparison against 39e9885); names, order,
anims, fps, hold_last, anchor and the dressing `switch` are identical.

| ids | before | now |
|---|---|---|
| `stereo0-5` | capacitor board, dark tee, legs down | sheet E 1-6, tank top, cross-legged on the desk chair |
| `bodyspray0-5` | bodyspray board, dark tee | sheet D 1-6 |
| `dress0-5` | hoodie board from a dark tee | sheet C 1-6 (C6 hood down = hand-over frame) |
| `aerosol0-5` | aerosol board, dark tee | unchanged (no approved replacement; unscripted) |

New atlas `alex_tank_top_contextual` (3584 x 1344, 18 frames) for the reusable tank-top set (Book Two):

| animation | frames | source |
|---|---|---|
| `sit` | `seat_idle` | A1 |
| `seated_look_down`, `seated_talk`, `seated_think`, `seated_face_hands`, `seated_recover` | `seat_look_down`, `seat_talk`, `seat_think`, `seat_face_hands`, `seat_recover` | A2-A6 |
| `drink` (3 fps, holds) | `drink0-3` | B1-B4 (B3 = corrected drink, tattooed foreground hand) |
| `beer_hold`, `beer_talk`, `beer_lower` | `drink0`, `beer_talk`, `beer_lowered` | B1, B5, B6 |
| `floor_interact` (2.5 fps, holds) | `floor_interact0-5` | E1-E6 on the floor |

`beer_talk` and `beer_lower` are separate poses, never part of the drink loop. A and E are different sitting styles.

## Engine and content
- `LAZY_SHEETS.alex_tank_top_contextual` merges into the tank-top sheet; the costume `alex_tank_top` lists it in
  `sheet.merge`, so it loads only when a charfx action needs it (Level 4 never does). Actions `sit` and `drink` resolve on
  the tank-top costume; the hoodie costume gains nothing.
- `AM.enterRoom` adds the hero's level outfit sheet to a separate `heroNeed` set that `blocking()` waits for (not to
  `need`, so `ENVOK` and room drawing are unchanged).
- Bedroom: the nightstand Sword can hides while Alex holds his (new presentation flag `l4_spray_in_hand`, set before
  the spray pose, cleared when the beat ends). The chair's hoodie already hides at the start of dressing. Same edits in
  `tools/layout_alex_bedroom.py`; the room was already marked edited in the ledger, which is unchanged.
- Outfit state is unchanged: tank top while `l4_hoodie_collected` is unset, one switch at the end of dressing. It is
  derived from saved flags, so dialogue completion, interruption and reload do not reset it.

## Validation
- `python tools/validate.py`: OK. `python tools/build_alex_illustrated.py --check`: OK (295 frames).
- `tests/regression/alex_tank_top_bedroom.js` (new, in the harness): 23/23. It covers the loading gate, atlas contract,
  every beat's sheet and frames, the can, reload before and after dressing, and the contextual set.
- Harness: 0 unexpected baseline differences; the five failing checks fail identically on main (Level 3 recipe, Tim
  lighting, two fire-escape landing checks, Level 6 station geometry). `./shadows test`: 9/12, same as main.
- `./shadows characters report`: same findings as main. `./shadows art review`: new heuristic warnings only for the
  intentional chair lift of `stereo0-5` and the sparse contextual atlas.
- In-engine review at 1920 x 1088: start, diagnosis, spray, Darcy interruption, dressing, after dressing.

## Memory
- `alex_tank_top_atlas.png`: 4.25 to 4.33 MB on disk; 77 MB decoded, unchanged; Level 4 only.
- `alex_tank_top_contextual_atlas.png`: 0.80 MB on disk, 19.3 MB decoded, only when used. The coverage report counts it
  as a possible Level 4 sheet (183.7 to 202.1 MB estimate); at run time the bedroom does not load it (probe check).

## Remaining gaps (author decisions)
1. Stereo hand alignment. Cross-legged on the desk chair, Alex's reaching hands land on the desk front about 10 logical px
   below the desktop, under the stereo, not on its controls. Sitting him on the chair's own depth line draws the chair over
   him. Options: (a) put the open stereo on the floor for the diagnosis (layout change in `tools/layout_alex_bedroom.py`;
   the capacitor/screw props move with it) and play `floor_interact`; or (b) request a chair-height variant of sheet E with
   the forearms at desktop height.
2. `aerosol0-5` still show the dark tee (unscripted). Drop, alias to `bodyspray`, or request a tank-top redraw.
3. Dressing hand-over: the tank-top boards draw a purple beanie and darker jeans; the default hoodie atlas has a grey
   beanie and blue jeans. Both change at the switch. The default hoodie art was left unchanged.
4. Sheets A and E are softer and lower-detail than B/C/D and the standing atlas; their scale is a head-size match.

## Not tested
- Real-browser playtest by a person (all checks are headless Chrome). Gamepad and touch input on the beats.
- Mid-beat reload: not reachable today (Level 4 saves only at its fire-escape and opening-street checkpoints). If a
  bedroom checkpoint is added later, a save taken mid-spray would keep the nightstand can hidden until the beat replays.
- The contextual set in any actual Book Two scene (none exists yet).
