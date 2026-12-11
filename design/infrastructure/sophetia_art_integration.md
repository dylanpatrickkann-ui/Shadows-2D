# Sophetia — approved art integration (2026-12-11)

Source: the author-approved December 10–11 handoff (`Sophetia_Complete_Art_Handoff.zip` + `Sophetia_Handoff_README.md`),
filed as art package `sophetia_illustrated_2026_12_10`. No gameplay data changed: no stats, cooldowns, ranges, talent
gates, grants or ability mechanics. Combat probes and the regression baselines are unchanged.

## Status (reported independently)

| Stage | Status |
|---|---|
| Source approval | Approved by the author in the handoff README (recorded in `art/source/sophetia_illustrated_2026_12_10/PROVENANCE.json`). The two reference boards are `reference_only` and filed in `art/reference/sophetia_2026_12_10/`, not promoted. The modular beam board is promoted on the handoff README's statement "previously approved modular beam package"; its own README still says "new art awaits author approval" (**please confirm**). |
| Slicing | Done for all 22 actor boards (126 frames), 11 effect boards (76 pieces), the equipment board (6) and the 12 revised portraits. The first six-portrait attempt and superseded concept boards were not delivered and are not imported. |
| Packing | `sophetia_atlas.webp` (P1, 54 frames), `sophetia_arts_atlas.webp` (ability poses, 54), `sophetia_scenes_atlas.webp` (cinematic gestures, 30), kits `sophetia_fx` (im 25), `sophetia_arts_fx` (im 26), `sophetia_items_kit` (im 27), `sophetia_beam_atlas.webp` (modular beam), portraits in `portraits_atlas.png`. All lossless WebP/PNG, never downscaled below the hero density (4 atlas px per logical px). |
| Activation | Active in the engine: Sophetia draws her sheet instead of the labelled provisional figure whenever she is in control; every P1 and P2/P3 ability key resolves to frames or a documented procedural effect (`art/requests/book_one_combat_art_inventory.md`: 0 missing for Sophetia). Portraits resolve through costume `sophetia_robes`. Scene gestures and item art are registered but no level or cinematic uses them yet. |
| Visual testing | In-engine headless probe at render scale 1: idle, walk, dash, jump, hurt, KO, talk, physical fallback, Light Bolt (cast, flight, impact), Aegis (rear/front, hit, shatter), Mirror Ward (surface, rebound), Sanctuary, Eclipse, Prism Beads, Light Lance (long, short, both facings, angled), Focused Ray, Phantasmal Double, cast poses for each Art; left-facing pass for bolt, wards, beam, dash. **Not done:** an author playtest in a browser, 2× render-scale review, light/dark room sweep beyond the test arena. |

## Pipeline

