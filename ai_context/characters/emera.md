# Emera (`emera`) — character context

Kind: hero · master: `content/characters/emera.char.json` · bio: `design/characters/emera.md` · speaker: `emera`

Levels: emera_drone_bay, level5_the_study, test_utilities · spoken lines: 7 · tracker: type=character, written=yes

Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/emera.webp`

Canonical art reference (full resolution; fetch only for detailed art direction): `art/source/emera_illustrated_2026-12-03/2026-12-03_emera_core_candidate_v1.png` sha256 `33e43abf21f1724f…` approved 2026-12-03

## Runtime art packages (separate status tracks)

| package | atlas | px | cell | frames | anims (frames) | status |
|---|---|---|---|---|---|---|
| `emera` | `art/atlases/prototype/emera_atlas.png` | 1792×336 | 112×112 @x1 (logical 112.0) | 43 | crouch_work:5, hurt:2, idle:7, interact:1, jump:4, land:2, run:8, talk:6, walk:8 | approval **integrated** · resolution legacy_1x (x1) · slicing sliced · packing packed · engine loaded (shared) |


## Art lifecycle records (`art/character_art_registry.json`)

| record | outfit / package | status | frame / runtime | visual debt |
|---|---|---|---|---|
| emera_base | base work outfit (teal utility jacket, goggles, tool belt, backpack) / 43 hero frames: idle 7, walk 8, run 8, jump 4, la | integrated | Extraction and runtime checked headless (tests/regression/hospital_escape.js, review shots). Author frame review pending. / Playable hero of emera_drone_bay (Emera roster). | 0 |
| emera_illustrated_haven_v1 | base work outfit: teal utility jacket, goggles, tool belt and backpack / illustrated movement, conversation, repair, dep | frame_approved | — / — | 5 |


Open visual debt (active records, first items):

- emera_illustrated_haven_v1: Review motion cadence, mirrored facing and jump/land transitions in the regular game.
- emera_illustrated_haven_v1: Check repair/deploy hand contact, prop placement, collision alignment and scene occlusion in the mining-drone bay.
- emera_illustrated_haven_v1: Four prop sizes are proposed; no scene placements or collision values changed.
- emera_illustrated_haven_v1: Review portrait and scene-override consistency before activation.


## Portraits (12) — `art/atlases/prototype/portraits_atlas.png`

`neutral`, `talk`, `concerned`, `determined`, `surprised`, `confused`, `happy`, `amused`, `frustrated`, `hurt`*, `angry`, `in_thought`

(* explicit: used only when a line asks for it)


## Dialogue

`bay_call`, `l5_train_opening`


## Retrieval

- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.
- Frame names: `ai_context/registry/animations.json` → the package key; full list in `art/atlases/prototype/atlas_meta.json`.
- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).
