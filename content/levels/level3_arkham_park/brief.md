# Level 3: Arkham Park (`level3_arkham_park`)

Evan crosses a quiet, weathered district to find Tim, can buy ichor from him, and finds a medical-study notice
pasted over a graffiti figure's hand. Follows Level 2 (diner door hands over), leads toward the proposed
Level 4, New Innsmouth Hospital (`level4_new_innsmouth`).

- Level: `level3_arkham_park.level.json` (master; injected by `tools/build_prototype.py` as `L3`)
- Dialogue: `dialogue/l3_tim.dialogue.json`, `l3_medical_flyer.dialogue.json`, `l3_sketch_view.dialogue.json`
- Source: ChatGPT handoff `Level3_Arkham_Park_Handoff.zip` (2026-11-28); its README is kept as `handoff_README.md`.
  All dialogue is newly drafted from the recovered outline, not manuscript text.
- Tests: `tests/regression/level3.js` (29 checks, run by `harness.py run`).

## Route
outskirts → boulevard (optional viewpoint at x 515–665: sketch pose + line) → tower door (back edge, x≈1140)
→ lobby → stairs → Tim's apartment → back out → boulevard east (locked until `l3_tim_spoken`) → notice wall
(flyer reads automatically in the aisle) → east edge (needs `l3_flyer_read`) → completion screen.

## Changes made on integration (vs. the handoff)
- `give_item: ichor_half` → registered id `ichor_half_vial`.
- Flyer trigger re-arms (`once: false`, `if: not_flag l3_flyer_read`) so an interrupted read can be reopened.
- New spawn `boulevard.from_flyer` (x 1360); coming back from the notice wall no longer lands at the tower door.
- Final exit is a `todo` ("Finish Level 3 …") instead of `end_level: level4_new_innsmouth`, so `validate.py --strict`
  stays green; the engine shows the Level 3 completion screen. Switch it to `end_level` when Level 4 exists.
- Narrator lines wrapped `*like this*`.
- Backgrounds: recipes `haven_facade_03/04/05`, `haven_arkham_lobby_01`, `haven_tim_apartment_01` in
  `art/atlases/prototype/haven_kit.json`, plus a per-room `grade` (cold desaturated daylight, horizon fog; dim amber interiors).
- Props mapped to library frames (see each prop's `notes`); the closed shop, lift display, apartment window and
  graffiti/flyer moved into the room recipes.

## Engine support added for this level
- Dialogue **choice `effects`** now run when the choice is picked (they were silently ignored before; Tim's purchase
  depends on it).
- `anim` effect: a looping hero pose (`sketch`), cancelled by moving.
- Room `grade` (saturate, brightness, tint, tint_alpha, fog, fog_color) and recipe `decals`
  (`graffiti_hooded`, `study_flyer`, code-drawn), interior `window_view: "overcast"`.
- `give_item` takes the display name/description from `content/items/` (new injected constant `ITEMS`).
- Rooms narrower than the screen still fill it.

## Open
- [CANON?] Tim's lines, his prices (20/12 Marks borrowed from the prologue dealer), the flyer wording and the chronology.
- Art (Priority A): Tim idle/talk sheet (stand-in: npc cell `x3`), graffiti + flyer (+ close-up), grey tower facade
  with one lit window, fog skyline (`todo_arkham_fog_skyline`). Priority B: worn pavers, lobby/apartment pieces,
  sofa (stand-in: prop-board booth), cluttered table (stand-in: crates), empty planter and signpost.
- A direct start from the menu has 0 Marks (no balance is authored), so the shop is only testable after a hand-over
  with Marks or via the test probe.