- Package: `art_package.json` generated from the handoff manifest (hashes verified, all 36 match). Handoff basenames
  repeat across `actor/` and `fx/` (`onyx_absorb.png`, `dispel.png`), so files are stored as `actor_*.png`, `fx_*.png`,
  `portraits_expressions.png`, `items_equipment.png` (bytes unchanged; the original path is in each file's notes).
- Manifest: `art/requests/sophetia_illustrated_2026_12_10.board_atlas.json` (`python tools/build_board_atlas.py build …`
  rebuilds every atlas byte-identically). Portrait crops: `art/requests/sophetia_portraits.json` → `art/sheets/sophetia/portraits/`.
- Modular beam: handoff folder filed at `art/source/sophetia_illustrated_2026_12_10/modular_beam/` (README, extraction
  script, sprites, renderer, tests; `node test_beam.mjs` passes). `python tools/build_sophetia_beam.py` packs the seven
  extracted pieces unchanged into `sophetia_beam_atlas.webp` + `sophetia_beam.json`.
- Tool changes (generic, no effect on existing art): `build_board_atlas.py` / `art_ingest.py` gain `"flatten": [r,g,b]`
  for RGBA boards with a contaminated alpha veil; `crop_portraits.py` gains an optional backdrop key-and-fill;
  `build_portrait_atlas.py` gets Sophetia's crop focus; `art_ingest.py` writes flat-cast frame keys correctly;
  `combat_art_inventory.py` reads the Sophetia atlases and lists documented procedural effects.

## Matte and crop decisions

| Board | Problem | Treatment |
|---|---|---|
| `actor/dash` | Stored alpha is a 130–180 haze veil over white | flattened over white, backdrop matte |
| `fx/eclipse` | White haze up to alpha 173 around the dark dome | flattened over white, `white_fx` unmix (dome and gold kept; a faint grey smudge remains under formation frame 0 on light floors) |
| `fx/sun_ring_bolt` | Haze up to alpha 91 | alpha ramp 70–235; soft outer glow below the haze level is lost (engine adds none) |
| `actor/jump_land`, `beam_sustain`, `protective_cast`, `illusion_cast`, `refugee_leadership`, portraits | RGB on a baked light checkerboard | backdrop matte (checker model) |
| `fx/onyx_absorb`, `fx/dispel` | RGB on white | `white_fx`; on dark scenes the gold strokes read darker/browner than on the board, so the engine draws the dispel burst additively |
| Every effect board | Art crosses nominal cells (ring spikes, bolt trails, mirror rebound beam) | custom crops: each connected part belongs to the cell holding its centre of mass, cells grow up to a quarter cell, neighbours' parts are erased; Mirror Ward rebound frames cropped by hand |
| Actor boards | Rows nearly touch (talk, jewel_ward, refugee) | nominal grid cells, `keep: main` |
| `fx/prism_beads` row 2 | Beam tiles | **not cut** (rays are drawn as vectors) |

## Scale and anchors

- Logical standing height **65 px** (feet to top of the bun): she is 5 ft 8 in against Evan 68 / Alex 66 / Rose 66
  (provisional choice, please confirm). Hero cell 112 × 112, feet at (56, 108), density 4, right-facing.
- One scale per board from its upright poses. Boards without an upright pose use the px scale of the session's 1536 ×
  1024 boards (run, hurt_ko, seal_inscribe) or a pose match (rest: seated 52 px; compassionate_aid: kneel matched to
  the interactions kneel). The jump/land board comes out 6.5 % larger than talk at the same standing height: its
  figures are drawn smaller.
- Casting-hand anchors measured from the runtime frames and recorded in `content/costumes/sophetia_robes.costume.json`
  (`sun_ring_gather`, `sun_ring_release`, `beam_emitter`, `onyx_raise`, `onyx_hand`, `spear_hands`). The book stays in
  her book-side hand in every frame checked; mirroring is the engine's (both facings verified).

## Frame mapping notes

- idle: 4 source poses play in the engine's 7 slots as 0 1 2 3 3 2 1 (`slot_alias`, no duplicated cells). run: 6 poses
  played as a 6-frame cycle (dash/lunge fallbacks use the real count). No new art is claimed. Motion quality of both is
  a playtest item.
- talk: the six poses are selectable gestures, one per dialogue line (`talk_mode: gesture`), not a cycle.
- Light Bolt follows the attack phases (prepare, gather in the wind-up; release on the shot; follow-through, recover).
  Physical fallback: windup, shove (hits 1 and 3) or swat (hit 2), recover.
- Hurt 1–2 → `hurt0/1`; brace and collapse → `ko0..2` (scripted `collapsed` pose; there is no gameplay KO animation
  state); recovery → `ko_recover0`.
- Ability poses play by cast phase (wind-up, active, recovery) instead of a fixed 12 fps. **ring_cast** (Light Lance)
  has no board of its own: it plays beam_sustain prepare, extend, sustain, recover (alias slots). `protective_cast`
  (near-identical to beam_sustain) is registered but bound to no ability. Please confirm or reassign.
- Cinematic gestures (book ritual, interactions, rest, refugee leadership, compassionate aid) are in `sophetia_scenes`
  and the costume's semantic actions (talk, gesture, inspect, examine_object, kneel, pick_up, use_item, sit, support_ally,
  recoil, collapse, cast). `aid_help_rise` (clasped hands) is not bound to anything, per the handoff note.

## Effects (engine/shared/sophetia_vfx.js; rendering only)

