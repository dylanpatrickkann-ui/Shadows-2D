# Level 3: Arkham Park (`level3_arkham_park`)

Evan crosses a quiet, weathered district to find Tim, can buy ichor from him, and finds a medical-study notice
pasted over a graffiti figure's hand. Follows Level 2 (diner door hands over), leads toward the proposed
Level 4, New Innsmouth Hospital (`level4_new_innsmouth`).

- Level: `level3_arkham_park.level.json` (master; injected by `tools/build_prototype.py` as `L3`)
- Dialogue: `dialogue/l3_tim.dialogue.json`, `l3_medical_flyer.dialogue.json`, `l3_sketch_view.dialogue.json`
- Source: ChatGPT handoff `Level3_Arkham_Park_Handoff.zip` (2026-11-28); its README is kept as `handoff_README.md`.
  All dialogue is newly drafted from the recovered outline, not manuscript text.
- NPC & quest expansion: ChatGPT `Arkham_Park_NPC_Quests_v2.zip` (2026-11-28), merged as additions only; README and
  merge guide kept as `handoff_npc_quests_v2_README.md` / `handoff_npc_quests_v2_merge_reference.json.txt`.
- Tests: `tests/regression/level3.js` (69 checks, run by `harness.py run`).
- Start balance: `player.marks: 20`. A fresh start gives Evan 20 Marks; a hand-over from Level 2 keeps a higher balance and
  tops a lower one up to 20, so a full ichor vial is always affordable.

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
- **Approved painted rooms (author, 2026-12-21, decision A5):** `tim_apartment` and `flyer_lane` draw painted plates instead of the
  recipes below; `tim_apartment` keeps its authored lighting (work lamp, window).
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

## Optional NPCs and quests (v2)
| NPC (cell) | Where | Dialogue | Role |
|---|---|---|---|
| Merrit (a0) | outskirts x 420 | `arkham_merrit_dialogue` | Flavour; points to Tim's lit window; reacts once Tim is found |
| Nessa (a1) | boulevard x 205, beside a maintenance panel | `arkham_nessa_dialogue` | **Technical Difficulties** |
| Mrs. Venn (a2) | boulevard x 720, by the bench/overlook | `arkham_venn_dialogue` | **Last Mile** recipient, **The Forgotten Towers** |
| Kit (a3) | boulevard x 1260, paces ±45 by the tower | `arkham_kit_dialogue` | **Last Mile** giver; graffiti lore after the flyer |

- **Technical Difficulties:** Nessa asks → `arkham_diagnostic_started`. The terminal (`haven_tech_03`, x 940 rear) is an
  explicit-interact trigger (`"on": "interact"`, E prompt), only once asked and until read (`arkham_diagnostic_terminal`
  → `arkham_diagnostic_read`). Report "Thirty-one degrees…" → +8 Marks + `arkham_diagnostic_complete`, once. "Four hundred
  degrees" ends the talk; retry by talking again. Declining sets nothing.
- **Last Mile:** Kit gives `arkham_sealed_parcel` (key item; no sell/discard/use path exists) → Mrs. Venn takes it
  (parcel takes priority over the sketch) → Kit pays +6 Marks once. Delivery is offered and stays reachable after the flyer.
- **The Forgotten Towers:** the viewpoint sets `arkham_skyline_sketched` whether or not Venn was met; showing her gives
  `arkham_forgotten_towers` once. No Marks. (No saves exist yet, so no flag migration is needed.)
- Rewards sit on choice effects guarded by the completion flag in both the entry rule and the choice `if`, so they can't repeat.
- Adaptations: Kit's graffiti talk closes with his thanks once the delivery is paid; declining the parcel gets a new
  Venn line (`later`); terminal readout lines are narrator italics. Lines otherwise as supplied ([CANON?] original game text).
- Sprites: `tools/cut_npc_sheets.py` cuts `art/source/2026-11-28_arkham_*_v1.png` (4x4: idle, talk, walk, gestures) into
  112 px cells (feet 56,108; heights 63/62/57/62) appended to `npc_atlas` as `a0-a3_<anim><n>`. Engine: 4-frame idle/talk/walk
  loops, a gesture frame at the start of every other line (`NPCGEST`), `wander` pacing for Kit.

## Tim recovery pack (2026-11-28)
- `Tim_Arkham_Park_Recovery.zip`: `l3_tim` is byte-identical to the integrated dialogue (live copy keeps the
  `ichor_half_vial` id fix); Tim's placement (tim_apartment x 480, y 270, facing left) already matches. Still no Tim sprite
  in any archive: he keeps the stand-in cell x3 (not one of the quest NPCs). README kept as `handoff_tim_recovery_README.md`.
- Art: `art/source/2026-11-28_arkham_interior_asset_sheet_v1.png` and `..._arkham_district_tileset_v1.png`.
  `tools/cut_env_pieces.py` cuts 23 pieces (`haven_ark_*`) into a strip below the kit atlas. Used for: worn sofa,
  cluttered table + chair, armchair, dead plant, radiator, bin, shelf, painting, sconces, deco door and boarded window
  (apartment); damaged lift doors, metal stair door, plant, radiator (lobby); grey-tower entrance and three closed
  shopfronts (boulevard); empty planter and utility box (outskirts); Nessa's cabinet and the diagnostic terminal.
- Library props in a graded room are now drawn with that room's grade, so they match the dim walls.

## Open
- [CANON?] Tim's lines, his prices (20/12 Marks borrowed from the prologue dealer), the flyer wording and the chronology.
- Art still needed: Tim idle/talk sheet (stand-in: npc cell `x3`), graffiti + flyer (+ close-up), fog skyline
  (`todo_arkham_fog_skyline`), worn pavers / interior floor tiles, mailboxes, empty signpost.
