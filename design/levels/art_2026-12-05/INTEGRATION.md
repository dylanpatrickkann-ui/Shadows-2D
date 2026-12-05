# Art and content handoffs, 2026-12-05: integration record

Eight packages (the Book One combat handoff was already integrated in `5de7e0a`; its second copy was identical).
Handoff READMEs, manifests and cue documents are kept verbatim under `handoffs/`. Source boards are byte-identical
copies under `art/source/<package>_2026-12-05/` with `PROVENANCE.json` (SHA-256 per file). No ZIP is kept.

## Pipeline and fidelity

All runtime art is built by `tools/build_board_atlas.py` from `art/requests/*.board_atlas.json` (explicit source rects,
per-board matte, one scale per board, feet/canvas anchors) into lossless WebP atlases. New matte modes: `backdrop`
(flat painted backdrop incl. enclosed gaps, colour-based rim alpha, edge unmixing) and a checker model for the RGB
"fake transparency" boards; new cut mode `keep: "canvas"` for fixed animation canvases.

Density rule: atlas px per logical px ≥ room zoom × render scale (2).

| Atlas | Density | Worst use | Needed | Decoded | On disk |
|---|---|---|---|---|---|
| arkham_tim (cast, lazy `arkham`) | 6 | tim_apartment zoom 2.2 × scale 1.25 | 5.5 | 20.7 MiB | 0.7 MiB |
| haven_weathered_kit (im 17) | 3 | Arkham rooms zoom 1 | 2 | 17.2 | 3.3 |
| arkham_story_kit (im 18) | 3 | flyer close-up ≤ 337 logical | ≤ 2.7 | 3.2 | 0.7 |
| haven_items_kit (im 19) | 8 | inventory detail ≤ 4× | 8 | 30.1 | 8.0 |
| haven_engineering_kit (im 20) | 8 | library | – | 31.4 | 6.7 |
| haven_vfx (im 21) | 3 | library | – | 11.1 | 1.0 |
| haven_phone_ui (im 22) | 2 (×0.5) | phone bubbles ≈ 0.74 | 1.5 | 13.0 | 2.1 |
| opening_fx (im 23) / opening_backdrops (im 24) | 2 | poster 404 plate px, Haven 470 | ≤ 2 | 35.2 / 16.0 | 3.9 / 2.6 |
| medical_staff_cast (lazy study, l5test, infil) | 6 | Level 6 research_lobby zoom 3 | 6 | 62.0 | 1.9 |
| study_group / study_physician / study_hero_scene casts | 6 | Study zoom 2 | 4 | 41.3 / 31.0 / 41.3 | 1.3 / 0.9 / 1.5 |
| haven_military_cast / haven_mech_soldier_cast | 6 | library | – | 41.3 / 41.3 | 1.5 / 2.0 |

Memory per level (new atlases only, decoded RGBA; cast frames are sliced into per-frame canvases on first use, and
mirrored copies are made lazily, so the live figure can reach about twice the cast numbers):
- Level 3 Arkham Park: +71 MiB (Tim 21, weathered 17, story 3, items 30 when the inventory shows an item). The 0.7 MiB
  x3 stand-in `tim_atlas.png` was removed.
- Level 5 The Study: +176 MiB (four casts). The legacy `level5_cast` stays loaded (shared, still used by Xeras/Sadem
  fallbacks, Alex companion, commuters and the legacy receptionist).
- Level 6 Infiltration: +62 MiB (medical_staff_cast).
- Opening: +64 MiB overlays + 78 MiB for the 13 plates (each decoded only while its room is shown).
- Library only (not loaded by any level): military 83 MiB, engineering 31 MiB, VFX 11 MiB.

Known fidelity limits: the opening plates are 1672 × 941 generations (below the 1920 × 1088 canvas; drawn with smooth
scaling, no claim of native detail); the alarm-reach canvas is 512 px and is shown ~1.26× at the 2× render scale
(source-limited). Nothing was downscaled on import; every atlas is lossless.

## What changed in play