- Sun ring glow at the casting hand during Light Bolt; Light Bolt flight and impact sprites.
- Onyx: absorb glow during the Eclipse cast; Stolen Light = the same glow held at the onyx hand with a slow, non-flashing
  pulse. The onyx effect is never Alex's living shadow (no teeth or eyes). `fx_onyx_ward` is registered, unbound.
- Prism Beads: bead sprites and optional placement burst; rays are vector strokes between the gameplay bead anchors
  (warm-gold outer, ivory core, faint prismatic accent); no ray atlas.
- Light Lance / Focused Ray: modular beam (emitter at the measured hand, tiled body, tip or hit cap). Length and angle
  come from the gameplay beam endpoints; the hit cap shows only where the gameplay scan stopped on a solid. Scale 0.115
  logical px per source px (body about 16 px thick) is a presentation choice.
- Aegis: shell formation then stable, rear layer behind her and front layer in front; impact flash on each absorbed hit;
  shatter when broken. Mirror Ward: surface in front, impact + rebound frames on each reflection; the reflected
  projectile keeps its sprite with an ivory-gold trail. Sanctuary: rune seal projected to the floor at the field radius,
  faint pillar while active, dissolve at the end. Eclipse: dome projected to the floor at the field radius.
- Dispel burst on the target; unravelled vulnerability mark loops over the target. Phantasmal Double: her own current
  frame, translucent and cool-shifted.
- Accessibility (presentation only): `?vfx_reduced_flash=1` / `s2d_vfx_reduced_flash` softens impacts and drops bursts
  and the prismatic shimmer; `?vfx_reduced_motion=1` / `s2d_vfx_reduced_motion` stops beam scrolling, spin and pulses.

## Memory and loading

| Asset | Download | Decoded |
|---|---|---|
| sophetia_atlas (P1) | 2.5 MB | 43 MB |
| sophetia_arts (merged into the hero sheet) | 3.2 MB | 43 MB |
| sophetia_scenes (first scripted pose only) | 1.5 MB | 24 MB |
| sophetia_fx / sophetia_arts_fx kits | 0.3 + 3.9 MB | 3 + 32 MB |
| sophetia_beam | 0.5 MB | 3 MB |
| portraits atlas (shared, all characters) | +0.4 MB | +0.7 MB |

Nothing loads at boot except the portrait cells (boot decoded 557.2 → 557.9 MB). Hero sheets load as `cached` when she
is in control; effect kits as `level` prefetch (never blocking). With her in control: about 125 MB decoded, up to about
210 MB with left-facing mirror copies and scene gestures. Combat today happens only in test levels (`aitest`,
`test_utilities`); no Book One level has her playable yet, so per-level cost applies when she joins.

## Tests run

- `python tools/validate.py` OK; `tools/build_registry.py`; `./shadows characters report`; `tools/combat_art_inventory.py`.
- `python tests/regression/harness.py run`: 0 unexpected differences; the two failures (Haven recipe grade, tim_apartment
  lighting pass) fail identically on unmodified main.
- `./shadows test`: 9/12, identical to main (editor ledger, cinematic director patches, campaign register fail there too).
- `./shadows art review`: Sophetia adds three expected warnings (idle hold, sparse sophetia_fx atlas, rectangular open
  book); the one error (level5_fx) predates this work.

## Open items for the author

1. Palette drift (visual debt, not regraded): P1 locomotion boards are softer plum/brown; ability and scene boards are
   saturated crimson; `jewel_ward` is tan. A non-destructive per-board colour match is possible on request.
2. Confirm logical height 65, the modular-beam approval, ring_cast → beam_sustain, and the unbound `protective_cast`,
   `fx_onyx_ward`, `aid_help_rise` and item art.
3. Eclipse frame labels: six cells for five named states (formation 0–1, expansion 2, active 3, contraction 4,
   dissipate 5 as integrated).
4. Motion review of the 4-pose idle and 6-pose run; replacement frames only if they read badly in play.
5. A browser playtest at render scale 2 on light and dark rooms (glow fringes on the sun-ring and bolt frames).
