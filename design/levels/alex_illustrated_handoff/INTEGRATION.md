# Alex illustrated handoff — December 3, 2026

Source: `AlexImages.zip` (author-approved higher-detail Alex designs) and the handoff "Alex Conant — approved art
handoff for Claude". Art approval covered the source boards; every crop, scale, anchor and runtime mapping below was
checked during this integration.

## What was supplied

- 39 PNGs: 35 unique boards plus four byte-identical UUID copies (aliases recorded in the manifest; the archive is kept
  unchanged as `art/source/alex_illustrated_2026-12-03/AlexImages.zip`). The zip's central directory spells U+2019 as
  `#U2019`; the real filenames are recorded beside snake_case copies.
- 33 animation boards (217 source poses after review) and two 12-panel portrait boards.
- Three hospital boards are RGBA. Their stored alpha is the matte, but the bodies sit at alpha ~240 inside a faint haze
  (alpha 1–40); the derived copies remap that alpha. "Evan Helps Alex Walk in the Hospital" also hides a glowing backdrop
  under alpha 0.

## Work done in this integration

- **Sources**: imported byte-for-byte with SHA-256, dimensions, outfit, action and `design_approved` status in
  `art/requests/alex_illustrated.json` (the master manifest: every source rectangle, scale calibration, anchor family and
  runtime mapping).
- **Extraction** (`python tools/build_alex_illustrated.py`): soft magenta key with backing unmix (no pink fringe; spray mist
  keeps soft alpha), RGBA haze remap for the hospital boards, speck removal; spell tendrils, teeth and red eyes, mist and
  detached hands stay in their frames. Full-resolution transparent crops: `art/sheets/alex_illustrated/full/`.
  Numbered previews on light and dark ground: `contact_hoodie.png`, `contact_tank_top.png`, `contact_hospital.png`.
- **Scale**: one body scale per board, from a standing reference where the board has one. Boards without a standing pose
  use a documented factor: skate push/ride and the look-back from the upright stance on the board (0.971 × standing,
  measured on the carry board), runs 0.90 × standing (legacy Alex and upgraded Evan), hospital walk 0.95 × the hunched
  stand, ladder 1.08 (raised fists), and visual head-size matches for ollie, hurt/kneel and the seated boards. The pair
  board is scaled so Evan stands 68 logical px. Every value and reason is in `frames.json`.
- **Anchors**: hips for standing locomotion, planted feet for actions, the board for skate frames, body centre of mass for
  the back-view ladder, one shared hip/feet anchor for the paired hospital frames. Dumpster hand/peek frames are offset
  so the hands sit on the folded lid; the hospital lying poses keep the legacy 15 px bed lift.
- **Density**: every Alex runtime atlas uses Evan's convention — 448 px cells, `res: 4`, the same 112 logical cell and
  feet at (56,108). World size, collision and movement values are unchanged.

## Runtime atlases

| Atlas | Meta key | Frames | Use |
| --- | --- | ---: | --- |
| `alex_atlas.png` | `alex` | 69 | Default hoodie hero: idle 7, walk 8, run 8, jump 4 + land 2, push 6, ride 6, ollie 6 (ollie3 = ollie2 apex hold), cast 6, talk + 4 gestures, interact, hurt + 3, kneel, carry walk 4 + idle 2 |
| `alex_scenes_atlas.png` | `alex_scenes` | 36 | Level 4 story actions, merged into the hero sheet when an Alex level starts: window climb, ladder (+ alternate), eight-pose dumpster mishap, look-back, board set-down / pick-up |
| `alex_tank_top_atlas.png` | `alex_tank_top` | 89 | Tank-top outfit: idle 7, walk 8, run 8, jump/land, push/ride/ollie, cast, hurt, six talk gestures; capacitor inspection, aerosol, Sword bodyspray, dressing |
| `alex_hospital_atlas.png` | `alex_hospital_illustrated` | 16 | Replaces the hospital cast actor `alex_hospital`: sleep, curl, sit, stand, rise, walk 8; loot 4 carried over |
| `alex_study_atlas.png` | `alex_study_illustrated` | 17 | Replaces the Level 5 cast actor `alex_study`: snicker, vial inspect / drink / after (study chair drawn behind); seat/slump/floor carried over |
| `evan_alex_hospital_atlas.png` | `evan_alex_hospital` | 7 | Paired hospital hero sprite: idle + six-pose support walk (one composite actor) |

Portraits: `art/requests/alex_portraits.json` → 12 hoodie portraits under the existing ids (expressions matched by face;
`hurt` stays explicit-only) and 12 `tank_top_*` outfit variants, packed by `tools/build_portrait_atlas.py`.

Legacy keys `push6`, `ride6` (Alex) and `walk6`, `walk7` (pair) no longer exist: the sources have six poses and the engine
now reads frame counts from the atlas. Every other legacy key resolves.

## Engine and content changes

- `engine/prototype/index.code.html`: res-aware hero cell constants; lazily loaded outfit / scene / NPC sheets
  (`LAZY_SHEETS`); level `player.appearance` (outfit and board-carry rules); frame counts from the atlas; Alex script poses
  take priority over board/air states; `hold_last` / `no_mirror` for scene actions; casting uses Alex's cast frames;
  one held gesture per dialogue line; board set-down / pick-up transition (visual only); companion Alex uses the hero
  frames; outfit portraits. Format notes: `design/rules/content-format.md`.