**Level 3 Arkham Park** — Tim is the illustrated cast (`arkham_tim`, id `tim` kept; position, dialogue, 20/12 marks,
flags unchanged). `l3_tim` cues: moon (look up → point, held), answer/shop/leave/after back to idle, the full-vial
choice plays the one-shot `sale` (held on the hand-off until `leave`), the half-vial choice a generic `handoff` (the
drawn vial is full, so the half purchase never shows it). Six Tim portraits are wired (expressions on moon, answer,
shop, sold). The notice-wall recipe decals draw the illustrated graffiti and flyer (the painted `flyer_lane` plate
already contains both); the `flyer` node of `l3_medical_flyer` shows the readable close-up (`closeup` effect). The
outskirts and boulevard skies carry the fog skyline (`hvw_fog_skyline`, sky horizon layer); the "Interim" notes are gone.
Tower lobby: mailbox bank, directory and intercom; outskirts: blank signpost. Inventory art: parcel, sketch, full and
half vial (`icon` on the item records).

**Level 5 The Study** — six subjects: participants 01, 02, 06, 10 + Evan and Alex, each with an always-drawn
`study_chair` (the new frames carry no chair). 02 moved to the former 04 seat and 10 to the former 09 seat; 01 and 06
keep theirs (Sadem's staging untouched). Removed placements and `npc_anim` references: 03, 04, 05, 07, 08, 09, 11
(`tools/layout_level5.py` updated the same way). Staging: 02 slump → floor at weakness; 10 slump → unconscious_seated
(held, never floor); 01 slump → floor as Alex goes down; 06 slump before the white-haired doctor leans, floor during
the intrusion. The waits of the removed actors are kept, so every beat lands at its old time. Student (05) and elderly
woman (11) dialogue files stay in the library, unattached (reassigning the student to 02 needs author approval).
Interview: Evan sits in the painted chair (`evan_scene_b` interview poses), the doctor stays seated behind the desk
(question / seat_note / observe / waiver_offer), the pose clears on black before the lounge. Lounge wait: seat →
recline → phone → impatient → relieved, then Evan stands for Alex's exchange. Vitals: Evan on the exam table (cuff,
listen, talk, amused), then Alex in the same place (`alex_vitals`, shown while `l5_vitals_alex_on_table`; offer_wrist
for the pulse, joke, look_away, neutral) with the nurse's poses; `l5_vitals_done` and the objective unchanged. Group
admin: attending doctor tablet_read → talk → instruct → observe. All flags, checkpoints, Sadem, Xeras, fade, end_level
and skip unchanged.

**Medical staff** — receptionist, nurse, lab tech and orderly use `medical_staff_cast` in Level 5, its test level and
Level 6. Level 6 `admission_guard`, `records_guard`, `stair_guard` and `resting_employee` (and the admission dialogue's
guard speaker) use `receptionist_legacy`, an engine alias that keeps the old receptionist cell. "Doctor" label kept for
`doctor_vitals`.

**Opening (new game)** — new level `opening` (`tools/layout_opening.py` → `content/levels/opening/`), started by the
"New game (opening)" button; the Prologue button still starts `prologue_party` directly. Thirteen painted shots:
BG-001 Elysium (drifting edge smoke), BG-002 the fall (dragons at three depths, smoke bank), BG-003 the imperial hall,
BG-004 Haven (dusk sky, isolated Haven, three cloud strips), BG-005 the Project (push-in, monitor states on the visible
screen, the second shadow rising behind the glass, last irregular pulse, cut to black), Alex's alarm (reach / contact /
withdraw over the 07:00 clock), the phone close-up (runtime UI: "You awake?", typing, "unfortunately"), Evan waits,
Alex emerges, the final morning walk with the recruitment poster in the kiosk, then the extension: skatepark, sunset
overlook, evening approach. Narration is runtime dialogue text, verbatim from `design/general_design_notes.md`. The
extension lines are the handoff's **proposed** dialogue, marked for author review in each dialogue file. Every shot is
skippable (hold Esc/Tab/I or the Skip control) and a skip goes straight to the Prologue. The hand-over is a fresh start
of `prologue_party` (Alex only, drunk, its own intro once, no carried marks/items/flags).

**Libraries (Book Two ready, no placements)** — `haven_military_cast` (officer, enlisted guard, red-eyed guard, warlock
coat), `haven_mech_soldier_cast`, `haven_items_kit` (personal items: sketchpad, wristband, belongings, food and drink,
phone states, ichor pouch/vials/box, medical supplies), `haven_engineering_kit` (Emera's tablet, grenades, multitool,
repair kit, rifle, trail sensor, wrench; 12 components), `haven_vfx` (explosion, smoke, electric discharge — the shared
base for future lightning magick — arcane discharge, welding, six device lights), `haven_weathered_kit` floors,
`haven_phone_ui` templates. Story-specific art stays separate (`arkham_story_kit`, Tim, `item_*`).

