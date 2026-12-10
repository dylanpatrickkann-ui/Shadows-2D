# Chuck (`chuck`) — character context

Kind: npc · master: `content/npcs/chuck.npc.json` · bio: `design/characters/chuck.md` · speaker: `chuck`

Levels: level1_errand, level2_breakfast · spoken lines: 60 · tracker: type=npc, written=yes, art_requested=yes, art_in=yes, integrated=yes, tested=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/chuck.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/chuck_illustrated_2026-12-03/2026-12-03_chuck_core_candidate_v1.png` sha256 `2efe2f25890aa7fe…` approved 2026-12-03

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `chuck` | `art/atlases/prototype/chuck_illustrated.png` | 3584×2688 | 448×448 @x4 (logical 112.0) | 46 | call_radio:1, idle:4, investigate:6, jump:4, land:2, run:8, sidearm:8, talk:4, walk:8, watch_cover:1 | approval **not_recorded** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (shared) |
| `chuck_diner` | `art/atlases/prototype/chuck_diner_illustrated.png` | 2688×448 | 448×448 @x4 (logical 112.0) | 13 | idle:8, talk:4, think:1 | approval **not_recorded** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (shared) |
| `skyrail_pairs` → `pair_evan_chuck_train` | `art/atlases/prototype/skyrail_pairs_atlas.webp` | 3840×256 | 320×256 @x4 (logical 64.0) | 7 | chuck_explains:1, evan_headache:1, evan_responds:1, evan_withdraws:1, idle:1, quiet_hangover:1, shared_silence:1 | approval **other** · resolution hd (x4) · slicing sliced · packing packed · engine loaded (level_scoped) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| chuck_brewer_approved_base | rolled-sleeve beige shirt, tie, shoulder holster and dark trousers / approved base sprite sheet with movement, interacti | design_approved | Six diner poses normalized; remaining movement, combat and portrait rows deferred. / Seated diner subset uses the additive chuck_diner package; original chuck.png retained for other uses. | 2 |
| chuck_diner_seated | rolled-sleeve beige shirt, tie, shoulder holster and dark trousers / Six seated poses: neutral, talk, thinking, coffee h | integrated | Visually inspected at gameplay scale beside Evan in headless Edge; author review pending. / Superseded by chuck_illustrated_haven_v1. | 2 |
| chuck_illustrated_haven_v1 | rolled-sleeve ivory shirt, dark tie, brown shoulder holster, dark trousers and brown shoes / illustrated idle, walk, tal | integrated | — / — | 1 |


Open visual debt (active records, first items):

- chuck_brewer_approved_base: Prioritize the seated / coffee frames for the breakfast diner scene.
- chuck_brewer_approved_base: Verify detail and scale beside Evan; align Chuck inside the existing booth with no floating torso.
- chuck_diner_seated: Six authored poses provide a low-frame-count coffee and gesture cycle; no additional in-between artwork.
- chuck_diner_seated: Standing, combat, gear and portrait rows are outside this diner pass.
- chuck_illustrated_haven_v1: Portraits and separate gear use the earlier source.


## Dialogue

`diner_sunday_breakfast`, `steamworks_balcony_talk`, `steamworks_entrance_talk`, `steamworks_hallway_talk`, `steamworks_skyrail_talk`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