- Level 4 (`tools/layout_level4.py`, `tools/layout_alex_bedroom.py` → level JSON): tank top until the hoodie; seated
  capacitor diagnosis on the desk chair; Sword bodyspray gag during Darcy's interruption; dressing beat (new flag
  `l4_hoodie_taken` empties the chair when he picks the hoodie up; `l4_hoodie_collected` switches the outfit when the
  dressing ends); board under the arm until it goes down; window climb; ladder descent; the eight-pose dumpster mishap; the
  quiet look-back on the board (no longer turns around on foot).
- Level 5: Alex snickers during the admin speech and inspects, drinks and lowers his vial with the group
  (level JSON, `l5_group_admin` dialogue and `tools/layout_level5.py`; that generator is behind the level JSON in other
  rooms, so the JSON was edited directly).
- Hospital: subject-room Alex and the corridor/stairwell pair use the new art through the same anim names.
- `tools/build_evan_master.py` no longer packs `evan_alex_hospital` (superseded pair).
- `tools/render_room.py` port: reads `evan_attacks` from atlas_meta (the parser failed on the current engine before this
  change), lazy sheets, appearance outfits and the companion mapping.
- Tests updated where they encoded the old art: chair state flag, Darcy/Alex height check at density 4, six-pose pair walk,
  dressing as a script, and the look-back staging.

## Verification

- `python tools/validate.py` — OK (existing warnings only). `python tools/build_registry.py` — run.
- `python tools/build_prototype.py`, then `python tests/regression/harness.py run`: 94 baseline values, 0 unexpected
  differences, no page errors. The run reports the same three failures as an untouched checkout (Haven recipe/grade rooms,
  two rooms without a lighting pass, fog drift speed); none involve this package. Level 4 scene pass 70/70, Level 4
  bedroom 17/17, hospital escape 40/40, Level 5 88/88, cinematics/portraits 63/63, render scale 20/20.
- Builder checks: source hashes and dimensions, rectangles inside the boards, every animation frame present, no duplicate
  names, every sprite inside its cell.
- In-game captures (`python tools/preview_alex_illustrated.py`, render scale 2): `art/sheets/alex_illustrated/review/`.
  Room renders (`tools/render_room.py`): `review/room_*.png`.

## Gaps and visual defects

- No skateboard is drawn in the window-climb, ladder and dumpster boards, so the carried board is not visible during those
  beats (it reappears under his arm / in the alley).
- The window climb plays in front of the bedroom window; the sill is not under his hands. A fade covers the exit.
- The bedroom action boards (capacitor, aerosol, bodyspray, dressing) draw a dark tee, while the idle/walk between them is
  the tank top, so the shirt changes between actions. A tee idle/walk board, or an author decision, would remove this.
  (2026-12-17: capacitor, bodyspray and dressing redrawn in the tank top; only the unscripted aerosol board keeps the
  tee. See `design/levels/alex_tank_top_bedroom_handoff/INTEGRATION.md`.)
- The aerosol board is packed but not scripted; the bodyspray board plays the spray beat.
- Hospital: no approved looting frames (legacy pixel cells kept for `loot`); `sit`/`rise` are packed but unscripted.
- Level 5: seat/slump/floor remain the provisional legacy cells; only the vial beat is new.
- Alex still borrows run/talk/interact frames for attacks (no attack art supplied).
- The paired walk begins each loop on the feet-together pose (a short settle).
- The rooftop scene keeps the approved `rooftop_cine` seated pose; Alex walks there in the hoodie.
- The single-file build grew from 54.5 MB to 68.3 MB.

## 2026-12-04 — additional hoodie clips (`Alex_Additional_Sprites_Claude_Handoff.zip`)

Source archive kept unchanged and hash-checked (`additional_archives` in `art/requests/alex_illustrated.json`).
Frames are cut from the `frames.json` rectangles (row-major; study collapse row break at y=432), alpha-matted
(`alpha_ramp [20,230]`, `min_alpha 0.04`, `keep: main` so padding never pulls in a neighbour), and registered with the new
`cell_ref` anchor: every frame keeps its position inside its source cell relative to frame 0, so a clip never slides,
and the lowest opaque row sits on the floor. One scale per clip, matched to the illustrated idle; crouching/prone frames
are never enlarged.

| Sheet | Atlas keys | Use in game |
|---|---|---|
| hit_stagger | `stagger0-5` (alex_scenes) | Alex hero, off the board: replaces the single `hurt` frame for the 0.32 s combat hurt timer |
| party_walk | `drunk_walk0-5` | Prologue while `status: drunk`: replaces the walk cycle (6 poses per stride, 6→1 seam checked) |
| standing_turn | `turn0-5` | Script `face` change while Alex stands: right→left as drawn, mirrored for left→right; the final frame matches the idle facing (no double flip) |
| standing_instability | `instability0-5` | Script pose `instability` (whisper reaction, feet planted); no scene uses it yet |
| knockdown_recovery | `getup0-5` | Script pose `getup` (enter from a grounded state); no scene uses it yet |
| standing_pickup | `pickup0-5` | Script pose `pickup` (collectible stays a separate prop, pocketed by f5); no scene uses it yet |
| study_seated_collapse | `collapse0-5` (alex_study) | Level 5 `group_testing`: `seat`/`seat_wait` = f1, `slump` = f2-3, `floor` = f4-6, `floor_still` holds f6 |

Level 5: the art has no chair, so `gr_alex_chair` is now always drawn (its `l5_alex_down` condition was removed) and the
old chair underlay in the vial frames was dropped. After `l5_study_done` Alex holds `floor_still`. The vial_* frames are
still the earlier illustrated set (purple-tinted hoodie) — a visible colour mismatch against the new collapse frames.

Previews: `art/sheets/alex_illustrated/review/{prologue_drunk_walk,hit_stagger,standing_turn,l5_study_collapse}*`.