**Talent system** — no ability art key is satisfied or changed by these packages (`tools/combat_art_inventory.py
--check` passes; the 102 missing combat keys are unchanged). The new kits use their own id prefixes and atlas slots
(im 17–24), so they cannot shadow combat keys.

## Engine additions (index.code.html)

Kit registration im 17–24 and seven lazy casts; `LEGACY_ALIAS` (receptionist_legacy); hero scene fallback to
`<hero>_scene_b`; effects `closeup`, `hero_place`, `phone`; script step `{"pose": null}`; sky `skyline` layer;
illustrated recipe decals; item `icon` art in the inventory; `hBlitS` (scaled kit frame); cinematic `skip_end`, queued
cinematic start after a script, `freshNext` level hand-over; the opening level. Documented in
`design/rules/content-format.md` and `design/rules/cinematics.md`.

## Checks

- `python tools/validate.py`: OK. `python tools/build_registry.py`: written. `tools/combat_art_inventory.py --check`: OK.
- `python tests/regression/harness.py run`: 0 unexpected baseline differences; every new or changed probe passes
  (Level 5 88/88 incl. six subjects / four chairs / three on the floor; Cinematics 71/71 incl. new game → opening →
  fresh prologue, skip from the first and the phone shot, direct prologue start; Level 3 Tim purchase paths; Level 6).
  Pre-existing failures, unchanged by this work: Level 3 "every room composes from a Haven recipe", Room lighting
  "existing rooms: no lighting pass", Room fog drift speed; pytest `tests/render_room` (2) and `tests/fog` (2);
  `tests/validator/test_v4_rules.py` (1) — all fail identically on the previous main.
- Room renders at 2×: Arkham outskirts, tower lobby, Tim's apartment; Study group room, interview, lounge, testing
  wing, research lobby; staged interview / lounge / vitals poses; all thirteen opening shots.

## Unresolved

1. Ichor canon: the Arkham board draws ichor as a red liquid vial (bound to `ichor_vial` / `ichor_half_vial`); the
   Personal Items pack draws corked vials of red flakes and a pouch (library only). Author decision needed.
2. Tim: shorter beard on the sale board than on the canonical idle sheet; no half-vial art.
3. Study: the plate's exam table is higher than the seated vitals frames, so Evan/Alex sit on its front edge; the
   seated interview doctor shows only head and shoulders above the desk; the Evan ↔ Alex swap on the table is a cut;
   `lounge_doorway` and `pulse_ready` imported but unstaged.
4. Opening: district lights-off masks, red tube flow, candle flicker and banner sway (BG-003), Haven's cyan reveal
   lights, monitor perspective mapping (flat fit now), second-shadow opacity, alarm/monitor audio, Alex's skate landing;
   the poster's science graphic is not the canonical emblem; extension dialogue wording awaits author review;
   `haven_morning_street` and `haven_reveal_reference` are reference only.
5. Generators: `tools/layout_level5.py` no longer reproduces the hand-tuned Level 5 JSON byte-for-byte (pre-existing
   drift, now noted in its header); the Python room renderer (`tools/roomrender`) still draws the code decals and does
   not port the skyline layer, closeup or phone overlays (the browser renderer and the game do).

## Superseded, safe to remove (kept until the author agrees)

- `art/source/haven_tim_military_2026-12-05/tim/tim_idle_talk_handoff.png`, `tim/tim_portraits.png` (older Tim design;
  status `superseded` in PROVENANCE.json).
- `level5_cast` cells for receptionist, nurse, lab tech, orderly, interview/attending doctor and participants 01, 02,
  06, 10 (no longer drawn; the receptionist cell is still used through `receptionist_legacy`). The cells for 03, 04, 05,
  07, 08, 09, 11 are the archived Book Two designs: keep.
- Removed already: `art/atlases/prototype/tim_atlas.png` (x3 stand-in) and its `tim` meta entry.
- Reference only, not runtime: `reference_only/` folders (receptionist alternate, warlock long-coat alternate) and the
  two Emera `alternates/` (not imported).
